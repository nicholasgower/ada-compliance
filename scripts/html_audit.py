#!/usr/bin/env python3
"""Conservative static WCAG triage for HTML pages.

This is a lead generator, not a conformance test. Every finding must be confirmed in the rendered
page, and the manual checks it prints still have to be done. It covers machine-checkable signals
only: names, labels, language, titles, parsing, risky ARIA, autoplay, viewport zoom locks, and a
few CSS patterns.

Usage:
    python html_audit.py https://example.com
    python html_audit.py https://example.com --crawl --max-pages 15 --json audit.json
    python html_audit.py --file page.html --file other.html
    python html_audit.py https://example.com --max-per-rule 20 --fail-on major

Exit codes: 0 clean (or below --fail-on), 1 at/above --fail-on, 2 error.
"""

from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from html.parser import HTMLParser

VERSION = "1.0"
TOOL = "html_audit.py"
DEFAULT_UA = "ADAAudit/1.0 (static WCAG triage; contact the site owner before large crawls)"

VOID_ELEMENTS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
    "param", "source", "track", "wbr",
}

AUTO_CLOSE = {
    "p": {"p"},
    "li": {"li"},
    "dt": {"dt", "dd"},
    "dd": {"dt", "dd"},
    "tr": {"tr"},
    "td": {"td", "th"},
    "th": {"td", "th"},
    "option": {"option"},
    "thead": {"tbody", "tfoot"},
    "tbody": {"tbody", "tfoot"},
}

SKIP_EXTENSIONS = {
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".zip", ".gz", ".tar",
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif", ".svg", ".ico", ".mp4", ".m4v",
    ".mov", ".mp3", ".wav", ".ogg", ".webm", ".css", ".js", ".json", ".xml", ".txt",
}

SKIP_URL_PATTERN = re.compile(
    r"/(log-?out|sign-?out|delete|remove|unsubscribe|destroy)(/|$|\?)", re.IGNORECASE
)

GENERIC_ALT = {
    "image", "photo", "picture", "graphic", "logo", "icon", "banner", "spacer",
    "image here", "photo here", "picture here", "alt", "decorative", "placeholder",
}

AMBIGUOUS_LINK_TEXT = {
    "click here", "here", "read more", "more", "learn more", "this link", "link",
    "details", "continue", "go", "see more", "view more",
}

# Rule metadata. severity is the default before impact review.
RULES: dict[str, dict] = {
    "page-title": {
        "sc": "2.4.2", "level": "A", "severity": "major", "confidence": "high",
        "title": "Page has no descriptive title",
        "fix": "Add a unique, descriptive <title>; put the page-specific information first.",
    },
    "html-lang": {
        "sc": "3.1.1", "level": "A", "severity": "major", "confidence": "high",
        "title": "Page language is not set",
        "fix": 'Add lang="en" (or the correct BCP 47 tag) to <html>.',
    },
    "html-lang-invalid": {
        "sc": "3.1.1", "level": "A", "severity": "minor", "confidence": "review",
        "title": "Page language tag looks invalid",
        "fix": "Use a valid BCP 47 language tag (for example en, en-US, es, zh-Hant).",
    },
    "img-alt": {
        "sc": "1.1.1", "level": "A", "severity": "major", "confidence": "high",
        "title": "Image has no text alternative",
        "fix": 'Add alt text that serves the same purpose, or alt="" if the image is decorative.',
    },
    "img-alt-quality": {
        "sc": "1.1.1", "level": "A", "severity": "minor", "confidence": "review",
        "title": "Image alt text looks like a filename or placeholder",
        "fix": "Replace with a description of the image's purpose in context, or alt=\"\" if decorative.",
    },
    "input-image-alt": {
        "sc": "1.1.1", "level": "A", "severity": "major", "confidence": "high",
        "title": "Image submit button has no text alternative",
        "fix": "Add alt or aria-label that names the action (for example alt=\"Search\").",
    },
    "area-alt": {
        "sc": "1.1.1", "level": "A", "severity": "major", "confidence": "high",
        "title": "Image map area has no text alternative",
        "fix": "Add alt text that names the destination or action.",
    },
    "svg-name": {
        "sc": "1.1.1", "level": "A", "severity": "minor", "confidence": "review",
        "title": "Inline SVG has no accessible name",
        "fix": "Add role=\"img\" and a <title> or aria-label, or aria-hidden=\"true\" if decorative.",
    },
    "button-name": {
        "sc": "4.1.2", "level": "A", "severity": "major", "confidence": "high",
        "title": "Button has no accessible name",
        "fix": "Add text, aria-label, or aria-labelledby; icon-only buttons need a name.",
    },
    "link-name": {
        "sc": "4.1.2", "level": "A", "severity": "major", "confidence": "high",
        "title": "Link has no accessible name",
        "fix": "Add link text, alt text on the image, or aria-label; never leave an empty link.",
    },
    "link-ambiguous": {
        "sc": "2.4.4", "level": "A", "severity": "minor", "confidence": "review",
        "title": "Link text is ambiguous out of context",
        "fix": "Make the link text describe the destination, or give it programmatic context.",
    },
    "javascript-href": {
        "sc": "2.1.1", "level": "A", "severity": "minor", "confidence": "review",
        "title": "Link uses a javascript: URL",
        "fix": "Use a real href to a URL, or a <button> with keyboard handling; javascript: links break "
               "open-in-new-tab, status preview, and some AT.",
    },
    "form-label": {
        "sc": "3.3.2", "level": "A", "severity": "major", "confidence": "high",
        "title": "Form control has no label",
        "fix": "Add a <label for>, aria-label, or aria-labelledby; a placeholder is not a label.",
    },
    "placeholder-label": {
        "sc": "3.3.2", "level": "A", "severity": "major", "confidence": "review",
        "title": "Form control relies on placeholder text as its label",
        "fix": "Add a persistent visible label; placeholder disappears on input and is not reliable.",
    },
    "empty-label": {
        "sc": "1.3.1", "level": "A", "severity": "minor", "confidence": "review",
        "title": "Label element is empty",
        "fix": "Put the field's visible label text inside the label element.",
    },
    "label-for-missing": {
        "sc": "1.3.1", "level": "A", "severity": "minor", "confidence": "high",
        "title": "Label points to a missing control",
        "fix": "Make label[for] match the control's id, or nest the control inside the label.",
    },
    "duplicate-id": {
        "sc": "4.1.1 (2.1)", "level": "A", "severity": "minor", "confidence": "high",
        "title": "Duplicate id values",
        "fix": "Make ids unique; duplicates break label, aria-labelledby, and anchor references. "
               "4.1.1 was removed in WCAG 2.2 but is still required by WCAG 2.1 AA.",
    },
    "heading-empty": {
        "sc": "1.3.1", "level": "A", "severity": "minor", "confidence": "high",
        "title": "Empty heading",
        "fix": "Remove the empty heading or put the section title inside it.",
    },
    "heading-skip": {
        "sc": "1.3.1", "level": "A", "severity": "minor", "confidence": "review",
        "title": "Heading levels skip",
        "fix": "Use heading levels for structure, not styling; avoid skipping levels for no reason.",
    },
    "no-h1": {
        "sc": "2.4.6", "level": "AA", "severity": "advisory", "confidence": "review",
        "title": "Page has no h1",
        "fix": "Give the page a single top-level heading that matches its purpose; not a strict WCAG failure.",
    },
    "positive-tabindex": {
        "sc": "2.4.3", "level": "A", "severity": "major", "confidence": "review",
        "title": "Positive tabindex changes focus order",
        "fix": "Use tabindex=\"0\" or natural DOM order; positive values create an unpredictable sequence.",
    },
    "aria-hidden-focusable": {
        "sc": "4.1.2", "level": "A", "severity": "major", "confidence": "review",
        "title": "aria-hidden hides a focusable element",
        "fix": "Remove aria-hidden, or remove the element from the tab order and make it truly inactive.",
    },
    "viewport-zoom": {
        "sc": "1.4.4", "level": "AA", "severity": "major", "confidence": "review",
        "title": "Viewport meta disables or limits zoom",
        "fix": "Remove user-scalable=no and maximum-scale values below 5; allow pinch zoom.",
    },
    "autoplay-audio": {
        "sc": "1.4.2", "level": "A", "severity": "major", "confidence": "high",
        "title": "Media autoplays with sound",
        "fix": "Remove autoplay, start muted, or provide a pause/stop control near the start of the page.",
    },
    "autoplay-video": {
        "sc": "2.2.2", "level": "A", "severity": "minor", "confidence": "review",
        "title": "Muted video autoplays",
        "fix": "Provide a pause/stop control if it runs longer than five seconds alongside other content.",
    },
    "marquee": {
        "sc": "2.2.2", "level": "A", "severity": "major", "confidence": "high",
        "title": "Obsolete moving content element",
        "fix": "Replace <marquee>/<blink> with CSS animation that can be paused, stopped, or hidden.",
    },
    "meta-refresh": {
        "sc": "2.2.1", "level": "A", "severity": "major", "confidence": "review",
        "title": "Page redirects or refreshes on a timer",
        "fix": "Remove the timed refresh; use a server redirect or a user-initiated action.",
    },
    "iframe-title": {
        "sc": "4.1.2", "level": "A", "severity": "major", "confidence": "high",
        "title": "Frame has no title",
        "fix": "Add a title that names the frame's content or purpose.",
    },
    "object-title": {
        "sc": "1.1.1", "level": "A", "severity": "major", "confidence": "review",
        "title": "Embedded object has no accessible name",
        "fix": "Add a title or aria-label, and a text alternative for the embedded content.",
    },
    "table-headers": {
        "sc": "1.3.1", "level": "A", "severity": "major", "confidence": "review",
        "title": "Data table has no header cells",
        "fix": "Use <th> with scope for row/column headers; keep layout tables free of table semantics.",
    },
    "table-presentation": {
        "sc": "1.3.1", "level": "A", "severity": "minor", "confidence": "review",
        "title": "Table marked presentational still has table semantics",
        "fix": "Remove role=\"presentation\" from a real data table, or remove headers/caption from a layout table.",
    },
    "table-scope": {
        "sc": "1.3.1", "level": "A", "severity": "advisory", "confidence": "review",
        "title": "Header cells have no scope",
        "fix": "Add scope=\"col\" or scope=\"row\"; use headers/id for complex tables.",
    },
    "skip-link": {
        "sc": "2.4.1", "level": "A", "severity": "major", "confidence": "review",
        "title": "No skip mechanism found before a long navigation",
        "fix": "Add a visible-on-focus skip link to main content, or an equivalent bypass mechanism.",
    },
    "main-missing": {
        "sc": "1.3.1", "level": "A", "severity": "advisory", "confidence": "review",
        "title": "No main landmark",
        "fix": "Wrap the primary content in <main> (one per page).",
    },
    "main-multiple": {
        "sc": "1.3.1", "level": "A", "severity": "minor", "confidence": "high",
        "title": "More than one main landmark",
        "fix": "Keep one visible <main>; hide inactive views from assistive technology.",
    },
    "nav-label": {
        "sc": "1.3.1", "level": "A", "severity": "advisory", "confidence": "review",
        "title": "Multiple navigation landmarks are not named",
        "fix": "Give each <nav> an aria-label that describes its purpose.",
    },
    "autocomplete": {
        "sc": "1.3.5", "level": "AA", "severity": "minor", "confidence": "review",
        "title": "Field collecting user information has no autocomplete token",
        "fix": "Add the matching autocomplete token (email, tel, name, street-address, postal-code, ...).",
    },
    "password-autocomplete": {
        "sc": "3.3.8", "level": "AA", "severity": "major", "confidence": "review",
        "title": "Password field does not declare its authentication purpose",
        "fix": "Use autocomplete=\"current-password\" or \"new-password\"; allow paste and password managers.",
    },
    "video-captions": {
        "sc": "1.2.2", "level": "A", "severity": "major", "confidence": "review",
        "title": "Video has no captions track",
        "fix": "Add an accurate <track kind=\"captions\"> or burned-in captions; verify accuracy.",
    },
    "audio-transcript": {
        "sc": "1.2.1", "level": "A", "severity": "major", "confidence": "review",
        "title": "Audio has no transcript nearby",
        "fix": "Provide an equivalent transcript next to the audio.",
    },
    "canvas-fallback": {
        "sc": "1.1.1", "level": "A", "severity": "minor", "confidence": "review",
        "title": "Canvas has no fallback or accessible name",
        "fix": "Add fallback text inside <canvas> and an accessible name for the widget.",
    },
    "outline-none": {
        "sc": "2.4.7", "level": "AA", "severity": "major", "confidence": "review",
        "title": "CSS suppresses outlines without a visible focus replacement",
        "fix": "Never remove the focus indicator; provide a 2 px+ high-contrast :focus-visible style.",
    },
    "orientation-lock": {
        "sc": "1.3.4", "level": "AA", "severity": "major", "confidence": "review",
        "title": "Script may lock screen orientation",
        "fix": "Do not lock orientation unless it is essential; support portrait and landscape.",
    },
    "dialog-name": {
        "sc": "4.1.2", "level": "A", "severity": "major", "confidence": "review",
        "title": "Dialog has no accessible name",
        "fix": "Add aria-labelledby pointing to the dialog title, or aria-label.",
    },
    "fieldset-legend": {
        "sc": "1.3.1", "level": "A", "severity": "minor", "confidence": "review",
        "title": "Radio/checkbox group has no fieldset and legend",
        "fix": "Wrap the group in <fieldset> with a <legend> that names the choice.",
    },
    "pdf-link": {
        "sc": "1.1.1", "level": "A", "severity": "advisory", "confidence": "review",
        "title": "PDF link: document accessibility needs its own review",
        "fix": "Check the PDF for tags, reading order, alt text, table headers, title, and language.",
    },
}

MANUAL_ALWAYS = [
    "1.4.3 Contrast (Minimum): measure rendered text/background pairs.",
    "1.4.4 Resize Text: 200% text without loss.",
    "1.4.10 Reflow: 320 CSS px width without 2D scrolling.",
    "1.4.11 Non-text Contrast: controls, focus rings, meaningful graphics.",
    "1.4.12 Text Spacing: apply the 1.5/0.12em/0.16em override.",
    "1.4.13 Content on Hover or Focus: dismissible, hoverable, persistent.",
    "2.1.1 Keyboard: every control operable without a mouse.",
    "2.1.2 No Keyboard Trap: focus can always leave.",
    "2.4.3 Focus Order: sequence preserves meaning.",
    "2.4.7 Focus Visible: indicator visible on every stop.",
    "2.4.11 Focus Not Obscured: sticky content does not hide focus.",
    "3.2.1 On Focus / 3.2.2 On Input: no unexpected context change.",
    "3.3.1-3.3.4 Errors, labels, suggestions, prevention: submit invalid data.",
    "3.3.7 Redundant Entry: repeat a multi-step process.",
    "3.3.8 Accessible Authentication: password manager, paste, no puzzle.",
    "4.1.2 Name, Role, Value: check the accessibility tree.",
    "4.1.3 Status Messages: trigger updates and listen.",
]


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


@dataclass(eq=False)
class Node:
    tag: str
    attrs: dict[str, str]
    parent: "Node | None" = None
    line: int = 0
    children: list = field(default_factory=list)

    def get(self, name: str, default: str = "") -> str:
        return self.attrs.get(name, default)

    def has(self, name: str) -> bool:
        return name in self.attrs


class DocParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", {}, None, 0)
        self.stack: list[Node] = [self.root]
        self.style_text: list[str] = []
        self.script_text: list[str] = []
        self.duplicate_attrs: list[tuple[str, str, int]] = []
        self._raw: str | None = None

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        while len(self.stack) > 1 and self.stack[-1].tag in AUTO_CLOSE.get(tag, set()):
            self.stack.pop()
        clean_attrs: dict[str, str] = {}
        for key, value in attrs:
            key = key.lower()
            value = value if value is not None else ""
            if key in clean_attrs:
                self.duplicate_attrs.append((key, value, self.getpos()[0]))
                continue
            clean_attrs[key] = value
        node = Node(tag, clean_attrs, self.stack[-1], self.getpos()[0])
        self.stack[-1].children.append(node)
        if tag not in VOID_ELEMENTS:
            self.stack.append(node)
        if tag in ("style", "script"):
            self._raw = tag

    def handle_startendtag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        self.handle_starttag(tag, attrs)
        if tag not in VOID_ELEMENTS and self.stack[-1].tag == tag:
            self.stack.pop()
        if tag in ("style", "script"):
            self._raw = None

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in ("style", "script"):
            self._raw = None
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data: str) -> None:
        if self._raw == "style":
            self.style_text.append(data)
            return
        if self._raw == "script":
            self.script_text.append(data)
            return
        self.stack[-1].children.append(data)


def iter_nodes(root: Node):
    for child in root.children:
        if isinstance(child, Node):
            yield child
            yield from iter_nodes(child)


def text_of(node: Node) -> str:
    parts: list[str] = []

    def walk(current: Node) -> None:
        for child in current.children:
            if isinstance(child, str):
                parts.append(child)
            elif child.tag not in ("script", "style", "template"):
                parts.append(" ")
                walk(child)
                parts.append(" ")

    walk(node)
    return clean_text("".join(parts))


def format_tag(node: Node, limit: int = 180) -> str:
    attrs = " ".join(f'{key}="{value}"' for key, value in node.attrs.items())
    tag = f"<{node.tag}{(' ' + attrs) if attrs else ''}>"
    return tag[:limit]


def selector_for(node: Node) -> str:
    parts: list[str] = []
    current: Node | None = node
    while current is not None and current.tag != "#document":
        segment = current.tag
        if current.get("id"):
            segment += f'#{current.get("id")}'
            parts.append(segment)
            break
        classes = [c for c in current.get("class", "").split() if c]
        if classes:
            segment += "." + ".".join(classes[:2])
        parent = current.parent
        if parent is not None:
            siblings = [c for c in parent.children if isinstance(c, Node) and c.tag == current.tag]
            if len(siblings) > 1:
                try:
                    segment += f":nth-of-type({siblings.index(current) + 1})"
                except ValueError:
                    pass
        parts.append(segment)
        current = parent
    return " > ".join(reversed(parts))


def is_focusable(node: Node) -> bool:
    if node.has("hidden"):
        return False
    tabindex = node.get("tabindex").strip()
    if tabindex and re.fullmatch(r"-?\d+", tabindex):
        return int(tabindex) >= 0
    if node.tag == "a" and node.has("href"):
        return True
    if node.tag == "area" and node.has("href"):
        return True
    if node.tag in ("button", "select", "textarea", "iframe", "object"):
        return True
    if node.tag == "input" and node.get("type", "text").lower() != "hidden":
        return True
    if node.tag in ("audio", "video") and node.has("controls"):
        return True
    if node.tag in ("summary", "details"):
        return node.tag == "summary"
    if node.get("contenteditable", "").lower() in ("", "true", "plaintext-only") and node.has("contenteditable"):
        return True
    return False


class PageAudit:
    def __init__(self, url: str, html: str) -> None:
        self.url = url
        self.html = html
        self.parser = DocParser()
        try:
            self.parser.feed(html)
            self.parser.close()
        except Exception:
            # HTMLParser is tolerant; a failure here means the page is unusable as HTML.
            pass
        self.root = self.parser.root
        self.nodes = list(iter_nodes(self.root))
        self.findings: list[dict] = []
        self.manual: list[str] = []
        self.features: set[str] = set()
        self.warnings: list[str] = []
        self.ids: dict[str, list[Node]] = {}
        self.labels: dict[str, list[Node]] = {}
        for node in self.nodes:
            node_id = node.get("id")
            if node_id:
                self.ids.setdefault(node_id, []).append(node)
            if node.tag == "label" and node.get("for"):
                self.labels.setdefault(node.get("for"), []).append(node)

    # ---------- helpers ----------

    def add(self, rule: str, node: Node | None = None, detail: str = "",
            confidence: str | None = None) -> None:
        meta = RULES[rule]
        self.findings.append({
            "rule": rule,
            "title": meta["title"],
            "sc": meta["sc"],
            "level": meta["level"],
            "severity": meta["severity"],
            "confidence": confidence or meta["confidence"],
            "detail": detail,
            "selector": selector_for(node) if node is not None else "",
            "line": node.line if node is not None else 0,
            "snippet": format_tag(node) if node is not None else "",
            "fix": meta["fix"],
        })

    def label_text(self, node: Node) -> str:
        node_id = node.get("id")
        if node_id and node_id in self.labels:
            return clean_text(" ".join(text_of(lbl) for lbl in self.labels[node_id]))
        parent = self.ancestor_label(node)
        if parent is not None:
            return text_of(parent)
        return ""

    def ancestor_label(self, node: Node) -> Node | None:
        parent = node.parent
        while parent is not None:
            if parent.tag == "label":
                return parent
            parent = parent.parent
        return None

    def accessible_name(self, node: Node) -> tuple[str, str]:
        labelledby = node.get("aria-labelledby")
        if labelledby:
            parts = []
            for target in labelledby.split():
                for match in self.ids.get(target, []):
                    parts.append(text_of(match))
            name = clean_text(" ".join(parts))
            if name:
                return name, "aria-labelledby"
        label = node.get("aria-label")
        if label.strip():
            return clean_text(label), "aria-label"
        if node.tag == "img" and node.has("alt"):
            return clean_text(node.get("alt")), "alt"
        if node.tag == "input":
            input_type = node.get("type", "text").lower()
            if input_type == "image":
                if node.has("alt"):
                    return clean_text(node.get("alt")), "alt"
            elif input_type in ("submit", "reset", "button"):
                value = node.get("value")
                if value:
                    return clean_text(value), "value"
            else:
                label_text = self.label_text(node)
                if label_text:
                    return label_text, "label"
        if node.tag in ("select", "textarea"):
            label_text = self.label_text(node)
            if label_text:
                return label_text, "label"
        if node.tag in ("button", "a", "area"):
            label_text = self.label_text(node)
            if label_text:
                return label_text, "label"
            descendant_text = text_of(node)
            if descendant_text:
                return descendant_text, "text"
            alt_parts = []
            for descendant in iter_nodes(node):
                if descendant.get("aria-label"):
                    alt_parts.append(descendant.get("aria-label"))
                if descendant.tag == "img" and descendant.get("alt"):
                    alt_parts.append(descendant.get("alt"))
                elif descendant.tag == "svg":
                    svg_label = descendant.get("aria-label")
                    if svg_label:
                        alt_parts.append(svg_label)
                    elif descendant.get("aria-labelledby"):
                        for target in descendant.get("aria-labelledby").split():
                            for match in self.ids.get(target, []):
                                alt_parts.append(text_of(match))
                    else:
                        for child in iter_nodes(descendant):
                            if child.tag == "title" and text_of(child):
                                alt_parts.append(text_of(child))
                                break
            if alt_parts:
                return clean_text(" ".join(alt_parts)), "alt"
        title = node.get("title")
        if title.strip():
            return clean_text(title), "title"
        placeholder = node.get("placeholder")
        if placeholder.strip():
            return clean_text(placeholder), "placeholder"
        return "", "none"

    # ---------- checks ----------

    def run(self) -> None:
        self.check_document()
        self.check_images()
        self.check_links_and_buttons()
        self.check_forms()
        self.check_structure()
        self.check_frames_tables()
        self.check_media()
        self.check_css()
        self.check_ids()
        self.detect_features()
        self.check_skip_and_landmarks()

    def check_document(self) -> None:
        titles = [n for n in self.nodes if n.tag == "title"]
        if not titles:
            self.add("page-title", detail="No <title> element.")
        elif not text_of(titles[0]):
            self.add("page-title", titles[0], "The <title> element is empty.")

        html_nodes = [n for n in self.nodes if n.tag == "html"]
        if not html_nodes:
            self.add("html-lang", detail="No <html> element.")
        else:
            lang = html_nodes[0].get("lang").strip()
            if not lang:
                self.add("html-lang", html_nodes[0], "The <html> element has no lang attribute.")
            elif not re.fullmatch(r"[A-Za-z]{2,3}(-[A-Za-z0-9]{1,8})*", lang):
                self.add("html-lang-invalid", html_nodes[0], f'lang="{lang}"')

        for key, value, line in self.parser.duplicate_attrs:
            self.findings.append({
                "rule": "duplicate-id",
                "title": "Duplicate attribute on one element",
                "sc": "4.1.1 (2.1)",
                "level": "A",
                "severity": "minor",
                "confidence": "high",
                "detail": f'Attribute "{key}" appears more than once on the same element.',
                "selector": "",
                "line": line,
                "snippet": "",
                "fix": "Remove the duplicate attribute; parsers use only one value.",
            })
            break

    def check_images(self) -> None:
        for node in self.nodes:
            if node.tag == "img":
                if node.get("aria-hidden", "").lower() == "true":
                    continue
                if node.get("role", "").lower() in ("presentation", "none"):
                    continue
                if not node.has("alt"):
                    if node.get("aria-label") or node.get("aria-labelledby"):
                        continue
                    self.add("img-alt", node, f'src="{node.get("src", "")}"')
                    continue
                alt = clean_text(node.get("alt"))
                if not alt:
                    continue
                if re.search(r"\.(png|jpe?g|gif|webp|svg|avif)$", alt, re.IGNORECASE):
                    self.add("img-alt-quality", node, f'Alt text looks like a filename: "{alt}"')
                elif alt.lower() in GENERIC_ALT:
                    self.add("img-alt-quality", node, f'Alt text is generic: "{alt}"')
                elif re.match(r"^(image|picture|photo|graphic) of\b", alt, re.IGNORECASE):
                    self.add("img-alt-quality", node, f'Alt text starts with a redundant phrase: "{alt}"')
            elif node.tag == "input" and node.get("type", "").lower() == "image":
                if not (node.get("alt") or node.get("aria-label") or node.get("aria-labelledby")):
                    self.add("input-image-alt", node)
            elif node.tag == "area" and node.has("href"):
                if not (node.get("alt") or node.get("aria-label") or node.get("aria-labelledby")):
                    self.add("area-alt", node)
            elif node.tag == "svg":
                if node.get("aria-hidden", "").lower() == "true":
                    continue
                if node.get("role", "").lower() in ("presentation", "none"):
                    continue
                # A decorative icon inside a named control does not need its own name.
                parent = node.parent
                while parent is not None and parent.tag not in ("button", "a"):
                    parent = parent.parent
                if parent is not None:
                    parent_name, _ = self.accessible_name(parent)
                    if parent_name:
                        continue
                has_title = any(child.tag == "title" and text_of(child) for child in iter_nodes(node))
                has_name = bool(node.get("aria-label") or node.get("aria-labelledby") or has_title)
                if not has_name:
                    self.add("svg-name", node)

    def check_links_and_buttons(self) -> None:
        for node in self.nodes:
            if node.tag == "button":
                name, source = self.accessible_name(node)
                if not name:
                    self.add("button-name", node)
                continue
            if node.tag == "input" and node.get("type", "").lower() == "button":
                name, source = self.accessible_name(node)
                if not name:
                    self.add("button-name", node)
                continue
            if node.tag == "a" and node.has("href"):
                href = node.get("href", "").strip()
                if href.lower().startswith("javascript:"):
                    self.add("javascript-href", node, f'href="{href}"')
                    continue
                name, source = self.accessible_name(node)
                if not name:
                    self.add("link-name", node, f'href="{href}"')
                    continue
                normalized = re.sub(r"[^a-z ]", "", name.lower()).strip()
                if normalized in AMBIGUOUS_LINK_TEXT:
                    self.add("link-ambiguous", node, f'Link text: "{name}"')

    def check_forms(self) -> None:
        skip_types = {"hidden", "submit", "reset", "button", "image"}
        for node in self.nodes:
            if node.tag == "label" and not text_of(node):
                has_image_alt = any(
                    child.tag == "img" and clean_text(child.get("alt"))
                    for child in iter_nodes(node)
                )
                if not has_image_alt and not (node.get("aria-label") or node.get("aria-labelledby")):
                    self.add("empty-label", node, f'for="{node.get("for", "")}"')
            if node.tag == "label" and node.get("for") and node.get("for") not in self.ids:
                self.add("label-for-missing", node, f'for="{node.get("for")}"')
            if node.tag not in ("input", "select", "textarea"):
                continue
            if node.tag == "input" and node.get("type", "text").lower() in skip_types:
                continue
            name, source = self.accessible_name(node)
            if not name:
                ancestor = self.ancestor_label(node)
                if ancestor is not None and not text_of(ancestor):
                    self.add("form-label", node,
                             "Wrapping label has no static text; it may be filled by script.",
                             confidence="review")
                else:
                    self.add("form-label", node, f'name="{node.get("name", "")}"')
            elif source == "placeholder":
                self.add("placeholder-label", node, f'placeholder="{node.get("placeholder", "")}"')
            if node.tag == "input" and node.get("type", "").lower() == "password":
                autocomplete = node.get("autocomplete", "").lower()
                if autocomplete not in ("current-password", "new-password", "one-time-code"):
                    self.add("password-autocomplete", node)
            self.check_autocomplete(node)

        # Radio/checkbox groups without a fieldset/legend.
        groups: dict[str, list[Node]] = {}
        for node in self.nodes:
            if node.tag == "input" and node.get("type", "").lower() in ("radio", "checkbox"):
                key = node.get("name")
                if key:
                    groups.setdefault(key, []).append(node)
        for key, nodes in groups.items():
            if len(nodes) < 2:
                continue
            parent = nodes[0].parent
            has_fieldset = False
            while parent is not None:
                if parent.tag == "fieldset":
                    has_fieldset = True
                    break
                parent = parent.parent
            if not has_fieldset:
                self.add("fieldset-legend", nodes[0], f'group name="{key}" ({len(nodes)} controls)')
                break

    def check_autocomplete(self, node: Node) -> None:
        if node.tag != "input":
            return
        input_type = node.get("type", "text").lower()
        if input_type in ("hidden", "password", "submit", "reset", "button", "image"):
            return
        if node.get("autocomplete", "").strip():
            return
        haystack = f'{node.get("name", "")} {node.get("id", "")}'.lower()
        purpose = None
        if input_type == "email" or "email" in haystack:
            purpose = "email"
        elif input_type == "tel" or re.search(r"\b(phone|tel)\b", haystack):
            purpose = "tel"
        elif re.search(r"\b(first|given)[-_ ]?name\b", haystack):
            purpose = "given-name"
        elif re.search(r"\b(last|family|sur)[-_ ]?name\b", haystack):
            purpose = "family-name"
        elif re.search(r"\b(zip|postal)\b", haystack):
            purpose = "postal-code"
        elif re.search(r"\b(street|address)\b", haystack):
            purpose = "street-address"
        elif re.search(r"\b(city|town)\b", haystack):
            purpose = "address-level2"
        elif re.search(r"\b(state|province)\b", haystack):
            purpose = "address-level1"
        elif re.search(r"\b(country)\b", haystack):
            purpose = "country-name"
        if purpose:
            self.add("autocomplete", node, f'expected autocomplete="{purpose}"')

    def check_structure(self) -> None:
        headings = [n for n in self.nodes if re.fullmatch(r"h[1-6]", n.tag)]
        for heading in headings:
            if not text_of(heading):
                has_alt = any(
                    (child.tag == "img" and clean_text(child.get("alt")))
                    or (child.tag == "svg" and (
                        child.get("aria-label") or child.get("aria-labelledby")
                        or any(grand.tag == "title" and text_of(grand) for grand in iter_nodes(child))
                    ))
                    for child in iter_nodes(heading)
                )
                if not has_alt and not (heading.get("aria-label") or heading.get("aria-labelledby")):
                    self.add("heading-empty", heading)
        previous = 0
        for heading in headings:
            level = int(heading.tag[1])
            if previous and level > previous + 1:
                self.add("heading-skip", heading, f"{heading.tag} after h{previous}")
                break
            previous = level
        if headings and not any(n.tag == "h1" for n in headings):
            self.add("no-h1", headings[0])

        for node in self.nodes:
            tabindex = node.get("tabindex", "").strip()
            if re.fullmatch(r"\d+", tabindex) and int(tabindex) > 0:
                self.add("positive-tabindex", node, f'tabindex="{tabindex}"')

        for node in self.nodes:
            if node.get("aria-hidden", "").lower() != "true":
                continue
            if is_focusable(node):
                self.add("aria-hidden-focusable", node, "aria-hidden container is itself focusable.")
                continue
            for descendant in iter_nodes(node):
                if is_focusable(descendant):
                    self.add("aria-hidden-focusable", descendant,
                             "Focusable element inside aria-hidden=\"true\".")
                    break

        viewports = [n for n in self.nodes
                     if n.tag == "meta" and n.get("name", "").lower() == "viewport"]
        for meta in viewports:
            content = meta.get("content", "")
            if re.search(r"user-scalable\s*=\s*(no|0)", content, re.IGNORECASE):
                self.add("viewport-zoom", meta, f'content="{content}"')
            else:
                match = re.search(r"maximum-scale\s*=\s*([0-9.]+)", content, re.IGNORECASE)
                if match and float(match.group(1)) < 5:
                    self.add("viewport-zoom", meta, f'content="{content}"')

        for node in self.nodes:
            if node.tag == "meta" and node.get("http-equiv", "").lower() == "refresh":
                content = node.get("content", "")
                match = re.match(r"\s*(\d+)", content)
                if match and int(match.group(1)) > 0:
                    self.add("meta-refresh", node, f'content="{content}"')

    def check_frames_tables(self) -> None:
        for node in self.nodes:
            if node.tag in ("iframe", "frame"):
                if not (node.get("title") or node.get("aria-label") or node.get("aria-labelledby")):
                    self.add("iframe-title", node, f'src="{node.get("src", "")}"')
            elif node.tag in ("object", "embed"):
                if not (node.get("title") or node.get("aria-label") or node.get("aria-labelledby")):
                    self.add("object-title", node, f'src="{node.get("src", "")}"')

        for table in [n for n in self.nodes if n.tag == "table"]:
            role = table.get("role", "").lower()
            rows = [n for n in iter_nodes(table) if n.tag == "tr"]
            headers = [n for n in iter_nodes(table) if n.tag == "th"]
            caption = any(n.tag == "caption" and text_of(n) for n in iter_nodes(table))
            if role in ("presentation", "none"):
                if headers or caption:
                    self.add("table-presentation", table)
                continue
            if len(rows) >= 2 and not headers:
                self.add("table-headers", table, f"{len(rows)} rows, no <th>")
            elif headers and len(rows) > 1:
                for header in headers:
                    if not header.get("scope") and not table.get("headers"):
                        self.add("table-scope", header)
                        break

        for node in self.nodes:
            if node.get("role", "").lower() in ("dialog", "alertdialog"):
                if not (node.get("aria-label") or node.get("aria-labelledby") or node.get("title")):
                    self.add("dialog-name", node)

    def check_media(self) -> None:
        for node in self.nodes:
            if node.tag in ("video", "audio") and node.has("autoplay"):
                muted = node.has("muted") or node.get("muted", "").lower() == "true"
                if node.tag == "audio" or not muted:
                    self.add("autoplay-audio", node,
                             confidence="high" if node.tag == "audio" else "review")
                else:
                    self.add("autoplay-video", node)
            if node.tag == "video":
                if node.has("autoplay") and not (node.has("muted") or node.get("muted", "").lower() == "true"):
                    pass  # already reported
                tracks = [n for n in iter_nodes(node) if n.tag == "track"]
                has_captions = any(
                    t.get("kind", "").lower() in ("captions", "subtitles") and t.get("src")
                    for t in tracks
                )
                if not has_captions:
                    self.add("video-captions", node)
            if node.tag == "audio":
                nearby = text_of(node.parent) if node.parent is not None else ""
                if "transcript" not in nearby.lower():
                    self.add("audio-transcript", node)
            if node.tag in ("marquee", "blink"):
                self.add("marquee", node)
            if node.tag == "canvas":
                if not text_of(node) and not (node.get("aria-label") or node.get("aria-labelledby")):
                    self.add("canvas-fallback", node)

        for node in self.nodes:
            if node.tag == "a" and node.get("href", "").lower().split("?")[0].endswith(".pdf"):
                self.add("pdf-link", node, f'href="{node.get("href")}"')

    def check_css(self) -> None:
        css = "\n".join(self.parser.style_text)
        css += "\n" + "\n".join(n.get("style") for n in self.nodes if n.get("style"))
        if re.search(r"outline\s*:\s*(none|0(?:px)?)\b", css, re.IGNORECASE):
            focus_rule = re.search(
                r":focus(?:-visible|-within)?[^{]*\{[^}]*outline\s*:\s*(?!none|0)",
                css, re.IGNORECASE | re.DOTALL,
            )
            if not focus_rule:
                self.add("outline-none", detail="CSS sets outline:none/0 and no :focus rule restores an outline. "
                                                "External stylesheets were not fetched.")

        scripts = "\n".join(self.parser.script_text)
        if re.search(r"screen\.orientation\.lock|lockOrientation", scripts):
            self.add("orientation-lock", detail="Script calls a screen orientation lock.")

    def check_ids(self) -> None:
        for node_id, nodes in self.ids.items():
            if len(nodes) > 1:
                self.add("duplicate-id", nodes[1],
                         f'id="{node_id}" appears {len(nodes)} times')
                if len([f for f in self.findings if f["rule"] == "duplicate-id"]) >= 10:
                    break

    def detect_features(self) -> None:
        tags = {n.tag for n in self.nodes}
        if tags & {"form", "input", "select", "textarea"}:
            self.features.add("forms")
        if tags & {"video", "audio"}:
            self.features.add("media")
        if "table" in tags:
            self.features.add("tables")
        if any(n.get("role", "").lower() in ("dialog", "alertdialog") for n in self.nodes):
            self.features.add("dialogs")
        if "iframe" in tags:
            self.features.add("iframes")
        if any("carousel" in (n.get("class", "") + n.get("id", "")).lower() for n in self.nodes):
            self.features.add("carousel")
        if any(n.tag == "input" and n.get("type", "").lower() == "password" for n in self.nodes):
            self.features.add("auth")
        if re.search(r"position\s*:\s*(sticky|fixed)", "\n".join(self.parser.style_text), re.IGNORECASE):
            self.features.add("sticky")

        body = next((n for n in self.nodes if n.tag == "body"), None)
        body_text = text_of(body) if body is not None else ""
        scripts = sum(1 for n in self.nodes if n.tag == "script")
        if len(body_text) < 200 and scripts > 0:
            self.warnings.append(
                "Body text is nearly empty and scripts are present; the page may render at "
                "runtime. Static results are incomplete; use the browser panel."
            )

    def check_skip_and_landmarks(self) -> None:
        mains = [n for n in self.nodes if n.tag == "main" or n.get("role", "").lower() == "main"]
        if not mains:
            self.add("main-missing")
        elif len(mains) > 1:
            self.add("main-multiple", mains[1], f"{len(mains)} main landmarks")
        navs = [n for n in self.nodes if n.tag == "nav" or n.get("role", "").lower() == "navigation"]
        if len(navs) > 1:
            for nav in navs:
                if not (nav.get("aria-label") or nav.get("aria-labelledby")):
                    self.add("nav-label", nav)
                    break

        skip = None
        for node in self.nodes:
            if node.tag != "a" or not node.has("href"):
                continue
            href = node.get("href", "").strip()
            if not href.startswith("#") or len(href) < 2:
                continue
            target = href[1:]
            text = text_of(node)
            if target in self.ids and re.search(r"skip|jump|main content|content", text, re.IGNORECASE):
                skip = node
                break
        if skip is None:
            before_main = 0
            for node in self.nodes:
                if node in mains:
                    break
                if node.tag == "a" and node.has("href"):
                    before_main += 1
            if before_main > 10:
                self.add("skip-link", detail=f"{before_main} links before main content and no skip link found.")

    def manual_for(self) -> list[str]:
        checks = list(MANUAL_ALWAYS)
        if "media" in self.features:
            checks.append("1.2.1-1.2.5 Media: captions, audio description, transcript, autoplay controls.")
        if "forms" in self.features:
            checks.append("1.3.5 / 3.3.x Forms: autocomplete, required, errors, suggestions, prevention.")
        if "tables" in self.features:
            checks.append("1.3.1 Tables: header associations and reading order with a screen reader.")
        if "dialogs" in self.features:
            checks.append("Dialog: name, focus in/out, trap, Esc, background inert.")
        if "carousel" in self.features:
            checks.append("Carousel: pause/stop, announcements, keyboard, no trap.")
        if "auth" in self.features:
            checks.append("3.3.8 Authentication: paste, password manager, no cognitive test.")
        if "iframes" in self.features:
            checks.append("Embeds: frame title, keyboard access, third-party accessibility.")
        if "sticky" in self.features:
            checks.append("2.4.11: sticky/fixed content does not cover focused elements.")
        return checks


# ---------- fetching ----------

def fetch(url: str, timeout: float, user_agent: str, max_bytes: int,
          insecure: bool = False) -> tuple[int, str, str]:
    request = urllib.request.Request(url, headers={
        "User-Agent": user_agent,
        "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.1",
    })
    context = ssl._create_unverified_context() if insecure else None
    with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
        content_type = response.headers.get_content_type()
        if content_type not in ("text/html", "application/xhtml+xml"):
            raise ValueError(f"not HTML ({content_type})")
        charset = response.headers.get_content_charset()
        raw = response.read(max_bytes + 1)
        if response.headers.get("Content-Encoding", "").lower() == "gzip":
            try:
                raw = gzip.decompress(raw)
            except OSError:
                pass
        if len(raw) > max_bytes:
            raw = raw[:max_bytes]
        if not charset:
            match = re.search(rb'<meta[^>]+charset=["\']?([a-zA-Z0-9_-]+)', raw[:4096])
            charset = match.group(1).decode("ascii", "ignore") if match else "utf-8"
        try:
            text = raw.decode(charset, errors="replace")
        except LookupError:
            text = raw.decode("utf-8", errors="replace")
        return response.status, response.geturl(), text


def extract_links(page_url: str, html: str) -> list[str]:
    parser = DocParser()
    try:
        parser.feed(html)
        parser.close()
    except Exception:
        return []
    base = page_url
    base_tags = [n for n in iter_nodes(parser.root) if n.tag == "base" and n.get("href")]
    if base_tags:
        base = urllib.parse.urljoin(page_url, base_tags[0].get("href"))
    links: list[str] = []
    for node in iter_nodes(parser.root):
        if node.tag not in ("a", "area") or not node.has("href"):
            continue
        href = node.get("href", "").strip()
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
            continue
        absolute = urllib.parse.urljoin(base, href)
        parsed = urllib.parse.urlparse(absolute)
        if parsed.scheme not in ("http", "https"):
            continue
        clean = parsed._replace(fragment="").geturl()
        if urllib.parse.urlparse(clean).netloc != urllib.parse.urlparse(page_url).netloc:
            continue
        if any(clean.lower().split("?")[0].endswith(ext) for ext in SKIP_EXTENSIONS):
            continue
        if SKIP_URL_PATTERN.search(parsed.path):
            continue
        links.append(clean)
    return list(dict.fromkeys(links))


def crawl(start_urls: list[str], max_pages: int, delay: float, timeout: float,
          user_agent: str, max_bytes: int,
          insecure: bool = False) -> list[tuple[str, int, str]]:
    socket.setdefaulttimeout(max(timeout, 5.0))
    robots_cache: dict[str, urllib.robotparser.RobotFileParser | None] = {}
    queue = list(dict.fromkeys(start_urls))
    seen: set[str] = set()
    pages: list[tuple[str, int, str]] = []

    def allowed(url: str) -> bool:
        parsed = urllib.parse.urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin not in robots_cache:
            parser = urllib.robotparser.RobotFileParser()
            parser.set_url(urllib.parse.urljoin(origin, "/robots.txt"))
            try:
                parser.read()
            except Exception:
                parser = None
            robots_cache[origin] = parser
        parser = robots_cache[origin]
        return True if parser is None else parser.can_fetch(user_agent, url)

    while queue and len(pages) < max_pages:
        url = queue.pop(0)
        if url in seen:
            continue
        seen.add(url)
        if not allowed(url):
            print(f"skip (robots.txt): {url}", file=sys.stderr)
            continue
        try:
            status, final_url, html = fetch(url, timeout, user_agent, max_bytes, insecure)
        except Exception as exc:
            pages.append((url, 0, f"ERROR: {exc}"))
            continue
        pages.append((final_url, status, html))
        for link in extract_links(final_url, html):
            if link not in seen and link not in queue:
                queue.append(link)
        if queue:
            time.sleep(delay)
    return pages


# ---------- output ----------

def summarize(pages: list[dict]) -> dict:
    findings = [f for page in pages for f in page.get("findings", [])]
    return {
        "pages": len(pages),
        "findings": len(findings),
        "confirmed_or_high": sum(1 for f in findings if f["confidence"] == "high"),
        "by_severity": dict(Counter(f["severity"] for f in findings)),
        "by_confidence": dict(Counter(f["confidence"] for f in findings)),
        "by_sc": dict(Counter(f["sc"] for f in findings)),
    }


def print_page(page: dict, max_per_rule: int) -> None:
    print()
    if page.get("error"):
        print(f'{page["url"]}  [error] {page["error"]}')
        return
    print(f'{page["url"]}  ({page["status"]}, "{page.get("title", "")}")')
    for warning in page.get("warnings", []):
        print(f"  warning: {warning}")
    findings = page.get("findings", [])
    if not findings:
        print("  no static findings")
        return
    counts = Counter(f["rule"] for f in findings)
    shown: Counter = Counter()
    for finding in findings:
        if shown[finding["rule"]] >= max_per_rule:
            continue
        shown[finding["rule"]] += 1
        print(f'  [{finding["severity"]}][{finding["sc"]} {finding["level"]}]'
              f'[{finding["confidence"]}] {finding["title"]}')
        if finding["detail"]:
            print(f'      {finding["detail"]}')
        if finding["selector"]:
            print(f'      at {finding["selector"]} (line {finding["line"]})')
        if finding["snippet"]:
            print(f'      {finding["snippet"]}')
        print(f'      fix: {finding["fix"]}')
    for rule, total in counts.items():
        if total > max_per_rule:
            print(f'  ... {total - max_per_rule} more instance(s) of {rule} not shown '
                  f'(use --max-per-rule to raise the cap)')


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    parser = argparse.ArgumentParser(
        description="Conservative static WCAG triage. Findings must be confirmed manually.",
    )
    parser.add_argument("urls", nargs="*", help="http(s) URLs to audit")
    parser.add_argument("--file", action="append", default=[],
                        help="local HTML file to audit; repeatable")
    parser.add_argument("--crawl", action="store_true",
                        help="follow same-origin links from the start URLs")
    parser.add_argument("--max-pages", type=int, default=10,
                        help="crawl page cap (default 10)")
    parser.add_argument("--delay", type=float, default=0.5,
                        help="seconds between crawl requests (default 0.5)")
    parser.add_argument("--timeout", type=float, default=15.0,
                        help="request timeout in seconds (default 15)")
    parser.add_argument("--user-agent", default=DEFAULT_UA)
    parser.add_argument("--max-bytes", type=int, default=3_000_000,
                        help="max HTML bytes per page (default 3 MB)")
    parser.add_argument("--insecure", action="store_true",
                        help="skip TLS certificate verification (only for trusted audit targets "
                             "when the local CA store is broken)")
    parser.add_argument("--max-per-rule", type=int, default=5,
                        help="max printed instances per rule per page (default 5)")
    parser.add_argument("--json", metavar="PATH", help="write full results as JSON")
    parser.add_argument("--quiet", action="store_true", help="suppress per-page output")
    parser.add_argument("--fail-on", choices=["none", "advisory", "minor", "major", "blocker"],
                        default="none", help="exit 1 if a finding at or above this severity exists")
    parser.add_argument("--version", action="version", version=f"{TOOL} {VERSION}")
    args = parser.parse_args(argv)

    if not args.urls and not args.file:
        parser.error("give at least one URL or --file")

    pages: list[dict] = []

    for path in args.file:
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                html = handle.read(args.max_bytes)
        except OSError as exc:
            pages.append({"url": path, "status": 0, "title": "", "error": str(exc)})
            continue
        audit = PageAudit(path, html)
        audit.run()
        pages.append({
            "url": path,
            "status": 200,
            "title": text_of(next((n for n in audit.nodes if n.tag == "title"), Node("title", {}))),
            "findings": audit.findings,
            "manual": audit.manual_for(),
            "features": sorted(audit.features),
            "warnings": audit.warnings,
        })

    if args.urls:
        if args.crawl:
            fetched = crawl(args.urls, args.max_pages, args.delay, args.timeout,
                            args.user_agent, args.max_bytes, args.insecure)
        else:
            fetched = []
            for url in args.urls:
                try:
                    status, final_url, html = fetch(url, args.timeout, args.user_agent,
                                                    args.max_bytes, args.insecure)
                    fetched.append((final_url, status, html))
                except Exception as exc:
                    fetched.append((url, 0, f"ERROR: {exc}"))
        for url, status, html in fetched:
            if status == 0:
                pages.append({"url": url, "status": 0, "title": "", "error": html})
                continue
            audit = PageAudit(url, html)
            audit.run()
            pages.append({
                "url": url,
                "status": status,
                "title": text_of(next((n for n in audit.nodes if n.tag == "title"), Node("title", {}))),
                "findings": audit.findings,
                "manual": audit.manual_for(),
                "features": sorted(audit.features),
                "warnings": audit.warnings,
            })

    summary = summarize(pages)
    report = {
        "tool": TOOL,
        "version": VERSION,
        "generated": now_iso(),
        "standard": "WCAG 2.2 Level A/AA static subset (plus 4.1.1 for WCAG 2.1)",
        "note": "Static triage only. Confirm every finding in the rendered page; do manual and "
                "assistive-technology testing before any conformance verdict.",
        "pages": pages,
        "summary": summary,
        "limitations": [
            "No computed styles, so contrast and target size are not measured.",
            "No script execution, so runtime names, states, and keyboard behavior are not tested.",
            "Hidden and conditional content may be misjudged.",
            "External CSS and JS are not fetched.",
            "External stylesheets can hide outline/focus problems or add missing names.",
        ],
    }

    if args.json:
        directory = os.path.dirname(os.path.abspath(args.json))
        os.makedirs(directory, exist_ok=True)
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2, ensure_ascii=False)
        if not args.quiet:
            print(f"wrote {args.json}")

    if not args.quiet:
        print(f"{TOOL} {VERSION} - static WCAG triage")
        print(report["standard"])
        print("Findings are leads. Confirm each one in the rendered page; this is not a verdict.")
        for page in pages:
            print_page(page, args.max_per_rule)
        print()
        print(f'Summary: {summary["pages"]} page(s), {summary["findings"]} finding(s) '
              f'({summary["confirmed_or_high"]} high-confidence)')
        if summary["by_severity"]:
            print("Severity: " + ", ".join(
                f"{key}={value}" for key, value in sorted(summary["by_severity"].items())
            ))
        print("Manual checks still required:")
        for check in MANUAL_ALWAYS:
            print(f"  - {check}")
        print()
        print("Not a conformance verdict. See the skill's checklist and testing protocol.")

    threshold = {"none": None, "advisory": 0, "minor": 1, "major": 2, "blocker": 3}
    limit = threshold[args.fail_on]
    errored = [page for page in pages if page.get("error")]
    if errored and len(errored) == len(pages):
        if not args.quiet:
            print("No page could be fetched; nothing was evaluated.", file=sys.stderr)
        return 2
    if limit is not None:
        rank = {"advisory": 0, "minor": 1, "major": 2, "blocker": 3}
        if errored:
            return 1
        if any(rank.get(f["severity"], -1) >= limit
               for page in pages for f in page.get("findings", [])):
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

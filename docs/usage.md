# Using ada-compliance

This guide covers installation details, a worked audit, every script flag, CI use, and the
troubleshooting cases that come up in real audits. For the audit method itself, read
[`SKILL.md`](../SKILL.md) and [`references/testing-protocol.md`](../references/testing-protocol.md).

## Contents

- [Install and invoke](#install-and-invoke)
- [Worked example](#worked-example)
- [Script reference](#script-reference)
- [Reading the JSON](#reading-the-json)
- [Using the scripts in CI](#using-the-scripts-in-ci)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)
- [Changing the skill](#changing-the-skill)

## Install and invoke

The repository is one skill directory. Clone it somewhere, then copy the whole directory — including
`references/` and `scripts/` — into a skills location your client reads.

```bash
git clone https://github.com/nicholasgower/ada-compliance.git
```

| Client | Skill location | Command location |
|---|---|---|
| OpenCode, global | `~/.config/opencode/skills/ada-compliance/` | `~/.config/opencode/commands/ada.md` |
| OpenCode, project | `.opencode/skills/ada-compliance/` | `.opencode/commands/ada.md` |
| Claude Code, global | `~/.claude/skills/ada-compliance/` | `~/.claude/commands/ada.md` |
| Claude Code, project | `.claude/skills/ada-compliance/` | `.claude/commands/ada.md` |

The directory name must stay `ada-compliance`. Keep `SKILL.md` at the root of that directory; the
`references/` and `scripts/` folders are resolved relative to it.

Reload the client after copying. Then either:

- run the command: `/ada https://example.com`; or
- ask in plain language: "Use the ada-compliance skill to audit https://example.com".

A bare `@ada-compliance` mention does nothing in clients where mentions are not commands. If the
skill picker does not list it, install the project-local copy.

## Worked example

This walkthrough uses a deliberately broken local page so every result is reproducible.
Save it as `page.html`:

```html
<!doctype html>
<html>
  <head><title>Sample</title></head>
  <body>
    <img src="hero.png">
    <a href="/x">Click here</a>
    <input type="text" placeholder="Email">
    <h2>Section</h2>
  </body>
</html>
```

### 1. Static triage

```bash
python scripts/html_audit.py --file page.html --json audit.json
```

The console output names each finding with its success criterion, level, severity, and confidence:

```text
page.html  (200, "Sample")
  [major][3.1.1 A][high] Page language is not set
      The <html> element has no lang attribute.
      at html (line 2)
      fix: Add lang="en" (or the correct BCP 47 tag) to <html>.
  [major][1.1.1 A][high] Image has no text alternative
      src="hero.png"
      at html > body > img (line 3)
      fix: Add alt text that serves the same purpose, or alt="" if the image is decorative.
  [minor][2.4.4 A][review] Link text is ambiguous out of context
      Link text: "Click here"
      fix: Make the link text describe the destination, or give it programmatic context.
  [major][3.3.2 A][review] Form control relies on placeholder text as its label
      placeholder="Email"
      fix: Add a persistent visible label; placeholder disappears on input and is not reliable.
  [advisory][2.4.6 AA][review] Page has no h1
  [advisory][1.3.1 A][review] No main landmark

Summary: 1 page(s), 6 finding(s) (2 high-confidence)
Severity: advisory=2, major=3, minor=1
Manual checks still required:
  - 1.4.3 Contrast (Minimum): measure rendered text/background pairs.
  - 2.1.1 Keyboard: every control operable without a mouse.
  ...
```

`high` means a mechanical pattern match; `review` means a heuristic. Both still need confirmation in
a rendered page, because frameworks inject names and labels at runtime. The list of manual checks at
the end is the part automation cannot do — hand it to the agent, or work through it with
[`references/testing-protocol.md`](../references/testing-protocol.md).

### 2. Contrast

```bash
python scripts/contrast.py "#767676" "#ffffff" --size 16
```

```text
#767676 on #ffffff
  #767676 on #ffffff: 4.54:1
  text: 16px (normal)
  1.4.3 AA text (4.5:1 required): PASS
  1.4.3 AA large (3.0:1 required): PASS
  1.4.6 AAA text: FAIL
  1.4.11 non-text (3.0:1 required): PASS
```

Large text is at least 24 px, or at least 18.66 px bold. `--suggest` returns the nearest darker and
lighter shades that reach a target ratio:

```bash
python scripts/contrast.py "#8a8a8a" "#ffffff" --suggest --target 4.5
```

### 3. Let the agent finish

In the chat:

```text
Use the ada-compliance skill to audit these findings and finish the manual pass. Treat the static
results as leads: confirm each in the rendered page, drop false positives, deduplicate by root
cause, and write the report. It is a business site; standard depth.
```

The skill then selects the sample, performs the manual protocol, classifies findings, chooses one of
the four verdict labels, and writes the report. Expect it to state what it could not test — no
screen-reader matrix, no authenticated area, too small a sample.

## Script reference

### `html_audit.py`

```
python html_audit.py [urls ...] [options]
```

| Option | Meaning |
|---|---|
| `urls` | One or more `http(s)` URLs |
| `--file PATH` | Audit a local HTML file; repeatable |
| `--crawl` | Follow same-origin links from the start URLs |
| `--max-pages N` | Crawl page cap (default 10) |
| `--delay N` | Seconds between crawl requests (default 0.5) |
| `--timeout N` | Request timeout in seconds (default 15) |
| `--user-agent STRING` | Override the user agent |
| `--max-bytes N` | Max HTML bytes per page (default 3 MB) |
| `--insecure` | Skip TLS verification; only for a trusted target when the local CA store is broken |
| `--max-per-rule N` | Max printed instances per rule per page (default 5) |
| `--json PATH` | Write full results as JSON |
| `--quiet` | Suppress per-page output |
| `--fail-on LEVEL` | Exit 1 if a finding at or above `advisory`, `minor`, `major`, or `blocker` exists |
| `--version` | Print the version |

Exit codes: `0` success, `1` when `--fail-on` is triggered, `2` bad input.

### `contrast.py`

```
python contrast.py [fg] [bg] [options]
```

| Option | Meaning |
|---|---|
| `fg`, `bg` | Any CSS colour: hex, `rgb()`, `hsl()`, or a named colour |
| `--pair FG,BG` | Add a pair; repeatable |
| `--file PATH` | Read `fg bg [label]` lines from a file |
| `--size N` | Font size in px (default 16) |
| `--bold` | Treat the text as bold for the large-text threshold |
| `--target N` | Target ratio for `--suggest` (default 4.5) |
| `--suggest` | Print nearest darker/lighter shades that reach the target |
| `--json` | Machine-readable output |
| `--fail-under N` | Exit 1 if any ratio is below N |
| `-h`, `--help` | Full help |

Exit codes: `0` success, `1` threshold failed, `2` bad input.

## Reading the JSON

`html_audit.py --json` writes one object with tool metadata and a `pages` array:

```json
{
  "tool": "html_audit.py",
  "version": "1.0",
  "generated": "2026-11-30T19:34:46+00:00",
  "standard": "WCAG 2.2 Level A/AA static subset (plus 4.1.1 for WCAG 2.1)",
  "note": "Static triage only. Confirm every finding ...",
  "pages": [
    {
      "url": "https://example.com/",
      "status": 200,
      "title": "Example",
      "findings": [
        {
          "rule": "img-alt",
          "title": "Image has no text alternative",
          "sc": "1.1.1",
          "level": "A",
          "severity": "major",
          "confidence": "high",
          "detail": "src=\"hero.png\"",
          "selector": "html > body > img",
          "line": 3,
          "snippet": "<img src=\"hero.png\">",
          "fix": "Add alt text that serves the same purpose, or alt=\"\" if the image is decorative."
        }
      ]
    }
  ]
}
```

Do not paste this JSON into a report as-is. Confirm each `review` item, drop false positives, and
group repeated `rule` values across pages into one finding with many URLs.

## Using the scripts in CI

The static tool works as a smoke test, not a compliance gate:

```yaml
- name: Accessibility triage
  run: |
    python scripts/html_audit.py "$PREVIEW_URL" --crawl --max-pages 20 \
      --fail-on major --json accessibility-triage.json
```

`--fail-on` fails the job on a static major-or-worse pattern. It cannot see contrast, focus order,
screen-reader behavior, or error handling, so a green job is not evidence of conformance. Pair it
with scheduled manual audits and keep the report that states the scope.

## Troubleshooting

**TLS certificate errors.** The local Python install may lack CA certificates. Save the page with
your browser or fetch tool and use `--file`, or use `--insecure` only for a target you trust and
control.

**403, 429, or bot walls.** Respect the site's terms and `robots.txt`. Slow down with `--delay`, use
a real user agent, or reduce the crawl. Do not bypass a CAPTCHA, paywall, or login.

**JavaScript-rendered pages.** The tool reads the HTML response, not the DOM after scripts run. Use a
browser panel or save the rendered DOM and audit that file. The manual pass is still required.

**Redirects and SPA routes.** Crawling follows same-origin links, but SPA route changes are not full
page loads. Test route changes manually for focus, title, and announcements.

**PDFs and documents.** The static tool only flags PDF links. Evaluate documents separately; a web
audit does not cover them.

**Authenticated areas.** Use a dedicated test account. Hand over credentials through a secret
manager or environment variable, never in chat, and record the area as untested if you have no
account.

## FAQ

**Does a clean report mean the site is ADA compliant?**
No. The skill does not issue that claim for anyone. It reports whether the evaluated scope conforms
to a named WCAG level, or that conformance was not established.

**Can I audit any site?**
Only sites you own or are authorised to assess. Otherwise use public evidence and be explicit about
the limits.

**Why not just run axe or Lighthouse?**
Run them as second opinions if you like. They are triage. This skill is built around the manual and
assistive-technology work that decides conformance, and around evidence rules that keep findings
defensible.

**Why does the report use "Title II" and "Title III"?**
Those are the two ADA titles that reach websites. Title II covers state and local government; its
rule names WCAG 2.1 AA. Title III covers businesses open to the public and has no fixed technical
standard, though WCAG is the de facto benchmark.

**Can I use it outside the United States?**
The technical testing is standard WCAG and transfers. The legal framing in `references/legal-us.md`
is U.S.-specific; other jurisdictions have their own rules.

**How do I update it?**
`git pull` in the clone, then copy the directory into the skills location again. Keep local edits in
a branch so updates stay simple.

## Changing the skill

- The audit method lives in `SKILL.md`. Keep the non-negotiable rules intact; they exist to prevent
  overclaiming.
- Test protocols belong in `references/testing-protocol.md`; success-criterion pass conditions in
  `references/wcag-22-aa-checklist.md`.
- New static checks go in `scripts/html_audit.py`. Give every check a rule id, a success criterion,
  a severity, a confidence, and a fix string.
- After changing a script, run it against a known page and diff the JSON. The output schema is part
  of the contract.

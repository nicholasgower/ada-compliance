---
name: ADA Compliance
description: Audit a website for ADA and WCAG accessibility compliance. Use for accessibility audits, WCAG 2.2/2.1 conformance reviews, ADA Title II/Title III risk assessments, Section 508 checks, and "is this site accessible or compliant" questions. Produces evidence-based findings, a conformance verdict for the evaluated scope, and a prioritized remediation report.
---

# ADA / WCAG Compliance Audit

Audit a website against **WCAG 2.2 Level AA**, the current W3C Recommendation, and against
**WCAG 2.1 Level AA**, the technical standard named by the U.S. Department of Justice's ADA
Title II rule. Then translate the technical result into a defensible compliance statement and a
fix list.

The work is evidence first, verdict second. Never average, score, or hand-wave a conformance
claim: WCAG conformance is binary per page and per level, and a sample can never certify a whole
site.

## Invoking this skill

A skill is loaded by the agent, not by a chat command. `@ada-compliance` is a mention, not an
action; it does nothing on its own. Use either:

- plain language: "Use the `ada-compliance` skill to audit https://example.com"; or
- the global command: `/ada https://example.com` (defined in
  `~/.config/opencode/commands/ada.md`).

If the client's mention picker does not list a global skill, copy this directory to the project's
`.opencode/skills/ada-compliance/` and reload.

## Non-negotiable rules

1. **Automated tools are triage, not a verdict.** They cover a minority of success criteria and
   cannot judge alt-text quality, reading order, focus behavior, error handling, or whether a
   widget is usable with a screen reader. The DOJ says a clean automated report does not mean a
   site is accessible. Run manual tests.
2. **Never say "ADA compliant."** Say what was tested, against which standard, on which pages,
   with which result, and what remains unknown. A legal conclusion belongs to counsel.
3. **Every finding needs reproducible evidence:** URL, element/selector, measured value or exact
   reproduction steps, and the success criterion it fails. No evidence, no finding.
4. **Separate confirmed failures from suspicions.** Use `confirmed`, `likely`, and `needs review`
   confidence. Only `confirmed` A/AA failures drive a "does not conform" verdict.
5. **Test to 2.2 AA, but also check 4.1.1 Parsing.** WCAG 2.2 removed 4.1.1, but WCAG 2.1 AA
   (the Title II standard) still requires it. For a Title II entity, a duplicate-ID or malformed
   markup failure counts.
6. **WCAG AAA is not required.** Report AAA gaps only as enhancements, never as compliance
   failures.
7. **Do not trust overlays or "accessibility widgets."** Audit the underlying page. An overlay
   that claims compliance is itself part of the page and must be tested.
8. **Do not break things, and only test what you may test.** Audit sites the user owns or is
   authorized to assess. No real purchases, no destructive account actions, no submitting real
   personal data, no bypassing CAPTCHAs, paywalls, or authentication. Use test accounts and test
   data. Respect `robots.txt`, rate limits, and the site's terms.
9. **State the limits.** If you could not use a screen reader, could not log in, or tested five
   pages of a 50,000-page site, say so where the verdict is made, not in a footnote.
10. **Legal facts change.** Verify the current compliance dates and standard before asserting
    them. `references/legal-us.md` is a snapshot, not a live source of law.

## Inputs

Ask only for what changes the audit. If the user gives a URL and no other detail, proceed with
stated assumptions instead of blocking.

| Input | Default if absent |
|---|---|
| URL(s) / scope | The given URL plus its same-origin linked pages |
| Who runs the site | Infer from footer/about; if unclear, assess as a business (Title III) and say so |
| Target standard | WCAG 2.2 AA, plus the 2.1 AA delta (4.1.1) |
| Depth | Standard audit (see below) |
| Test account | None; authenticated areas become a stated limitation |
| Output | Markdown report using `references/report-template.md` |

Never ask for a real user's password. If a login is needed, ask for a dedicated test account and
handle any credential through a secret manager or environment variable, never in chat or a report.

## Depth modes

| Mode | Sample | Manual coverage | What you may claim |
|---|---|---|---|
| **Quick scan** | 1–3 pages | Automated + keyboard + zoom + spot checks | "Preliminary scan; not a conformance evaluation" |
| **Standard audit** | 6–15 representative pages + key flows | Full keyboard, zoom/reflow, forms, contrast, widgets; screen reader on core pages | "Evaluated sample; conformance / non-conformance for that sample" |
| **Full WCAG-EM audit** | Structured sample + 10% random + complete processes | Full manual + AT matrix (NVDA, JAWS, VoiceOver, TalkBack), documents, media | "WCAG-EM evaluation of the defined scope" |

Default to **Standard audit**. Say which mode you used in the report header.

## Workflow

### Phase 0 — Frame the legal question

1. Identify the regime from the site itself (government domain, `.gov`, public school, federal
   agency, business, nonprofit) or from the user.
2. Read `references/legal-us.md` and record:
   - the applicable standard (Title II: WCAG 2.1 AA; Title III: no fixed standard, WCAG is the
     de facto benchmark; Section 508: WCAG 2.0 AA; unknown: WCAG 2.2 AA best practice);
   - the compliance date if Title II;
   - any exceptions that plausibly apply (archived content, preexisting documents, third-party
     posts, password-protected individualized documents).
3. Write one sentence: "This audit evaluates [scope] against [standard] because [reason]."

### Phase 1 — Reconnaissance

1. Fetch the home page and record status, title, language, framework, and page weight.
2. Map the site's **templates and unique page types**, not every URL: home, section landing,
   article/detail, search results, form, auth, account, checkout/application, error, 404, legal,
   accessibility statement.
3. List the **essential journeys** (the things the site exists to let people do).
4. Identify risky surfaces: forms, authentication, CAPTCHA, carousels, modals, tabs, date
   pickers, data tables, maps, chat, cookie banners, video/audio, PDFs, iframes, third-party
   payment or scheduling widgets, infinite scroll, SPA routing.
5. Fetch `robots.txt` and `sitemap.xml` if present. Note crawl limits.
6. If the site is a SPA, plan to test route changes (focus, title, announcements), not just full
   page loads.

### Phase 2 — Select the sample (WCAG-EM)

Follow `references/testing-protocol.md` §2. At minimum include:

- every common view (header, nav, footer, search, help, contact);
- one instance of every distinct template;
- each essential process **end to end**, including error and success states;
- states that change accessibility: logged out/in, empty, loading, error, mobile, 200%/400% zoom;
- documents and media that carry information;
- a random sample of 10% of the structured sample (skip only on very small sites).

Record every URL and the reason it was selected. The sample is part of the report.

### Phase 3 — Automated pass

```bash
python <skill-dir>/scripts/html_audit.py https://example.com --crawl --max-pages 15 --json audit.json
python <skill-dir>/scripts/contrast.py "#767676" "#ffffff" --size 16
```

`html_audit.py` is a conservative static triage tool: missing names, labels, titles, language,
duplicate IDs, risky ARIA, autoplay, viewport zoom locks, outline suppression, and similar
machine-checkable signals. Its `confidence` field is `high` for a mechanical pattern match and
`review` for a heuristic; both still need confirmation in the rendered page. Treat every result
as a lead, not a conclusion. It prints the manual checks that remain.

Optional second opinions (record tool and version): axe DevTools, WAVE, Lighthouse, IBM Equal
Access, Pa11y. Do not paste their output into the report unverified.

If the local machine cannot verify TLS certificates, either save the page with the fetch tool and
audit it with `--file`, or use `--insecure` only for a trusted audit target. Never disable
verification for a site you do not trust.

Triage rules:

- Confirm in the rendered page, not just the HTML. Frameworks inject names at runtime.
- Drop false positives and say why (e.g., "empty alt is correct for this decorative image").
- Group one root cause across pages into one finding with many URLs.
- Keep `needs review` items out of the conformance count.

### Phase 4 — Manual pass

This is where conformance is actually decided. Use `references/testing-protocol.md` and the
checklist in `references/wcag-22-aa-checklist.md`. Cover at least:

- **Keyboard:** every control reachable, operable, visible focus, logical order, no trap, focus
  not hidden by sticky headers/footers (2.4.11), skip link works.
- **Screen reader:** landmarks, headings, link list, form labels, table navigation, dynamic
  updates, error announcements, image alternatives in context, reading order.
- **Zoom/reflow:** 200% text, 400% zoom at 1280 px (320 CSS px), 320 px mobile, landscape.
- **Text spacing:** the 1.4.12 override does not clip or overlap content.
- **Contrast:** measured text and non-text pairs, including hover/focus/disabled states and
  text over images/gradients.
- **Forms:** labels, instructions, required indicators, autocomplete, error identification and
  suggestion, focus/announcement, redundant entry, accessible authentication.
- **Widgets:** dialogs, menus, tabs, comboboxes, carousels, date pickers, tooltips — native
  semantics or correct ARIA plus the APG keyboard model.
- **Motion and media:** pause/stop/hide, no harmful flashing, captions, audio description,
  transcripts, autoplay.
- **Mobile/touch:** orientation, target size, dragging alternatives, pinch zoom, gestures.
- **Content:** heading quality, link purpose, consistent help, language of parts, sensory
  instructions, plain-language errors.

If a browser panel is available, use it: open the page, snapshot the interactive elements, press
`Tab` repeatedly, resize to mobile, inspect computed styles, and capture evidence. If not, say
which checks were done from source only.

### Phase 5 — Verify and classify

For each candidate finding, answer in order:

1. **Which success criterion?** If none, it is a best practice, not a failure.
2. **Which level?** A/AA failures affect conformance; AAA does not.
3. **Does an exception apply?** Decorative image, inactive control, logo, essential presentation,
   user-agent-controlled, third-party content outside the author's control, etc.
4. **Is it author-controlled?** A vendor widget still counts if the site chose and embedded it;
   note who must fix it.
5. **Does it block a real task?** This drives severity, not conformance.

Assign:

| Severity | Meaning |
|---|---|
| **Blocker** | A person using a common assistive technology cannot complete a core task (apply, register, pay, book, log in). |
| **Major** | Task is possible only with difficulty or a workaround; or the defect affects a whole template. |
| **Minor** | Friction, low-frequency, or cosmetic; workaround is easy. |
| **Advisory** | Best practice or AAA enhancement; not a conformance failure. |

Deduplicate by root cause. A single missing label pattern repeated on 40 fields is one finding
with 40 instances, not 40 findings.

For remediation wording, use `references/development-practices.md`: name the native element,
the ARIA state, and the keyboard behavior the fix needs, not just "make it accessible."

### Phase 6 — Decide the verdict

Use exactly one of these for the evaluated scope:

| Verdict | Conditions |
|---|---|
| **Conforms to WCAG 2.2 AA (evaluated scope)** | Every sampled page and complete process passes all Level A and AA criteria, including manual and AT checks, and the sample is documented. Rare. |
| **Does not conform to WCAG 2.2 AA (evaluated scope)** | At least one **confirmed** Level A or AA failure on a sampled page or process. Quote the failures. |
| **Conformance not established** | No confirmed failure, but coverage is incomplete (no AT testing, blocked pages, too small a sample). Say what is missing. |
| **Not evaluated** | Site unreachable, fully gated, or out of scope. |

Decision procedure, in order:

1. Build the page × criterion matrix for the sample, with `pass`, `fail`, `not present`, or
   `unknown` for every A/AA criterion.
2. If any cell is a confirmed **fail**, the scope **does not conform**. One failure is enough; do
   not net it against passes.
3. If any A/AA criterion is `unknown` on a sampled page, conformance cannot be claimed; report
   **conformance not established** and say what could not be tested. Do not turn an unknown into
   a failure.
4. If every cell is `pass` or `not present`, and the sample covers every template, every complete
   process, and the AT baseline, the scope **conforms**.
5. If the site could not be reached or every page was blocked, **not evaluated**.

For a **Title II** entity, run the same procedure against WCAG 2.1 AA including 4.1.1, and report
that result separately: `Meets / does not meet the WCAG 2.1 AA technical standard named by 28 CFR
35.200 for the evaluated scope`. Do not say the entity is "ADA compliant"; say the evaluated
content does or does not meet the technical standard, and note that the rule also has
non-technical duties (effective communication, reasonable modifications).

For a **Title III** business, do not issue a legal verdict. State the barrier count, the core
journeys affected, and that exposure is fact-specific. Recommend counsel for a legal opinion.

Never report a percentage such as "92% compliant." If a dashboard needs a number, report counts
by severity and the number of pages/processes with confirmed failures.

### Phase 7 — Report

Use `references/report-template.md`. The report must contain:

1. Verdict box: standard, scope, date, verdict, coverage, biggest risk.
2. Executive summary: what a disabled user cannot do today, top 5 blockers, effort estimate.
3. Method and sample: pages, states, browsers, AT, tools, what was not tested.
4. Findings, sorted by severity, each with SC, level, evidence, impact, fix, and retest step.
5. What passed (briefly) so the report is not only bad news.
6. Remediation roadmap: fix now / next / backlog, with owner hints.
7. Legal context (if applicable), clearly labeled as not legal advice.
8. Appendix: full URL list, tool versions, glossary.

## Coverage honesty

State these limits in every report:

- A sample cannot prove a whole site conforms. WCAG-EM itself says conformance claims cannot be
  based on a subset alone.
- Automation cannot determine conformance. It is strongest on names, labels, language, and
  parsing; weakest on meaning, order, interaction, and error handling.
- Screen-reader results depend on browser, AT, version, and settings. Record the matrix.
- Third-party content may be outside the site owner's control but still blocks users. Report it
  and name the vendor.
- PDFs, native apps, kiosks, and email templates need their own evaluation; a web audit does not
  cover them.
- "Accessibility overlay" tools do not remove the underlying barriers and do not create
  conformance.

## Reference files

| File | Use it for |
|---|---|
| `references/wcag-22-aa-checklist.md` | Every Level A/AA success criterion, its pass condition, how to test it, and common failures. |
| `references/testing-protocol.md` | Step-by-step manual tests: keyboard, screen reader, zoom, contrast, forms, widgets, media, mobile, documents. |
| `references/development-practices.md` | How accessible implementations are built: page shell, forms, dialogs, widgets, SPA state, motion, engineering workflow, anti-patterns. |
| `references/legal-us.md` | ADA Title II/III, Section 508, state law, deadlines, exceptions, and how to phrase risk. |
| `references/report-template.md` | Report structure, finding schema, and defensible verdict wording. |
| `references/sources.md` | Standards, W3C guidance, U.S. law, tooling, AT documentation, and international context. |
| `scripts/html_audit.py` | Static triage for one page or a bounded crawl; JSON output. |
| `scripts/contrast.py` | WCAG contrast math, pass/fail thresholds, and nearest passing shade. |

## Definition of done

- Scope, standard, sample, tools, and AT matrix are recorded.
- Every confirmed failure has a success criterion, level, evidence, and reproduction step.
- Every `needs review` item is either verified or explicitly left open.
- The verdict matches the evidence and uses one of the four allowed labels.
- Legal statements are dated, sourced, and marked as not legal advice.
- The report tells the owner what to fix first and how to verify the fix.

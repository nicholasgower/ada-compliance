# ada-compliance

An evidence-first **ADA / WCAG accessibility audit** skill for AI coding agents. Give it a URL and it
runs a structured audit against **WCAG 2.2 Level AA** and the **WCAG 2.1 Level AA** delta that the
U.S. Department of Justice's ADA Title II rule names, then returns a defensible verdict and a
prioritised remediation report.

WCAG 2.2 AA · WCAG 2.1 AA · Section 508 context · Python 3.9+ · MIT

**[Read the usage guide →](docs/usage.md)** — installation, a worked audit, script flags, CI use,
and troubleshooting.

## What it does

- **Frames the legal question** — public entity (Title II), business (Title III), federal agency
  (Section 508), or unknown — and records which standard applies and why.
- **Selects a defensible sample** using WCAG-EM: templates, complete user journeys, auth and error
  states, mobile, and zoom.
- **Runs the bundled static triage tools** (`html_audit.py`, `contrast.py`) and treats every result
  as a lead, not a conclusion.
- **Walks the manual protocol** — keyboard, screen reader, reflow, text spacing, forms, widgets,
  media, motion, touch, documents, and content.
- **Classifies every issue** by success criterion, level, confidence, severity, and root cause, with
  reproducible evidence.
- **Issues one of four verdict labels** instead of a vague score, then writes a report with a
  fix-now / next / backlog roadmap.

It refuses to average results into a percentage or call a site "ADA compliant". That restraint is the
point: WCAG conformance is binary per page and per level, and a sample cannot certify a whole site.

## Why a skill and not another scanner

Automated tools cover a minority of success criteria and none of the hard parts: whether alt text
means the right thing, whether reading order makes sense, whether a widget works with a screen
reader, or whether an error message is actually announced. A clean Lighthouse or axe run is triage.

This skill encodes the rest of the job:

- evidence for every finding (URL, selector, measured value, success criterion);
- `confirmed` / `likely` / `needs review` confidence, so only real failures drive a verdict;
- one finding per root cause, not forty findings for forty unlabeled fields;
- coverage limits stated where the verdict is made;
- legal statements dated, sourced, and marked as not legal advice.

## Requirements

- **Python 3.9 or newer** for the bundled scripts. They are standard-library only — nothing to
  `pip install`.
- **Network access** to fetch pages when auditing a live URL. Local saved HTML also works with
  `--file`.
- No API keys, no browser automation dependency. A browser or screen reader is useful for the manual
  pass, but the skill will state which checks were done from source only.

## Install

A skill is loaded by the agent, not by a chat command. `@ada-compliance` is only a mention; on its
own it does nothing. Install the skill directory, then invoke it with a slash command or plain
language.

### OpenCode (global)

```bash
git clone https://github.com/nicholasgower/ada-compliance.git
mkdir -p ~/.config/opencode/skills ~/.config/opencode/commands
cp -r ada-compliance ~/.config/opencode/skills/ada-compliance
cp ada-compliance/commands/ada.md ~/.config/opencode/commands/ada.md
```

PowerShell equivalent:

```powershell
git clone https://github.com/nicholasgower/ada-compliance.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.config\opencode\skills", "$env:USERPROFILE\.config\opencode\commands" | Out-Null
Copy-Item -Recurse .\ada-compliance "$env:USERPROFILE\.config\opencode\skills\ada-compliance"
Copy-Item .\ada-compliance\commands\ada.md "$env:USERPROFILE\.config\opencode\commands\ada.md"
```

Restart or reload the client. The skill appears as `ada-compliance` and the command as `/ada`.

### OpenCode (project-local)

```bash
mkdir -p .opencode/skills .opencode/commands
cp -r /path/to/ada-compliance .opencode/skills/ada-compliance
cp /path/to/ada-compliance/commands/ada.md .opencode/commands/ada.md
```

### Claude Code

```bash
mkdir -p ~/.claude/skills ~/.claude/commands
cp -r ada-compliance ~/.claude/skills/ada-compliance
cp ada-compliance/commands/ada.md ~/.claude/commands/ada.md
```

For a single project, use `.claude/skills/ada-compliance/` and `.claude/commands/ada.md` instead.

### Any other agent

Point the agent at this repository's `SKILL.md` and make the `references/` and `scripts/` paths
available to it. The skill is plain Markdown plus Python; nothing depends on a specific client.

## Use it

```text
/ada https://example.com
```

or, in plain language:

```text
Use the ada-compliance skill to audit https://example.com. It's a city government site.
```

More examples:

```text
/ada https://example.org — quick scan, small nonprofit, we own it
/ada https://shop.example.com — standard audit, include checkout; I can provide a test account
/ada https://agency.gov — full WCAG-EM audit; Title II entity, deadline applies
```

### What to give it

Only the URL is required. These change the audit, so add them when you know them:

| Input | Default if omitted |
|---|---|
| URL(s) and scope | The given URL plus same-origin linked pages |
| Who runs the site | Inferred from the footer or about page; unclear means assessed as a business (Title III) |
| Target standard | WCAG 2.2 AA, plus the 2.1 AA delta (4.1.1 Parsing) |
| Depth | Standard audit |
| Test account | None; authenticated areas become a stated limitation |
| Output | Markdown report following `references/report-template.md` |

Never send a real user's password. If a login is needed, use a dedicated test account and hand the
credential over through a secret manager or environment variable, not in chat.

### Depth modes

| Mode | Sample | Manual coverage | What the report may claim |
|---|---|---|---|
| **Quick scan** | 1–3 pages | Automated, keyboard, zoom, spot checks | "Preliminary scan; not a conformance evaluation" |
| **Standard audit** (default) | 6–15 representative pages + key flows | Full keyboard, zoom/reflow, forms, contrast, widgets; screen reader on core pages | "Evaluated sample; conformance / non-conformance for that sample" |
| **Full WCAG-EM audit** | Structured sample + 10% random + complete processes | Full manual + AT matrix (NVDA, JAWS, VoiceOver, TalkBack), documents, media | "WCAG-EM evaluation of the defined scope" |

### What you get

A Markdown report containing:

1. A verdict box: standard, scope, date, verdict, coverage, biggest risk.
2. An executive summary: what a disabled user cannot do today, top blockers, effort estimate.
3. Method and sample: pages, states, browsers, assistive technology, tools, what was not tested.
4. Findings sorted by severity, each with success criterion, level, evidence, impact, fix, and a
   retest step.
5. What passed, briefly.
6. A remediation roadmap: fix now / next / backlog.
7. Legal context, clearly labelled as not legal advice.
8. An appendix with the full URL list, tool versions, and glossary.

### Verdict labels

The report uses exactly one of these for the evaluated scope:

| Verdict | Meaning |
|---|---|
| **Conforms to WCAG 2.2 AA (evaluated scope)** | Every sampled page and complete process passes all A and AA criteria, including manual and AT checks, and the sample is documented. Rare. |
| **Does not conform to WCAG 2.2 AA (evaluated scope)** | At least one confirmed Level A or AA failure on a sampled page or process. |
| **Conformance not established** | No confirmed failure, but coverage is incomplete. The report says what is missing. |
| **Not evaluated** | The site was unreachable, fully gated, or out of scope. |

For a Title II entity the skill runs the same procedure against WCAG 2.1 AA (including 4.1.1) and
reports that result separately. For a Title III business it states barriers and exposure, and leaves
the legal conclusion to counsel.

## Bundled scripts

Both are optional; the agent decides when to run them. They are also useful on their own.

### `scripts/html_audit.py` — static triage

```bash
python scripts/html_audit.py https://example.com --crawl --max-pages 15 --json audit.json
python scripts/html_audit.py --file saved-page.html
python scripts/html_audit.py https://example.com --fail-on major   # CI gate; exit 1 on major+
```

Checks machine-detectable signals: page title and language, image and control names, form labels,
duplicate IDs, heading order, risky ARIA, viewport zoom locks, outline suppression, autoplay,
iframe titles, table headers, media, and more. Each result carries a `confidence` of `high`
(mechanical match) or `review` (heuristic). It also prints the manual checks that remain.

Full options: `python scripts/html_audit.py --help`.

### `scripts/contrast.py` — contrast math

```bash
python scripts/contrast.py "#767676" "#ffffff" --size 16
python scripts/contrast.py "#767676" "#ffffff" --size 18 --bold
python scripts/contrast.py --pair "#777,#fff" --pair "#333,#eee" --json
python scripts/contrast.py --file pairs.txt --fail-under 4.5
python scripts/contrast.py "#8a8a8a" "#ffffff" --suggest
```

Reports 1.4.3 text and 1.4.11 non-text results at WCAG 2.2 thresholds, and `--suggest` returns the
nearest passing shades. Input lines for `--file` are `fg bg [label]`.

Full options: `python scripts/contrast.py --help`.

## Repository layout

| Path | Contents |
|---|---|
| `SKILL.md` | The skill definition: rules, inputs, workflow, verdicts, definition of done |
| `references/wcag-22-aa-checklist.md` | Every Level A/AA success criterion, its pass condition, how to test it, common failures |
| `references/testing-protocol.md` | Manual test protocols: keyboard, screen reader, zoom, contrast, forms, widgets, media, mobile, documents |
| `references/development-practices.md` | How accessible implementations are built, and the anti-patterns to avoid |
| `references/legal-us.md` | ADA Title II/III, Section 508, state law, deadlines, exceptions, phrasing risk |
| `references/report-template.md` | Report structure, finding schema, verdict wording |
| `references/sources.md` | Standards, W3C guidance, U.S. law, tooling, AT documentation |
| `scripts/html_audit.py` | Static triage for one page or a bounded crawl; JSON output |
| `scripts/contrast.py` | WCAG contrast calculator and nearest-passing-shade suggestions |
| `commands/ada.md` | The `/ada` slash command |
| `docs/usage.md` | Worked examples, script flags, CI use, troubleshooting |

## Limits

- A sample cannot prove a whole site conforms. WCAG-EM says conformance claims cannot rest on a
  subset alone.
- Automation cannot determine conformance. It is strongest on names, labels, language, and parsing;
  weakest on meaning, order, interaction, and error handling.
- Screen-reader results depend on browser, AT, version, and settings. The report records the matrix.
- Third-party content may be outside the owner's control but still blocks users. The report names it
  and the vendor.
- PDFs, native apps, kiosks, and email templates need their own evaluation.
- Accessibility overlay widgets do not remove underlying barriers and do not create conformance.
- This skill produces a technical assessment, not legal advice.

Audit only sites you own or are authorised to assess. Use test accounts and test data, respect
`robots.txt` and rate limits, and do not make real purchases or destructive changes.

## License

MIT — see [LICENSE](LICENSE).

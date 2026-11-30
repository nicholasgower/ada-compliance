# Audit Report Template

Use this structure. Keep the verdict box and limitations honest; they are what make the report
defensible. Replace bracketed text.

---

# Accessibility Audit: [Site / Product]

**Prepared for:** [owner]  
**Prepared by:** [auditor]  
**Date:** [YYYY-MM-DD]  
**Evaluation standard:** WCAG 2.2 Level AA (and WCAG 2.1 Level AA delta for ADA Title II)  
**Scope:** [domains, paths, authenticated areas, documents, excluded areas]  
**Method:** [automated + manual + AT; WCAG-EM sampling]  
**Audit depth:** [Quick scan / Standard audit / Full WCAG-EM]

## Verdict

| | |
|---|---|
| **Conformance (evaluated scope)** | **Does not conform to WCAG 2.2 AA** / **Conforms** / **Conformance not established** / **Not evaluated** |
| **Confirmed Level A/AA failures** | [n] unique findings on [m] of [p] sampled pages |
| **Blockers** | [n] — [one-line summary] |
| **Title II 2.1 AA result** | [Meets / does not meet / not applicable] |
| **Coverage** | [pages, states, processes, browsers, AT] |
| **Not tested** | [authenticated area, mobile app, PDFs, third-party vendor, etc.] |

> [One-sentence verdict in plain language. Example: "People who use a keyboard or screen reader
> cannot complete the appointment form because the date picker and error messages are not
> operable or announced."]

## 1. Executive summary

- What the site is for and who uses it.
- The three to five things a disabled user cannot do today, in task terms.
- The most common root causes (for example, one unlabeled form component, one low-contrast token,
  one focus style).
- The effort estimate: [S/M/L] and the recommended first two weeks.
- The legal deadline if the owner is a Title II entity, stated as a date, with the source.

Do not lead with a score. Lead with the barriers.

## 2. Scope and method

### 2.1 Scope

| Included | Excluded | Why excluded |
|---|---|---|
| [https://example.com and same-origin pages] | [mobile app] | [not provided] |
| [public pages] | [logged-in account area] | [no test account] |
| [HTML pages] | [PDFs] | [separate document audit] |

### 2.2 Sample

| # | URL / view | Template / journey | States tested | Why selected |
|---|---|---|---|---|
| 1 | `/` | Home | default, mobile, 400% | common view |
| 2 | `/apply` | Form | empty, error, success | essential process |
| ... | | | | |

### 2.3 Environment

- Browsers: [Chrome 1xx, Firefox 1xx, Safari 1xx]
- OS: [Windows 11, macOS 1x, iOS 1x, Android 1x]
- Screen readers: [NVDA 20xx.x, JAWS 20xx, VoiceOver, TalkBack]
- Other: [Windows High Contrast, reduced motion, 200%/400% zoom, 320 px viewport]
- Tools: [html_audit.py 1.0, contrast.py 1.0, axe DevTools x, WAVE x, Lighthouse x]

### 2.4 Method

Automated triage, then manual keyboard, screen-reader, zoom/reflow, contrast, forms, widget,
media, and mobile testing against `references/wcag-22-aa-checklist.md`. Findings were verified in
the rendered page; automated output alone was not accepted. Sampling followed WCAG-EM 2.0:
structured sample plus [n] random pages plus complete processes.

## 3. Results by principle

| Principle | Criteria tested | Confirmed failures | Blockers | Status |
|---|---|---|---|---|
| 1. Perceivable | 20 | [n] | [n] | Fail / Pass |
| 2. Operable | 20 | [n] | [n] | Fail / Pass |
| 3. Understandable | 13 | [n] | [n] | Fail / Pass |
| 4. Robust | 3 (+4.1.1 for 2.1) | [n] | [n] | Fail / Pass |

Status is **Fail** if any confirmed A/AA failure exists on a sampled page. Do not compute a
percentage.

## 4. Findings

Sort by severity, then by user impact. One finding per root cause. Use the schema below.

### Finding schema

| Field | Content |
|---|---|
| ID | `A11Y-001` |
| Title | Short, specific, in plain language |
| Success criterion | `1.4.3 Contrast (Minimum)` |
| Level | A / AA |
| Severity | Blocker / Major / Minor / Advisory |
| Confidence | Confirmed / Likely / Needs review |
| Pages / instances | URLs and count |
| Evidence | Selector, DOM snippet, measured value, screenshot, AT quote |
| User impact | Who cannot do what |
| Remediation | Specific fix, with component/token if known |
| Retest | Exact step to confirm |
| Effort | S / M / L |
| Owner | Frontend / content / design / vendor |

### Example finding

**A11Y-001 — Body text fails minimum contrast**

- **SC:** 1.4.3 Contrast (Minimum), Level AA
- **Severity:** Major
- **Confidence:** Confirmed
- **Pages:** `/`, `/events`, `/about` (3 pages, 14 instances)
- **Evidence:** `.lede` renders `#8A8A8A` on `#FFFFFF` at 16 px. Measured 3.54:1. Required 4.5:1.
  `contrast.py "#8a8a8a" "#ffffff" --size 16` reproduces it. Screenshot `evidence/contrast-lede.png`.
- **Impact:** Low-vision users and older users cannot read introductory text; it is the only
  summary on the events page.
- **Fix:** Change the muted text token from `#8A8A8A` to at least `#767676` on white (4.54:1), or
  use the design system's `--text-muted` token and re-measure every surface.
- **Retest:** Re-measure `.lede` on all three pages; confirm ≥4.5:1 in default and hover states.
- **Effort:** S
- **Owner:** Design tokens / frontend

### Findings table

| ID | Finding | SC | Level | Severity | Pages | Owner | Effort |
|---|---|---|---|---|---|---|---|
| A11Y-001 | Body text contrast 3.54:1 | 1.4.3 | AA | Major | 3 | Frontend | S |
| A11Y-002 | Date picker not keyboard operable | 2.1.1 | A | Blocker | 1 | Frontend | M |
| ... | | | | | | | |

## 5. What passed

Briefly list the areas that held up, so the report is balanced and the owner knows what not to
change: for example, "headings and landmarks were correct on all sampled templates", "the main
navigation is fully keyboard operable", "captions were accurate on the three videos reviewed".

## 6. Remediation roadmap

### Fix now (blockers, this sprint)

1. [A11Y-002] Replace the date picker with a keyboard-operable component; add a text-entry
   fallback.
2. [A11Y-005] Associate labels with the application fields; move focus to the error summary.

### Next (major, next 1–2 sprints)

1. Fix the muted-text token and re-measure all surfaces.
2. Add visible focus styles for buttons, links, cards, and form controls.
3. Add captions and transcripts to the [n] videos on the help page.

### Backlog (minor / systemic)

1. Add `autocomplete` tokens to account and checkout fields.
2. Replace icon-only buttons with named buttons.
3. Add an accessibility statement and a reporting channel.

### Process fixes

- Add the checklist to the definition of done for new components.
- Add automated checks to CI, with manual sign-off for new widgets.
- Add an accessibility acceptance criterion to vendor contracts.
- Re-audit after the fixes and annually.

## 7. Legal context

[Only if applicable. Keep it factual and dated. This is not legal advice.]

- **Regime:** [Title II / Title III / Section 508 / other]
- **Standard and source:** [28 CFR 35.200 / DOJ guidance / 36 CFR 1194]
- **Date:** [compliance date or "no fixed deadline"]
- **Result:** [does / does not meet the technical standard for the evaluated scope]
- **Other duties:** [effective communication, reasonable modifications, alternative access]
- **Counsel:** [recommend review for a legal opinion]

## 8. Limitations

State all that apply:

- The sample was [n] pages of [N]; it cannot certify the whole site.
- [Area] was not tested because [no test account / CAPTCHA / out of scope].
- Screen-reader testing covered [AT/browser]; other combinations may behave differently.
- Automated tools cover only a subset of criteria; no automated result was treated as a verdict.
- Documents, native apps, kiosks, and email templates were [included / excluded].
- Third-party [widgets] were tested as rendered; the vendor may need to fix them.
- Findings reflect the site on [date]; content and code change.

## 9. Appendix

### A. Full sample and URLs

### B. Tool versions and commands

```bash
python scripts/html_audit.py https://example.com --crawl --max-pages 15 --json audit.json
python scripts/contrast.py "#8a8a8a" "#ffffff" --size 16
```

### C. Evidence index

| Finding | File | What it shows |
|---|---|---|
| A11Y-001 | `evidence/contrast-lede.png` | measured 3.54:1 |
| A11Y-002 | `evidence/date-picker-focus.mp4` | focus does not enter the grid |

### D. Glossary

WCAG, success criterion, Level A/AA/AAA, AT, VPAT/ACR, reflow, focus indicator, live region.

---

## Verdict wording bank

Use one of these, unchanged in substance:

**Confirmed failure**

> This evaluation found [n] confirmed Level A/AA failures on [m] of [p] sampled pages and on
> [k] complete processes. The evaluated content does not conform to WCAG 2.2 AA. Because the
> sample was not exhaustive, this result applies to the evaluated scope and does not certify the
> entire site.

**Clean sample**

> No confirmed Level A/AA failures were found in the evaluated sample of [p] pages and [k]
> processes. This is not a certification: the sample was not exhaustive, and [AT coverage /
> blocked areas] limit what can be concluded. Conformance for the whole site is not established.

**Blocked**

> The evaluation could not reach [area] because [reason]. The verdict covers only the public
> pages listed in §2.2; [area] remains unevaluated.

**Title II**

> For the evaluated scope, the content [meets / does not meet] the WCAG 2.1 AA technical standard
> required by 28 CFR 35.200. The compliance date for this entity is [date]. This is a technical
> finding, not a legal determination; the entity's other ADA duties and any exception or defense
> require counsel.

**Title III**

> The evaluation found [n] confirmed A/AA failures affecting [journeys]. DOJ takes the position
> that Title III applies to web content, and courts have looked to WCAG as a benchmark. Whether
> these barriers constitute discrimination is fact-specific and is not decided here.

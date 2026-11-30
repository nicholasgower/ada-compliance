# WCAG 2.2 Level A and AA Checklist

All 55 Level A and AA success criteria in WCAG 2.2, plus 4.1.1 Parsing (required by WCAG 2.1 AA
and therefore by the ADA Title II rule). Use this as the audit worksheet. A success criterion
with no relevant content on the page is **satisfied**, not "N/A failure."

**Standard:** WCAG 2.2, W3C Recommendation (12 December 2024). Level AA.
**Companion legal standard:** WCAG 2.1 AA (28 CFR 35.200, ADA Title II).
**Markers:** `NEW` = added in 2.2. `2.1` = removed from 2.2 but required by WCAG 2.1.

## How to use

- **Pass condition** is the testable statement. If it is false for any content on a full page,
  the page fails that criterion.
- **Test** codes: `S` source/DOM, `V` visual, `K` keyboard, `AT` screen reader, `C` measured
  contrast, `I` interaction/state, `M` media, `D` document.
- **Common failure** is the defect you will actually find. Confirm it before reporting.
- Do not report a failure without a URL, element, and evidence.

## 1. Perceivable

### 1.1 Text Alternatives

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 1.1.1 Non-text Content | A | Every image, icon, chart, CAPTCHA, and non-text control has a text alternative serving the same purpose; decorative content is ignored by AT; CAPTCHA has an alternative modality. | S, V, AT | Missing `alt`; `alt="image"` or a filename; informative icon with no name; chart with no text equivalent; CAPTCHA with no audio/other mode. |

### 1.2 Time-based Media

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 1.2.1 Audio-only and Video-only (Prerecorded) | A | Audio-only has a transcript; video-only has a transcript or audio track with equivalent information. | M, D | Podcast with no transcript; silent demo video with no text alternative. |
| 1.2.2 Captions (Prerecorded) | A | All prerecorded audio in synchronized media has accurate, synchronized captions, including speakers and meaningful sounds. | M | Auto-captions left uncorrected; captions missing sound effects or speaker IDs; no captions at all. |
| 1.2.3 Audio Description or Media Alternative (Prerecorded) | A | Prerecorded video has audio description or a full text alternative for the visual information. | M, D | Video explains a diagram visually with no description; "audio description" track absent. |
| 1.2.4 Captions (Live) | AA | Live synchronized media has captions. | M | Live webinar or stream with no live captions. |
| 1.2.5 Audio Description (Prerecorded) | AA | Prerecorded video has audio description. | M | Description track missing even though the visual content matters. |

### 1.3 Adaptable

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 1.3.1 Info and Relationships | A | Structure and relationships conveyed visually are available programmatically or in text: headings, lists, tables, labels, fieldsets, landmarks, emphasis. | S, AT | Fake headings styled with `<div>`; layout tables with data; labels not associated; radio groups with no `fieldset`/`legend`. |
| 1.3.2 Meaningful Sequence | A | The DOM/reading order matches the meaningful reading order. | S, AT, V | CSS reorders columns; absolutely positioned content read in the wrong order; "Read more" cards read before their headings. |
| 1.3.3 Sensory Characteristics | A | Instructions do not rely only on shape, color, size, visual location, orientation, or sound. | S, V | "Click the green button"; "use the menu on the right"; "the round icon". |
| 1.3.4 Orientation | AA | Content works in portrait and landscape unless one orientation is essential. | V, I | Orientation lock; "rotate your device" wall. |
| 1.3.5 Identify Input Purpose | AA | Fields collecting user information expose their purpose via `autocomplete` (or equivalent). | S | Email/phone/name/address fields with no `autocomplete`. |

### 1.4 Distinguishable

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 1.4.1 Use of Color | A | Color is not the only visual means of conveying information, action, response, or distinction. | V, C | Required fields marked only red; error state only red; links distinguished only by color with no underline/contrast cue; chart series only by color. |
| 1.4.2 Audio Control | A | Audio that autoplays longer than 3 seconds can be paused/stopped, or its volume can be controlled independently. | M, I | Autoplaying background audio with no control. |
| 1.4.3 Contrast (Minimum) | AA | Text and images of text have ≥4.5:1 contrast; large text (≥24 px, or ≥18.66 px bold) ≥3:1. Exceptions: incidental, inactive, logo. | C | Muted gray body text; placeholder text; text over photos; gradient worst case below threshold. |
| 1.4.4 Resize Text | AA | Text can resize to 200% without loss of content or functionality. | V | Fixed-height containers clip text; text in images does not grow; overlapping labels. |
| 1.4.5 Images of Text | AA | Text is real text, not an image, unless the presentation is essential or customizable. | V, S | Headlines, buttons, prices, or tables exported as images. |
| 1.4.10 Reflow | AA | At 320 CSS px width (1280 px at 400%) content reflows without 2D scrolling, except content that needs 2D (maps, data tables, video, games). | V | Sticky sidebars force horizontal scroll; fixed-width layouts; clipped modals on mobile. |
| 1.4.11 Non-text Contrast | AA | UI component boundaries/states and meaningful graphics have ≥3:1 against adjacent colors. Exceptions: inactive, user-agent default, essential. | C, V | White icon on pale gray; input border invisible; focus ring too faint; chart lines below 3:1. |
| 1.4.12 Text Spacing | AA | Applying line-height 1.5, paragraph spacing 2×, letter spacing 0.12em, word spacing 0.16em loses no content or function. | V | Fixed-height cards clip; overlapping text; buttons truncate. |
| 1.4.13 Content on Hover or Focus | AA | Extra content on hover/focus is dismissible (Esc), hoverable, and persistent until dismissed or invalid. | K, I | Tooltip disappears when the pointer moves to it; no Esc; hover-only menu inaccessible by keyboard. |

## 2. Operable

### 2.1 Keyboard Accessible

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 2.1.1 Keyboard | A | All functionality is operable through a keyboard without requiring specific timings, except path-dependent input. | K | Custom dropdown only opens on click; drag-only reorder; canvas editor with no keyboard path; hover-only menus. |
| 2.1.2 No Keyboard Trap | A | Focus can always leave a component using standard keys; if a non-standard exit is required, the user is told. | K | Modal traps focus with no Esc/close; embedded player traps Tab. |
| 2.1.4 Character Key Shortcuts | A | Single-character shortcuts can be turned off, remapped to include a modifier, or are active only on focus. | K, S | `s` opens search globally; `?` opens help with no off switch. |

### 2.2 Enough Time

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 2.2.1 Timing Adjustable | A | Time limits can be turned off, adjusted (≥10×), or extended with warning and ≥20 s; exceptions: real-time, essential, >20 h. | I | Session timeout with no warning; countdown that cannot be extended. |
| 2.2.2 Pause, Stop, Hide | A | Moving/blinking/scrolling content that starts automatically, lasts >5 s, and sits alongside other content can be paused/stopped/hidden; auto-updating content can be paused or its frequency controlled. | V, I | Auto-rotating carousel; ticker; auto-refreshing feed; animated background. |
| 2.3.1 Three Flashes or Below Threshold | A | Content does not flash more than three times per second, or flashes below the general/red flash thresholds. | V, M | Strobing banner; flashing sale badge; violent scene in autoplay video. |

### 2.4 Navigable

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 2.4.1 Bypass Blocks | A | When blocks repeat across pages, a mechanism skips them (skip link, landmarks, collapsible nav, headings). | K, AT | No skip link and 30 nav links before main content; no landmarks. |
| 2.4.2 Page Titled | A | Each page has a descriptive, distinguishing `<title>`. | S, AT | "Home" on every page; empty title; title is the site name only. |
| 2.4.3 Focus Order | A | Focus order preserves meaning and operability. | K | Positive `tabindex` scrambles order; modal focus goes behind the overlay; CSS order differs from DOM. |
| 2.4.4 Link Purpose (In Context) | A | Link purpose is clear from link text, or from its programmatic context. | S, AT | "Click here", "Read more", "Learn more" repeated with no context; image links with no alt. |
| 2.4.5 Multiple Ways | AA | More than one way to locate a page, except steps in a process. | S, V | Only a search box, or only a menu; no sitemap/search/breadcrumb combination. |
| 2.4.6 Headings and Labels | AA | Headings and labels describe topic or purpose. | S, AT | "Section 1"; labels like "Field 2"; vague headings. |
| 2.4.7 Focus Visible | AA | Keyboard focus indicator is visible on every focusable element. | K | `outline: none` with no replacement; focus ring clipped by `overflow: hidden`; dark ring on dark background. |
| 2.4.11 Focus Not Obscured (Minimum) `NEW` | AA | A focused component is not entirely hidden by author-created content. | K, V | Sticky header/footer covers the focused field; cookie banner covers the submit button; chat widget covers links. |

### 2.5 Input Modalities

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 2.5.1 Pointer Gestures | A | Multipoint or path-based gestures have a single-pointer alternative, unless essential. | I | Pinch-only zoom; two-finger rotate; swipe-only carousel; path-drawn signature with no alternative. |
| 2.5.2 Pointer Cancellation | A | The down-event does not trigger the action; completion is on up-event, or the action can be aborted/undone. Exceptions: essential, legal. | I | `mousedown` submits/deletes; press-and-hold only. |
| 2.5.3 Label in Name | A | The accessible name contains the visible label text. | S, AT | Visible "Search" but `aria-label="Submit query"`; visible "Delete" but name "Remove item". |
| 2.5.4 Motion Actuation | A | Device-motion functions have a UI alternative and can be disabled, unless essential. | I | Shake-to-undo only; tilt-to-scroll with no alternative. |
| 2.5.7 Dragging Movements `NEW` | AA | Anything done by dragging can be done with a single pointer without dragging, unless dragging is essential. | I | Drag-only sliders; drag-and-drop upload/reorder with no buttons; map panning that blocks all else. |
| 2.5.8 Target Size (Minimum) `NEW` | AA | Pointer targets are ≥24×24 CSS px, or meet the spacing, equivalent, inline, user-agent, or essential exception. | V, I | Tiny icon buttons in a toolbar; close X 12×12; adjacent links with no spacing. |

## 3. Understandable

### 3.1 Readable

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 3.1.1 Language of Page | A | The page's default language is programmatically set (`<html lang>`). | S, AT | Missing/empty `lang`; wrong language code. |
| 3.1.2 Language of Parts | AA | Passages in another language are marked with `lang`, except proper names and technical terms. | S, AT | French quote or Spanish paragraph read with English pronunciation; `lang` on the wrong element. |

### 3.2 Predictable

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 3.2.1 On Focus | A | Receiving focus does not change context. | K | Focusing a field opens a modal, submits, or navigates. |
| 3.2.2 On Input | A | Changing a control does not change context unless the user is warned first. | K, I | Selecting a radio option immediately navigates; typing in search reloads the page. |
| 3.2.3 Consistent Navigation | AA | Repeated navigation appears in the same relative order on every page, unless the user changes it. | V, S | Menu order changes between sections; footer links shuffled. |
| 3.2.4 Consistent Identification | AA | Components with the same function are identified consistently. | V, S | "Search" on one page, "Find" on another; same icon means different actions. |
| 3.2.6 Consistent Help `NEW` | A | Help mechanisms (contact, chat, self-help, automated contact) repeat in the same relative order across pages. | V, S | Chat in the corner on some pages, in the footer on others; phone number moves. |

### 3.3 Input Assistance

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 3.3.1 Error Identification | A | Errors are identified in text and described to the user. | I, AT | Red border only; "Invalid input"; error not announced; error summary does not say which field. |
| 3.3.2 Labels or Instructions | A | Labels or instructions are provided when input is required. | S, V | Placeholder-only fields; no format hint for dates/phone; required fields unmarked. |
| 3.3.3 Error Suggestion | AA | When a correction is known, the error suggests it. | I | "Invalid date" without the accepted format; "Password too weak" without rules. |
| 3.3.4 Error Prevention (Legal, Financial, Data) | AA | Legal/financial/data submissions are reversible, checked for errors, or confirmed before finalizing. | I | One-click delete with no confirmation; payment submitted with no review step; no way to cancel. |
| 3.3.7 Redundant Entry `NEW` | A | Information already entered in the same process is auto-populated or selectable, unless re-entry is essential, security-related, or stale. | I | Re-typing address at checkout; re-entering email on every step. |
| 3.3.8 Accessible Authentication (Minimum) `NEW` | AA | No cognitive function test (memory, puzzle, transcription) in authentication without an alternative, a mechanism, object recognition, or personal content. | I, S | Blocking paste/password managers; puzzle CAPTCHA with no alternative; transcription-only OTP; no show-password. |

## 4. Robust

| SC | Lvl | Pass condition | Test | Common failure |
|---|---|---|---|---|
| 4.1.2 Name, Role, Value | A | Every UI component exposes name, role, value/state; state changes are programmatically available. | S, AT | Custom div button with no role/name; `aria-expanded` never updated; checkbox state not exposed; modal not marked. |
| 4.1.3 Status Messages | AA | Status messages are programmatically determinable without receiving focus. | AT, I | "Saved" appears silently; cart count changes with no announcement; error toast not in a live region. |
| 4.1.1 Parsing `2.1` | A | Complete start/end tags, proper nesting, no duplicate attributes, unique IDs. Removed in WCAG 2.2; still required by WCAG 2.1 AA / ADA Title II. | S | Duplicate `id`; unclosed tags; duplicate attributes; malformed lists/tables. |

## Level AAA is not required

These are commonly mistaken for AA requirements. Report them only as enhancements:
1.2.6, 1.2.7, 1.2.8, 1.2.9, 1.3.6, 1.4.6, 1.4.7, 1.4.8, 1.4.9, 2.1.3, 2.2.3, 2.2.4, 2.2.5,
2.2.6, 2.3.2, 2.3.3, 2.4.8, 2.4.9, 2.4.10, 2.4.12, 2.4.13, 2.5.5, 2.5.6, 3.1.3, 3.1.4,
3.1.5, 3.1.6, 3.2.5, 3.3.5, 3.3.6, 3.3.9.

Note: 2.4.12 (Focus Not Obscured Enhanced) is AAA, but 2.4.11 (Minimum) is AA. Do not confuse them.

## WCAG 2.2 changes that affect an audit

- Nine new criteria: 2.4.11, 2.4.12, 2.4.13, 2.5.7, 2.5.8, 3.2.6, 3.3.7, 3.3.8, 3.3.9.
- 4.1.1 Parsing is **obsolete and removed** in 2.2. WCAG 2.1 AA still includes it.
- Conformance is still binary per page: all A + AA criteria, full pages, complete processes,
  accessibility-supported technologies, non-interference.
- WCAG 2.2 is backwards compatible: conforming to 2.2 AA also conforms to 2.1 AA except for the
  removed 4.1.1, so test 4.1.1 separately when 2.1 is the legal target.
- WCAG 3.0 is a Working Draft (latest September 2026) and is **not** a conformance standard.
  Do not audit against it.

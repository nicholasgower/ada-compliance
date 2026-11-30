# Manual Accessibility Testing Protocol

Automated checks find symptoms. This protocol finds barriers. Work through it on every sampled
template and on every complete process. Record the browser, OS, assistive technology (AT) and
version for anything you report.

## 1. Set up

### Browser and viewport

- Current Chrome or Edge, Firefox, and Safari (macOS/iOS) where available.
- Test at 1280×1024, at 320 CSS px width, and at 400% zoom from 1280 px.
- Test portrait and landscape on a phone.
- Enable "reduce motion" and a high-contrast mode once per template.
- Keep browser zoom at 100% for baseline keyboard/AT tests unless the test says otherwise.

### Assistive technology baseline

Pick at least one desktop screen reader and, for mobile, one phone screen reader:

| Platform | AT | Browser |
|---|---|---|
| Windows | NVDA (free) | Firefox or Chrome |
| Windows | JAWS | Chrome |
| macOS | VoiceOver | Safari |
| iOS | VoiceOver | Safari |
| Android | TalkBack | Chrome |

Record versions. If you cannot run a screen reader, say so; do not claim AT coverage.

### Test data and safety

- Use a dedicated test account and test data. Never a real customer's account.
- Do not complete real payments, delete real content, or send messages to real people.
- Do not bypass CAPTCHA, authentication, or paywalls. Record the block as a limitation.
- Redact names, emails, addresses, and account numbers from screenshots and reports.

### Evidence capture

For each finding capture as many as apply:

- URL and the exact state (logged in/out, step, viewport, zoom).
- Element selector or a short DOM snippet.
- Screenshot with focus ring or error visible.
- Measured value (contrast ratio, target size in CSS px, timing).
- AT announcement, quoted.
- Reproduction steps a developer can follow.

## 2. Select the sample (WCAG-EM)

WCAG-EM 2.0 (W3C Group Note, July 2026) defines the procedure. Apply it proportionally.

1. **Define scope.** Domains, paths, languages, authenticated areas, documents, third-party
   widgets. State what is excluded and why.
2. **Explore.** List common views, essential functionality, sample types (templates, widgets,
   technologies), and other relevant pages (accessibility statement, help, contact, legal).
3. **Structured sample.** Include every common view, one of each template, each essential
   process, each widget type, and each technology (HTML, PDF, video, iframe).
4. **Random sample.** Add 10% of the structured sample count, chosen without a pattern from the
   whole scope. On a small site, evaluate everything and skip sampling.
5. **Complete processes.** Include every step of each core journey: start, default path, common
   error branch, confirmation/success, and the post-completion state.
6. **States.** For each sampled page, test: default, hover/focus, expanded/collapsed, loading,
   empty, error, success, logged out/in, mobile, 200%/400% zoom.

Minimum standard-audit sample: home, a section landing page, a detail page, search results, a
form, authentication, account/settings, checkout or application, confirmation, 404, and the
accessibility statement. Add every distinct widget and document type.

## 3. Keyboard protocol

Put the mouse away. Reload the page. Press `Tab` from the URL bar into the document.

For each page and process:

1. **Reach everything.** Tab to every link, button, field, checkbox, radio, select, slider, tab,
   menu item, dialog control, and media control. If a mouse-only control exists, it is 2.1.1.
2. **See focus.** At every stop, confirm a visible indicator (2.4.7). Check it against the
   background and against sticky headers/footers (2.4.11). Check it is not clipped by
   `overflow: hidden`.
3. **Follow order.** The sequence should match the visual and reading order (2.4.3). Watch for
   positive `tabindex` and CSS-reordered grids.
4. **Operate.** `Enter` activates links; `Space` activates buttons and toggles checkboxes;
   arrow keys move within radio groups, tabs, menus, listboxes, sliders, and grids; `Esc` closes
   dialogs/menus; `Home`/`End` work where expected.
5. **Escape traps.** Tab forward and backward through every embedded widget, iframe, editor, and
   media player. If you cannot leave with standard keys, it is 2.1.2. Verify the page tells you
   any non-standard exit.
6. **Skip repeated blocks.** Reload and press `Tab` once. A skip link should appear and move
   focus to main content (2.4.1). If there is no skip link, check that landmarks and headings
   provide an equivalent mechanism for AT users; keyboard-only users still need a way past a
   long nav.
7. **Check focus management.** Open a modal: focus moves into it, is trapped there, `Esc`
   closes, and focus returns to the trigger. Close a menu: focus returns. Submit a form with
   errors: focus moves to the error summary or first invalid field.
8. **Check shortcuts.** Press single letters (`s`, `?`, `/`, `k`) on a page with no field focused.
   If a shortcut fires, confirm it can be disabled or remapped (2.1.4).

## 4. Screen reader protocol

Listen to the page, not just the DOM. Use the rotor/elements list and the browse mode.

For each representative page:

1. **Page identity.** The title is announced and distinguishes the page (2.4.2). The language is
   announced correctly (3.1.1).
2. **Landmarks.** Navigate by landmark: banner, navigation, main, complementary, contentinfo,
   search, form. There is one main; repeated navs are named (1.3.1, 2.4.1).
3. **Headings.** List headings. They form a sensible outline, do not skip levels gratuitously,
   and describe their sections (1.3.1, 2.4.6). Fake headings are absent from the list.
4. **Links.** List links. Names make sense out of context, or the context is programmatic
   (2.4.4). No "click here" walls. Image links announce their purpose.
5. **Forms.** Each field announces a label, type, state, required status, and instructions
   (1.3.1, 3.3.2). The visible label is in the name (2.5.3). Groups announce their legend.
6. **Images.** Informative images announce useful alternatives; decorative images are silent
   (1.1.1). Charts have a text equivalent.
7. **Tables.** Data tables announce caption, headers, and cell relationships; layout tables do
   not pretend to be data tables (1.3.1).
8. **Dynamic content.** Trigger a status change, validation error, filter result, or cart update.
   It is announced without moving focus (4.1.3). Loading states are announced.
9. **Dialogs and widgets.** The role, name, state, and instructions are announced. Arrow-key
   navigation works. `Esc` works. Focus is not lost.
10. **Reading order.** Read the page top to bottom. Content is not repeated, skipped, or read in a
    nonsensical order (1.3.2).
11. **Language changes.** Quoted foreign-language passages switch pronunciation (3.1.2).

Useful commands (versions vary):

- NVDA: `Insert+Space` browse/focus mode; `H` next heading; `1`–`6` heading level; `D`
  landmark; `F` form field; `B` button; `K` link; `T` table; `Insert+F7` elements list.
- JAWS: `H`, `1`–`6`, `R` region, `F` form field, `B` button, `U` unvisited link, `T` table;
  `Insert+F7` links list; `Insert+F5` form fields.
- VoiceOver (macOS): `VO+U` rotor; `VO+Right/Left` move; `VO+Command+H` next heading. Enable
  keyboard navigation in System Settings for Tab to reach all controls.
- TalkBack: swipe right/left; open the local context menu for headings, links, and controls.

## 5. Zoom, reflow, and text spacing

### Resize text (1.4.4)

1. Set browser zoom to 200% (or text-only zoom where available).
2. Confirm all text grows, nothing is clipped, controls remain usable, and no text overlaps.
3. Check fixed-height cards, buttons, tabs, and navigation.

### Reflow (1.4.10)

1. Set viewport to 1280 px wide and zoom to 400% (or set width to 320 CSS px).
2. Confirm no horizontal scrolling for normal content. Exceptions: data tables, maps, video,
   diagrams, games, toolbars that must stay in view.
3. Repeat at 320×568 for mobile. Check sticky headers, modals, tables, and code blocks.

### Text spacing (1.4.12)

Apply this override in the browser console or a user stylesheet:

```css
* {
  line-height: 1.5 !important;
  letter-spacing: 0.12em !important;
  word-spacing: 0.16em !important;
}
p { margin-bottom: 2em !important; }
```

Confirm no content is clipped, truncated, or overlapping. Fixed-height containers are the usual
culprit.

### Orientation (1.3.4)

Rotate a phone or resize to portrait. Content must not demand landscape unless the orientation is
essential (check, piano, VR).

## 6. Contrast and color

### Measure text (1.4.3)

- Normal text: ≥4.5:1.
- Large text: ≥3:1. Large = ≥24 px (18 pt), or ≥18.66 px (14 pt) bold.
- Measure the actual rendered colors, including text over images, gradients, and transparency.
- For gradients or images, measure the worst-case area behind the text.
- Exceptions: logos, decorative text, inactive controls, text that is part of a picture with
  significant other visual content.

Use `scripts/contrast.py` or a color picker, but measure the rendered page. Do not trust CSS
variables alone; states and overlays change the computed color.

Check states separately: default, hover, focus, visited, disabled, error, success. Disabled
controls are exempt from 1.4.3 but not from being identifiable.

### Non-text contrast (1.4.11)

- Input borders, checkboxes, radio buttons, toggle tracks, icons that convey meaning, focus rings,
  chart lines, and meaningful graphics: ≥3:1 against adjacent colors.
- Inactive components and user-agent-default controls are exempt.
- A control that is identifiable only by a low-contrast boundary fails.

### Color alone (1.4.1)

- Required/error/success states need text or icon cues, not just red/green.
- Links in body text need a non-color cue (underline, weight, shape) or ≥3:1 against surrounding
  text plus a hover/focus cue.
- Charts need patterns, labels, or direct annotations.

## 7. Forms and authentication

For every form, including search, newsletter, contact, application, checkout, and login:

1. **Labels.** Clicking the visible label focuses the field. The AT name matches the visible label
   (2.5.3). Placeholder is not a label.
2. **Instructions.** Format hints, constraints, and required indicators appear before the field
   and are programmatically associated (3.3.2). Required is not color-only (1.4.1).
3. **Autocomplete.** Fields collecting user information expose `autocomplete` tokens
   (1.3.5): `name`, `email`, `tel`, `street-address`, `postal-code`, `cc-number`, etc.
4. **Errors.** Submit empty and invalid data.
   - Errors are listed in text, identify the field, and are announced (3.3.1).
   - The message suggests a correction when one is known (3.3.3).
   - Focus moves to the summary or first invalid field; data is preserved.
   - The error is not color-only.
5. **Error prevention.** For legal, financial, or data-deleting submissions, confirm review,
   confirmation, or undo (3.3.4).
6. **Redundant entry.** Complete a multi-step process. Do not re-enter information already given
   unless re-entry is essential or security-related (3.3.7).
7. **Authentication.** Log in with a password manager and paste.
   - Paste is not blocked; password managers work.
   - A show-password control exists.
   - No puzzle or memory test without an alternative (3.3.8).
   - OTP can be pasted; no transcription-only step.
   - Session timeout warns and can be extended (2.2.1).
8. **Time limits.** Start a long form and wait. Check warning, extension, and data preservation.

## 8. Widgets and dynamic content

Prefer native HTML. For custom widgets, check name, role, value/state, keyboard model, and focus
management against the WAI-ARIA Authoring Practices pattern.

| Widget | Check |
|---|---|
| Modal dialog | `role="dialog"`, accessible name, focus moves in, trap, `Esc`, focus returns, background inert |
| Menu / menubar | Button announces expanded state; arrows navigate; `Esc` closes; focus returns |
| Tabs | `role="tablist"/"tab"/"tabpanel"`, `aria-selected`, arrow keys, Home/End, panel labelled |
| Accordion | Button with `aria-expanded`/`aria-controls`; Enter/Space toggles; heading structure intact |
| Combobox / autocomplete | Input role/name, listbox popup, `aria-expanded`, `aria-activedescendant`, arrows, Enter, Esc, announced results |
| Carousel | Pause/stop control, no autoplay trap, slide changes announced, controls named, no keyboard trap |
| Date picker | Keyboard entry alternative, grid semantics, month/year navigation, announced selection |
| Tooltip | Shows on focus and hover, dismissible with Esc, hoverable, persistent (1.4.13) |
| Toast / status | `role="status"` or `aria-live="polite"`; not focus-stealing; errors use assertive only when warranted |
| Data table | Caption, `th`, `scope`, sort state announced, row/column headers on complex tables |
| Infinite scroll | Keyboard reachable, new content announced, focus not lost, "load more" alternative |
| Drag and drop | Single-pointer or keyboard alternative (2.5.7) |
| Canvas / custom editor | Accessible name, keyboard path, text alternative or fallback (1.1.1, 2.1.1) |

For SPAs: after a route change, update the document title, move focus to the new heading or main
region, and announce the change. Back/forward must restore a sane state.

## 9. Media and motion

1. **Captions (1.2.2).** Play the video with sound off. Captions are present, synchronized,
   accurate, identify speakers, and include meaningful sounds. Auto-captions count only if
   corrected.
2. **Audio description (1.2.3, 1.2.5).** Watch with eyes closed or screen off. Can you follow the
   visual information? If not, is there a description track or a full text alternative?
3. **Transcripts (1.2.1).** Audio-only content has an equivalent transcript.
4. **Live captions (1.2.4).** Live streams provide captions.
5. **Autoplay (1.4.2, 2.2.2).** Audio does not autoplay over 3 seconds without a control. Any
   auto-moving content over 5 seconds can be paused, stopped, or hidden.
6. **Flashing (2.3.1).** Nothing flashes more than three times per second, or below threshold.
7. **Controls.** Player controls are keyboard operable, named, and visible; captions/audio
   description can be turned on before playback where possible.
8. **Reduced motion (AAA 2.3.3, still worth checking).** Parallax, large transitions, and
   auto-animation respect `prefers-reduced-motion`.

## 10. Mobile and touch

1. **Viewport.** At 320 px wide, no horizontal scroll for normal content (1.4.10).
2. **Target size (2.5.8).** Interactive targets are ≥24×24 CSS px, or have enough spacing. Measure
   icon buttons, close buttons, pagination, and adjacent links.
3. **Gestures (2.5.1).** Swipe, pinch, or multi-finger actions have a single-pointer alternative.
4. **Dragging (2.5.7).** Sliders, reorder lists, and maps have button/keyboard alternatives.
5. **Orientation (1.3.4).** Both orientations work.
6. **Zoom.** Pinch zoom is not disabled; text remains readable at 200%.
7. **Screen reader.** Swipe through with VoiceOver/TalkBack: names, roles, states, and order are
   correct; custom gestures are documented.
8. **Motion.** Shake/tilt actions have a UI alternative and can be disabled (2.5.4).

## 11. Documents, PDFs, and third parties

### Documents

- PDF is tagged, has a title and language, correct reading order, alt text, table headers, and
  accessible form fields.
- Scanned PDFs have OCR text, not just an image.
- Office documents use real styles, alt text, table headers, and accessible links.
- Check with the platform's accessibility checker plus a manual read-through.
- Under ADA Title II, some archived or preexisting documents are excepted, but documents still
  used to apply for, access, or participate in a service are not.

### Third-party content

Test cookie banners, chat widgets, maps, payment forms, scheduling tools, video players, social
embeds, CAPTCHA, and SSO. They are part of the page's conformance if the site chose and embedded
them. Note the vendor and whether the site can replace or configure it. A vendor VPAT is evidence
of intent, not proof of the rendered experience.

## 12. Content and language

- Headings describe their sections and form a usable outline.
- Link text makes sense in a link list.
- Instructions do not rely on color, shape, position, or sound.
- Error messages say what is wrong and how to fix it.
- Help mechanisms (contact, chat, self-help) are in the same relative order across pages.
- Foreign-language passages are marked.
- Plain language: short sentences, common words, no unexplained jargon. (AAA 3.1.5, but a real
  barrier for cognitive disabilities.)
- Consistent labels for the same action across the site.

## 13. Avoid false positives

Before reporting, check:

- Is the element actually rendered and perceivable in this state? Hidden menus still need to work
  when opened, but hidden content is not a current failure.
- Is the image decorative? Empty `alt` is correct then.
- Is the control inactive/disabled? 1.4.3 and 1.4.11 have exceptions.
- Is the text part of a logo? 1.4.3 exempts it.
- Is the target inline in a sentence? 2.5.8 has an inline exception.
- Is the content user-agent-controlled (native select, native video controls)? Some criteria
  exempt it.
- Is the failure caused by browser extensions, your zoom, or a test account setting?
- Is it third-party content the site cannot control? Still report it, but attribute it.
- Does the framework add the accessible name at runtime? Check the accessibility tree, not only
  the HTML source.
- Is the issue actually AAA? Do not count it as a conformance failure.
- Is it a duplicate of an existing finding? Group by root cause.

## 14. Re-test and acceptance

For each fix:

1. Reproduce the original failure with the original steps.
2. Confirm the fix in the same browser/AT matrix.
3. Confirm no regression in keyboard order, focus, or announcements.
4. Re-run the automated scan and compare counts.
5. Update the finding status and evidence; do not delete the history.

Acceptance is the success criterion passing on the full page and, where relevant, through the
complete process, not just the single element looking better.

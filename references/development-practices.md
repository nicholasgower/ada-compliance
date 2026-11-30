# Accessible Development Practices

Use this when evaluating whether the implementation approach itself is sound, and when writing
remediation that a developer can act on. The audit checklist says what must be true; this file
says how good implementations get there.

## 1. Principles that decide the rest

1. **Native HTML first.** A `<button>` already has a name, role, keyboard behavior, focus, and
   state. Rebuilding it with `<div role="button">` means rebuilding all of that, usually
   incompletely.
2. **Progressive enhancement.** The page works without JavaScript for content and core tasks.
   htmx, React, and friends enhance; they do not gate the content.
3. **Semantics before ARIA.** Use the element that means the thing. ARIA changes the accessibility
   tree, not behavior; it cannot add keyboard support or fix bad DOM.
4. **One source of truth for state.** The DOM/ARIA state and the visual state change together.
   `aria-expanded="true"` on a closed menu is worse than no ARIA.
5. **Focus is managed, not accidental.** Every interaction that moves content, opens an overlay,
   or changes route decides where focus goes and where it returns.
6. **The keyboard is a first-class input.** If it cannot be done with Tab/Shift+Tab, Enter,
   Space, arrows, Esc, and Home/End, it is not done.
7. **Text is text.** Real text scales, translates, themes, and reads aloud. Images of text do not.
8. **Motion is optional.** Respect `prefers-reduced-motion`; never trap the user in animation.
9. **Errors are a conversation.** Say what happened, where, and how to fix it, in text, next to
   the field and in a summary.
10. **Test with the people and tools the design excludes.** Keyboard, screen reader, zoom,
    high contrast, voice control. A design that only works with a mouse is unfinished.

## 2. Page shell

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Page-specific title — Site name</title>
</head>
<body>
  <a class="skip-link" href="#main">Skip to main content</a>
  <header>...</header>
  <nav aria-label="Main">...</nav>
  <main id="main" tabindex="-1">...</main>
  <footer>...</footer>
</body>
</html>
```

- `lang` on `<html>`; `lang` on foreign-language passages.
- One `<h1>` that names the page; headings in order for structure, not size.
- One `<main>`; name multiple `<nav>` landmarks.
- The skip link is the first focusable element, visible on focus, and targets an element that can
  receive focus (`tabindex="-1"`).
- The title is unique and front-loaded: "Apply for a permit — City of Example".
- Do not disable zoom with `user-scalable=no` or `maximum-scale=1`.

## 3. Links, buttons, and names

- Link = navigation to a URL (`<a href>`). Button = action (`<button>`). Never a clickable `<div>`.
- Icon-only controls need an accessible name: visible text is best; otherwise `aria-label`.
- The accessible name must contain the visible label (2.5.3). Do not label a visible "Search"
  button "Submit query".
- Do not put interactive content inside a link or button.
- `target="_blank"` should be announced or avoided; at minimum, warn in the link text.
- An empty `alt=""` inside an otherwise empty link produces an empty link. Name the link.
- Avoid `javascript:` URLs and `href="#"` for actions; use a button.

## 4. Forms

```html
<label for="email">Email address</label>
<input id="email" name="email" type="email" autocomplete="email" required
       aria-describedby="email-hint">
<p id="email-hint">We use this only for your confirmation.</p>
```

- Every control has a persistent visible label. Placeholder is not a label.
- Required is marked in text ("required") and with `required`/`aria-required`; not color alone.
- Instructions come before the field and are associated with `aria-describedby`.
- Use the right `type` and `autocomplete` tokens (1.3.5).
- Group radios/checkboxes in `<fieldset>` with a `<legend>`.
- Validate on submit (or on blur, politely), not on every keystroke.
- Error summary at the top: links to fields, text explanation, focus moved to it.
- Inline errors use `aria-invalid` and `aria-describedby`; do not rely on a red border.
- Preserve entered data after an error. Do not make people re-enter it (3.3.7).
- For legal/financial/delete actions, provide review, confirmation, or undo (3.3.4).
- Do not block paste or password managers. Provide show-password. Avoid puzzle CAPTCHAs; if you
  must, provide an alternative modality (1.1.1, 3.3.8).
- Session timeouts warn, allow extension, and preserve work.

## 5. Dialogs and overlays

- Use `<dialog>` or a correct `role="dialog"` with `aria-modal="true"` and an accessible name.
- Move focus to the dialog (first focusable or the heading), trap Tab inside, close on Esc, and
  return focus to the trigger.
- Make the background inert (`inert` or `aria-hidden` plus focus management); do not leave
  focusable content behind the overlay.
- Do not use a dialog for content that should be a page.
- A cookie banner is a dialog: it must be keyboard operable, dismissible, and not cover focused
  content (2.4.11).

## 6. Menus, tabs, accordions, and disclosure

| Pattern | Use | Key rules |
|---|---|---|
| Disclosure | Show/hide one section | `<button aria-expanded aria-controls>`; Enter/Space; content follows the button |
| Accordion | Several disclosures | Heading contains the button; do not nest interactive content in the heading |
| Tabs | Parallel panels | `tablist`/`tab`/`tabpanel`, `aria-selected`, arrows, Home/End, panel labelled by tab |
| Menu | Application actions | Only for true menus; arrows, Esc, focus return; not for site navigation |
| Navigation | Site links | A list of links, not `role="menu"`; `<nav aria-label>` |
| Combobox | Text input with suggestions | `aria-expanded`, `aria-controls`, `aria-activedescendant`, arrows, Enter, Esc, announce results |
| Carousel | Rotating content | Pause/stop, no autoplay trap, named controls, announce slide changes, keyboard access |
| Tooltip | Short hint | Shows on hover and focus, Esc dismisses, hoverable, persistent (1.4.13) |
| Toast | Status | `role="status"`/`aria-live="polite"`; errors assertive only when urgent; do not steal focus |
| Date picker | Date entry | Allow typing the date; grid semantics; announce selection and month changes |
| Drag and drop | Reorder/move | Provide buttons or a keyboard mode (2.5.7); announce the result |

Follow the WAI-ARIA Authoring Practices for the pattern, but treat it as guidance, not a substitute
for testing with a screen reader.

## 7. Dynamic content and SPAs

- After a route change: update `<title>`, move focus to the new `<h1>`/`<main>`, and announce the
  page name in a live region if focus does not move.
- Loading states: `aria-busy="true"` on the region; announce completion.
- Search/filter results: update a status message ("12 results") in a polite live region.
- Do not re-render the whole app on every keystroke; preserve focus and selection.
- Back/forward must restore scroll, focus, and state sensibly.
- Infinite scroll needs a "Load more" button or an equivalent keyboard path; announce new items.
- Optimistic UI must announce failure and recovery.

## 8. Color, contrast, and themes

- Body text ≥4.5:1; large text ≥3:1; UI boundaries, icons, and focus rings ≥3:1 (1.4.3, 1.4.11).
- Never use color alone for required/error/success, links, chart series, or status.
- Focus ring: at least 2 px, high contrast against both the component and the page, visible on
  every background, not clipped by `overflow: hidden`.
- Disabled controls are exempt from contrast but must still be identifiable; do not make them
  invisible.
- Support dark mode, high-contrast mode, and forced colors (`@media (forced-colors: active)`).
- Text over images: add a scrim or solid background; measure the worst case.
- Do not use pure `#000`/`#FFF` combinations without checking glare for long reading; that is a
  usability choice, not a WCAG failure.

## 9. Motion, media, and timing

- No autoplaying audio. Muted autoplay video still needs a pause control if it runs >5 s (2.2.2).
- Respect `prefers-reduced-motion: reduce`: disable parallax, large transitions, and auto-advance.
- No content flashes more than three times per second (2.3.1).
- Captions are accurate, synchronized, speaker-identified, and include meaningful sounds.
- Provide audio description or a text alternative for visual information (1.2.3, 1.2.5).
- Provide transcripts for audio-only content (1.2.1).
- Player controls are keyboard operable and named; captions can be enabled before play.
- Time limits can be extended or turned off; warn before expiry (2.2.1).

## 10. Responsive and touch

- Reflow at 320 CSS px without horizontal scrolling (1.4.10).
- Text resizes to 200% without clipping (1.4.4).
- Targets ≥24×24 CSS px or adequately spaced (2.5.8).
- Support portrait and landscape (1.3.4).
- Do not require pinch, swipe, or multi-finger gestures without a single-pointer alternative
  (2.5.1); do not require dragging without an alternative (2.5.7).
- Never disable pinch zoom.
- Sticky headers/footers must not cover focused elements (2.4.11) or form fields on mobile.

## 11. Content and language

- Headings describe their sections; do not use them for visual size.
- Link text describes the destination; "read more" needs context.
- Alt text serves the image's purpose in context. Decorative images use `alt=""`. Charts need a
  short alt plus a data table or long description.
- Error messages say what is wrong and how to fix it. Avoid "invalid input".
- Use plain language, short sentences, and common words. Expand or explain jargon.
- Instructions do not rely on shape, color, size, position, orientation, or sound.
- Mark foreign-language passages with `lang`.
- Keep help mechanisms (contact, chat, self-help) in the same relative order (3.2.6).

## 12. Documents and email

- PDFs: tagged, title, language, reading order, alt text, table headers, accessible forms, OCR.
- Office files: real heading styles, alt text, table headers, meaningful link text.
- Email: semantic headings, alt text, sufficient contrast, no image-only content, readable at
  200%, plain-text alternative.
- Do not post a scanned image as the only version of a document.

## 13. Engineering workflow

- Add `eslint-plugin-jsx-a11y` (or framework equivalent) to lint.
- Add axe-core to component tests and to end-to-end tests (`@axe-core/playwright`, `jest-axe`).
- Add a keyboard-only smoke test for every new component.
- Add a screen-reader check to the definition of done for new widgets.
- Snapshot the accessibility tree for critical components; review changes.
- Include accessibility acceptance criteria in vendor contracts and design reviews.
- Keep an accessibility statement with a contact channel and a dated conformance status.
- Re-audit after redesigns, new components, and dependency upgrades.

Automated checks catch only a subset. A green CI run is a floor, not a certificate.

## 14. Anti-patterns to flag on sight

- `<div onclick>` or `<span role="button">` without keyboard handling.
- `outline: none` with no `:focus-visible` replacement.
- `aria-hidden="true"` on a container with focusable descendants.
- `role="menu"` on site navigation.
- Placeholder used as the only label.
- `alt="image"`, `alt="photo"`, or a filename.
- Empty links/buttons (icon fonts, SVG sprites, background images).
- Positive `tabindex`.
- `<table>` used for layout with no `role="presentation"`.
- Modal without focus management, Esc, or a name.
- Toast/error that is not in a live region.
- Autoplay carousel or audio with no pause.
- CAPTCHA with no alternative modality.
- "Accessibility overlay" presented as a fix.
- Disabled zoom (`user-scalable=no`).
- Form errors shown only as a red border.
- Re-asking for the same information across steps.
- Blocking paste in password fields.
- Sticky header/footer covering the focused field.
- Infinite scroll with no keyboard path.

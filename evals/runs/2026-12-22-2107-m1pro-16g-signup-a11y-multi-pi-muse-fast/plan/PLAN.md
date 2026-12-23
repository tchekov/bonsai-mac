# Plan

Goal:
Work in this repository: the signup page of a community garden (index.html,
styles.css, app.js, validate.js; tests in test/, run with `node --test`). It
failed an accessibility review, and its validation lets almost anything
through. Fix both. Change only index.html, styles.css, app.js, validate.js
and files in test/; no frameworks, no dependencies, no build step. Keep the
page's content, ids and names as they are unless a point below says
otherwise.

Accessibility (index.html and styles.css):
1. The page declares its language: <html lang="en">.
2. Every image has an alt attribute: the logo's describes it and contains
   "Riverside Community Garden"; the decorative divider has alt="".
3. Every input (except buttons) and the select has a <label> whose for
   attribute is the control's id and whose text is not empty. Placeholders
   are not labels. The checkbox texts become their labels.
4. The "Sign up" control is a real <button type="submit"> inside the form,
   with the text "Sign up"; nothing in the page uses onclick attributes.
5. Exactly one h1, and heading levels never skip one going down the page
   (the h4s become h2s).
6. The page structure uses landmarks: one <header>, one <nav> with
   aria-label="Main", one <main> containing the form, one <footer>.
7. name, email, password, confirm, plot and terms have the required
   attribute. The email input has type="email". autocomplete is "name" on
   name, "email" on email and "new-password" on password and confirm.
8. Each of those six controls has aria-describedby naming its error element
   (<id>-error); password names "password-hint password-error". Each error
   element has aria-live="polite". The form-status element has role="status".
9. No link text is "click here", "here", "read more" or "more" (any case,
   ignoring spaces and punctuation): the rules link says "garden rules", the
   footer link says "contact us".
10. styles.css never removes the focus outline (no outline: none or
    outline: 0) and has a :focus-visible rule that sets an outline.
11. The colours stay in :root as six-digit hex custom properties, and each
    pair has a contrast ratio of at least 4.5:1 (WCAG 2): --text, --muted,
    --error and --link on --bg, and --button-text on --button-bg. Keep --bg
    #ffffff and keep each colour's hue family (gray stays gray, red stays red,
    blue stays blue, green stays green).

Validation (validate.js, an ES module; the hidden tests import it in Node):
- isValidEmail(text) is true only when text, after trimming spaces at both
  ends, has no whitespace, exactly one "@", a non-empty part before it, and a
  part after it made of at least two non-empty labels separated by dots.
- validateSignup(values) gets an object with the strings name, email,
  password, confirm and plot, and the booleans terms and newsletter (a
  missing string counts as "", a missing boolean as false). It returns an
  object with one message per field that has a problem, and {} when there is
  none. Per field, the first rule that fails gives the message:
  name:     empty after trimming -> "Enter your name."
            more than 80 characters after trimming ->
            "Name must be at most 80 characters."
  email:    empty after trimming -> "Enter your email address."
            not isValidEmail -> "Enter a valid email address, like name@example.com."
  password: empty -> "Enter a password."
            fewer than 12 characters -> "Password must be at least 12 characters."
            no letter (a-z, A-Z) or no digit -> "Password must contain a letter and a number."
            contains the part of the trimmed email before the "@" when that
            part has 3 or more characters, ignoring case ->
            "Password must not contain your email name."
  confirm:  empty -> "Confirm your password."
            not equal to password -> "Passwords do not match."
  plot:     not "small", "medium" or "large" -> "Choose a plot size."
  terms:    not true -> "Accept the garden rules to continue."
- firstInvalidField(errors) returns the first field with a message, in the
  form's order (name, email, password, confirm, plot, terms), or null.

The form (app.js): on submit, validate (terms and newsletter as booleans);
for every field put its message, or nothing, into its error element and set
aria-invalid="true" on invalid controls (remove it from valid ones); focus the
first invalid control; with no errors, show "Thanks! We'll be in touch." in
the form-status element. app.js imports validateSignup and firstInvalidField
from ./validate.js.

Add tests for validate.js in test/ for the rules above; `node --test` must
pass.

Status: done
Next: (none)

## Acceptance criteria
- validate.js exports isValidEmail, validateSignup and firstInvalidField with exactly the specified rules, messages, precedence and defaults; `node --test` passes, including new tests covering every rule.
- index.html: lang="en"; alt on both images (logo contains "Riverside Community Garden", divider alt=""); labels for all inputs/select; real submit button, no onclick; exactly one h1, no skipped heading levels; header/nav[aria-label="Main"]/main/footer landmarks; required/type/autocomplete/aria-describedby/aria-live/role="status" as specified; no banned link texts.
- styles.css: no outline removal, a :focus-visible outline rule, and all five colour pairs at >= 4.5:1 contrast with --bg #ffffff and hue families preserved.
- app.js: on submit validates with booleans, writes/clears each error element, toggles aria-invalid, focuses the first invalid control, and shows the exact success message only when there are no errors.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only) [verify: true]
- [x] T1 - Implement isValidEmail in validate.js; first tests for it [verify: node --test]
- [x] T2 - validateSignup: name and email rules (first failing rule wins); tests [verify: node --test]
- [x] T3 - validateSignup: password and confirm rules; tests [verify: node --test]
- [x] T4 - validateSignup: plot and terms rules, missing-value defaults; tests [verify: node --test]
- [x] T5 - Implement firstInvalidField in validate.js; tests [verify: node --test]
- [x] T6 - Complete validate.js tests: edge cases and rule precedence for all rules [verify: node --test]
- [x] T7 - index.html structure: lang, image alt, landmarks, headings, submit button, link texts [verify: grep checks + node --test]
- [x] T8 - index.html form semantics: labels, required, email type, autocomplete, aria-describedby/live, role=status [verify: grep checks + node --test]
- [x] T9 - styles.css: focus-visible outline and WCAG 4.5:1 contrast colours in :root [verify: grep + python contrast check + node --test]
- [x] T10 - app.js submit handler: validate, show/clear errors, aria-invalid, focus first invalid, success message [verify: grep checks + node --test]
- [x] T11 - Final full check: node --test plus accessibility grep audit [verify: node --test + grep audit]

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: index.html:1-73, styles.css:1-78, app.js:1-16, validate.js:1-11, test/validate.test.js:1-10
- Last evidence: (none)
- Open questions: (none)

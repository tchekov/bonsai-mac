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

Status: in_progress
Next: T2 - Implement validateSignup name and email rules (first failing rule wins, missing strings count as empty) and add tests

## Acceptance criteria
- validate.js exports isValidEmail, validateSignup and firstInvalidField with exactly the messages, rule order and defaults above; `node --test` passes, including new tests in test/ covering every rule.
- index.html: lang, landmarks, headings, alts, labels, required/autocomplete/type, aria-describedby/aria-live/role=status, submit button, no onclick, descriptive link texts — all per points 1-9.
- styles.css: no outline removal, a :focus-visible outline rule, and every colour pair at >= 4.5:1 with --bg #ffffff and hue families kept.
- app.js imports both validators, handles submit per the form spec (error text, aria-invalid, focus first invalid, success message).

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - Implement isValidEmail in validate.js and add its first tests in test/validate.test.js
      Trim, no internal whitespace, exactly one @, non-empty local part, domain of >=2 non-empty dot-separated labels. Verify: `node --test`.
- [ ] T2 - Implement validateSignup name and email rules (first failing rule wins, missing strings count as empty) and add tests
      name: trimmed-empty / >80 chars after trimming. email: trimmed-empty / not isValidEmail. Verify: `node --test`.
- [ ] T3 - Add validateSignup password and confirm rules and tests
      password: empty / <12 / no letter or no digit / contains >=3-char email local part (case-insensitive). confirm: empty / != password. Verify: `node --test`.
- [ ] T4 - Add validateSignup plot and terms rules (missing booleans count as false) and tests; a fully valid form returns {}
      plot must be small/medium/large; terms must be true. Verify: `node --test`.
- [ ] T5 - Implement firstInvalidField(errors) in form order (name, email, password, confirm, plot, terms) or null, and add tests
      Verify: `node --test`.
- [ ] T6 - index.html structure: lang=en, header/nav[aria-label=Main]/main/footer landmarks, one h1 with h4s demoted to h2, alt attributes, and descriptive link texts (garden rules, contact us)
      Verify: grep chain for lang/landmarks/h1/no h4/alts/link texts + `node --test`.
- [ ] T7 - index.html labels and required/autocomplete: <label for=id> for every input except buttons and the select (checkbox texts become labels), required on name/email/password/confirm/plot/terms, type=email on email, autocomplete name/email/new-password/new-password
      Verify: grep chain for all labels and attributes + `node --test`.
- [ ] T8 - index.html aria wiring and submit button: aria-describedby on the six controls (password: password-hint password-error), aria-live=polite on all six error elements, role=status on #form-status, and replace the onclick div with <button type="submit">Sign up</button> inside the form
      Verify: grep chain for aria/button/no onclick + `node --test`.
- [ ] T9 - styles.css focus visibility: remove outline:none, add a :focus-visible rule that sets an outline
      Verify: `! grep -Eq 'outline:[[:space:]]*(none|0)([[:space:];]|$)' styles.css && grep -Fq ':focus-visible' styles.css && node --test`.
- [ ] T10 - styles.css contrast: darken --muted, --error, --link, --button-bg (keep --bg #ffffff and hue families, six-digit hex in :root) so all pairs reach >=4.5:1
      Verify: node contrast-ratio script + `node --test`.
- [ ] T11 - app.js submit handler: import validateSignup and firstInvalidField from ./validate.js; validate with terms/newsletter as booleans, write/clear each field error, set aria-invalid on invalid controls and remove it on valid ones, focus first invalid, show success message on no errors
      Verify: greps for imports/aria-invalid/focus/success + `node --test`.
- [ ] T12 - Complete validate.js tests for every rule/edge case (first-rule-wins, trimming, missing values, email-name case-insensitivity, firstInvalidField ordering) and run the full check
      Last task: full check = `node --test` plus HTML/CSS greps. If a test exposes a bug, add a fix task and stop instead of debugging here.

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

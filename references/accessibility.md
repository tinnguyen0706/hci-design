# Web accessibility workflow

Use this page for web-content accessibility design, review, or conformance work. It supplements—not replaces—product requirements and the [evidence policy](../rules/evidence.md). For a concrete widget interaction, use the [APG pattern task index](principles/apg-patterns.md); for a WCAG task, use the relevant [criterion index](principles/index.md#web-accessibility-lookup). Check the individual record's scope and exceptions. Do not apply ARIA prescriptions to native non-web interfaces or TUI.

## Choose the claim scope first

Ask which WCAG version and conformance level the evaluation targets. WCAG 2.2 Level A, AA, and AAA requirements are cumulative: AA includes A and AA; AAA includes A, AA, and AAA. If the target is unknown, report findings conditionally by criterion and level; do not imply a conformance conclusion. Some content cannot satisfy all AAA criteria, and a complete WCAG claim has scope conditions beyond checking criteria. See the [WCAG 2.2 Conformance](https://www.w3.org/TR/WCAG22/#conformance) provisions, especially [5.2.1–5.2.5](https://www.w3.org/TR/WCAG22/#conformance-reqs): full pages, complete processes, accessibility-supported ways of using technologies, and non-interference. WCAG 2.2 removed 4.1.1 Parsing as obsolete; it is not a current criterion.

A tool result or this workflow never establishes conformance by itself. State the evaluated pages, states, process paths, technologies, target level, evidence, and limitations; reserve conformance claims for a complete evaluation against the applicable requirements and scope conditions.

## Review in distinct passes

1. **Scope and coverage:** enumerate page templates and states, important task paths, content types, and embedded technologies. Identify the intended WCAG target, if any. Include complete process paths—not just their starting screens—and check that inaccessible content does not block access to other content.
2. **Native semantics and structure:** prefer semantic HTML, native controls, and browser behavior. Check headings, landmarks, labels, relationships, alternatives, and status exposure. Use ARIA only when native HTML cannot express the needed semantics; custom roles bring behavioral obligations. Never prescribe web ARIA for TUI or other non-web interfaces.
3. **Automated checks:** run an automated accessibility checker against representative pages and states. Triage each result; automation can identify encoded patterns and defects but cannot establish full criterion coverage, task usability, or conformance.
4. **Manual keyboard pass:** with keyboard only, traverse all controls and task paths; check order, visible focus, entry and exit from composites/dialogs, activation, cancellation, and traps. Verify focus movement separately from selection state.
5. **Assistive-technology pass:** use relevant screen readers and browser combinations to inspect names, roles, values, state changes, announcements, reading sequence, and landmark/form navigation. Confirm meaningful text alternatives rather than merely checking that an alt/name exists.
6. **Pointer/touch pass:** exercise tap/click, dragging and alternatives, gesture complexity, cancellation, target reachability, and touch behavior on representative devices. Do not infer pointer/touch accessibility from keyboard results.
7. **Visual pass:** inspect contrast, focus visibility and obstruction, zoom/reflow, text spacing, color-only distinctions, motion/flashing, and content revealed on hover or focus. Include relevant viewport sizes and states.
8. **Record and retest:** map findings to specific criteria and task impact. Retest affected states and the whole relevant process after changes; keep automated and human evidence distinct.

## Semantic choice example

A brief, non-blocking save confirmation is a status message: keep focus where the user is and expose the update appropriately (see `wcag-4.1.3`). A destructive confirmation requiring a decision interrupts the task: use a dialog interaction only when the decision truly needs a modal, with an accessible name, intentional focus entry, contained interaction, and a reliable return path (see `apg-dialog-modal`). Do not turn every notification into a modal or every update into an alert.

## Evidence finding format

`Finding: [observed behavior] | Task/state: [path, page, state] | Criterion: [WCAG version, SC, level] or APG pattern | Impact: [user consequence] | Evidence: [manual method/device/AT or tool + result] | Scope/limits: [coverage, conditions] | Status: [confirmed / needs investigation]`

Example: `Finding: keyboard focus disappears behind sticky footer | Task/state: checkout, address step → payment | Criterion: WCAG 2.2 SC 2.4.11 AA | Impact: focused control cannot be seen or operated reliably | Evidence: keyboard-only at 200% zoom, reproducible on payment submit | Scope/limits: one viewport and browser tested | Status: confirmed`.

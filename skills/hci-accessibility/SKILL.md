---
name: hci-accessibility
description: "Scope and assess accessibility for web content, native interfaces, TUI, and hybrid surfaces."
disable-model-invocation: true
---

# Accessibility workflow

Use when designing or reviewing accessibility behavior. First identify the rendered surface and task; preserve project requirements and platform conventions. Do not turn this workflow into a blanket checklist or claim of conformance. For mixed visual/stack/craft work, use the [cross-plugin workflow](../../rules/integration.md) conditionally; UIUX recommendations remain advisory, never WCAG criteria.

## Scope the work

1. Split the interface into **web content**, **native UI**, **TUI**, and any embedded or hybrid portions. An OS or device does not determine semantics: a WebView's HTML is web content, while host chrome and native controls remain native. Apply web guidance only to the web portion.
2. For a web conformance evaluation, identify the WCAG version, level, pages/states, complete process paths, technologies, and accessibility-supported ways of use. Ask for the intended level if necessary; otherwise report criterion-specific findings conditionally. Never assume AA. WCAG levels are cumulative (AA includes A and AA); a full conformance claim requires all applicable criteria and WCAG scope conditions, not a tool score.
3. Keep guidance types distinct: WCAG criteria are normative only within their stated web-content scope; WAI-ARIA Authoring Practices Guide (APG) patterns are advisory interaction guidance, not WCAG requirements; platform guidance is selective and advisory. Do not apply ARIA semantics to native or TUI controls.

## Evaluate relevant paths

Select checks from the actual task, controls, inputs, technologies, and scoped criteria; omit irrelevant checks and record why material areas were not tested.

- **Web:** prefer native HTML semantics and browser behavior; inspect names, roles, values, relationships, alternatives, and status exposure. Use ARIA only where native semantics cannot express the need, and follow the chosen pattern's behavioral obligations. For a concrete widget, consult the [APG pattern index](../../references/principles/apg-patterns.md); for a criterion, use the [WCAG task index](../../references/principles/index.md#web-accessibility-lookup). Check individual scope and exceptions. WCAG 2.2 removed 4.1.1 Parsing; do not report it as a current criterion.
- **Native mobile/desktop:** follow the actual framework, platform, and project conventions; inspect the accessibility semantics exposed to platform assistive technology and the supported input methods. Use [platform routing](../../references/platforms.md) to select relevant guidance. Do not transpose web markup or ARIA rules.
- **TUI:** inspect the terminal's actual navigation, focus/selection distinction, labels and state text, keyboard operation, screen-reader/terminal compatibility where supported, and recovery. Use TUI conventions and tested tools; do not infer WCAG or web semantics.
- **Hybrid/embedded web:** assess host controls and rendered HTML separately, then check their handoff and shared task state. Scope WCAG only to the web content.
- **Across applicable surfaces:** test keyboard and other supported non-pointer input, focus visibility/order/entry/exit, touch reachability and gesture alternatives, assistive-technology announcements and reading sequence, and cognitive clarity of instructions, errors, choices, and recovery. Check visual contrast, zoom/reflow, motion, or other areas only where relevant to the surface and task. Selection is not focus; confirmation is not necessarily a modal; a notification does not automatically need an alert role.

## Evidence and verification

Use automation to find machine-detectable patterns on representative states; triage results. It cannot establish full criterion coverage, task usability, comprehension, or conformance. Manually exercise relevant keyboard, touch/pointer, assistive-technology, visual, and cognitive paths with stated devices, browsers, frameworks, and versions. Do not claim a method was used unless it was.

For a known criterion or task, optionally invoke `python3 "$skill_dir/../../scripts/search.py" "query text" --platform surface`, adding `--level A|AA|AAA` only when a web target level is explicit. Use `python3 "$skill_dir/../../scripts/recommend.py" --platform surface --task "task text"` or `python3 "$skill_dir/../../scripts/checklist.py" --platform surface --task "task text"` only for a focused, task-specific lookup. Use the actual absolute Skill directory provided by OMP, or the parent directory of this physical `SKILL.md` path from OMP metadata, as the anchor. Resolve `../../scripts/<name>.py` from that anchor to an absolute path before invocation. If the anchor is unknown, use manual lookup. Never guess from the current directory, caller script, or shell environment, and never interpolate user text into shell code. Pass each query/task and option as a separate argv value. CLI results are retrieval aids, not verification. Read records' scope, force, exceptions, and verification method; manual reference lookup remains valid. Platform values include `web`, `ios`, `ipados`, `macos`, `watchos`, `visionos`, `tvos`, `android`, `physical`, `mobile`, `desktop`, and `tui`.

Record each finding as: `Observed behavior | task/state | WCAG version + criterion + level (if applicable), or APG pattern/platform guidance | user impact | evidence/method | tested scope and limits | status`. Distinguish confirmed observations from hypotheses and recommendations. State untested cases and coverage gaps; retest affected states and the relevant complete process after changes. Never imply an audit, WCAG conformance, or successful retest without sufficient evidence.
---
name: hci-design
description: Use when designing, changing, or reviewing a web, mobile, desktop, or terminal user interface; not for backend-only work.
---

# HCI design

Use this skill to structure interface work around user goals, tasks, context, and observable interaction. Cover web, mobile, desktop, and TUI interfaces. Do not apply it to backend-only changes.

## Route

- Before design or implementation: clarify the user goal, primary tasks, platform/context, constraints, and success criteria. Use these to guide interface decisions; do not invent research findings or domain-specific HCI rules. If the user goal is known but task structure is unclear, consult `../../references/task-analysis.md`; research is not a prerequisite.
- For uncertain user needs, behavior, or context that affects a design decision, consult `../../references/research.md` and only its relevant records. For a known task needing decomposition, preconditions, branches, recovery, or success criteria, consult `../../references/task-analysis.md` independently. Micro-edits and backend-only work need neither guide.
- During design or implementation: use relevant project requirements and existing conventions. Consult `../../rules/routing.md` or `../../references/` only when their contents directly apply. For a targeted interaction question, use `../../references/principles/index.md` to retrieve only relevant records from `../../data/principles/`; treat the entries as advisory and check their cited scope and exceptions.
- After reviewing an interface: optionally use `ui-ux-pro-max` for design-system, layout, visual, or platform-specific guidance, and optionally use `antislop` for UI quality, accessibility, responsive layout, or copy. They are independent tools: use either, both, or neither as relevant; neither replaces this skill's task framing.

During design or implementation, consult `../../references/interaction.md` for interface states, inputs, or recovery. For web accessibility, consult `../../references/accessibility.md` for applicable WCAG/APG requirements; those standards do not apply to native or TUI interfaces. Use `../../references/principles/index.md` for a targeted interaction question and retrieve only relevant records from `../../data/principles/`; treat records as advisory within their cited scope and exceptions.

Meet applicable project requirements and web accessibility standards; explicitly report any unmet applicable requirement rather than reclassifying or silently overriding it. For evidence classification, claim scope, traceability, and manual versus automated verification, follow `../../rules/evidence.md`.

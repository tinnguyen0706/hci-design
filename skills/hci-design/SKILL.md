---
name: hci-design
description: Use when designing, changing, or reviewing a web, mobile, desktop, or terminal user interface; not for backend-only work.
---

# HCI design

Use this skill to structure interface work around user goals, tasks, context, and observable interaction. Cover web, mobile, desktop, and TUI interfaces. Do not apply it to backend-only changes.

## Route

- Before design or implementation: clarify the user goal, primary tasks, platform/context, constraints, and success criteria. Use these to guide interface decisions; do not invent research findings or domain-specific HCI rules. If the user goal is known but task structure is unclear, consult `../../references/task-analysis.md`; research is not a prerequisite.
- For uncertain user needs, behavior, or context that affects a design decision, consult `../../references/research.md` and only its relevant records. For a known task needing decomposition, preconditions, branches, recovery, or success criteria, consult `../../references/task-analysis.md` independently. Micro-edits and backend-only work need neither guide.
- During design, implementation, or review: follow project requirements and existing conventions first. Use `../../rules/routing.md` and `../../references/platforms.md` to select guidance that matches the rendered surface, known framework, and task. Use `../../references/principles/index.md` for targeted platform or interaction lookups; each record's scope, force, and exceptions control its use. WCAG records are normative only within their stated web-content conformance scope; APG and platform-principle records are advisory. Neither advisory guidance nor this skill overrides applicable project requirements or WCAG obligations.
- For interface states, inputs, or recovery, consult `../../references/interaction.md` only when relevant. For web accessibility, use `../../references/accessibility.md` and its task indexes. For uncertain user needs, use `../../references/research.md`; research is not a prerequisite. Optional `ui-ux-pro-max` and `antislop` guidance can help with design-system, visual, accessibility, responsive, or copy questions; use either, both, or neither as relevant.
- Follow `../../rules/evidence.md` for evidence scope, traceability, and verification. Report unmet applicable project or WCAG requirements explicitly; never reclassify or silently override them.

---
name: hci-design
description: Use when designing, changing, or reviewing a web, mobile, desktop, or terminal user interface; not for backend-only work.
---

# HCI design

Use this skill for interface work on web, mobile, desktop, or TUI; backend-only work is out of scope. Follow project requirements first. Choose depth by risk and uncertainty, not file size: a small change with consequential user impact needs more care than a large low-risk refactor. Never invent research, user behavior, or validation.

## Route

Resolve Antislop mode only when `antislop` appears in the available skill metadata and the work is UI, copy, or code-comment work; follow its installed resolution order and notice rules, and if unresolved ask its prescribed question and stop, including for Audit. Otherwise proceed without it and never ask about an uninstalled companion. For mixed HCI and visual/stack/craft work, read [cross-plugin workflow](../../rules/integration.md) before planning. HCI owns the user, task, constraints, interaction, and final task-based evaluation; companions contribute only their defined guidance.

- **Micro:** Small, local, low-risk change with known behavior. Check relevant project conventions and the affected interaction/accessibility detail; skip broad analysis.
- **Standard:** Typical interface change. Identify user goal, task, rendered surface, constraints, and observable success. Load only the relevant specialist and reference guidance below.
- **Full:** Uncertain needs, high-impact or safety-critical flows, cross-surface behavior, or complex task paths. Resolve material uncertainty, model the task, and plan targeted evaluation. Increase depth only where risk warrants it.
- **Audit:** Inspect and report only. Tie findings to evidence and scope; separate observed facts, recommendations, and unresolved questions. HCI Audit is not Antislop mode and never authorizes artifact or report writes.

A known task does not require research. Use [research](../hci-research/SKILL.md) only when unresolved user needs, behavior, or context could change a decision. Use [task analysis](../hci-task-analysis/SKILL.md) for a known goal needing decomposition, prerequisites, paths, recovery, or measurable success. They are independent choices, not sequential gates.

Before reporting a proposal, implementation, or audit, follow the [task-level evaluation](../../references/evaluation.md#task-level-evaluation) after applicable criterion checks, even for HCI alone. Judge the representative path end to end. For Micro, check only the affected task segment unless the change alters the whole path. Method planning alone needs neither a checklist nor a study.

## Select only what applies

- Uncertain user needs or context → [research](../hci-research/SKILL.md); no user evidence available → label assumptions and limits.
- Known complex goal, dependencies, branches, or recovery → [task analysis](../hci-task-analysis/SKILL.md).
- Memory, attention, decision, learning, or workload friction → [cognition](../hci-cognition/SKILL.md).
- Finding, naming, grouping, navigation, or disclosure problems → [information architecture](../hci-information-architecture/SKILL.md).
- States, controls, feedback, input, interruption, or recovery → [interaction](../hci-interaction/SKILL.md).
- Accessibility behavior, conformance scope, or assistive use → [accessibility](../hci-accessibility/SKILL.md).
- Choosing or planning a prototype → [prototyping](../hci-prototyping/SKILL.md).
- Heuristic inspection, walkthrough, usability study, or documented findings → [evaluation](../hci-evaluation/SKILL.md), including evaluation-only requests.

Select the actual rendered surface and known framework; a device OS does not make web content native. For mixed design, visual, stack, or craft work, follow [cross-plugin workflow](../../rules/integration.md); companion use is optional and independently conditional. For targeted lookup, use `../../rules/routing.md`, `../../references/platforms.md`, and `../../references/principles/index.md` only as needed. When invoking HCI bundled tools, use the actual absolute Skill directory provided by OMP, or the parent directory of this physical `SKILL.md` path from OMP metadata, as the anchor. Resolve the selected `../../scripts/search.py`, `../../scripts/recommend.py`, or `../../scripts/checklist.py` from that anchor to an absolute path, then invoke `python3` with each input as its own quoted argument. If the anchor is unknown, use manual lookup. Never guess from the current directory, caller script, or shell environment; do not use shell interpolation. Preserve CLI safe pointers, provenance, evidence limits, and existing corpus/script use described there. Web WCAG obligations apply only within stated web-content conformance scope; APG and platform guidance are advisory. Optional `ui-ux-pro-max` and `antislop` guidance can help with design-system, visual, accessibility, responsive, or copy questions; neither is required. Do not load broad references by default.

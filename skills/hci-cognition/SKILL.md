---
name: hci-cognition
description: "Diagnose cognitive friction in interfaces and choose targeted design checks."
disable-model-invocation: true
---

# HCI cognition

Use for memory, attention, decision, learning, and workload issues across web, mobile, desktop, and TUI. Treat laws as lenses, not fixed thresholds or proof. Match a concrete symptom to a candidate record, then inspect the task and verify with observed behavior.

## Symptom → lens → check

- Users lose track of what they were doing, forget values, or must remember instructions across steps → `working-memory`, `cognitive-load`, `nielsen-6-recognition-rather-than-recall`. Keep relevant state/instructions visible or retrievable near the decision; check whether users resume and act correctly without prompting. Tradeoff: persistent context can crowd the task view.
- People miss a control or notice, or scan repeatedly → `selective-attention`, `law-of-proximity`, `law-of-common-region`, `chunking`. Align emphasis and grouping with task relevance; check whether users locate the target and distinguish its group in realistic scans. Tradeoff: strong emphasis can mislead priority; grouping can imply false relationships.
- A menu or screen feels crowded, choices are hard to compare, or people overlook an option → `hicks-law`, `choice-overload`, `chunking`, `nielsen-8-aesthetic-and-minimalist-design`. Group related choices and consider staged access only when secondary choices remain findable; test finding, comparison, and completion. Tradeoff: fewer visible options reduce clutter but can hide needed choices or increase navigation.
- Users misread labels or expected behavior → `mental-model`, `jakobs-law`, `nielsen-2-match-between-system-and-real-world`, `nielsen-4-consistency-and-standards`. Use users' domain language and familiar conventions where fit; ask users to predict outcomes and interpret labels. Tradeoff: consistency with convention may preserve a poor fit; departures need clear cues.
- People struggle to learn a flow, repeatedly ask what to do, or miss advanced capabilities → `paradox-of-the-active-user`, `flow`, `nielsen-10-help-and-documentation`. Place concise help at the point of need and keep it available after onboarding; observe first-use completion and later retrieval. Tradeoff: instructions can interrupt competent users.
- A choice is slow or users choose by guesswork → `hicks-law`, `cognitive-bias`, `nielsen-6-recognition-rather-than-recall`. Clarify meaningful differences and make consequential defaults/framing inspectable; ask users to explain their choice and tradeoff. Tradeoff: added comparison detail costs attention; do not infer preference from speed alone.
- Users make repeated entry or calculation errors, or cannot tell what changed → `cognitive-load`, `teslers-law`, `nielsen-1-visibility-of-system-status`, `nielsen-5-error-prevention`. Reduce avoidable mental work while showing consequential values and outcomes; observe error type, correction, and confidence in the result. Tradeoff: automation can conceal assumptions or remove control.

## Use

1. State the observed task, context, and symptom; separate evidence from hypotheses about causes.
2. Select only relevant IDs above. Read each record's scope, exceptions, and verification in `../../data/principles/`; consult `../../references/principles/index.md` for related lenses.
3. Name the competing cost or user group affected. Avoid numeric rules unless a project requirement or cited standard supplies one.
4. Check the actual interface with a realistic task: observe discovery, interpretation, errors, recovery, and outcome. Use the evidence needed to resolve the design choice; do not claim usability from a heuristic match.

Complete when the symptom is tied to a testable design change and an observable check, with material tradeoffs and unknowns stated.
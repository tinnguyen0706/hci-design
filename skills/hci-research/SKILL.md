---
name: hci-research
description: "Plan and synthesize research when interface decisions depend on uncertain user needs, behavior, or context."
disable-model-invocation: true
---

# HCI research

Use for a decision-relevant uncertainty, not as a required step before task analysis or routine interface work. Applies across web, mobile, desktop, and TUI.

## Workflow

1. State the decision and the specific uncertainty. Record roles, setting, constraints, and coordination only when supported; mark gaps as unknown. Do not invent personas or treat a hypothetical profile as evidence.
2. Choose the lightest method that can resolve it: interviews for accounts and motivations; contextual inquiry/observation for situated behavior, artifacts, interruptions, or coordination; quantitative methods for measurable patterns. Separate reported attitudes from observed behavior. Recruit for relevant roles and contexts; state coverage limits rather than claiming representativeness.
3. For contextual inquiry, observe real work in its setting when feasible, ask neutral questions without taking over, and check interpretations with the participant. Do not infer a general rule from one session.
4. Before collecting participant data, explain purpose and collection, obtain consent, and get separate permission before recording. Minimize sensitive data; follow applicable project/privacy protocol for access, storage, retention, and withdrawal. Pilot prompts and setup; note changes and limits. Do not proceed without consent or when the setting/data cannot be handled safely.
5. Keep observations and exact quotes linked to provenance and separate from interpretations, assumptions, and recommendations. Preserve contradictory signals; do not force consensus. Mark unvalidated synthesis provisional.
6. Handoff the decision, evidence and provenance, interpretations, disagreement, sample/method limits, assumptions, unknowns, and next validation. Recommend action only to the strength of evidence.

## Input and output

Input: decision or question, known context, existing evidence, constraints. If no decision-relevant uncertainty exists, stop and use [task analysis](../hci-task-analysis/SKILL.md) or the [research reference](../../references/research.md) only as needed. Ask for clarification when the decision, participant access, or safe consent/privacy handling is unclear.

Output: a concise evidence-backed brief, proportional to the decision:

```text
Decision / uncertainty:
Roles and context: evidence | unknown
Method and rationale | participants / coverage | limits:
Evidence: observation or quote | provenance | interpretation
Contradictions | assumptions | unknowns:
Consent / privacy / pilot:
Implication | validation or handoff:
```

Do not fabricate users, quotations, rates, consensus, or findings. For method details and grounded principle records, see [research planning and synthesis](../../references/research.md); load only relevant records from `../../data/principles/research.json`.

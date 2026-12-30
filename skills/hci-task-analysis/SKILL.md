---
name: hci-task-analysis
description: "Frame and decompose a known user task, including dependencies, paths, recovery, priorities, and observable success."
disable-model-invocation: true
---

# HCI task analysis

Use when a known user goal needs structure for design or evaluation. Research is not a prerequisite. If the task or its context is uncertain, mark unknowns and use [HCI research](../hci-research/SKILL.md) only where resolving them changes a decision. Applies across web, mobile, desktop, and TUI.

## Workflow

1. State the user’s intended outcome, not a feature or prescribed click sequence. Decompose into meaningful subgoals; distinguish essential task from any currently observed procedure.
2. Record relevant roles and context, prerequisites, dependencies, information needed and its source. Mark unknown policy, data, or ownership; request clarification when these facts change task scope or safety.
3. Map the main path and plausible alternatives. Include interrupted/resumed, failed, correction, and safe recovery or abandonment paths when evidence, domain risk, or user impact warrants them. Do not invent a path and present it as observed; label proposed paths as hypotheses.
4. Prioritize only with a stated basis: evidence and scope for frequency, complexity, and criticality, or mark each unknown. Define success as an observable user outcome, including what the person can verify or understand; do not equate completion with reaching a screen.
5. For evaluation, validate with a realistic, neutral scenario: provide the goal and context/data genuinely available, not instructions to use the design. Observe outcome, path, errors, and recovery.

## Input and output

Input: known goal, relevant context, available evidence, constraints. Stop when the goal, material dependencies, paths, and observable success are clear enough for the decision; do not add speculative branches. Ask for clarification when an unknown changes eligibility, safety, ownership, or success criteria.

Output: a concise task model, proportional to the task:

```text
Goal / role / context:
Preconditions and information (source or unknown):
Subgoals and dependencies:
Main path | alternatives:
Interruption / failure | safe recovery / abandon:
Priority (basis and scope, or unknown):
Observable success:
Validation scenario | observed outcome or open question:
```

For method detail and grounded principle records, see [task analysis](../../references/task-analysis.md); load only relevant records from `../../data/principles/task-analysis.json`. Keep this model about goals and task structure, not a duplicate research plan or UI specification.

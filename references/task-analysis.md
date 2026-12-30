# Task analysis

Use when a user goal or its dependencies, branches, or success conditions need structure. Load relevant records from `../data/principles/task-analysis.json`: `task-goal-and-hierarchy`, `task-preconditions-and-information`, `task-paths-and-recovery`, `task-evidence-and-priority`, `task-observable-success-and-validation`. This models goals, not a required UI sequence.

## Procedure

1. Name the outcome the user seeks, not a click sequence or system feature. Decompose into meaningful goal/subgoal hierarchy; retain concrete observed steps only as evidence, not as the sole design model.
2. For each goal, list preconditions, prerequisite goals, required information and source, and dependencies. Mark unknown policy or data needs rather than inventing them.
3. Map primary and plausible alternative paths; add exceptional conditions, interruption/resumption, failure, correction, and abandonment paths when evidence or domain risk warrants them.
4. Record frequency, complexity, and criticality with evidence and scope, or mark unknown; treat these as workflow outputs of the project prioritization framework, not as dimensions established by the cited sources. Define observable success separately from path.
5. Validate with a neutral, realistic scenario: give only a goal and context/data genuinely available to a user. Do not teach controls or steer toward the design. Observe outcome, path, error, and recovery.

## Reusable task model

```text
Goal:
Roles / context:
Preconditions and required information (source or unknown):
Subgoals and dependencies:
Primary path | alternatives:
Exceptions | interruption and resume | recovery / abandon:
Frequency / complexity / criticality (evidence or unknown):
Observable success:
Validation scenario and observed outcome:
```

## Hypothetical continuation of the refund example

Suppose the team has only defined a question, not collected evidence. Candidate goal: “Resolve a refund request for an eligible purchase” (eligibility itself is unknown). Possible subgoals: identify purchase → establish request eligibility → choose or confirm refund destination → submit request → verify outcome. Dependencies, actual information available, actor ownership, and policy require validation. Candidate exception questions: purchase unavailable, eligibility unclear, submission fails, or the person is interrupted and returns later. These are hypotheses, not observed paths. Frequency, complexity, and criticality remain unknown. Candidate success criterion: the request reaches a known disposition and the person can tell what happens next; validate this criterion with stakeholders and users before treating it as accepted. Neutral scenario: “You bought an item recently and now want your money returned. Use this service to resolve the request; you may stop if you cannot continue.” Do not mention buttons or steps. Record whether the outcome is reached and any actual path or recovery; report no usability finding until a session occurs.

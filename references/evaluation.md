# Interface evaluation

Choose the method that matches the question. Inspection identifies plausible issues; observing people attempting tasks provides behavioral evidence. A plan is not a result.

## Select a method

- **Heuristic inspection:** inspect a bounded surface, user/task context, and relevant heuristic set. Review independently only when multiple evaluators actually participate; then consolidate duplicates. Inspection can find candidate problems on prototypes, but does not show how representative users behave.
- **Cognitive walkthrough:** follow an explicit task path, step by step. Ask whether a user with the goal will notice the needed action, recognize it as the intended action, and understand the feedback as progress. Record the exact step and reason for a breakdown. This is evaluator reasoning, not user observation.
- **Task-based usability study:** use when the question depends on what people do, understand, or recover from. Plan representative participants and realistic, neutral goal prompts; define observable success and what to record. Observe without coaching toward the intended path. Think-aloud can reveal expectations, but may change behavior; avoid treating it as an unaltered performance measure. Run a study only with permission and report only sessions actually conducted.

## Task-level evaluation

After applicable criterion checks, step back and judge whether the user can accomplish the task. Apply this to proposals, implementations and read-only audits, not requests solely to plan a method.

1. **Trace one representative path.** Name the user, goal and observable success. Follow the same task from entry through decisions to the result, including relevant recovery or return to work. For Micro, check the affected segment from its starting state to its outcome; expand only if the change alters the whole path.
2. **Check orientation and feedback.** At each transition, can the user tell where they are, what is selected or pending, what changed, and how to proceed or recover? On return, check what context survives. Can a newcomer find the ordinary route without knowing a shortcut?
3. **Inspect repeat work.** For an expert path, count observable actions (such as clicks) and context switches over the same start and end points. Check direct access to frequent actions and whether values can be compared without remembering them across screens. Weigh saved steps against discoverability, errors and recovery; fewer clicks alone do not establish better usability. Report time only if measured. See [Nielsen 6 and 7](../data/principles/nielsen.json).
4. **Test perceived grouping.** Which item does each control appear to affect? Check alignment and [Gestalt cues](../data/principles/laws-of-ux.json) (`law-of-proximity`, `law-of-common-region`, `law-of-uniform-connectedness`). Look for conflicting signals, such as an action closer to the next row than its own target.
5. **Challenge the controls.** Could any be removed, combined or demoted without losing task utility, safeguards or discoverability? Compare visually quieter alternatives only if they preserve applicable [accessibility requirements](accessibility.md) and keep focus and state cues perceptible. Keep scoped web WCAG criteria distinct from advisory APG and platform guidance. A walkthrough cannot establish conformance.

**Evidence limits:** Label a proposal walkthrough as predicted behavior, not implementation or user evidence. In Audit, inspect only available evidence without creating or modifying artifacts, including reports. For a partial screenshot, limit observations to the visible state; mark unseen steps, behavior, recovery and completion unverified. Identify the next check rather than filling gaps.

**Report the overall task judgment separately** from individual criterion results and any companion plugin gate report, if applicable. State what supports or obstructs completion, the evidence and its limits, or why the outcome remains unknown. Passing controls do not cancel a breakdown between screens.

## Finding format

Each finding includes:

- **Location:** screen/state/control or exact flow step, sufficiently precise to revisit.
- **Task:** user goal and relevant context; for an inspection, label the task as the evaluator's scenario.
- **Observation:** what was seen in the artifact or actually observed in a session; distinguish facts from interpretation.
- **Principle/source:** named heuristic, walkthrough question, or other cited basis and its locator.
- **Impact:** consequence for task progress, comprehension, error, recovery, or access; explain the causal link.
- **Severity:** justify using supported frequency, impact (difficulty to overcome), and persistence; keep it provisional when evidence is limited. Do not use generic scores or counts, or average ratings unless multiple evaluators actually rated the issue.
- **Fix:** smallest change that addresses the supported cause, or a question to resolve when cause remains uncertain.
- **Verification:** specific task/state and evidence that would show the fix works; identify whether inspection or a user study is needed.

Do not fabricate users, evaluator counts, quotations, observations, or study results. If evidence is missing, state the gap and propose a plan rather than turning a hypothesis into a finding.

## Method records

See [evaluation.json](../data/principles/evaluation.json): `evaluation-heuristic-inspection`, `evaluation-cognitive-walkthrough`, `evaluation-neutral-task-study`.

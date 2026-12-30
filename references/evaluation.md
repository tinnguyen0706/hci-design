# Interface evaluation

Choose the method that matches the question. Inspection identifies plausible issues; observing people attempting tasks provides behavioral evidence. A plan is not a result.

## Select a method

- **Heuristic inspection:** inspect a bounded surface, user/task context, and relevant heuristic set. Review independently only when multiple evaluators actually participate; then consolidate duplicates. Inspection can find candidate problems on prototypes, but does not show how representative users behave.
- **Cognitive walkthrough:** follow an explicit task path, step by step. Ask whether a user with the goal will notice the needed action, recognize it as the intended action, and understand the feedback as progress. Record the exact step and reason for a breakdown. This is evaluator reasoning, not user observation.
- **Task-based usability study:** use when the question depends on what people do, understand, or recover from. Plan representative participants and realistic, neutral goal prompts; define observable success and what to record. Observe without coaching toward the intended path. Think-aloud can reveal expectations, but may change behavior; avoid treating it as an unaltered performance measure. Run a study only with permission and report only sessions actually conducted.

If inspecting a screenshot, limit claims to visible content and state. A screenshot cannot establish behavior over time, unseen states, task completion, or participant response. Keep an audit non-mutating: report findings; make fixes separately.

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

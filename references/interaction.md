# Interaction design

Use this guide to turn a user goal into a coherent action-and-feedback loop across relevant states and input methods. It complements task analysis; it is not a screen-sequence recipe or a platform conformance standard. Load the matching records from [`../data/principles/interaction.json`](../data/principles/interaction.json). Reuse linked task-analysis and Nielsen/Shneiderman IDs rather than restating their records.

## Task → principle index

| Design question | Principle IDs |
|---|---|
| What outcome and subtasks matter? | `task-goal-and-hierarchy`, `task-preconditions-and-information`, `task-paths-and-recovery` |
| Can people discover actions and understand their effects or limits? | `interaction-affordances-and-signifiers`, `interaction-mapping-and-constraints` |
| How will feedback show state and task completion? | `nielsen-1-visibility-of-system-status`, `shneiderman-3-offer-informative-feedback`, `shneiderman-4-design-dialogs-to-yield-closure`, `interaction-uncertain-outcome-and-safe-retry` |
| Can the action be canceled or reversed, and is recovery clear? | `nielsen-3-user-control-and-freedom`, `nielsen-5-error-prevention`, `nielsen-9-help-users-recognize-diagnose-and-recover-from-errors`, `shneiderman-5-prevent-errors`, `shneiderman-6-permit-easy-reversal-of-actions`, `interaction-uncertain-outcome-and-safe-retry` |
| What changes across modes, input methods, interruption, or elapsed time? | `interaction-mode-awareness`, `interaction-interruption-and-resumption`, `task-paths-and-recovery` |
| How will the task model be checked? | `task-observable-success-and-validation`; apply the `verification` field for each relevant new interaction record |

## Procedure

1. **Start with the goal.** State the user's sought outcome, not a control sequence. Reuse `task-goal-and-hierarchy` and `task-preconditions-and-information` to identify subgoals, required information, dependencies, unknown policy, and observable success.
2. **Map applicable states.** For each subgoal, identify preconditions and meaningful states (for example, available, pending, completed, failed, or outcome unknown). Include only states that change what a person can do or reasonably expects. Use `task-paths-and-recovery` for alternate paths, failure, interruption, and abandonment.
3. **Specify the interaction loop.** For each consequential action, write: **trigger/input → guard/precondition → outcome/state transition → feedback → available recovery**. Include what happens when a guard fails and how a person can tell whether the action took effect. Make affordances, control-to-effect mapping, and constraints discoverable (`interaction-affordances-and-signifiers`, `interaction-mapping-and-constraints`).
4. **Separate cancel from undo.** Cancel stops or exits work that has not yet committed; undo reverses an effect that already committed. State which applies, what scope is reversed, and whether reversal is complete or partial. Do not label a committed action “cancel”; do not promise undo when an external effect cannot be reversed. Apply `nielsen-3-user-control-and-freedom` and `shneiderman-6-permit-easy-reversal-of-actions` within their real capabilities.
5. **Handle uncertain outcomes explicitly.** If an acknowledgment can be lost after an action takes effect, show “outcome unknown” rather than “failed.” Provide a way to inspect authoritative status. Retry only after known non-completion, or when repeat safety is established; never infer failure from a timeout and never silently issue an unsafe automatic retry (`interaction-uncertain-outcome-and-safe-retry`).
6. **Check alternate inputs and time.** Repeat the loop for supported keyboard, pointer, touch, voice, hardware, or other relevant input paths. Identify mode/focus/gesture-state differences; expose consequential mode changes (`interaction-mode-awareness`). Interrupt at each meaningful stage and resume later, including after context changes (`interaction-interruption-and-resumption`). Do not assume all platforms provide the same inputs.
7. **Verify with people and state evidence.** Walk the paths with a realistic goal and minimal instruction. Ask what happened, what remains, and what they would do next; inspect system state to catch false success or duplicate effects. Combine automated state-transition checks with manual checks of comprehension, discoverability, input differences, interruption/resumption, and recovery. Automation does not prove usability. Record unknowns rather than filling them with assumed policy.

## Worked hypothetical: refund request interrupted after submission

This is a design example, not a claim about any real refund policy or system. Eligibility, processing time, refund destination, and available status sources must be established by the product/domain team.

- **Goal and states:** request a refund for an identified purchase. Candidate states: draft → submitting → confirmed, rejected, or **outcome unknown**. The unknown state is necessary when the request may have reached the server but its response did not reach the user.
- **Trigger and guard:** the person chooses “Submit refund request.” Before sending, check only established prerequisites (for example, required purchase identity and known eligibility rules); describe missing or unverified prerequisites rather than inventing them. Make the action and its effect clear before commitment.
- **Outcome and feedback:** show a pending state while a response is awaited. If the response confirms acceptance, show the request identifier and next known step. If the connection ends before confirmation, show that the outcome is unknown and explain how to check status. A missing response is not evidence of failure.
- **Recovery and retry:** offer status lookup or another established authoritative way to resolve the request state. If confirmed submitted, resume by showing its status, not by submitting again. If confirmed not submitted, allow the person to retry. If the system cannot determine status and repeat safety is not established, do not automatically retry or encourage a second submission; present the uncertainty and a safe contact/escalation route if one exists.
- **Cancel versus undo:** before submission, cancel may discard or retain the draft according to stated behavior. After acceptance, “undo” is not promised unless the domain confirms a supported reversal; any cancellation request is a new action with its own state and outcome.
- **Inputs and interruption:** check each supported input route for the same target, guard, state, and feedback. If interrupted during submission, returning should restore the request's actual status, not replay the submit action. Confirm focus/mode cues where they change action meaning.
- **Manual verification:** use scripted scenarios for confirmed success, confirmed rejection, delayed response, and accepted request with lost acknowledgment. A reviewer verifies no duplicate request is produced, state labels match backend truth, cancel and reversal are not conflated, and a participant can explain whether a request exists and the safe next step.

## Scope and evidence

Principle records are advisory project guidance, not platform requirements. Their source citations support the named design ideas; the specific state model, safe-retry rule, refund example, and verification procedure above are **project synthesis**, not quoted or normative source requirements. Sources consulted: IxDF, “What is Interaction Design?” (`4D: Time`, `5D: Behaviour`, and `Important questions interaction designers ask`); IxDF, “5. Affordances” (`5.0.1 Norman's use of the term`); MIT 6.831 Lecture 5, *Errors and user control* (PDF pp. 6–14, 26–33); and Shneiderman, “Golden Rules” (rules 1, 3–5, 7). The MIT lecture supports analysis of slips, modes, error prevention, feedback, control, and undo; it does not specify a universal network retry protocol.

For web-specific accessibility patterns and criteria, consult [`accessibility.md`](accessibility.md). This guide does not apply ARIA or WCAG requirements to native, desktop, physical, or TUI interfaces; platform-specific guidance must be scoped separately.

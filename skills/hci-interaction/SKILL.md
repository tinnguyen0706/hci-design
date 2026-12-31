---
name: hci-interaction
description: "Design or review task flows, control behavior, feedback, state changes, and recovery."
disable-model-invocation: true
---

# Interaction design

Use this procedure when a task involves discoverability, meaningful states, inputs, feedback, interruptions, or recovery. Keep project requirements and existing conventions first. For task decomposition, use [task analysis](../../references/task-analysis.md); for surface-specific choices, use [platform routing](../../references/platforms.md). Do not treat this skill or the principle corpus as a conformance standard.

## Procedure

1. **Name the outcome.** State what the person is trying to accomplish and what observable evidence means success. Identify relevant prerequisites, unknown product policy, and alternate paths. Do not invent domain behavior.
2. **Model only consequential states.** Include states that change available actions or expectations, such as ready, pending, completed, failed, or outcome unknown. Include interruption and resumption where state can persist or change while away.
3. **Specify each consequential interaction:** `signifier → trigger/input → guard → result/state → feedback → safe next action`. Ensure the control's purpose and mapping to its effect are discoverable. State what happens when a guard fails. Include only supported input methods and meaningful mode/focus differences.
4. **Make time and uncertainty visible.** While work is pending, show that it is in progress and prevent misleading duplicate actions. Distinguish confirmed failure from an unknown outcome (for example, lost acknowledgment). For unknown outcomes, provide an authoritative status check when available; retry only after non-completion is known or repeat safety is established. Never infer failure from timeout alone.
5. **Define recovery precisely.** Cancel stops work before commitment; undo reverses an already committed effect. Name scope, limits, and resulting state; do not promise reversal of an irreversible external effect. Retry must not duplicate an uncertain action. Explain interruption, return, and resumption without replaying consequential actions implicitly.
6. **Verify the actual paths.** Exercise representative successful, blocked, failed, pending, interrupted, unknown-outcome, and recovery paths as applicable. Check state truth and duplicate effects as well as whether people can identify what happened and what to do next. Use automation for encoded transitions and manual review for discoverability, comprehension, input differences, and recovery; automation does not prove usability.

## Retrieval

Use the smallest relevant corpus lookup; skip it when the decision is already grounded in project requirements or task evidence.

- Resolve bundled script paths from the actual absolute Skill directory provided by OMP, or the parent directory of this physical `SKILL.md` path from OMP metadata. Resolve `../../scripts/search.py` from that anchor to an absolute path; invoke `python3` with `"query text"` and options such as `--platform surface` as separate argv values. If the anchor is unknown, use manual lookup. Never guess from the current directory, caller script, or shell environment, or interpolate user text into shell code. Add `--framework` only when applicable. Read selected records' scope, exceptions, and verification, not just titles.
- When task-specific guidance or checks are useful, invoke `python3 "$skill_dir/../../scripts/recommend.py" --platform surface --task "task text"` or `python3 "$skill_dir/../../scripts/checklist.py" --platform surface --task "task text"`. These are selective aids, not required gates or proof. Pass task text as a quoted argument, never interpolate it into shell code. CLI platform values: `web`, `ios`, `ipados`, `macos`, `android`, `mobile`, `desktop`, `tui`, `watchos`, `visionos`, `tvos`, `physical`. Use `--level` only for an explicitly scoped web accessibility task.
- For hand lookup, consult [interaction records](../../data/principles/interaction.json) or the [principle index](../../references/principles/index.md). For a concrete widget's web semantics, route to [accessibility workflow](../hci-accessibility/SKILL.md); do not apply ARIA to native UI or TUI.

## Output

Return only the useful interaction model, proportionate to the request: goal and relevant states; key `trigger → guard → result` transitions with feedback; applicable pending/unknown/error/interruption behavior; and safe cancel, undo, or retry. Mark unresolved product rules explicitly. If reviewing, distinguish observed behavior from recommendations and state untested paths. Do not claim an audit or successful verification without evidence.
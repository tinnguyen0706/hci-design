---
name: hci-information-architecture
description: "Shape and evaluate interface hierarchy, grouping, labels, navigation, and disclosure."
disable-model-invocation: true
---

# Information architecture

Use for problems where people cannot find, understand, navigate, or resume relevant information or actions. Covers web, mobile, desktop, and TUI. Let known goals, task evidence, platform conventions, and project constraints determine the structure; do not infer user motives from a failed attempt.

## Diagnose and shape

- **Hierarchy and paths:** For a cluttered or hard-to-scan view, map content/actions to user goals and prerequisites. Put task-critical information on the path where it is needed; use `chunking`, `law-of-prägnanz`, `nielsen-8-aesthetic-and-minimalist-design`. Tradeoff: a simple hierarchy may conceal exceptions or expert tools. Check whether users can state where they would go next and locate task-critical information.
- **Grouping:** For related items that are mistaken as separate, or unrelated items treated as one, group by task meaning using `law-of-proximity`, `law-of-common-region`, `law-of-similarity`, `law-of-uniform-connectedness`, `chunking`. Tradeoff: visual proximity or similarity can falsely imply shared meaning. Have users classify items and find a requested item; inspect misgroupings and scan paths.
- **Labels:** For ambiguous, internal, inconsistent, or misleading terms, use `mental-model`, `jakobs-law`, `nielsen-2-match-between-system-and-real-world`, `nielsen-4-consistency-and-standards`. Prefer recognizable task/domain terms and consistent names, then check comprehension by asking users what a label contains or does. Tradeoff: familiar wording can be ambiguous across audiences; avoid unexplained jargon and false precision.
- **Wayfinding:** For backtracking, getting lost, or uncertainty about location/progress, apply `nielsen-1-visibility-of-system-status`, `nielsen-3-user-control-and-freedom`, `nielsen-6-recognition-rather-than-recall`. Show location, available routes, and safe return where they help the task. Tradeoff: breadcrumbs, tabs, and progress indicators add chrome and can imply a fixed sequence where none exists. Test orientation, route choice, and recovery after a detour.
- **Primary and expert paths:** For novices facing specialist complexity, or experienced users repeating lengthy work, distinguish the common evidenced path from legitimate alternatives. Use `nielsen-7-flexibility-and-efficiency-of-use`, `hicks-law`, `choice-overload`, and `working-memory`; expose shortcuts/advanced options without making required capabilities obscure. Tradeoff: expert accelerators can confuse or create inconsistent behavior; a novice-first default can burden frequent users. Compare first-use and repeat-use completion, errors, and findability for both groups.
- **Progressive disclosure:** For a dense surface with genuinely occasional details, defer secondary material behind an explicit, descriptive control. Keep frequently needed and decision-critical information available; make the next level's contents predictable and return easy. See `ia-progressive-disclosure`. Tradeoff: reduced initial complexity versus discoverability, extra navigation, and hidden dependencies. Check whether users find the disclosure, predict its contents, retrieve needed details, and return without losing context.
- **Externalizing state:** When a task requires remembering values, tracking progress, comparing items, or resuming later, consider visible state, saved inputs, annotations, reminders, or comparison views. See `ia-external-cognition`; also `working-memory`, `nielsen-1-visibility-of-system-status`, `nielsen-6-recognition-rather-than-recall`. Tradeoff: persistent state can expose sensitive information, become stale, or add visual load. Check whether users can resume, verify current values, and recover state after interruption; check privacy and clear/reset behavior where applicable.

## Validate

Build a realistic find-and-recovery task from the user's goal, context, and information genuinely available. Give the goal, not a route or control tutorial. Observe whether people can locate the right information/action, explain labels and relationships, notice their location, recover from a plausible wrong turn, and complete or resume the task. Record path, time only where useful, errors, backtracks, requests for help, and outcome; do not use a single metric as a usability verdict. Include novices and experienced users when both paths matter. Report evidence separately from interpretation and unresolved questions.

Use `../../references/task-analysis.md` when goals, dependencies, or success criteria need modeling; use `../../references/principles/index.md` for platform-scoped guidance and source-record caveats. The focused evidence guide is `../../references/information-architecture.md`.

Complete when the proposed structure addresses a stated user task, its alternatives and recovery remain findable, and a realistic task can verify the choice.
# Interaction principles: task lookup

Select only principles that help with the current task. They are advisory evaluation lenses, not a checklist or evidence that an interface is usable. Each record gives scope, caveats, verification, and a source section; see `../../rules/evidence.md` for evidence limits. Data is in `../../data/principles/`; local source extracts are not part of the corpus.

## Platform guidance lookup

Use the [platform routing guide](../platforms.md) for the compact selection workflow. Choose by rendered surface and known framework, not by device OS. These references are scoped advisory guidance; consult only the matching family and relevant records:

- [Apple HIG](apple-hig.md): Apple-native interfaces.
- [Material for Android](material-android.md): Android-native interfaces; distinguish Views and Compose where the record does.
- [Material Web](material-web.md): web projects already using Material Web. Its cited documentation is in maintenance mode and the Android source set is bounded; neither index claims full Material 3 coverage.

For WebViews and hybrid apps, split native host chrome from rendered web content. Generic web still follows project conventions and applicable accessibility requirements without opting into Material. Linux, Windows, and TUI do not imply an Apple or Android family. Principles are advisory within their cited scope and exceptions; they do not override project requirements or scoped WCAG obligations. See `../../rules/routing.md` for routing and conflict handling.

## Find a family

- **Choices and prioritization:** `../../data/principles/laws-of-ux.json` — `choice-overload`, `hicks-law`, `serial-position-effect`, `pareto-principle`; `cognitive-bias` when reviewing defaults, framing, or ordering; Nielsen `nielsen-8-aesthetic-and-minimalist-design` when deciding what belongs on a view.
- **Labels, expectations, and consistency:** laws `jakobs-law`, `mental-model`, `law-of-similarity`; `../../data/principles/nielsen.json` — `nielsen-2-match-between-system-and-real-world`, `nielsen-4-consistency-and-standards`; `../../data/principles/shneiderman.json` — `shneiderman-1-strive-for-consistency`.
- **Grouping and scanability:** laws `chunking`, `law-of-common-region`, `law-of-proximity`, `law-of-prägnanz`, `law-of-uniform-connectedness`.
- **Targets and attention:** laws `fitts-law`, `selective-attention`, `von-restorff-effect`.
- **Feedback, progress, and completion:** laws `doherty-threshold`, `goal-gradient-effect`, `peak-end-rule`, `zeigarnik-effect`; `../../data/principles/nielsen.json` — `nielsen-1-visibility-of-system-status`; `../../data/principles/shneiderman.json` — `shneiderman-3-offer-informative-feedback`, `shneiderman-4-design-dialogs-to-yield-closure`.
- **Errors and recovery:** laws `postels-law`; `../../data/principles/nielsen.json` — `nielsen-5-error-prevention`, `nielsen-9-help-users-recognize-diagnose-and-recover-from-errors`; `../../data/principles/shneiderman.json` — `shneiderman-5-prevent-errors`, `shneiderman-6-permit-easy-reversal-of-actions`.
- **Memory and learning:** laws `cognitive-load`, `millers-law`, `working-memory`, `paradox-of-the-active-user`; `../../data/principles/nielsen.json` — `nielsen-6-recognition-rather-than-recall`, `nielsen-10-help-and-documentation`; `../../data/principles/shneiderman.json` — `shneiderman-8-reduce-short-term-memory-load`.
- **Efficiency, complexity, inclusion, and control:** laws `flow`, `occams-razor`, `parkinsons-law`, `teslers-law`; `../../data/principles/nielsen.json` — `nielsen-3-user-control-and-freedom`, `nielsen-7-flexibility-and-efficiency-of-use`; `../../data/principles/shneiderman.json` — `shneiderman-2-seek-universal-usability`, `shneiderman-7-keep-users-in-control`.
- **Visual first impressions vs task success:** `../../data/principles/laws-of-ux.json` — `aesthetic-usability-effect`; assess appearance ratings separately from task completion and errors.
- **Decision outcomes:** `../../data/principles/laws-of-ux.json` — `cognitive-bias`; inspect defaults, framing, and ordering, and validate how users interpret consequential options.

## Web accessibility lookup

- [Web accessibility workflow](../accessibility.md) covers WCAG scope and separate automated, keyboard, assistive-technology, pointer/touch, and visual checks.
- **WCAG task → criterion:** [perceivable](wcag-perceivable.md), [operable](wcag-operable.md), [understandable](wcag-understandable.md), [robust](wcag-robust.md); each index groups every ID from its corresponding `../../data/principles/wcag-*.json`.
- **Custom web interaction → APG pattern:** [pattern task lookup](apg-patterns.md), records in `../../data/principles/apg-patterns.json`.
- **Web ARIA implementation practice:** [APG practice lookup](apg-practices.md), records in `../../data/principles/apg-practices.json`.
- **General interaction question:** continue with `../../data/principles/interaction.json` via [interaction reference](../interaction.md). WCAG records are scoped normative requirements; APG pattern and practice records are advisory. Check each record's scope and cited source.

## Focused workflow references

Use [information architecture](../information-architecture.md) for hierarchy, grouping, labeling, navigation, or disclosure decisions.

Use [prototyping](../prototyping.md) when choosing prototype fidelity, scope, tasks, or observable evidence for a concrete decision.

Use [evaluation](../evaluation.md) to choose an inspection or study method, define evidence and severity, or report findings. It also applies to evaluation-only work; an audit does not authorize artifact changes.


## Research and task analysis

Use [research](../research.md) when unresolved user needs, behavior, or context could change a design decision. Use [task analysis](../task-analysis.md) for a known goal needing decomposition, prerequisites, paths, or observable success; research is not a prerequisite. Load only relevant records from `../../data/principles/research.json` or `../../data/principles/task-analysis.json`. These records are operational advice grounded in cited material, not product findings. Preserve evidence provenance and limits; see `../../rules/evidence.md`.

## Applying competing guidance

- **Fewer options vs discoverability:** `hicks-law` and `choice-overload` support reducing decision burden; Nielsen `nielsen-6-recognition-rather-than-recall` supports keeping relevant choices available. Prefer meaningful grouping, filters, or progressive disclosure only when users can still find and compare alternatives. Check whether task completion improves without hiding needed options.
- **Consistency vs error prevention:** Nielsen `nielsen-4-consistency-and-standards` and Shneiderman `shneiderman-1-strive-for-consistency` favor predictable patterns; Nielsen `nielsen-5-error-prevention` may justify a distinct confirmation for consequential deletion. Keep the exception understandable and test whether users distinguish it without slowing routine actions.
- **Automation vs user control:** laws `teslers-law` and Shneiderman `shneiderman-7-keep-users-in-control` support reducing avoidable effort while retaining user authority. Autofill can save work (`parkinsons-law`), but users should be able to inspect and correct consequential values. Verify both reduced effort and correct recovery.

Use observed task performance and user understanding to resolve these tensions; a principle name alone does not settle a design decision.
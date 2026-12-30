# Platform routing

Choose guidance by the **rendered surface**, then the known framework and input context—not by device OS alone. Keep project requirements and conventions first; consult only applicable references.

## Decision workflow

1. **Identify each rendered surface.** Apple-native UI → [Apple HIG principles](principles/apple-hig.md). Android-native UI → [Material for Android principles](principles/material-android.md), distinguishing Views and Compose wherever a record does. Web content → project conventions and applicable [accessibility guidance](accessibility.md); use [Material Web principles](principles/material-web.md) only if the project already uses Material Web. Use [interaction guidance](interaction.md) for relevant cross-surface task, state, feedback, or recovery questions.
2. **Handle missing or unsupported context.** If the surface or framework is unknown, ask for it when it changes the recommendation; otherwise label guidance conditional and stay with task-level interaction and applicable accessibility requirements. Do not infer Apple or Android guidance from iOS/Android hosting, or from Linux/Windows/TUI. For other native desktop and TUI, follow actual framework and project conventions plus relevant interaction guidance; do not import web ARIA/WCAG semantics.
3. **Split hybrids.** Route host chrome and native controls to the host platform; route rendered HTML and web widgets to web guidance. Apply both only to the respective parts of a shared interaction.

## Scope and units

Platform principles are selective, scoped, advisory guidance—not blanket adoption or overrides for project requirements or scoped WCAG obligations. Material Android guidance is bounded by its records and does not claim complete Material 3 coverage. Material Web applies only to projects already using Material Web; its documentation snapshot is in maintenance mode and is not a general Material 3 guide or adoption recommendation. Generic web does not imply Material.

Keep platform measurements in context: Apple points (pt), Android density-independent pixels (dp), and CSS pixels (px) are not one universal target threshold. Evaluate each platform's layout, scaling, framework conventions, and input modalities; do not convert units into a shared size rule.

## Example and verification

For a plan-selection task on native iOS, native Android Compose, and desktop web inside a WebView, decompose the selection goal once. Apply Apple guidance to native iOS controls, Compose-relevant Android records to Android, and web accessibility plus existing web conventions to the WebView; add Material Web only if that web project already uses it. Treat any native WebView host controls separately. Verify selection, comprehension, keyboard/touch or other supported input, errors, and recovery on each surface. Keep WCAG checks scoped to the web content, and compare task outcomes without forcing identical controls or dimensions across platforms.

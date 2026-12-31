# Routing

Use for interface design, implementation, or review across web, mobile, desktop, and TUI. Backend-only work is out of scope. Before HCI depth selection or analysis, resolve Anti Slop mode only when `antislop` appears in the available skill metadata and the work is UI, copy, or code-comment work: follow its installed resolution order exactly, and if unresolved ask its prescribed question and stop, including for read-only work. Otherwise proceed without it and never ask about an uninstalled companion. Preserve project requirements and conventions. Consult only directly relevant guidance; research is conditional, not a prerequisite. For mixed HCI and visual, stack, or craft work, read [cross-plugin workflow](integration.md) before planning. See `../skills/hci-design/SKILL.md` for the compact specialist map.

## Platform selection

- **Native Apple UI:** use [Apple HIG principles](../references/principles/apple-hig.md) only when the platform is an Apple-native product and the cited HIG guidance matches the task. Do not infer Apple-native from iOS alone: an iOS browser or embedded web page remains web content.
- **Native Android UI:** use [Material Android principles](../references/principles/material-android.md) when the surface is Android-native; distinguish Views from Jetpack Compose when guidance is framework-specific.
- **Web UI:** use [Material Web principles](../references/principles/material-web.md) only when Material Web is the actual project/design-system choice. Generic web keeps applicable accessibility guidance and project conventions without defaulting to Material.
- **Hybrid apps / WebViews:** route native chrome and platform controls to the host platform; route rendered HTML and web widgets to web guidance. For shared or crossing interactions, consult both only for the respective parts.
- **Other native desktop / TUI:** do not apply Apple HIG or Android guidance by operating-system guess. Use actual framework/project conventions and relevant general interaction guidance; no platform family is implied for Linux, Windows, or terminal UI.

Platform guidance is selective, scoped and advisory, not blanket adoption. Material Web's referenced documentation is in maintenance mode, and the Android source set is bounded; these references are not a claim of full Material 3 coverage.

## Accessibility and conflicts

For web content, follow `../references/accessibility.md` and its task-based WCAG/APG indexes. Apply WCAG requirements only within the criterion's stated conformance scope; APG patterns and practices are advisory implementation guidance, not additional WCAG requirements. Native and TUI interfaces do not inherit web WCAG or ARIA semantics merely because they share a task. Keep project requirements and platform guidance distinct from normative web obligations. When guidance conflicts, preserve applicable project requirements and scoped WCAG obligations; treat APG and platform guidance as advisory, explain the trade-off, and verify the resulting task with representative users or task evidence where the conflict affects outcomes.

Never convert Apple points, Android dp, and CSS pixels into one universal target threshold. Evaluate each platform's own units, layout behavior, framework conventions, and input modalities.

## Example

A user asks to compare and select a plan on iOS, Android, and desktop web. First identify each rendered surface and existing design system: native iOS → Apple HIG; native Android Compose → Android guidance specific to Compose; web on desktop or inside a WebView → web accessibility and project conventions, plus Material Web only if the product already uses it. Decompose the shared selection task once, then check platform-specific controls, focus/input paths, errors, and completion on each surface. Keep WCAG obligations scoped to web content, and compare observable selection success and recovery rather than forcing identical control sizes across units.
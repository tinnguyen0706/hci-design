# hci-design

Standalone OMP plugin with an HCI design skill for web, mobile, desktop, and TUI interface work. Backend-only work is out of scope.

## Install and invoke

Install this repository at user scope, from Git or from a local checkout:

```sh
omp plugin install --scope user github:tinnguyen0706/hci-design
omp plugin install --scope user <path-to-this-repository>
```

Claude Code loads the same skill files through the bundled `.claude-plugin/plugin.json`, which points at `./skills/`.

The package exposes nine skills: `hci-design` is the model-discoverable router; eight specialists are manually invoked and stay out of initial model discovery. Invoke `hci-design` for general interface work, or a specialist directly when its task matches.

For temporary use without installation, expose all nine skills:

```sh
omp --skill <path-to-this-repository>/skills/hci-design \
  --skill <path-to-this-repository>/skills/hci-research \
  --skill <path-to-this-repository>/skills/hci-task-analysis \
  --skill <path-to-this-repository>/skills/hci-cognition \
  --skill <path-to-this-repository>/skills/hci-information-architecture \
  --skill <path-to-this-repository>/skills/hci-interaction \
  --skill <path-to-this-repository>/skills/hci-prototyping \
  --skill <path-to-this-repository>/skills/hci-accessibility \
  --skill <path-to-this-repository>/skills/hci-evaluation
```

Manual invocation uses `/skill:hci-design`, `/skill:hci-research`, `/skill:hci-task-analysis`, `/skill:hci-cognition`, `/skill:hci-information-architecture`, `/skill:hci-interaction`, `/skill:hci-prototyping`, `/skill:hci-accessibility`, or `/skill:hci-evaluation` when skill commands are enabled. Specialists are available on request, not auto-loaded by the router: read only the relevant `skills/<name>/SKILL.md` and linked reference. Repo-relative links remain readable in installed files. Exact skill URIs, where supported: `skill://hci-research/SKILL.md`, `skill://hci-task-analysis/SKILL.md`, `skill://hci-cognition/SKILL.md`, `skill://hci-information-architecture/SKILL.md`, `skill://hci-interaction/SKILL.md`, `skill://hci-prototyping/SKILL.md`, `skill://hci-accessibility/SKILL.md`, `skill://hci-evaluation/SKILL.md`. To resolve a relative sibling link physically, start from `skills/hci-design/`: `../hci-.../SKILL.md`; references use `../../references/...`.

The package includes all nine skill files plus `rules/`, `references/`, `data/`, and `scripts/*.py`; raw source material is excluded. Local path installs expose repository files directly. No runtime task depends on `sources/`.

## Scope
Use for web, mobile, desktop, and TUI interfaces. Backend-only changes are out of scope. Choose Micro, Standard, Full, or Audit depth by material risk and uncertainty, not code size. Examples: a small visual correction may need only a targeted check; uncertain onboarding behavior may need research; a known multi-step checkout may need task analysis and interaction guidance; an evaluation-only request requires an audit with no changes. See [routing](rules/routing.md) and the [HCI design router](skills/hci-design/SKILL.md).

## Cross-plugin work
HCI remains the task and evaluation owner. For mixed design or implementation work, optional `ui-ux-pro-max` offers visual-system/layout/stack recommendations; optional `antislop` filters craft and delivery. Their use is independent and conditional on OMP metadata, scope, and authorization—not assumed from this plugin. The on-demand [integration workflow](rules/integration.md) covers discovery, mode and audit constraints, safe tool ownership, conflict handling, and deduplicated findings. All nine HCI skills remain usable standalone; invoke a specialist directly when its scope matches.

## Guidance strength

Recommendations are advisory by default. **MUST** marks explicit requirements or clear correctness/accessibility needs; **SHOULD** marks strong recommendations; **MAY** marks optional choices. Do not present a preference as a mandate.

## Sources and provenance

`sources/` is for local source material and is ignored by Git except for its safe `.keep` marker. Source material is not part of the plugin distribution. Do not place source files there if they must be committed or distributed. Every `local_path` in `data/sources.json` is a repository-relative study path under that excluded `sources/` tree, so it is provenance rather than a file the package ships.

When adding future rules or reference pages, keep them focused and record each claim's source and page/section (or stable URL anchor) alongside the claim. Distinguish sourced requirements from recommendations. Do not invent HCI facts, citations, or page provenance; omit unsupported material until a source is available. Follow the [evidence policy](rules/evidence.md) and validate registry and principle data against the schemas in `data/`.

`references/` holds focused, sourced material; `rules/` holds actionable guidance. `data/principles/` contains cited principle records; `references/principles/index.md` is the task lookup hub, including selective links to Apple HIG, Android, and Material Web platform guidance. Choose platform guidance from the rendered surface and known framework; preserve the project design system. Hybrid apps split native chrome from web-rendered content; generic web does not default to Material. Platform principles, including the bounded Android source set and Material Web maintenance-mode docs, are advisory and do not imply full Material 3 coverage.

Web accessibility work starts at `references/accessibility.md` and its WCAG criterion, APG pattern, or APG practice task index. WCAG requirements are normative only within their stated web-content conformance scope; APG guidance is advisory. `data/sources.json` registers source metadata without embedding source text. Its coverage is limited to local indexes and does not change source redistribution rights.

## Local tools

Requires Python 3.9 or newer. Run from the repository root; each script resolves its data relative to its own file.

```sh
python3 scripts/search.py 'destructive action'
python3 scripts/recommend.py --platform web --task checkout --component form
python3 scripts/checklist.py --platform mobile --task authentication
python3 scripts/validate.py
python3 scripts/coverage.py --unused
```

`search.py` accepts a required free-text query; without `--platform` or `--framework`, it searches across all frameworks and preserves exact-ID lookup across the full corpus. Supplying a platform scopes search results: Material Web records require `--platform web --framework material-web`, and Android records explicitly limited to Jetpack Compose (including the Material 3 theme record) require `--platform android --framework compose`. `recommend.py` and `checklist.py` require `--platform` and `--task`; `--component` optionally narrows the task. Platform values:
 `web`, `mobile`, `desktop`, `tui`, `ios`, `ipados`, `android`, `macos`, `watchos`, `visionos`, `tvos`, `physical`. Native platform values also include their general family (`ios`/`ipados`/`android` → mobile, `macos` → desktop); `watchos`, `visionos`, `tvos`, and `physical` match only themselves. Optional `--framework` values are `material-web` (requires `--platform web`) and `compose` (requires `--platform android`);  `--level A|AA|AAA` is web-only and filters WCAG records above that level. `--task` and `--component` are accepted only by `recommend.py` and `checklist.py`. Retrieval commands accept `--limit N` (positive integer, default `5`) and `--json`; JSON emits complete selected records as an array, including `[]` when no matches. `checklist.py --json` adds a `"checklist"` array to each record: its `verification` items in record order, each prefixed `[ ] `, with every other field unchanged. Plain output is empty when nothing matches. Invalid arguments exit with argparse status 2; corpus/read errors go to stderr and retrieval commands exit 1.

`validate.py` checks principle and source registry data against the schemas; `--json` emits `{"ok": ..., "errors": [...]}` and validation errors exit 1. `coverage.py` summarizes registry/citation counts; `--unused` lists unused source IDs and `--json` emits the complete report, including its scope note. It validates before reporting and exits 1 on corpus errors. Coverage describes registry metadata and citations only—not design quality, compliance, source quality, or complete coverage. 

## Offline comparison (source checkout only)

Run these commands from the checkout. The benchmark reads `cases.json` beside the script, even when `--root` points to an unpacked package. It never runs a model or enables skills.

```sh
python3 benchmarks/benchmark.py --case checkout --profile hci
python3 benchmarks/benchmark.py --case backend --profile baseline --json
python3 benchmarks/benchmark.py --case micro --prompt-only
python3 benchmarks/benchmark.py --profile combined --uiux /path/to/ui-ux-pro-max --antislop /path/to/antislop
```

`baseline` includes no skills. `hci` (default) uses `package.json` → `pi.skills`. `uiux` and `antislop` add the named companion to HCI; `combined` adds both. Point each required flag at the skill directory containing its own `SKILL.md`. Use `--help` for all cases. The default case is `checkout`.

Discovery metadata counts UTF-8 bytes of `name: description` plus one LF per visible skill, excluding frontmatter quotes and trailing YAML comments. Skills with `disable-model-invocation: true` contribute no metadata. Keep these three fields on one line each. Use plain text, single quotes with doubled apostrophes, or double quotes with JSON escapes. Quote a literal `>` or `|` at the start of a value. The benchmark rejects YAML block scalars.

Full `SKILL.md` sizes include frontmatter. The report separates available files from one illustrative HCI selection per case. Do not add those overlapping counts. They measure neither actual prompt traffic nor tokens, skill use or answer quality.

For a blind comparison, configure each profile separately. Use the same model, settings, tools and project snapshot in fresh sessions. Give each session only the identical `--prompt-only` output, never the rubric. Save responses and observed skill reads separately. Shuffle responses under anonymous IDs and mask profile clues before grading. For each rubric item, record a verdict with a quote or a specific omission. Mark unrun cases and unavailable profiles explicitly. Reveal profiles after grading and report only observed results.

## Pack the local release candidate

From the checkout, create and inspect the tarball without publishing it. The benchmark and cases stay in the checkout.

```sh
out=$(mktemp -d)
npm pack --offline --ignore-scripts --pack-destination "$out"
tar -xzf "$out/hci-design-0.1.0-rc.2.tgz" -C "$out"
python3 benchmarks/benchmark.py --root "$out/package" --case checkout --json
```

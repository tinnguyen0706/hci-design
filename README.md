# hci-design

Standalone OMP plugin with an HCI design skill for web, mobile, desktop, and TUI interface work. Backend-only work is out of scope.

## Use

Install this local repository at user scope with `omp plugin install --scope user <path-to-this-repository>`, then invoke `hci-design` for interface design, implementation changes, or review. Local path installs support user scope only; `--scope project` is supported for marketplace installs, not local paths. For temporary use without installing, run `omp --skill <path-to-this-repository>/skills/hci-design`.

OMP discovers the skill from `skills/hci-design/SKILL.md` via the `pi.skills` entry in `package.json`. A local path install links the repository, so its local files remain exposed to OMP. Marketplace package installs instead use the package allowlist, which includes the skill and its local guidance but excludes `sources/`.

The skill is a concise router, not a bundled HCI handbook. Start with the user's goals, tasks, context, and constraints. For uncertain user/context questions, open `references/research.md`; for a known task needing goal decomposition or path analysis, open `references/task-analysis.md` independently. These guides provide procedures, templates, and explicitly hypothetical examples, not findings about the current product. Open other rules and references only when directly relevant. Optional `ui-ux-pro-max` and `antislop` guidance can be used independently; neither is required.

## Guidance strength

Recommendations are advisory by default. **MUST** marks explicit requirements or clear correctness/accessibility needs; **SHOULD** marks strong recommendations; **MAY** marks optional choices. Do not present a preference as a mandate.

## Sources and provenance

`sources/` is for local source material and is ignored by Git except for its safe `.keep` marker. Source material is not part of the plugin distribution. Do not place source files there if they must be committed or distributed.

When adding future rules or reference pages, keep them focused and record each claim's source and page/section (or stable URL anchor) alongside the claim. Distinguish sourced requirements from recommendations. Do not invent HCI facts, citations, or page provenance; omit unsupported material until a source is available. Follow the [evidence policy](rules/evidence.md) and validate registry and principle data against the schemas in `data/`.

`references/` holds focused, sourced material; `rules/` holds actionable guidance. `data/principles/` contains cited principle records; `references/principles/index.md` is the task lookup hub, including selective links to Apple HIG, Android, and Material Web platform guidance. Choose platform guidance from the rendered surface and known framework, not device OS; preserve the project design system and load only relevant guidance. Hybrid apps split native chrome from web-rendered content; generic web does not default to Material. Platform principles, including the bounded Android source set and Material Web's maintenance-mode docs, are advisory and do not imply full Material 3 coverage.

Web accessibility work starts at `references/accessibility.md` and its WCAG criterion, APG pattern, or APG practice task index; WCAG requirements are normative only within their stated web-content conformance scope, while APG guidance is advisory. General interaction lookups remain in `references/interaction.md`. `sources/` is ignored from Git. The packageable `data/sources.json` registry lists distinct source documents without embedding source text; each record carries a stable ID, canonical source URL, title, local path, and evidence type/scope limits. It includes retained PDFs but excludes indexes, metadata, and duplicate Apple JSON payloads. Coverage is bounded by the local indexes: catalog-only book descriptions, historical course lectures, selected platform guidance, WCAG 2.2 as the normative standard, and APG as implementation guidance rather than a standard. The registry does not change source redistribution rights.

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
 `web`, `mobile`, `desktop`, `tui`, `ios`, `ipados`, `android`, `macos`. Native platform values also include their general family (`ios`/`ipados`/`android` → mobile, `macos` → desktop). Optional `--framework` values are `material-web` (requires `--platform web`) and `compose` (requires `--platform android`);  `--level A|AA|AAA` is web-only and filters WCAG records above that level. `--task` and `--component` are accepted only by `recommend.py` and `checklist.py`. Retrieval commands accept `--limit N` (positive integer, default `5`) and `--json`; JSON emits complete selected records as an array, including `[]` when no matches. Plain output is empty when nothing matches. Invalid arguments exit with argparse status 2; corpus/read errors go to stderr and retrieval commands exit 1.

`validate.py` checks principle and source registry data against the schemas; `--json` emits `{"ok": ..., "errors": [...]}` and validation errors exit 1. `coverage.py` summarizes registry/citation counts; `--unused` lists unused source IDs and `--json` emits the complete report, including its scope note. It validates before reporting and exits 1 on corpus errors. Coverage describes registry metadata and citations only—not design quality, compliance, source quality, or complete coverage. 

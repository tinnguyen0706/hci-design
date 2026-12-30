# Evidence policy

Principle records are claims with traceable support, not a catalog of attractive advice. Each record must identify its evidence kind, scope, strength, practical recommendation, exceptions, verification method, and source section. `data/principles.schema.json` defines the exact shape; `data/sources.schema.json` defines the source registry shape.

## Evidence kinds and strength

- `normative_standard`: a formally published standard. `MUST` is reserved for a requirement explicitly stated by that standard and must remain scoped to its applicable conformance context. `SHOULD` and `MAY` retain the standard's stated force where applicable.
- `platform_guideline`: platform-owner guidance, not a cross-platform standard. Do not label it `MUST`.
- `interaction_pattern`: a documented interaction solution or convention, not a universal requirement. Do not label it `MUST`.
- `empirical_model`: an evidence-derived descriptive or predictive model. Do not turn a model into a prescription or label it `MUST`.
- `heuristic`: a practical evaluation aid. It is advisory, not proof of usability and not a `MUST`.
- `design_principle`: a broad design rationale or principle. It is advisory, not a `MUST`.
- `hypothesis`: a tentative proposition that requires validation. It is not established evidence and cannot be a `MUST`.

Strength describes the claim's force, not confidence in its truth. Non-normative records may use `SHOULD` or `MAY`; reserve `MUST` for scoped normative requirements. Where source wording does not establish a force, use advisory strength and explain the recommendation without overstating the source.

## Project obligations and scope

Project-level obligations are separate from source claims. Repository instructions, product requirements, and explicit user constraints can require a design outcome independently; do not attribute those obligations to a standard unless the cited standard actually says so. State the project obligation at the point it applies, and keep the evidence record's kind and citation honest.

Every claim must state `platforms` and `applies_when` precisely enough to prevent advice from being applied outside its context. Record meaningful exceptions rather than presenting conditional guidance as universal. Do not extrapolate between platforms, populations, tasks, or conformance levels without evidence.

## Traceability and evidence limits

Each `sources` entry names a `source_id` from `data/sources.json` and a specific page, section, criterion, or stable URL anchor. The reference must support the claim and its scope, not merely discuss a related topic. IDs must resolve to registry records; schema validation alone cannot establish this cross-file and semantic relationship. Keep registry metadata accurate; never cite an unavailable local file as though it were reviewed.

Do not treat catalog descriptions, search snippets, indexes, or secondary summaries as evidence for claims they do not substantiate. A source being listed in the registry is not evidence that it supports a particular recommendation. Omit unsupported claims or mark genuinely provisional claims as `hypothesis` with an explicit validation path.

## Verification

`verification` states how a practitioner can check application or conformance, including what to inspect or measure. Separate automated checks from manual evaluation: automation can verify only encoded criteria and observable states, not general usability, comprehension, satisfaction, or real-world effectiveness. Name human review, user testing, or field evidence when those are needed. Never imply that an automated check proves a broader outcome.

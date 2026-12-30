# Prototyping

Use an artifact to reduce uncertainty about a concrete design choice, not as a deliverable by default. Start with the decision: “If we learn X, we will choose/change Y.” If no plausible evidence changes a decision, skip the prototype.

## Choose the smallest useful artifact

- **Sketch or paper interaction:** cheap early exploration; useful when structure, content, or broad action flow is the question. It can be interactive with a facilitator simulating responses.
- **Storyboard or linked screens:** communicate sequence, states, and alternatives. State which transitions are simulated; static hotspots can test navigation of the prototype rather than the intended product.
- **Higher-fidelity interactive prototype:** use only when visual detail, timing, input, or feedback is material to the question. Do not imply real backend behavior if it is stubbed.

Treat fidelity as multidimensional: represented feature breadth, look, and feel can differ. Prototype the dimension the decision depends on; omit details that do not affect the evidence. Capture alternatives side by side when the decision is comparative. Narrow options as evidence accumulates rather than polishing one option before testing the choice.

## Plan the evidence

Write down before making/building or evaluating:

- Decision/question and competing options, if any.
- Intended users, context, and realistic task(s); task prompts should describe a goal, not teach the controls.
- What will be observed or compared: successful outcome, action path, errors/recovery, comprehension, or the specific visual/interaction behavior in question.
- Prototype coverage and limitations: missing branches, simulated responses, unavailable timing, backend, accessibility, device or input behavior.
- Decision threshold or rationale for not using one. Thresholds are decision-specific (for example, which observed failure blocks a direction); do not import generic pass rates or scores.

A paper prototype can expose structure and task-flow problems but not reliably establish fine visual quality, target size, real response time, or implementation behavior. A static storyboard may be suitable for discussion, not a claim about task usability. Match conclusions to what the artifact actually represents.

Do not build artifacts, recruit participants, or run sessions without authorization. Without permission, deliver an actionable prototype/evaluation plan and label it as a plan; do not claim evidence was collected.

## Method records

See [prototyping.json](../data/principles/prototyping.json): `prototype-decision-and-fidelity`, `prototype-task-and-limitations`.

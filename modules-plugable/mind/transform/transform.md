# Model transform

This optional face realizes the core [Model](../../../modules/mind/model/model.md) as a **stateless transform** over Contents: an ordered bag of input Contents in, output Contents plus relating edges out (`reply_to`, `event_is`, …). It does not decide *why* those inputs were chosen. Cognitive selection of material belongs to [Mind](../../../modules/mind/mind.md) ([Cognition](../../../modules/mind/cognition/cognition.md), [Attention](../../../modules/mind/attention/attention.md), [Decision Making](../../../modules/mind/decision_making/decision_making.md)) composed with Content, Text, Rule, Modularity, and Graph. [Agency](../../../modules/management/agency/agency.md) may orchestrate need-more expansion and bag-discipline checks around a call; it does not own the meaning of the bag. The transform has no session or chat-role surface of its own. Incomplete work is a first-class output Content (need-more shaped) that owners expand the bag for and re-invoke; it is not a polite chat refusal. Bag identity for a Model call is carried on provenance fields with the authorship User; Contents themselves stay immutable after create.

Model-produced meaning is authored by a **Model as User** (product/family identity). Version and execution path sit on provenance fields beside that User; adaptors and hosts (Cursor, CLI, MCP, …) are never authorship Users. The transform face is [`services/transform/`](../../../modules/mind/model/services/transform/protocol/transform.kh); provenance helpers stay with Content ([provenance](../../../modules/knowledge/content/services/provenance/provenance.md)).

## Locked redesign claims (hub digest)
Ratified on hub `20261116-T070005Z-21344` (digest/design path); restated here so module docs, not only the task plan, hold them:

- Model transform is a **stateless** bag→Contents+edges operation; bag selection is Mind + Content owners; Agency may own need-more expansion and bag-discipline eval as thin orchestration.
- **No model session/chat-role domain** — durable meaning is Content + Timeline + Task + edges.
- **Content is immutable** after create; preparations attach by edges ([preparation](../../../modules/knowledge/content/edges/preparation/preparation.md)).
- **Model User = family**; version and bag ids on provenance fields ([provenance](../../../modules/knowledge/content/services/provenance/provenance.md)).
- **Eval before living faces** — Agency [`bag_discipline_eval`](../../management/agency/services/bag_discipline_eval/bag_discipline_eval.md) / [rule](../../management/agency/rules/eval-before-living-faces/eval-before-living-faces.md).
- Ask kinds under transform; concepts and media in the bag; multi-ask on one datum allowed (SIMD-like, below).

## Ask kinds and bag concepts
Recognition and generation **skill** live in Model weights and adaptors. What the work asks the Model to *do* is named by **transform ask kinds** in [`ask-kind.kh`](../../../modules/mind/model/services/transform/protocol/ask-kind.kh) — Detect, Translate, Transcribe, … — carried as Content in the bag.

**Concepts** the ask applies to — animal, dog, human face, car, a spoken phrase, a layout region — are ordinary Content in the bag, not Model subtypes and not folders under a retired AI umbrella. Media (image bytes, text, voice) is Content's concern; Mind owners decide which Contents belong; Agency does not judge inclusion.

Example: identify a dog in an image → bag holds (1) ask Content `Detect`, (2) concept Content "dog" / "animal", (3) the image Content. The Model supplies recognition skill; this face does not own a `Dog` or `Image` taxonomy tree.

### Multi-ask on one datum (SIMD-like)
One shared datum Content may sit in the bag with **several** ask Contents at once. Example: one CCTV frame plus asks to count humans, identify goods those humans carry, and emit fields for density / heat-map construction. Owners place the frame once and the asks beside it; one transform returns several output Contents (and edges tying each out to its ask and to the shared frame). That is the Memar shape of SIMD: same data lane, many instruction lanes — not N product endpoints and not modality trees. Some asks may finish while others emit need-more; expansion covers only what those need and re-invokes. Whether the Model family fuses the asks in one forward pass is adaptor detail under this contract.

Former compound names from the removed `ai/{image,text,voice}/protocol/dt-type.kh` inventories (e.g. `HumanFaceDetection`) are **not** restored as modality product trees. Each maps to an ask kind in `ask-kind.kh` plus concept Content; the mapping comments there preserve the inventory so removal did not erase it.

This optional transform depends on core [Model](../../../modules/mind/model/model.md) and Content. Agency may call it; Agency does not define its subject.

## Research that shapes this face (landed)
Findings from the Agency/Model redesign research children bind here as constraints on the transform and on what surrounding owners owe the bag — not as ecosystem product names. Full notes stay on those task timelines; here only what this face must keep:

- **Compose over dump** (`20261116-T072132Z-17000`). Iterative retrieve/generate scales where stuffing documents plateaus; lost-in-middle and instruction dilution are selection risks Mind must budget against. Long context and RAG are not interchangeable; parametric RAG (knowledge in weights) is a named opposing school and an open risk for a small-param + large-window bet. Prefer many selected Contents over one prelabeled act dump; keep language competence parametric, org/domain procedures content-only.
- **Tools as Contents** (`20261116-T072138Z-17000`). Tool schemas already enter industry models as prompt contents; loading all tools fails (bloat, wrong selection). Top-k retrieval of service capability Contents (Tool-RAG shape, Memar-native) plus lazy schema disclosure matches Mind compose. Adaptor/MCP is wire, not Model. Wrong retrieval → confident misuse remains a risk; permission filtering maps later to labels/identity.
- **Bag-grounding / leave-aside** (`20261116-T082245Z-1212`, `20261116-T094649Z-15088`). Outputs under support-from-bag; incomplete bags → need-more Content; corpus/PLC bleed leave-aside; compose-loop measured by Agency `bag_discipline_eval` before living faces when Agency orchestrates the call.
- **Prepare-by-edges** (hub design path). Preparations attach on `has_preparation`; vendor prompt cache stays adaptor-side ([preparation](../../../modules/knowledge/content/edges/preparation/preparation.md)).
- **Owned structure over frontier windows** (`20261116-T075429Z-32444`). Competence per activated parameter over owned Contents outranks attaching a large vendor context window; curriculum staging belongs in Model structure work, not in the transform API.

## What this face does not own
- Selecting the bag — Mind + Content/Text/Rule owners. Need-more expansion around a call may be orchestrated by Agency without Agency owning selection meaning.
- Content identity, media facets, preparation artifacts on edges, or Normative References *lists* — Content.
- World/domain concept taxonomies (human, car, dog, …) — Content / the module that owns the subject.
- Vendor APIs and prompt-cache wiring — `memar_adaptor` parts (one-adaptor-bundle). Domain port: `transform(..., call=)` / `ModelCallResult` — injectible bag→completion; no session surface.

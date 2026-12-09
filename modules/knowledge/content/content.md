---
Title: "Content"
Start Date: "2026-07-27"
ID: 495880
---
# Content

## Abstract
This document defines **Content** as a conceptual model — independent of any markup language, authoring syntax, or rendering technology. It originated from a decade-old idea to eliminate CSS-first thinking in UI development ("write semantic HTML, let a Design Language render it"), but through sustained discovery evolved into something broader: a model of how meaning, reference, composition, arrangement, and interaction relate to one another when describing any piece of content, for any consumer (human via GUI/VUI/Braille, or non-human: search engines, AI agents, accessibility tools).

The document does not propose a new markup language. It identifies distinct **concerns** — Semantic Reference, Addressability, Composition, Layout, Theme, Event — that existing languages (HTML, Markdown, XML, JSX) conflate into a single syntax, and defines what each concern *means* without dictating how it is implemented. Implementation of most of these concerns belongs to library and module implementations; the Khayyam modules hosted in this repository are one current realization, alongside consumer projects such as `organization`; this document is concerned with the *concept*, not the *mechanism*.

A central discovery running through the document: much of what appeared at first to require new semantic primitives turned out to already be solved — better — by a proper type system with absolute encapsulation (no unwrapped primitives). What a type system does not reach is content that carries no predefined field to hold its meaning: **unstructured content** — content of any medium, which is a Type like everything else and become independently addressable entities, so what meaning they carry attaches to them as Reference edges rather than as a schema they would have had to be shaped to carry. This is where the [Semantic](#semantic-definition-and-scope) and [Addressability](#addressability) topics concentrate their weight.

**Content identity is immutable after create.** A correction or successor is a new Content (and edges), not an in-place rewrite of the identity's meaning. Derived forms are owned by the domain that produces them: Text tokenization attaches to the Text through the [tokens edge](../text/edges/tokens/tokens.md), not to Content as a second Content. Authorship and bag context for Model-produced Contents sit on provenance fields beside the authorship User ([provenance service](services/provenance/)), not by inventing adaptors as Users.

## Introduction

### Motivation
The originating idea was narrow: developers should not think about CSS while writing markup. Standard, semantic HTML should be sufficient; a pluggable Design Language should handle all visual rendering. Today's frameworks invert this — Bootstrap's `btn btn-primary`, Material's `mdc-button`, React's `<Button variant="contained">` all mix semantic intent with presentational styling in the same syntax. The original goal was closer to what SQL promised for databases but never fully achieved due to vendor fragmentation:

```
Application → Semantic HTML → Design Language (pluggable renderer)
```

Early exploration treated this as an HTML-extension problem: catalog HTML5 elements and ARIA attributes, find the gaps, propose new attributes like `importance="primary"`. This approach was abandoned as a starting point (though HTML/ARIA remain valuable *observational corpus*) for a specific reason: cataloguing existing tags anchors thinking to HTML's historical accretion rather than to the underlying concepts HTML happens to express imperfectly. A recurring pattern emerged instead — `disabled` is not intrinsic to `<button>`, `href`/`src` are not fundamentally different, `role` is not intrinsic to any one element, hyperlink is not intrinsic to `<a>`. Each investigated "primitive" turned out to be a **composition** of something more fundamental, or to belong to a **different concern** than initially assumed (semantic vs. interaction vs. rendering vs. composition).

This document is the outcome of that discovery process, not a continuation of the HTML-extension approach.

### Methodology
Several methodological commitments shaped this document, consistent with the project's general modeling principles:

**Discovery precedes design.** Concepts are extracted by examining real, concrete cases (legacy code the author had written a decade earlier, actual HTML/ARIA usage, actual research literature) before any abstraction is proposed. Multiple early proposals (a six-way `Type/Role/Capability/State/Relation/Rule` matrix; a `Group A–J` HTML attribute catalog) were explicitly rejected as premature projection — borrowed from other domains before being earned through discovery in this one.

**Existing languages are corpus, not authority.** HTML, ARIA, RDF, RDFa, JSON-LD, Markdown, and others are treated as evidence of what problems real systems have historically tried to solve, and how — not as the correct model to extend or emulate. Where existing languages converge on a solution (e.g., "hyperlink" as a concept present across virtually every hypertext system studied), that convergence is treated as a *signal worth investigating*, not as *proof of correctness*.

**Concept precedes implementation mechanism.** Throughout discovery, most concerns that appeared to need a new semantic layer were found to already be properly addressed by a rigorous, strongly-typed capsule language (Khayyam) — provided that language forbids unwrapped primitive types and enforces absolute encapsulation. Where this document defines a concern (e.g., Composition, Layout, Theme, Event), it defines *what the concern means*, and explicitly delegates *how it is mechanically expressed* to host languages and consumer projects.

**A semantic model must not depend on how a human ultimately perceives or interacts with content.** This principle, arrived at through repeated correction of GUI-centric bias (e.g., "Input is Data Entry" — a GUI framing rejected in favor of "Input is a Receive action"), applies uniformly whether the eventual consumer is a sighted GUI user, a voice interface, a Braille display, a search engine, or an AI agent.

**Numeric claims from AI-generated research are qualitative judgments, not measured data**, and are never cited as such in this document. See Documentation — Research → Findings.

---
## Explanation

### What "Content" Means Here, and What This Document Is Not
**Content is a conceptual model, not a syntax.** HTML, Markdown, XML, JSON, and any future authoring language are alternative *representations* of the same underlying model — never the model itself. This document does not attempt to design a better markup language; it attempts to discover the conceptual model that any content language, present or future, should be built upon.

This document's scope is broader than its early working title ("Semantic Interface Architecture") suggested. Through discovery, "Semantic" (in the narrow, linguistic sense of meaning/reference) turned out to be only one of several concerns that content genuinely requires — alongside Composition, Layout/Arrangement, Theme/Rendering-mapping, and Event/reactive propagation. All of these are addressed here, each with the same structure: **what the concern means** is defined in this document; **how it is mechanically realized** is delegated to host languages (chiefly Khayyam) and to consumer projects (chiefly `organization`, an independent project built using Memar's approach, not a component of Memar itself). Silence about a concern here would not be neutral: a reader encountering Layout or Theme with no guidance from this document would default to ecosystem assumptions (CSS, Flexbox, component-based theming) that this project explicitly does not want to inherit uncritically. Acknowledging and bounding each concern — without resolving its implementation — is therefore itself part of this document's job.

### Foundational Principles
- **Discovery precedes design.** Concepts here were extracted from concrete cases, not from committee-style enumeration of a "complete" taxonomy up front.
- **Existing representation languages (HTML, ARIA, Markdown, RDF, RDFa, JSON-LD, and future languages) are observational corpus, not architectural authority.** They inform discovery; they do not define correctness.
- **Semantic is not a serialization format.** A semantic relationship (e.g., "this text references that concept") is equally true whether expressed as an HTML attribute, a JSON-LD block, a graph database edge, or nothing visible at all. The relationship precedes and outlives any particular encoding of it.
- **A semantic model must not depend on the consumer.** The same underlying relationship must remain valid whether the eventual consumer is a sighted human, a screen reader, a voice assistant, a search engine crawler, or an AI agent. If a definition changes depending on consumer type, part of Interaction or Rendering has leaked into the Semantic layer.
- **Concept ≠ Implementation Mechanism.** This document defines what a concern means, why it exists, and where its boundaries lie. It does not define data structures, algorithms, or concrete syntax for realizing that concern — those live in host languages and libraries.

### Semantic: Definition and Scope
Two senses of "semantic" were repeatedly conflated early in discovery and must be kept separate:

- **Linguistic [semantics](https://en.wikipedia.org/wiki/Semantics)** — meaning as studied by linguistics: the relationship between an expression and the concept(s)/object(s) it denotes (the classical *sense* vs. *reference* distinction).
- **What this document needs** — closer to: *information that increases what another system can know about represented content, without modifying the content itself.*

The working definition adopted:

> **Semantic information is information that increases what another system can know about represented content without modifying the content itself.**

This definition deliberately avoids the word "meaning" in favor of "what another system can know" — because the definition must remain valid regardless of which system (renderer, AI, screen reader, search engine) eventually consumes it. Under this definition:

- Declaring a passage's language increases available knowledge without touching the text.
- Marking a passage as a quotation increases available knowledge without touching the text.
- Asserting that a passage references an external concept increases available knowledge without touching the text.

None of these require embedding a tag inside the content stream. This motivates the position developed in [Reference as a Relation, Not a Property](#reference-as-a-relation-not-a-property): semantic relationships are edges in a graph, not properties embedded in markup.

### Reference as a Relation, Not a Property
Nearly every existing markup language treats reference as an *attribute of an element* — `href` on `<a>`, `src` on `<img>`, `[text](url)` in Markdown. This framing was tested against a concrete counter-example: what happens when a single piece of content (e.g., an image) needs *more than one* reference simultaneously (a link to a higher-resolution version, a link to its source, a link to a related product)? Under the attribute model, this forces either multiple ad-hoc attributes or an awkward `Reference` "type" that a node can only hold one of. Neither is satisfactory.

**Conclusion: Reference is a relation (a graph edge), not a property of a type.**

```
Thing ──references──▶ Thing
Thing ──references──▶ Locator
```

A single Thing can carry an unbounded number of reference edges without needing a new "type." This is more consistent with graph modeling generally: identity and relationships are separate concerns, and forcing a node to declare a bounded set of typed attributes for something inherently unbounded (references) reintroduces the same rigidity being avoided elsewhere.

**Reference vs. Locator.** These are distinct and must not be collapsed:

- *Reference* means "this content is related to that content" — a semantic fact.
- *Locator* means "here is a mechanism to retrieve/find the referenced content" — `URL`, `URN`, `ISBN`, `DOI`, a database identifier, etc.

A reference may have zero, one, or several locators (a book referenced by title alone; the same book with an ISBN and several mirror URLs). Conflating the two — as HTML's `href` implicitly does — forces every reference to also be a location, which is not always true or desirable.

**`URI` is preferred over `URL`** as the general locator concept, since it accommodates `URN`-style identifiers (e.g., referencing a book by ISBN without committing to a specific retrieval location) without further extension.

**Hyperlink is not a primitive; it is a composition.** What HTML calls a "hyperlink" is better understood as: a Reference, plus a Locator, plus an **Affordance** (the assertion that a consumer may act on/follow this reference). None of these three, individually, requires a dedicated element or tag. A renderer decides — per modality — how to expose that affordance: underlined blue text, a spoken prompt, a QR code, a footnote number, or no visible cue at all.

**Navigation is not intrinsic to Reference.** `<a href="/article/123">` asserts only "this resource references that resource." That a browser, upon click, changes the visible page is a *behavior the browser chose to attach to that relation* — an Interaction/Rendering-layer decision, not a property of the Reference itself. The same reference relation could instead trigger a tooltip, a sidebar preview, or nothing.

**Navigating, embedding, and executing are one consumer decision, not three kinds of edge.** No field on the edge names which applies: such a field would record a consumer's choice in the Semantic layer, which the [Foundational Principles](#foundational-principles) forbid — a definition that changes with consumer type has Interaction or Rendering leaking into it.

### Lexical Token vs. Sense — Handling Ambiguity
The identity of a word or phrase repeated inside free text, and how its ambiguity (polysemy, homonymy) is handled, is a question about text and is stated in [Text → Lexical tokens and senses](../text/text.md#lexical-tokens-and-senses).

### Addressability
A second, related question surfaced from the same discovery thread: reference edges require *some* identifiable node on each end — but what, exactly, is allowed to be a node? Can a part of a spoken recording be one? A rectangular region of an image? A time range inside a video? A part of a written text?

**Working principle (with an acknowledged flaw):**

> Any part of content that needs to carry an independent relation, property, or rule should become an independently addressable entity.

This was deliberately phrased as **Addressable Entity**, not "Thing," because it remains unresolved whether, in the eventual model, this coincides with the project's general `Thing` primitive or is a distinct concept.

**Khayyam export.** Document and section identity under Addressability is [`Addressable_Entity`](./protocol/addressable-entity.kh): equality of that identity; a filesystem Path does not conform. That type is identity of an addressable material, not a retrieval Locator in the [Reference vs. Locator](#reference-as-a-relation-not-a-property) sense. Other media keep stating their own addresses; consumers that need document/section identity import this export and mint no second material-address type.

**This principle is honestly circular and this document does not resolve the circularity.** One cannot know in advance that a fragment "needs" a relation until that need actually arises — but by then, the fragment has often already been produced/stored without independent addressability, making retrofitting costly. The principle explains *after the fact* why a fragment became addressable; it does not tell an author, *in advance*, which fragments to make addressable. An alternative framing worth pursuing in future work: instead of asking "what might need a relation," ask "what units are *naturally* independently referenced within a given medium's own conventions" (a word, a sentence, an image region, a video timestamp) — an observable, empirical question rather than a predictive one.

**Addressability is recursive and applies to content of any medium.** The same reasoning that motivates addressing a part of a recording applies unchanged to addressing a Widget inside a Page (deep-linking to a specific dialog; a comment that targets one specific component, not the whole page; a partial-page refresh). This suggests Addressability is a **general primitive shared between unstructured content and Composition**, not two separate concepts that happen to look similar — see [Composition](#composition) and [Multi-Instance and Addressable Runtime Identity](#multi-instance-and-addressable-runtime-identity) for the composition-side consequences.

**Each medium states its own address.** The address of a part is meaningful only against one immutable value and differs by medium (a range of a written text in a stated unit, a region of an image, a time range of audio or video); a domain that needs it introduces its own protocol and abstraction for it, and a shared one is kept only if it states a requirement common to all (see Text → Handoff).

**Unstructured media are covered by this same primitive rather than by one of their own.** An image region or a video time range that needs to carry an independent relation becomes an independently addressable entity, and meaning attaches to it as Reference edges exactly as it does to a span of free text.

**Automatic discovery vs. explicit assertion are distinct and must not be conflated.** A system inferring "this paragraph likely mentions a person" (automated semantic discovery, with confidence, possibly wrong, possibly using a more precise boundary — a dotted outline around a face rather than a bounding box) is architecturally different from a human explicitly asserting "this exact span refers to this exact concept." Both are legitimate, and a model should be able to hold both simultaneously about the same content without one overwriting the other — but they are not the same kind of fact and should not be represented identically.

### Composition
Content is rarely atomic. A product listing contains a title, price, image, and an action; an invoice contains line items; a paragraph may itself be composed of sentences carrying independent semantic weight. The relation "this Thing contains/consists-of these Things" is real, necessary, and unavoidable — the question is how it should be modeled.

**Composition is real semantic information about Content, but its concrete mechanics are not defined by this document.** `contains` and `refers-to` are the same kind of edge playing different roles — both are ordinary edges, and what separates them is what the edge asserts: a reference is a pointer the referencing node depends on but does not own, while ownership binds the referenced node's lifecycle to the owning one ([Modeling → Edge Types and Their Traditional Counterparts](../../../modules/mind/modeling/modeling.md#edge-types-and-their-traditional-counterparts)). Ownership therefore needs no primitive of its own; what it adds is obligations, not a different kind of edge. Where Composition is expressed for a well-typed structure (a form, a widget, a domain aggregate), it is fully — and better — expressed in a host language's type/capsule system (e.g., Khayyam), where fields carry real types (`Price`, not `string`) and derived values can be guaranteed correct by construction rather than manually kept in sync across multiple call sites. A concrete legacy example examined during discovery showed exactly the failure mode this avoids: four separate code paths each manually incrementing/decrementing the same running totals, with no single source of truth — a class of bug that a proper Aggregate/derived-property model eliminates by construction.

**A critical distinction discovered during this analysis: Composition appears in at least two structurally different graphs, and conflating them is a specific, observed failure mode.**

- **Aggregate composition** — the domain-consistency boundary. Example: an `Invoice` and its `LineItems`, where totals must remain correct. This graph has business-rule obligations (consistency, transactional integrity) and belongs entirely to the type/capsule system.
- **Presentation composition** — how a given Aggregate is arranged for a particular consumer (a GUI widget tree, a printed layout, a spoken reading order). This graph has no domain-consistency obligation of its own — an "increase quantity" button in a presentation tree has no counterpart node in the domain model at all; it exists purely to let a consumer act upon the Aggregate.

Both are legitimate uses of a general "contains" relation, but **they are not the same graph and must not be collapsed into one.** The observed failure mode (a single `<table>` element simultaneously carrying structural nesting, domain data, and display styling) is precisely what results from collapsing them.

**Implementation note:** The concrete mechanics of expressing composition — how a capsule declares its parts, how instances are constructed, how consistency is enforced — belong to the host language's type/capability system (Khayyam), not to this document.

### Layout / Spatial and Sequential Arrangement
Once multiple Things are composed together, Composition alone does not answer a further, distinct question: in what **arrangement** do the parts relate to one another, for a given consumer? Side-by-side or stacked? In what order does a screen reader visit them? What happens when available space changes — narrow phone, wide monitor, or no visual space at all in a voice-only context?

**Why this is a genuinely distinct concern from Composition, not a sub-case of it:** Composition answers "what is part of what" — a fact that stays true regardless of consumer. Layout answers "how are these parts related *spatially or sequentially*, for *this* consumer" — an answer that legitimately changes per rendering context, per device, per modality, and even per era of design practice.

That last point has architectural weight. Layout methodology is one of the fastest-moving areas of interface design: table-based layout gave way to floats, which gave way to Flexbox, which was found insufficient for certain problems and supplemented (not replaced) by Grid — and further approaches will likely follow. This history is presented here purely as evidence of a fast-evolving space, not as a recommendation of any specific algorithm; a framework that locked in one specific layout model at the architectural level would both go stale within a few years and be presumptuously narrow today, since GUI arrangement is only one of the modalities this project cares about — VUI reading order, Braille sequencing, and spatial arrangement in AR/VR are equally legitimate arrangement problems, each with different rules entirely, none of which reduce cleanly to a 2D box model.

XML/HTML-family markup conflates all three of Role (`<button>`), Composition (nested children), and Layout (document order = default visual order) into a single syntax by construction — even with zero CSS, the mere order of tags in a document implies a default top-to-bottom, left-to-right arrangement. This is precisely the conflation this project set out to avoid, and precisely why "document order" cannot be trusted as an implicit arrangement signal once VUI, Braille, or AR/VR consumers are taken seriously: reading order for a screen reader is not necessarily the same as visual arrangement order.

What can be stated today without over-committing to a specific solution:

- Whatever "arrangement" turns out to be, it is a relation **between siblings within a Composition**, not a property of a single node in isolation — tentatively suggesting it belongs to the same relational family as `contains`, rather than being an attribute like a role or a state.
- Arrangement is consumer-dependent in a way Composition is not: the same composed structure legitimately requires multiple, simultaneously valid arrangements (a phone layout and a desktop layout are not two different Compositions of the same content — they are two arrangements of one Composition).
- Whether this project needs *any* shared, rendering-agnostic arrangement vocabulary (even something minimal and algorithm-agnostic, e.g., "these siblings form an ordered sequence" vs. "these siblings form an unordered set," without specifying how that sequence is physically rendered) — or whether arrangement should be left entirely to each Design Language/Renderer with zero shared vocabulary — is genuinely unresolved.

**Implementation note:** Any concrete arrangement vocabulary is expected to live in renderer and library modules, potentially beginning in a local module such as the Khayyam modules in this repository or in consumer projects such as `organization`, and may migrate into shared architecture only once real usage justifies a stable abstraction — not before.

### Theme / Role-to-Rendering Mapping
Separate from spatial arrangement is the question of how a given semantic Role is rendered in isolation — what a "primary action" looks like, sounds like, or feels like. This concern's shape is more settled than Layout's, though still not resolved in detail.

If composed nodes carry a Role (e.g., `PrimaryAction`, `DestructiveAction`, `Heading`), a Design Language can define a one-time mapping from Role to concrete rendering — analogous to how a browser's default stylesheet maps HTML tag names to default styles, except here the mapping is explicit and pluggable rather than implicit and singular to one engine. This is the mechanism through which the original motivating idea (see [Motivation](#motivation)) is realized: the same semantic markup renders as a Material raised button, a Fluent filled button, or a spoken confirmation prompt, purely by swapping the active Role→Rendering mapping.

**User freedom is intrinsic to this concept, not an add-on.** A Theme is simply another Role→Rendering mapping, authored by whoever wants one, without requiring changes to the semantic/composition model itself. This directly addresses a gap the author identified in the current web ecosystem: no widely-adopted framework cleanly supports arbitrary user-authored themes precisely because Role and Rendering are rarely factored apart in the first place — instead, styling is scattered as classes with weak semantic weight (a pattern the author's own decade-old `button.css` prototype also fell into, despite good intentions).

Naming conventions for Roles, how mappings are registered, and how conflicts between overlapping mappings are resolved all remain open — but the *shape* of the answer (Role as the stable interface, mapping as the replaceable implementation) is comparatively settled relative to Layout.

#### Where Theme's Authority Ends
The relationship between [Layout](#layout--spatial-and-sequential-arrangement) and Theme is genuinely unresolved, and this document does not claim otherwise. In much of the existing ecosystem, Layout is informally treated as a sub-concern of Theme — a Theme "includes" spacing and arrangement rules alongside color and typography. But this framing does not survive scrutiny once non-web platforms are examined: on Android, for instance, a **Theme** governs visual styling, but a separate concept, the **Launcher**, enforces structural decisions (which surfaces exist, how the home screen and app drawer are organized, what can and cannot be rearranged by the user) that a Theme alone does not control and cannot override. This demonstrates that "everything visual/structural is Theme" is not a universal truth — it is one platform's particular choice about where to draw a boundary, and a different platform draws it differently.

This project does not yet have a settled answer to where the Theme/Layout boundary should sit, or whether a third concept (analogous to a Launcher — something that can enforce structural constraints a Theme cannot override) is needed. A further, more radical possibility was raised and is recorded here explicitly rather than resolved: **should the freedom this document grants for user-authored Themes extend even further, to user-authored Page and Widget composition itself** — i.e., should end users (not just Design Language authors) be able to compose their own arrangements of Widgets into Pages, constrained only by what the underlying Semantic Graph exposes, the way a Launcher lets a user rearrange (but not redefine) home-screen content? This is not decided. It is recorded here because it directly affects how much authority a future Theme/Layout document should claim, and premature closure on this question would risk designing Layout/Theme too narrowly.

**Implementation note:** Role naming conventions, mapping registries, and conflict resolution are library/renderer concerns, not defined here.

#### What a Host's Own Mechanism Costs a Realization
A host is not a neutral consumer of a Role and a value. Each has its own rules about how a token may be named, how a position takes its colour, which key a setting is matched by, and whether the answer is computed at all — and a realization designed without those rules learns them the only way one can, by handing a reader a file that looks right and is not. The four below were read out of one host's own source (the editor this project's Khayyam display contract is realized in), are stated as that host's behaviour and as what it costs a realization, and are recorded with the code each was read from in the toolchain's folder (display.handoff.md → What a Host's Own Mechanism Costs a Realization (`bundles/khayyam/display/display.handoff.md#what-a-hosts-own-mechanism-costs-a-realization`)). They are facts about one host, not a taxonomy of hosts, and they claim nothing about any other software.

- **A host holding both a grammar's tokens and a semantic layer's tokens merges them field by field, and the semantic token wins every field it supplies.** Over one line the host walks the grammar's tokens, and across the span a semantic token covers the result is `(grammar & ~mask) | (semantic & mask)` — every field the semantic token supplies wins, every field it does not stands. **What it costs us:** a Role with no resolvable value does not look unstyled; it looks like the grammar's colour, which is a plausible wrong answer rather than a gap, and a Role whose token was discarded is indistinguishable, on screen and in the line, from a token the server never sent.
- **A semantic token's type may not carry a separator.** A host that reaches Roles by selector parses a styling rule's key at its first separator, reads the type before it and the modifiers after it, and requires the type to be found in the token's own hierarchy. **What it costs us:** a type name carrying a separator can never be matched by a rule keyed the same way, and nothing reports it — the token resolves no style and is then discarded by the entry above, so the editor asks for tokens, receives them, and draws the grammar's colours alone.
- **A language-scoped setting and a theme-scoped setting are different axes, and a `[name]` key inside a colour customization is matched against the active theme.** Every key of the setting that looks like `[…]` and holds an object is matched against the active theme's own identifier, and a key that matches no theme contributes nothing. **What it costs us:** this extension contributes its values inside a language-scoped default, so a language key nested inside that block is inert — present in the manifest, matched against no theme, and skipped as a rule. What is left of that axis — the reader who selects no theme — is an open question.
- **Whether a semantic layer is computed at all is decided by a setting whose default hands the decision to the Theme.** **What it costs us:** a realization that satisfies the contract can still be invisible, and visibility follows the reader's theme, so no observation made under one theme settles it.

**The consequence, stated once: the display contract is renderer-independent, every renderer is a realization of it, and a realization is where a host's mechanism is met.** What a language owes its reader — the Roles, and the values a Theme supplies for them — is stated without reference to any renderer, and an editor is one place that contract is shown, not the place it is defined. Where a host's mechanism is incomplete or awkward, as every one of these four is, the translation belongs in the host's own files, in the adapter the realization is, and never in what the contract says: a contract reshaped to fit one host's mechanism becomes a property of that host and leaves every other realization with nothing to satisfy. The toolchain's own documents carry this as a decision and state what it costs its one shipped editor (display.handoff.md → Decisions (`bundles/khayyam/display/display.handoff.md#decisions`), display.md → How a consumer implements it (`bundles/khayyam/display/display.md#how-a-consumer-implements-it`)).

### Event / Reactive Propagation
Multiple independent parts of a composed structure frequently need to react when one part changes — a running total recalculating when a line item changes, a footer updating when a list changes, a sidebar refreshing when a related record updates elsewhere. Manually keeping such derived values synchronized at every call site was identified as a concrete, recurring source of bugs in reviewed legacy code (the same invoice example referenced in [Composition](#composition)).

**This concern is considered resolved in direction, though not yet implemented.** No dedicated Event primitive or vocabulary is defined by this document. The direction that emerged is both narrower and more general at once: **any capsule that adopts a general Observable/Dispatchable capability becomes a valid event source** — request/response interaction with a service is simply one possible dispatchable action among others, not a special case requiring its own event vocabulary. If a need for a dedicated event abstraction ever arises beyond this, that need itself signals that the underlying service abstractions were modeled incorrectly, and the fix belongs in the modeling of those abstractions, not in a new Event primitive.

**Implementation note:** This concern's mechanics belong entirely to Khayyam's capability system (an `Observable`/`Dispatchable` capability any capsule can adopt), generated by tooling rather than hand-implemented per capsule.

### Type Reference — Where Semantic Meets a Type System
RDFa-style annotation (`property="price"`) attempts to solve a real problem — asserting that a piece of content is an instance of some external, well-defined concept — but does so by conflating two separate acts that must be kept apart:

1. **This node refers to an externally-defined concept** (a Reference/edge, as in [Reference as a Relation, Not a Property](#reference-as-a-relation-not-a-property)).
2. **What that concept's structure is** (a Type Definition — fields, constraints, validation) — which belongs to a domain model, not to the content layer.

Carried into this project's terms: a content node carries a `refers-to-type` edge to a Type Definition (e.g., `Price`), and that Type's full structure — currency handling, validation, formatting — is defined exactly once, in Khayyam, in the consuming domain model. The content layer never repeats or re-derives that structure. This directly resolves a concrete legacy problem examined during discovery: a decade-old template (`<ins title="Payable price" property="price" content="${p.PayablePrice}">${p.PayablePrice}</ins>`) that scattered the same value and its associated metadata across four separate places in one tag — a template maintenance hazard that a Compiler-mediated separation (Authoring Model → Semantic Graph → rendered outputs, see [Authoring Syntax vs. Semantic Graph](#authoring-syntax-vs-semantic-graph)) removes structurally rather than through developer discipline.

**Architecture defines the mechanism of reference; it does not define a default vocabulary.** What must be standardized is only the `refers-to-type` edge itself — the capability for any node to reference a Type Definition. What Types exist (`Price`, `Currency`, `Person`, `Password`), what fields they carry, and what constraints they enforce are left entirely to consuming projects such as `organization`, whose modeling choices may legitimately diverge from external vocabularies (e.g., modeling `Password` as a kind of connection-token rather than following schema.org's or any other external vocabulary's framing). This mirrors how RDF standardizes the triple mechanism without prescribing which predicates exist — that is left to external vocabularies such as schema.org, which sit *above* RDF, not inside it.

**Case study: search-engine structured data.** Investigation into whether shared vocabularies like schema.org remain relevant confirmed they do, and arguably more so as of 2026: entity-disambiguation markup (`SameAs`, `knowsAbout`) has become a high-leverage signal for AI-driven search citation, even as certain rich-result *types* (FAQ, HowTo) have been deprecated by search engines independently of the underlying vocabulary's validity. This volatility is itself evidence for the architectural position taken here: a project's internal model should never be authored *as* a specific external vocabulary, because that vocabulary can change or be deprecated on a timeline outside the project's control. Instead, compatibility with any external vocabulary (schema.org, JSON-LD, or a future replacement) should be produced by an optional, separate **mapping/compiler layer** that translates the internal model outward — the same mechanism already used to render the same internal model to HTML, voice, or Braille (see [Authoring Syntax vs. Semantic Graph](#authoring-syntax-vs-semantic-graph)). schema.org becomes one of several possible *targets* of a Reference edge, never a foundation the internal model is built upon.

The historical migration from RDFa/Microdata (embedded inline in markup) to JSON-LD (a separate `<script>` block) in the SEO industry is worth noting for a different reason: it was driven by tooling convenience, not by architectural superiority, and it reproduces exactly the dual-source-of-truth problem this document rejects (content in one place, its structured-data description in another, requiring manual or semi-manual synchronization). The Compiler-mediated model in [Authoring Syntax vs. Semantic Graph](#authoring-syntax-vs-semantic-graph) avoids this dual-source problem entirely — neither inline annotation nor a separate JSON block is ever hand-authored; both are generated outputs, independently reached from the same underlying Semantic Graph, so synchronization is a compiler property, not a discipline the author must maintain.

### Multi-Instance and Addressable Runtime Identity
A concrete legacy failure examined during discovery: an `invoicePage` implemented as a single global singleton object (`this.invoiceList`), which made it structurally impossible to have two invoices open simultaneously, including across browser tabs that arguably should have stayed synchronized. This is presented as a cautionary case, not as a solved problem.

**Widgets and Pages should support multiple simultaneous instances by default,** the same way any other capsule in a properly-typed language is freely instantiable — singleton behavior, where genuinely needed, should be an explicit design choice at the point of use, never an accidental consequence of how the abstraction happens to be structured.

**Cross-runtime state synchronization (e.g., between browser tabs) is a distinct concern**, belonging to the Platform layer (PersiaOS), not to this document — it is a runtime-synchronization problem, not a content-modeling problem, even though the failure mode that motivated noticing it originated in content-layer code.

**Page as a specialized Widget, not a separate primitive.** Building on the recursive-addressability conclusion in [Addressability](#addressability): if a Widget nested deep inside a Page can, like any addressable fragment of unstructured content, legitimately need an independent address (deep-linking to a specific dialog; a comment targeting one specific sub-component), then the meaningful difference between "Page" and "Widget" is not a difference in *kind* but a difference in **degree of addressability** — a Page is simply a Widget with the additional property of being addressable at the top level (via something resembling a URL). This suggests a simplification: rather than two separate primitives (`Page`, `Widget`), a single primitive (`Widget`, composable and optionally, recursively addressable) may suffice.

### Authoring Syntax vs. Semantic Graph
The syntax an author types is not the Semantic Graph the model operates on; the authoring side (an authoring model compiling to the graph, the cautionary cases, the verbosity of typing) is a question about text and is stated in [Text → Authoring syntax](../text/text.md#authoring-syntax). The graph itself is reached by many independent renderers:

```
                          Semantic Graph
                                │
        ┌───────────┬───────────┼───────────┬───────────┐
        │           │           │           │           │
   reached by   reached by  reached by  reached by  reached by
        ▼           ▼           ▼           ▼           ▼
  GUI Renderer  GUI Renderer  Voice     Braille    SEO Mapper
  (Theme A)     (Theme B)     Renderer  Renderer   (JSON-LD)
```

These two relationships are not symmetric. **Authoring compiles to the Graph** — a many-to-one relationship in the sense that different authoring syntaxes could in principle compile to the same graph shape, but for any single authored document, there is one resulting graph. **The Graph is reached by many independent Renderers** — a one-to-many, fan-out relationship. No single "compilation" produces "the" output; rather, each Renderer (a specific Theme's GUI renderer, a Voice renderer, a Braille renderer, an SEO mapping layer, a programmatic API renderer) independently traverses the same canonical Graph and derives its own representation from it, on its own schedule, without the others being aware of it. This is precisely *why* this layer needs to exist at all: the whole motivation from the [Introduction](#introduction) — one semantic source, many simultaneous renderings — only holds if the Graph is a stable thing multiple independent readers can reach, not a one-shot compilation target that produces a single fixed output.

### "Khayyam-manner" Languages, Not Khayyam-Only
The architectural preference throughout this document for a strongly-typed capsule language should not be read as a hard dependency on Khayyam specifically — the intent is a **class of languages sharing certain properties**, of which Khayyam is the first and most disciplined instance. Dynamic-typed languages can, in principle, approximate this class, and what the friction names is that they approximate rather than state it: their Types exist, as any system's do ([Type → Type vs Implementation Type](../../computer/type/type.md#type-vs-implementation-type)), and none of them is written down in their source. But the two properties that matter cannot be abandoned without losing the benefits this document relies on throughout:

- **No unwrapped primitive types** flowing through the system without a meaningful, named Type wrapping them (the direct lesson behind Khayyam's own elimination of bare primitives).
- **Absolute encapsulation** — no accidental exposure of internal structure that would let a caller bypass a Type's own invariants.

### Structural Notation Within an Authoring Syntax Itself
Whether the structural notation of an authoring format is itself embedded semantic tagging is a question about text, and its two positions are stated in [Text → Structural notation within an authoring syntax](../text/text.md#structural-notation-within-an-authoring-syntax). The passages below stay here until they are split to the documents the owner named.

#### Concrete Evidence: Tree/Graph Notation in This Very Document
A self-referential piece of evidence bears directly on the Position A/B question above, and was noticed only by examining this document's own authoring habits rather than any external system.

Throughout this document (in [Reference as a Relation, Not a Property](#reference-as-a-relation-not-a-property), [Composition](#composition), [Authoring Syntax vs. Semantic Graph](#authoring-syntax-vs-semantic-graph), and elsewhere), tree and graph structures are represented using spatially-arranged ASCII notation:

```
Thing ──references──▶ Thing
```

or

```
Semantic Graph
        │
   ┌────┼────┐
   ▼    ▼    ▼
Renderer Renderer Renderer
```

This notation relies on **two-dimensional spatial arrangement** — indentation depth, vertical alignment of branches, the horizontal position of an arrow — to encode structural and semantic information: which node is a child of which, which edges originate from which source, sibling ordering. This is, without qualification, a **visual/GUI convention**, no different in kind from a Flexbox layout: it assumes a reader capable of parsing two-dimensional spatial relationships on a rendered page or screen.

This matters as direct evidence for Position B, not merely a hypothetical concern: a screen reader, a Braille display, or a plain sequential token stream (the kind an AI language model actually consumes, character by character, with no privileged access to two-dimensional layout) cannot recover the same structural information from this notation without either (a) a GUI-style rendering step that reintroduces exactly the visual dependency this document argues against, or (b) treating the whitespace/indentation/arrow characters themselves as implicit structural markers requiring special-cased parsing — which is exactly the "inline structural notation instead of an external edge" problem Position B describes, just at the diagram level rather than the Markdown-heading level. In other words: **at least for tree/graph diagrams, Position B is not merely plausible — it is directly demonstrable**, because the author and both AI participants writing this very document have been unable to avoid GUI-shaped notation even while explicitly arguing against GUI-centric modeling elsewhere in the same document. This is a stronger form of evidence than the Markdown-heading case, which remains debatable; this one is self-evident from the document's own text.

This also reframes a claim commonly made about Markdown's own design goal — that it was created specifically to remain meaningful even without rendering, as plain text. That goal, examined against this evidence, is itself GUI-adjacent rather than GUI-neutral: "readable as plain text" implicitly assumes a *sighted* reader scanning a monospaced grid, for whom indentation and alignment are legible structural cues. It does not extend to a non-visual consumer (a screen reader reading character-by-character, a Braille display without spatial layout, or a language model without privileged access to a rendered grid) for whom the same whitespace carries no reliable structural signal at all. "Meaningful unrendered" and "meaningful without any visual/spatial parsing whatsoever" are not the same claim, and Markdown — like the diagrams in this very document — only satisfies the first.

The same evidence carries a second consequence, and it is about checking rather than reading. Notation whose structure a reader recovers by eye is also notation whose errors a reader cannot see: a sentence that misstates a relationship is checked by reading the sentence against what its writer meant, while a diagram that misplaces an edge is checked by looking at the diagram, and the eye supplies the very structure whose correctness is in question. A diagram is therefore a claim of lower inspectability than the prose stating the same claim, and the asymmetry holds for every consumer alike — a sighted reader, a screen reader, and a language model each fail to notice a wrong edge in the same way, because each trusts the rendering it can see. A generated diagram carries the asymmetry twice over: it holds the generator's reading of the subject and the generator's rendering of that reading in one artifact, and it offers its reader no cue about which of the two to check. What makes a diagram worth producing — that a shape is grasped faster than a sentence is read — is the same property that makes it unsafe to govern by, which is why a Renderer may draw one and a governing document may not.

That asymmetry says what such a rendering may be used for, and the answer is not nothing. A generated diagram is a **comparator, not a substitute**. It earns a reader's trust at the moment it disagrees with a reading that reader already holds, because a disagreement is the one thing a rendering can show that prose cannot; it locates the difference, and locating it is what sends the reader back to the subject. The moment the diagram agrees, it stops testing anything: a reader who already holds a reading has it confirmed rather than examined, and a reader who never formed one has been handed the generator's reading of the subject in the belief that it is the subject's. The rendering is therefore worth producing and worth reading, and what it may never become is the material a later reader is given — a rendering promoted into the record is not a clearer statement of the model but a second source of it, and the promotion is silent, because the promoted text reads like the project's own knowledge from the position where the project's own knowledge sits.

What makes such a rendering legitimate rather than malformed is that it names its reader. A Facet is defined by the reader's relationship to its content ([Documentation → Facet](../../../modules-plugable/knowledge/documentation/documentation/documentation.md#facet)), and a rendering is classifiable the same way: a diagram produced so that a person can see at a glance whether a plan took the right path is a well-formed artifact of the human-oversight class, and it stops being well-formed at the moment some later reader is expected to recover the model from it. The medium is not neutral in what it carries ([Cognition → A Conversation as Two Cognitive Systems Connected Through a Medium](../../../modules/mind/cognition/cognition.md#a-conversation-as-two-cognitive-systems-connected-through-a-medium)), and a notation chosen because a human eye reads it quickly is not thereby a notation a token stream reads at all — that is a property of the artifact's declared reader, not a defect in the artifact.

This settles only the consequence for renderers. The broader question above — the appropriate replacement for tree/graph notation in a fully non-visual-neutral Authoring Model — is left open, along with the rest of this topic.

## Proposals and replacement
Status of this section: **Tentative**. It states the owner's rulings of 2026-11-05.

A piece of work may produce many contents, each answered by replies that say what to change. When one of them is finally accepted, it stands in place of the content it was meant to replace. Other tools call this an issue, a branch, a pull request and a merge. Here it is edges already declared between contents, so commits, branches and "the latest of a kind" leave the model. Who may decide is a rights question, who decided is the Request's, and what a text is and how it is searched are Text's.

### The edges
Content declares no edge of its own for a proposal. Three declared edges serve:
- **A proposal** is an ordinary content that replies to the content it would replace, `(proposal)-[:reply_to]->(content)` ([reply](edges/reply/reply.md)), and carries the Status word `Proposed` through Label's `label` edge ([Label](../label/label.md)).
- **Accepting a proposal** is one write of Thing's [supersedes](../../identity/thing/edges/supersedes/supersedes.md), `(proposal)-[:supersedes]->(content)`. A relation several domains need is defined once, and Thing defines this one ([Modeling → A relation several domains need is defined once](../../../modules/mind/modeling/modeling.md#a-relation-several-domains-need-is-defined-once)).
- **The path of changes** of a content is its line of `supersedes` edges, read along their reverse.

### Under change before the change exists
Someone can say they are changing a content before any proposal exists. They do this with the Ownership edge [claimer](../../rights/ownership/edges/claimer/claimer.md), `(content)-[:claimer_is]->(user)`, which means "this user holds the work of this content now". It hangs on the content, and Content adds no edge for it.
- **Who intends to change a content** is the set of its `claimer_is` sides.
- **Who has proposed a change** is the set of contents that reply to it and carry `Proposed`, each with the proposal's `creator`.
- **Who has changed it** is the content that supersedes it.
- **Keeping two writers apart** is not done by the edge. Two `claimer_is` sides on one content are visible to both writers. Whether the second claim is refused is a rule an organization may choose either way ([Kernel Neutrality](../modularity/rules/kernel-neutrality/kernel-neutrality.md#the-rule)), so it is not Content's. The conflict that matters is caught when a proposal is accepted: an acceptance against a content that is no longer current is refused.

A claim is ended (Graph `end_edge`) when the work is given up or its proposal is decided. Ending it is the claimer's act, or the act of the widget that decides the proposal.

### Approval and the current content
Accepting a proposal is one `supersedes` write from the proposal to the content it replies to, done by a party allowed to do it. **At most one `supersedes` enters a content**: the write is refused when the content is already superseded, and the store's compare-and-swap on the content's reverse side makes sure two acceptances can never both succeed. Thing owns the edge and its write; this rule of when a content may take it is Content's ([Supersedes → Policies](../../identity/thing/edges/supersedes/supersedes.md#policies-rules)), and its refusal is [`Content_Error_AlreadySuperseded`](errors/supersedes.kh).

After that, the proposal is the current content wherever the earlier content stood. A content is **current** when nothing supersedes it. The current content reached from any content is found by following the reverse of `supersedes` until there are no more. There is at most one at each step, so the path is a line and never a tree. This read is Content's (Graph `path`), and a module that holds a content reads its current content this way. The module does not have to move its own edge on every change. Whether a module holds its first content by an edge of its own, and how a content is added to a module where none stood before or removed from one, is the module's subject. Both are queued (see [Open decisions](#open-decisions-on-proposals)). No shortcut edge to the current content is kept: it would hold what the line of `supersedes` already derives.

The earlier content stays readable, and so does every proposal. The discussion of each step is the replies to the proposals along it. Nothing is ended or erased to make a replacement. Because every node is connected in the graph, whoever reaches a module's node can walk the whole chain of replacements and replies at no great cost, which a version-control history could not offer.

**Approval of correctness is a different thing from acceptance.** A verdict that a content is correct, given by a reviewer who did not do the work, is a content of kind `approval` ([Documentation — Approval](../../../modules-plugable/knowledge/documentation/approval/approval.md)) together with the Ownership edge [confirmation](../../rights/ownership/edges/confirmation/confirmation.md). It is evidence. Acceptance is the act that makes a proposal current. An organization may require an `approved` verdict before an acceptance. That rule is a choice, held by rights or by the widget that accepts, and Content fixes none of it.

### Who decides
Who decided an acceptance is the Request's: the Request that wrote the `supersedes` edge names who asked it ([Request](../../process/request/request.md)), so the edge carries no decider field. The write does not judge whether the decider is allowed. Who may accept or withdraw a proposal is a question for rights. For example: the owners of the target may accept a proposal. It is queued to rights. The widget that accepts a proposal combines rights' answer with Content's write, because joining another domain's answer is a widget's work ([Widget aggregates](../../computer/ui/rules/widget-aggregates/widget-aggregates.md#the-rule)).

### Several proposals on one content
Contents P1, P2 and P3 may each be meant to replace the same content C, with replies between them asking for changes.
- **Each one replies to C, not to the one before it.** Each proposal replies to the content it would stand in place of, so the target of all three is C, and "what is proposed for C" is one read of the replies to C that carry `Proposed`.
- **The requests for change reply to the proposals.** The reply that asked P1 for a change is `(R1)-[:reply_to]->(P1)`. A reply has no kind of its own beyond the kind label of the content that replies.
- **Only one can be accepted.** When P3 is accepted, C is superseded, so accepting P1 or P2 is refused afterwards. The other open proposals stay as they are and read as **stale**: being stale is read from the target, not stored, and nothing is written on them.

### Relation to replies
- **Only `supersedes` decides which content is current.** A reply is something said about a content, and no reply sets anything aside. A reply that carries `Proposed` becomes current only by the `supersedes` write.
- **The current content of a kind** is the contents of that kind that nothing supersedes.

### What text owns and what content owns
| Concern | Owner |
| --- | --- |
| The value read: the characters, the language, the checks of the bytes | Text ([Text → Model](../text/text.md#model), [Checking text](../text/text.md#checking-text)) |
| Successive values of one text while it is drafted, and the edit that writes them ([Editing a held text](../text/text.md#editing-a-held-text)) | Text |
| Translations, and suggested translations, between texts | Text ([translation](../text/edges/translation/translation.md), [translation suggestion](../text/edges/translation_suggestion/translation_suggestion.md)) |
| Search and likeness over texts | Pluggable text ([Retrieval](../../../modules-plugable/knowledge/text/retrieval/retrieval.md), [Likeness](../../../modules-plugable/knowledge/text/likeness/likeness.md)); kernel [Text](../text/text.md#text-search-and-retrieval) only points |
| Which Text identity a Content refers to | Content (`has_text` relation; [Text relation](edges/text/text.md)) |
| Which content is proposed for which; the rule that at most one `supersedes` enters a content; the current content; the path of changes | Content (this section) |
| The `supersedes` edge itself | Thing |
| Replies, quotes, forwards and attachments between contents | Content |
| The kind of a content, and the Status word `Proposed` | Label |
| Who decided an acceptance | Request |
| Who claims, created or confirmed; who may decide | Rights (Ownership) |

A **version** of a module's content is a content on the line of `supersedes` edges, which is Content's. A **revision** of a text is Text's. Whether a text may still be edited in place once its content has been proposed or replied to is queued to Text. If the text changed after a reply was written, the reply would no longer read the text it answered.

### What leaves the model
| Earlier mechanism | Becomes |
| --- | --- |
| commit, history, log | the line of `supersedes` edges, read backwards |
| branch, pull request | a proposal: a content that replies to its target and carries `Proposed` |
| review comment | a reply to the proposal (`reply_to`) |
| merge | the `supersedes` write |
| merge conflict | an acceptance refused because the target is already superseded |
| "the latest of a kind" | not a read: the current content is the one nothing supersedes |
| "I am working on this file" | `claimer_is` on the content |

### Abstractions
Proposing is a widget's composition of separate calls: `Add_Has_Text` adds the proposal Content's `has_text` relation to an existing Text, `Add_Reply_To` adds its `reply_to` relation to the target Content, and Label's attach service adds `Proposed`. Each call has its own Request and outcome. Accepting is Thing's write of `supersedes` under Content's rule that at most one enters a content. Content's refusal of a second one is [`Content_Error_AlreadySuperseded`](errors/supersedes.kh); Thing's service for the write is Thing's and is owed there. A proposal is rejected or withdrawn by replacing its Status word `Proposed` with `Rejected` or `Withdrawn` through Label's `Label_Replace` (owner, 2026-11-05).

### Considered and not chosen
- **Moving the module's edge on every acceptance.** It needs the module domain to write on every change, which takes a second domain into one decision. The current content is read along `supersedes` instead.
- **A proposal replying to the proposal before it.** This makes the chain P1 → P2 → P3, so a reader has to walk through discussion to find the target. Each proposal replies to the content it would replace instead.

### Open decisions on proposals
1. Who may accept a proposal, and whether a second `claimer_is` on one content is refused. These are queued to rights.
2. **Owner decided 2026-11-29:** Modularity owns Content membership as an explicit graph relation, documented in [Modularity — Content Membership](../../../modules-plugable/knowledge/modularity/content-membership.md). The cardinality, lifecycle, and physical graph/store resolution are still open in that owner's specification.
3. Whether a text is fixed once its content is proposed or replied to. This is queued to Text.

## Checking a node
A check answers whether a node is fit to be kept and read. Content holds a node's labels and edges, so it is the dispatcher: the check of a node asks each domain the node belongs to, and content fixes none of those domains' rules. A domain attaches its check through the relationship content exposes for it, so a project adopts a domain's rules by attaching its check, and a node outside a domain is judged by none of that domain's rules. A finding has a severity, a place and a message; a problem fails the check, and a warning or a hint is printed and not counted. A finding about a set of nodes belongs to the check of the set. What each domain judges, and when a check runs, is stated by the domain: for text, in [Text → Checking text](../text/text.md#checking-text).

- **Until the dispatcher is built** `memar content_check` stays as it is, on files, with the rules where they are written today, and after it is built the dispatcher serves `check --id` over nodes while `check` over a path keeps judging files until the files adapter exists; building the dispatcher moves each rule to the domain that owns it without changing what it reports, and what `--memar-rules` decides becomes whether the documentation domain's check is attached.

Owed: content.check-dispatcher

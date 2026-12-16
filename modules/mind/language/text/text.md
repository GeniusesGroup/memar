# Text
The word text has its origins in [Quintilian](https://en.wikipedia.org/wiki/Quintilian)'s [Institutio Oratoria](https://en.wikipedia.org/wiki/Institutio_Oratoria), with the statement that "after you have chosen your words, they must be weaved together into a fine and delicate fabric", with the Latin for fabric being [textum](https://en.wiktionary.org/wiki/textus#Participle).

Within the field of [literary criticism](https://en.wikipedia.org/wiki/Literary_criticism), "text" also refers to the original information content of a particular piece of writing; that is, the "text" of a work is that primal symbolic arrangement of letters as originally composed, apart from later alterations, deterioration, commentary, translations, paratext, etc.

## Text (literary theory)
In [literary theory, a text](https://en.wikipedia.org/wiki/Text_(literary_theory)) is any object that can be read, literally or figuratively, whether this object is a work of literature, a street sign, an arrangement of buildings on a city block, or styles of clothing. It is a set of signs that is available to be reconstructed by a reader (or observer) if sufficient interpretants are available.[citation needed] This set of signs is considered in terms of the informative message's content, rather than in terms of its physical form or the medium in which it is represented.

## Model
- `Text` — the value a human reads. It is the one kind of value human-readable
  text is written as; every other domain holds a relation to it (a `username`,
  an `email`, a title, a comment body) rather than a copy. `Text` is a `String`,
  and it is the text domain's own value rather than a bare `String` because the
  text is text *for a human in a locale*, not a byte sequence.
- `Field_Text` / `GetText` — the surface a holder of text answers to. The body
  comes from the generator (an `Implements` intent), never hand-written.
- `Field_TextID` / `TextID` — a text's identity. A text is a thing, so its
  identity is a `MemoryAddress`; the text domain does not declare a competing
  identifier. One exact Text value resolves to one stable identity across all
  holders and domains. A spelling difference, including a typo, is a different
  Text value and receives a different identity. Language is related to the Text
  value through `text_language`; it does not create a second identity for the
  same exact value.
- `Text_Model` — what a thing in the text domain's model must be: the thing
  domain's model, a text identity, and text. The `uri` domain composes
  `Text_Model`, which is the shape of the decision above seen from outside: a
  URI is a thing that reads as text.

## Where things live
Read the module by folder, not by opening every file in `protocol/`:

| Folder | Holds |
| --- | --- |
| [`protocol/`](protocol/) | Shared concepts of Text: `Text`, `Field_TextID`, `Field_Text_Scope`, `Field_Text_Holder`, `Text_Holders`, port `Text_Holders_Of_Text`, structure (`Text_Section` / `Text_Item` / `Text_Span` / `Text_Link` and their editable/mutator/observer facets), module-wide codec port (`Text_Codec`), shared value `Text_Version`, and canonical Text record Type identity (`Text_Record_Type` / `Text_Record_Type_Identifier`). Lifecycle notification is not a parallel Event DTO: writers' services expose request/response `EventTarget` faces ([Modularity → Event as a Module Capability](../../../knowledge/modularity/modularity.md#event-as-a-module-capability)) |
| [`services/<name>/protocol/`](services/) | One base service's contract — including `edit-text` (line-ending choice/rule and its edit-only ports), `text-check`, `place-text` (`Text_Place`, `Text_Names`), `text-nodes`, `structure-codec`, `fold-text` (`Text_Fold`, normalize before lex). Never put a `Service` or a one-service value/port in the main `protocol/` ([Protocol folder → Placement test](../../../knowledge/protocol/rules/protocol-folder/protocol-folder.md#placement-test-refuse-the-main-folder)) |
| [`widgets/<name>/services/<name>/protocol/`](widgets/) | Widget-local operations that compose owner services; the Text-owned [`Resolve_Text_Identifier` method](widgets/resolve_text_identifier/services/resolve/protocol/resolve-text-identifier.eng.kh) validates a generic Identifier against Text_Record_Type and returns the same Text_Identifier |
| Pluggable [Terms From Text](/modules-plugable/mind/language/text/likeness/widgets/terms-from-text/terms-from-text.md) | Retrieval surfaces for text likeness, independent of language recognition |
| [`services/*.py`](services/) | Current Python realizations (flat names); new work puts realizations **beside** that service's `protocol/` with the same base name |
| [`errors/`](errors/) | Refusals and failures of this domain |
| [`edges/`](edges/), [`edges-loop/`](edges-loop/) | Graph edges this domain owns |
| [`widgets/`](widgets/), [`ui/`](ui/) | Aggregation for Text's own acts; IR term extraction lives under pluggable likeness ([`Terms_From_Text`](../../../../modules-plugable/mind/language/text/likeness/widgets/terms-from-text/protocol/terms-from-text.kh)), not as Labels |
| Pluggable [Likeness](../../../../modules-plugable/mind/language/text/likeness/likeness.md) / [Retrieval](../../../../modules-plugable/mind/language/text/retrieval/retrieval.md) | Optional; not required to understand kernel Text |

## Editing a held text
Exact-text replacement and whole-value writing are Text-owned acts. [`Replace_Text`](services/edit-text/protocol/edit-text.eng.kh) reads and writes under the Text edit lock and uses the module codec and line-ending rule; [`Write_Text`](services/write-text/protocol/write-text.eng.kh) writes a whole value. Their refusals are in [`errors/edit.kh`](errors/edit.kh).

## Durable storage
A text’s durable value is the character sequence of the `Text` — the bytes of that sequence as the text domain stores them as a memory part. How a Memory parts format embeds those part bytes inside one node body is private to the bound codec and is not Text’s concern. **Escaped JSON** that wraps a long body (the JSON codec’s `$memar.text` object) is **not** Text’s durable form. Memar projects follow [Long Body Not JSON-Escaped](rules/long-body-not-json-escaped/long-body-not-json-escaped.md): bind a Memory parts format that does not force that shape; JSON is not mandatory; [Syllab](../../../computer/codec/syllab/syllab.md) is the intended bind once its Memory parts format exists. For character encoding itself, [Harf](../../../../modules-plugable/mind/language/harf/harf.md) stands alongside `UTF-8` as a BOM-free, script-fair, canonical codec option that prevents presentation-form duplicates and cross-language character pollution from splitting one `Text` value into competing identities.

## Text with style
Text carries style. HTML and CSS are more expressive than Markdown and are what
article text should be written in.

## Locale text
A `Text` is a value used in the human world — a title, a label, a sentence.
The value need not be a unique name for the thing that holds it: many things
may use the same exact Text value and refer to its one stable Text identity.
Spelling differences, including typos, are different Text values. Language and
meaning are relations or interpretations of a Text value; they do not create a
parallel identity for an equal spelling.

## Text Search and retrieval
**Likeness** (ranking texts by kept word signatures) and **retrieval** (words + typed field predicates + bound scoring) are not this kernel module's subject. They are optional pluggable capabilities under [Text (pluggable)](../../../../modules-plugable/mind/language/text/text.md): [Likeness](../../../../modules-plugable/mind/language/text/likeness/likeness.md) and [Retrieval](../../../../modules-plugable/mind/language/text/retrieval/retrieval.md). Kernel Text stays extensible: an organization may omit either or both, use only graph standing among texts, or bind other methods. Identifiers follow [Identifiers Are Memory Addresses](../../../computer/memory/address/rules/identifiers-are-memory-addresses/identifiers-are-memory-addresses.md).

## Articles
- https://en.wikipedia.org/wiki/Linguistics
- https://en.wikipedia.org/wiki/Lexicology
- https://en.wikipedia.org/wiki/Word
- https://en.wikipedia.org/wiki/Lexeme
- https://en.wikipedia.org/wiki/Lexicon
- https://en.wikipedia.org/wiki/Lexical_semantics

## Validation
A `Text` is validated before it is stored, on two counts.

- **Size.** A text may declare a minimum and a maximum length. A text shorter
  than the minimum lacks; a text longer than the maximum overflows. The length
  check belongs to memar's `validators` domain
  ([`ValidateTextLength`](https://github.com/GeniusesGroup/memar)), which owns
  both conditions; the text domain states the requirement, not the check.
- **Characters.** A text may forbid characters that must not appear in it. The
  reason is that a text is rendered into a page: the stored value is a
  candidate for markup that a browser will execute. Reference material for the
  attack surface is the
  [OWASP XSS filter evasion cheatsheet](https://owasp.org/www-community/xss-filter-evasion-cheatsheet)
  and the
  [PortSwigger XSS cheat sheet](https://portswigger.net/web-security/cross-site-scripting/cheat-sheet).
  Two properties of that surface are worth keeping, because they are what a
  naive escaping rule gets wrong: a `script` element inserted through
  `innerHTML` or `insertAdjacentHTML` does not execute, and a template literal
  is not a defence — an `img` carrying an `onload` attribute placed inside one
  still runs.

## Lexical tokens and senses
A word or phrase is a Text value. Its identity is the stable Text identity for that exact spelling; repeated occurrences and holders refer to that identity. A spelling change, including a typo, is a different Text value. There is no second Lexical_Token identity beside Text. Tokenization records occurrences that point to Text identities; it does not create another identity for the lexical value ([Token](edges/tokens/protocol/token.kh)).

Text identity does not settle meaning. A single exact spelling may be used with different senses, and one phrase may provide context for interpreting its component words. The phrase itself has its own Text identity because it is a distinct exact Text value; no token-composition identity is needed to make that true. Any relationship that records a sense or a phrase's semantic composition belongs to the model that owns that meaning, not to a second lexical-string registry declared here.

- **Polysemy** describes related senses sharing a root. "Architecture" may refer to building design or software design; the same Text identity can remain ambiguous until context is considered.
- **Homonymy** describes unrelated senses that share spelling or pronunciation by historical accident, such as Persian "شیر" (lion, water tap, milk). The shared spelling keeps one Text identity; the unrelated meanings remain distinct interpretations.
- **Unresolved meaning is valid.** A title, tag, or isolated word may not provide enough context to choose among senses. No consumer must force one sense, and an unresolved interpretation is not an error.

The distinction between polysemy and homonymy remains useful for interpreting language, but neither case creates another identity for an equal Text value. This section describes the ambiguity; it does not declare a sense relation or an interpretation algorithm.

## Authoring syntax
The syntax an author types is not the model it compiles to. This section was moved here from [Content → Authoring Syntax vs. Semantic Graph](../../../knowledge/content/content.md#authoring-syntax-vs-semantic-graph), which keeps the half about the graph and its renderers.

A cross-cutting concern surfaced repeatedly across the concern topics of [Content](../../../knowledge/content/content.md#explanation): **the syntax an author physically types must not be conflated with the Semantic Graph the model actually operates on.** A recurring architectural shape emerged, but it must be described carefully as two distinct relationships, not one:

```
Authoring Model  (concise, readable, blends free prose with structured data)
        │  compiles to
        ▼
Semantic Graph   (the single, canonical, format-independent model)
```

**A cautionary case examined against the Authoring side of this shape:** Pug/Jade and JSX were investigated as candidate precedents for a compact authoring syntax and found instructive for the opposite reason expected — both correctly identified real problems with HTML (mixing logic and markup harms readability; HTML's tag vocabulary is historically bloated and inconsistent) but "solved" the second problem by *removing all constraints on tag creation*, letting any developer invent any tag freely. This is the exact opposite of this project's direction (reducing an unconstrained vocabulary to a small set of discovered primitives, not replacing one unconstrained vocabulary with an even less constrained one). The conclusion drawn: a workable Authoring Syntax must be compact and readable, but **constrained to the primitives actually discovered through [Content's](../../../knowledge/content/content.md#methodology) process** — not an open invitation to invent arbitrary new tags.

**Type-system verbosity is not, by itself, a reason to abandon strong typing for content templates.** Concern was raised that a verbose, strongly-typed language like Khayyam might make content templates unreadable if used directly and unaided. The resolution reached: this is a solved problem in general-purpose programming (JSX, Vue's Single-File-Component syntax, Terraform's HCL — none of these were adopted because their underlying execution model was incomplete; each exists because writing the underlying API directly, by hand, for every UI/config unit, would be unreadable at scale). The correct response is therefore a dedicated, compact Authoring Syntax that *compiles to* Khayyam graph/capsule calls — not raw Khayyam typed by hand for every template, and not abandonment of Khayyam's typing discipline in favor of an untyped markup language.

Two decade-old legacy examples examined during discovery (`${hamburgerMenuWidget.ConnectedCallback()}` embedded directly in an HTML template; an invoice table row template binding fields such as `${pr.Quiddity.Title}` and `${pr.PayablePrice}` directly into table cells) were read, in retrospect, not as isolated hacks but as symptoms of the author already reaching, a decade prior and without the vocabulary to name it, toward exactly this Composition-as-typed-graph model — treating a Widget as a composable function call rather than a Custom Element, and treating a table row as a typed Composition of `Product Title / Original Price / Payable Price / Quantity / Actions` rather than as an HTML `<table>` structure.

## Structural notation within an authoring syntax
Moved here from [Content → Structural Notation Within an Authoring Syntax Itself](../../../knowledge/content/content.md#structural-notation-within-an-authoring-syntax-itself), per the owner's ruling of 2026-10-24 recorded in the handoff. The diagram passages that follow it there are not moved: they split to other documents.

A question is recorded here precisely because it is unresolved and directly tests the principles established in [Content](../../../knowledge/content/content.md#foundational-principles) against a concrete, everyday case: **is the structural notation of an authoring format itself a form of embedded semantic tagging?**

The concrete trigger: this project's own documentation is authored in Markdown, and Markdown documents in this project also carry a YAML front-matter block for metadata (Title, Status, Start Date, ID — as at the top of [content.md](../../../knowledge/content/content.md)). This means **two separate mechanisms currently coexist for attaching non-prose information to a document**: inline notation within the text stream itself (`#` for headings, `-` for list items, `**bold**` for emphasis) and a separate front-matter block at the top of the file. This is precisely the "two competing places for the same kind of information" problem the Content document has otherwise argued against (the RDFa-vs-JSON-LD case in [Type Reference](../../../knowledge/content/content.md#type-reference--where-semantic-meets-a-type-system)) — except here it appears inside the very format used to write documents like this one, not in a hypothetical external example.

The deeper question this raises: does a Markdown heading marker (`#`) merely delimit where one Text unit ends and another begins (a purely structural fact about the stream, arguably necessary at some level for any serialization to exist at all) — or does it simultaneously **assert semantic information** (this line has `Importance = 1`, this line has the `Role: Heading`) **inline**, in exactly the way [Reference as a Relation, Not a Property](../../../knowledge/content/content.md#reference-as-a-relation-not-a-property) argued a Reference must *not* be embedded as an attribute, and [Type Reference](../../../knowledge/content/content.md#type-reference--where-semantic-meets-a-type-system) argued Type information must *not* be scattered across a template? If `#` is doing the latter, then by the Content document's own logic, that Importance/Role assertion should be an external edge from an addressable Text fragment to a Role/Type — not a character embedded in the text stream itself — and Markdown's heading syntax is a smaller-scale instance of the exact problem this document exists to correct, not an innocent structural convenience.

**This question was not resolved when it was recorded.** Two candidate positions were identified, neither adopted:

- **Position A — Pure delimiter, not semantic.** `#` merely marks a boundary in the raw text stream (equivalent to a paragraph break), and any *interpretation* of what that boundary means (a heading, its importance level) is a separate act performed by a parser producing a `refers-to-type` edge afterward — the character itself carries no semantic weight, only structural segmentation, analogous to how a comma delimits list items in CSV without asserting anything about their meaning.
- **Position B — Implicit semantic tagging.** `#` is functionally indistinguishable from writing `role="heading" importance="1"` inline — it *does* assert a Role, merely with a terser syntax than an explicit attribute, and therefore violates the same principle established for Reference and for Type: information about a Text fragment's role should be an edge external to the fragment, not a character prefixing it in the stream.

The owner's ruling of 2026-10-24 (handoff) that markup is annotation on spans of one plain value takes Position B's model for Text; Position A stays true of an encoding's own delimiters. The owner confirmed on 2026-10-30 that the ruling settles Position B for Text.

If Position B is correct, the implication extends beyond headings to every structural marker in every authoring format examined so far — Markdown's `-`/`*` (list-item role), numbered-list digits (ordinal-position role), `**bold**`/`*italic*` (emphasis role) — each would need to be re-examined as implicit semantic tagging requiring an external edge, not inline notation. This would materially affect the still-unresolved Authoring Syntax question in [Authoring Syntax vs. Semantic Graph](../../../knowledge/content/content.md#authoring-syntax-vs-semantic-graph): a fully consistent Authoring Syntax under Position B could carry **no** inline structural notation at all, only boundaries between minimal, addressable Text units, with every interpretive fact (heading, list-item, emphasis, and beyond) expressed as an edge from those units — a considerably more radical Authoring Model than anything proposed so far.

## Checking text
A check answers whether a node's text is fit to be kept and read. [Content](../../../knowledge/content/content.md#checking-a-node) is the dispatcher: the check of a node asks each domain the node belongs to, and content fixes none of those domains' rules.
- **What this domain judges.** Bytes and encoding: a byte-order mark, invalid UTF-8, the replacement character, the fingerprints of mojibake, mixed line endings and a missing final newline. The other domains a node belongs to judge their own: an authoring syntax the conventions of the syntax a text is written in (for Markdown the blank lines under a heading and the anchors it names), and the documentation domain what a document owes the others (its links and anchors, its normative references, its propagations and its owed marks).
- **When a check runs.** When a text node is written, the one function of the text domain through which a text node is written (a writer above the named-text view `Text_Place`, whose `WriteText` runs no check) runs the checks that decide from the text's bytes alone, those of this domain, as part of the batch that stores it, and invalid text is refused with nothing stored; a content that is not text points to a `blob` node, whose bytes no text check judges; the migration of the old task folders is the one named exception, a legacy mode of the same function that stores a failing text byte for byte with the label `legacy-unchecked`, declared by this module, which the text check reports as a warning and not a problem; the memory contract stays blind to encodings, since it holds bytes under addresses ([Memory → Forms of Retained Data and Access](../../../computer/memory/memory.md#forms-of-retained-data-and-access)). The checks that need other nodes, as a link does, or that a draft may break midway, as a convention may, run as a query: `check --id` for one node, and over a selection of nodes for a set.
- **A node belongs to a domain by a label,** and a text node names the authoring syntax it is written in by a label, the syntax's id; a text with none is judged by this domain alone.

## Structure of a text
A text is read as a structure apart from how any language writes it: sections of a level, items with an optional name and links placed in their value, each node saying which part of the encoded form it was decoded from, with mutators that change a node while the encoding keeps the bytes of the rest. The Khayyam abstractions are the root `Text_Section` (level 0) with its `Text_Item` entries, `Text_Link`, `Text_Span`, and their editable forms in [`protocol/`](protocol/); the services `Text_Nodes`, `Text_Structure_Codec`, and `Text_Place` live under [`services/`](services/) in each service's `protocol/` (Draft). Only a codec says that a section of level 2 is written `##`; a domain that reads a text as a structure, such as the changelog, names no markup symbol. How this structure relates to the ruling that markup is annotation on the spans of one plain value, and to the caution that Text may have no view of the structure of a document, is open: see the handoff.

## Widgets
A text is shown through a widget, and the widget's contract is the same shape
the record domain uses: conditions that say how the widget may render the text,
and services the widget offers.

- Conditions: whether the text overflows the widget it is shown in. The value
  is the same kind of value a CSS `overflow` carries, so the widget and the
  stylesheet cannot disagree about it.
- Services: save, edit, copy the text, open the whole text when it does not fit,
  find the mentions in it, create a link from it, and control whether sensitive
  content in it is shown, hidden, or marked.

## Idea backlog
Review discipline per modules/management/vocabulary-discipline.handoff.md. Nothing below is ratified.

- **Idea**: two levels of index service — user level and global level — must have a strong authorization model. The one proposed solution recorded in the source (both services private, callable only by other services, not by users) "seems not work": a user may change her last choice, e.g. make her content private/public many times in her life, so a static private-to-services stance cannot hold. Still unresolved.
- **Review questions**: GUI/services-layer concern, not a core edge — who enforces visibility for user-level vs global indexes (per-content ACL re-checked per query)? Does the answer live in this module's services or in a pluggable search-analytic capability (no module at that path yet)? Strong authorization expressed as rules (core never knows rule) or service-layer checks?

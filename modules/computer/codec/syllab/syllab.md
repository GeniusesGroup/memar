---
Title: "Syllab"
Labels: Draft
Start Date: 2020-05-10
ID: 441409
---
# Syllab

## Abstract

Syllab is a binary layout and codec contract for known Khayyam Types. It stores each value in one bounded byte buffer with a fixed Stack region and a dynamic Heap region. Generated Type-specific codecs let callers read or write known fields directly from that buffer without first materializing a generic object graph.

## Introduction

### Motivation

A parse-first codec turns bytes into a second, general-purpose object graph before a caller can inspect a field. That work can add allocation, copying, and latency, especially when a caller needs only a few fields. Syllab makes a Type's known layout available to generated accessors so they can reach those fields in place.

This direct access matters when the encoded value is part of a large NVM buffer. The storage owner resolves a key to the record's starting position; Syllab does not define key lookup. From that position, reading one field should not require walking unrelated earlier fields or preparing every nested Type in the record. Syllab keeps fixed field locations discoverable from the known Type layout, so the caller can reach the requested value without constructing an object graph for data it will not use.

### Methodology

A Syllab value is meaningful together with its known Khayyam Type and the generated codec for that Type. The codec defines how that Type's fields occupy bytes; Syllab defines the common buffer, position, length, and validation contracts that let generated code work over those bytes.

## Explanation

### The value layout

One encoded value occupies a bounded byte buffer. The Stack is its fixed-layout region: it holds fixed-size fields and descriptors such as indexes, lengths, counts, or other values needed to locate dynamic data. The Heap holds runtime-sized payload bytes when the Type's codec chooses a dynamic representation. These are distinct, nonoverlapping spans in the same byte-index space. For a value with starting Stack index stackIndex, its Stack span is [stackIndex, stackIndex + StackLength); every dynamic Heap payload span must be disjoint from that span. Stack size is known from the Type layout at code-generation time, while Heap positions and lengths are runtime values.

A Type's codec determines field order, Stack offsets, element stride or count rules, value representation, and byte order. It also determines how an empty value is represented and whether alignment is needed. Syllab does not infer these choices from host-language types.

### Why Stack and Heap are separate

The split keeps the location of each fixed field and descriptor independent of the runtime size of dynamic payloads. The Type definition gives the generator the layout before a value is written. During code generation, it can assign the fixed Stack offsets for the Type and its known nested structure. Runtime payload lengths then affect where payload bytes occupy the Heap, but do not move those Stack offsets.

A generated accessor can therefore seek to a known Stack offset to inspect one field or descriptor in a large buffer. If that descriptor points to dynamic bytes, the accessor reads that descriptor, checks the referenced span, and accesses only the requested payload. It need not read preceding dynamic values to discover where the requested fixed field begins, nor prepare every nested value in sequence. This is the reason for maintaining Stack and Heap as separate layout regions: code generation resolves stable locations once, while runtime-sized data does not change the fixed layout.

The split does not eliminate all interpretation. A reader still interprets the selected field and any descriptor according to that Type's codec, and validation still checks the relevant bounds. Direct access also depends on the Type exposing a known offset: a lookup in an unsorted map can scan its entries, and a variable-length representation may require work defined by its codec.

### Read and write without a generic parse pass

The caller provides the known Type, its generated codec, a bounded source or destination buffer, and the relevant byte positions. A field-specific generated accessor can use the Type's layout to read or write a requested field at its known position. For a dynamic field, it reads the Type-defined index and extent, then checks that the referenced bytes lie within the buffer. The current native generators do not yet emit field-specific accessors; their whole-value behavior is described under Current native generator scope.

This still interprets bytes according to the Type's codec. Syllab's layout does not require a generic parse pass before a field can be accessed, but it does not make field interpretation or validation disappear. Current whole-value DecodeSyllab methods inspect and decode every field. A zero-copy view can avoid copying payload bytes, while still sharing the underlying buffer's lifetime and mutation behavior.

### Positions and lengths

Stack and Heap positions use one absolute byte-index space measured from the start of the buffer. A position may also be the exclusive write cursor one byte past the last written byte. These are logical indexes into a bounded buffer, not machine addresses.

A length counts bytes, while a position identifies a byte boundary. The source Stack position is an explicit argument to CheckSyllab and DecodeSyllab. Destination Stack and Heap positions are explicit arguments to EncodeSyllab. Each codec call uses these supplied positions, so generated Type codec code can be reused across values and locations. A buffer's internal cursor does not determine where CheckSyllab or DecodeSyllab reads, or where EncodeSyllab writes.

At runtime, a value exposing Get__Syllab_Stack and Get__Syllab_Heap is already bound to one backing Computer_Buffer and the Stack and Heap spans for that value. Each getter returns a bounded view over only its region; the two views share the backing bytes and their lifetime and mutation behavior. The getters do not discover a buffer from the most recent EncodeSyllab or DecodeSyllab call and do not change how those codec methods use their explicit buffer and index arguments. The runtime binding must be established by the concrete runtime adapter before the getters are called. The current Computer_Buffer contract has no general zero-copy bounded-view constructor, so this is not yet available on every Buffer implementation.

CheckSyllab validates each dynamic payload against the supplied buffer and the value's Stack span. It does not establish one contiguous Heap extent: valid payload descriptors may point to separated spans, and their enclosing range may cross unrelated bytes or the Stack. A runtime adapter can expose one Heap view only when it has an explicit contiguous extent and verifies that every payload lies within it. Supporting scattered payloads through the Heap getter would require a multi-span or field-level view contract. The wire validation itself does not impose that additional layout restriction.

The caller can ask for Stack length, Heap length, or the total byte length. Stack length includes fixed fields and descriptors. Heap length counts dynamic payload bytes. These lengths let a caller size an output buffer and locate dynamic data. Length queries that combine Whole values propagate resource errors rather than wrapping or hiding a failed computation.

### A small example

Suppose a Type stores a fixed-width kind and count in Stack, followed by a Heap string referenced by an index and a byte length.

The generated reader can inspect the kind or count at its known Stack position without decoding the string. To read the string, it reads the Type-defined index and length, verifies the range, and views those bytes in the same buffer. It does not need to construct unrelated fields first.

The field encodings remain choices of that Type. For example, a Type that stores the integer 0x01020304 as a four-byte little-endian value writes the byte sequence `04 03 02 01`. Another Type can choose another supported representation or byte order. Syllab neither requires little-endian nor selects a byte order for a Type.

### Generated codec companion

A Type selects Syllab through a codec companion generated for its implementation language. In Memar's Khayyam integration, the sibling `<base>.codec.syllab.kh` companion declares the Type-specific codec and the Khayyam generator produces its implementation. A standalone project can use Syllab without Khayyam or other Memar components: its language-native generator writes a sibling `<base>.codec.syllab.<language>` file, such as `.codec.syllab.go`, `.codec.syllab.py`, `.codec.syllab.ts`, or `.codec.syllab.js`. Both routes follow the same Syllab byte-layout contract; they do not require the other route's companion. Developers provide the Type's representation choices to the generator rather than hand-writing a separate encoder and decoder body for every Type.

The generated code follows the Type's choices for its own index and length fields. Different Types may choose different concrete widths and byte orders for storing Whole positions and counts. Syllab places no global width limit or uniform-width requirement on those fields. A Type codec must either represent the positions and lengths it accepts or return an error when a value exceeds its chosen representation; it must not wrap the value. An exclusive terminal cursor may be one greater than the last byte index.

### Current native generator scope

The four native generators currently emit whole-value codec operations. Their `DecodeSyllab` methods first validate the Type's Stack and every dynamic descriptor, then decode every field into the destination value or a newly materialized value. They do not currently emit a field-only getter or setter. The fixed layout makes such access possible without walking preceding fields, but that property is not yet an API provided by these generators. Claims that the current generated API can read an arbitrary single field without checking or decoding the rest of the value would be inaccurate.

The Go generator reads a Go struct declaration and its Syllab field tags. The Python, JavaScript, and TypeScript generators instead receive an explicit TypeSpec describing the fields; they do not verify that specification against the source class, interface, or record declaration. The caller is responsible for keeping that specification aligned with the language-level Type.

Their supported representations also differ. The Go generator accepts selected fixed scalar kinds plus dynamic byte slices and strings. The Python, JavaScript, and TypeScript generators currently accept fixed unsigned fields and dynamic bytes or strings. Python materializes decoded dynamic bytes as `bytes`; JavaScript and TypeScript return copied `Uint8Array` slices; Go aliases the source bytes by default and can be configured to copy them. Thus the contract does not promise identical zero-copy behavior in every language.

The current tests cover representative round-trips, selected field widths and byte orders, span bounds, Stack/Heap overlap, generated companion ownership, and Go generated-code type checking. They do not establish cross-language byte-for-byte compatibility, relative speed or output size, nor benchmark performance. No performance comparison is claimed here.

### Khayyam's reference-oriented route

Khayyam gives Syllab a path to expose a field as a reference into the same backing Computer_Buffer instead of first decoding the field into a separate language value. A fixed numeric field such as an int32 can use its compile-time Stack offset to identify its encoded byte span, just as a dynamic field uses its descriptor to identify Heap bytes. Dereferencing a numeric field still follows that Type's byte order and representation. A reference to encoded bytes is not automatically a native int32 pointer: alignment, host byte order, mutation, and the backing buffer's lifetime must agree before a target can provide that stronger form.

This model can avoid decoding every field into an intermediate object graph; for dynamic values it can also avoid copying payload bytes into separate allocations. A fixed-width numeric value may still need to be loaded and interpreted when the caller uses it. When access stays near other fields in the same buffer, it can improve spatial locality and make cache-line reuse more likely. Cache residency and CPU performance depend on the target, layout, and access pattern; Syllab has no benchmark evidence for a hot-cache speedup yet.

The Khayyam route's reference-based field access is a design advantage over the four native generators described above, which currently decode whole values and return materialized fields. It is not a claim that every other language is inherently unable to alias bytes: their available view and pointer forms differ, and a target still needs an implementation that preserves Syllab's bounds, type, byte-order, and lifetime contracts.

### Validation and direct-access costs

Dynamic references introduce an extra lookup and a range check. Before following them, validation must use checked arithmetic, ensure that every referenced span fits the supplied buffer, and reject any Heap payload span that intersects the value's Stack span. A root Stack-length check alone cannot validate dynamic payload ranges or Stack/Heap separation.

Direct access does not make every operation constant-time. An array with a known stride can be indexed directly; lookup in an unsorted map may scan. A variable-length representation may also require work defined by its Type codec.

### Scope ownership

Syllab owns the shared contract for representing and accessing a known Type's bytes in one bounded buffer. It deliberately does not define schema identity or evolution, schema-version policy, unknown-field preservation, tags or vtables, reflection, compatibility guarantees, or data migration.

A consumer that stores records may put a version field in its own Type and select a codec or migration behavior in its store domain. Syllab only reads and writes the fields that the known Type's codec defines. Those external policy choices do not change the byte-layout contract.

## Changelog

- 2026-12-07: Restored the fixed-offset/code-generation rationale for separating Stack and Heap, including the NVM direct-access use case and its limits. Renamed the main protocol abstraction to Syllab and clarified that Stack positions are call-scoped arguments rather than state of a reusable Type codec. Fresh review confirmed the choice and Buffer role names; it identified follow-up work for per-value length observers and number-domain ownership.
- 2026-12-08: Added one Observer contract for each serialized, Stack, and Heap length; Syllab_Lengths now composes them without defining getters. Syllab_Index composes ElementIndex and Syllab_Length composes NumberOfElement. NumberOfElement.Add returns a type-preserving Whole sum for serialization length, and total/Heap length queries propagate its resource errors. Syllab no longer declares or imports Unsigned. Parser behavior and type safety are not certified.
- 2026-12-10: Removed the unsupported receiver-binding interpretation. CheckSyllab and DecodeSyllab read from their explicit source_Buffer and stackIndex; EncodeSyllab writes to destination_Buffer at its explicit stackIndex and heapIndex. Buffer cursor state does not determine these positions. Runtime Syllab values expose Stack and Heap views only when already bound to one backing Computer_Buffer and their respective spans; the binding is not inferred from a codec call. The general Buffer contract still lacks a zero-copy bounded-view constructor.
- 2026-12-10: The owner ruled that each value's dynamic Heap payload spans must be disjoint from its compile-time-sized Stack span. CheckSyllab validates both buffer bounds and disjointness; generated encoders validate the complete Stack and Heap spans before writing. Independent review confirmed the rule and the runtime view boundary: no-argument view getters operate on a value already bound to one buffer and two bounded spans, while codec calls continue to use explicit buffers and positions.
- 2026-12-11: Final generator audit clarified that current native outputs decode a whole value rather than expose field-only accessors. It also recorded the different TypeSpec inputs and dynamic-byte copy behavior across languages. A separate Buffer review found that the current validation contract permits scattered Heap payloads, so a single Heap view needs an explicitly bound contiguous extent; no universal view was added to Computer_Buffer.

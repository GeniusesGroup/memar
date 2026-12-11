---
Title: "Khayyam Language Gaps"
Labels: Draft
Start Date: 2026-10-01
ID: 497461
---
# Khayyam Language Gaps
## Current Contract Boundary
This is a design analysis, not the language specification. Its intervention drafts are alternative design material, not active requirements. The current Scope contract admits source-unit declarations and nested executable Scope declarations; a declared Scope Type may be named in a Method signature position where the owning Type contract permits it. An organization may impose a narrower placement policy separately from Khayyam grammar. For the current Scope and signature model, read [Khayyam](../../../../modules/computer/khayyam/khayyam.md#scope-declarations), [Type Scope](../../../../modules/math/type-scope/type-scope.md), and [Scope Types in Method Signatures](./sc-in-signature.md).

## Abstract
This document preserves analysis from three modelling sessions that measured the JavaScript target and drafted possible documentation interventions. Those measurements and drafts are historical research, not the current Khayyam specification. In particular, the earlier concern that an Abstraction signature could not name `Scope` is settled by the direct-Type signature contract: `Scope` may be named as an Abstraction, and a declared Scope Type may be supplied where the receiving Method contract admits that type-level argument. Sections I-C, I-E, and I-M record that current boundary. The remaining proposals and corpus measurements below are not endorsements or current requirements; verify their named sources and ownership afresh before acting on them.

## Introduction
### Motivation
The three models discussed in the original sessions were Control Flow, Construction, and Host Interface. Their reported blockers are historical findings from that review, not current status. The signature question that the first two reports tied to scope spelling is now settled: a contract may name the `Scope` Abstraction directly, and scope-bearing calls depend on the receiving Method's accepted type-level arguments. Any remaining blocker in those domains must be established from their current sources and owners; this document does not assert it.

The measurements are not all of the same kind, and treating them as one is the failure this document exists to prevent. Some are claims about the grammar: what may be written where a signature writes a type, whether a body-less method and an empty body are one declaration or two. Some are claims the framework owns: whether deciding to run a body is an operation that can fail, which class of error a halt carries. Some are rules of this toolchain: how a name a body may reach is decided by the tool, not by the language, and the language documents are silent about it correctly. Writing any of the third kind into `modules/computer/khayyam/` would put a claim in a document that has no standing to make it, and that is the most expensive error available here.

### Methodology
The original probe results, line references, and corpus counts were verified against the checkout available to those modelling sessions. This document has not re-run those measurements as a whole. Treat numeric counts and claims about current parser, compiler, target, or consumer behavior as snapshot evidence, not as verified current state. The direct-Type signature statements in I-C, I-E, and I-M were checked against the current language guide; other proposed interventions remain drafts and require their sources, ownership, and consequences to be revalidated before use.

## Explanation
### What this target measured, and what the measurements found
The probes and what each shows are in [`target.md`](./target.md#what-a-compiler-written-in-khayyam-would-need) and the paired handoff; this section records only what bears on the interventions below.

Target probes are implementation evidence, not language rules. Method groups name direct Types, and a Method Type may be supplied where the receiving contract admits that type-level argument. A probe's refusal can depend on its imports or target implementation; this document does not treat an earlier parse result as the current signature contract. Construction, scope execution, assignment, and body-less declarations remain separate questions from how a Method group names its Types.

Two scans over the tree add what the probes do not.

**The language guide distinguishes a body-less declaration from an explicit empty body.** The source guide records that distinction in [Body-bearing and body-less declarations](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations). The JavaScript realization reads a declaration with no block as body-less in [`core/src/parse.ts`](../../core/src/parse.ts) and classifies the owner-dependent implementation form in [`targets/js/src/program.ts`](./src/program.ts). That classification is target behavior; the shared Type Method protocol does not yet define it.

An earlier corpus scan and the Host Interface document disagreed about body-less declarations on concrete capsules. The scan's counts and its interpretation are historical evidence only; this document has not independently reconciled them against the current corpus. They do not establish a current language gap or authorize a source change. The body-bearing/body-less rule and any remaining Host Interface concern must be checked against their present owning documents before use.

### How the interventions are ordered
The ordering below was written for the original research pass and is not a current work plan. The direct-Type treatment of Scope is already stated in I-C, I-E, and I-M; those sections must not be read as pending proposals to add category keywords or relax the Abstraction/Capsule boundary. The other intervention drafts address separate language, protocol, or toolchain questions. Their priority, evidence, and dependencies have not been re-audited here, so no current critical path or completion claim follows from this list.

### The interventions
#### I-A — Which spelling declares a method body-less
**The gap.** [`modules/computer/khayyam/khayyam.md:89`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations) and [`modules/computer/khayyam/khayyam.md`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations) write the body-less form as `{}`, while [`Khayyam`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations) and the parser at [`core/src/parse.ts`](../../core/src/parse.ts) write it as a declaration that ends at its third group, so the language does not say which of the two a body-less method is and the corpus's fifty arithmetic conversions on numeric capsules are classified one way while its three doubtful declarations are classified the other.

**Document and anchor.** [`modules/computer/khayyam/khayyam.md`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations), section **Method** (`#### Method`, under *Type*, anchored at the `Body-less Methods (FFI & Contracts)` bullet) — replacing that bullet's first sentence; and [`modules/computer/khayyam/khayyam.md`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations), section **Body-less Methods (FFI and Contracts)** — replacing its opening sentence. The same sentence appears twice, once in each document's own section for the form, which is why one sentence in each is the whole of the edit.

**Proposed text.** For [`khayyam.md`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations):

```
- **Body-less Methods (FFI & Contracts):** A method is declared body-less when its line ends at the third group. A method whose line ends with `{}` is declared with a body, and an empty body is a body carrying no command. The two are different declarations, and a tool that reads one as the other is wrong rather than lenient. This is legitimately used in two scenarios:
```

For [`Khayyam`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations):

```
A method is declared without a body when nothing follows its third group; `{}` at the end of a declaration is a body, and an empty body is a body carrying no command. Nothing in the grammar makes the two one declaration, and what a body-less declaration asks for is not what an empty one asks for. This is legally used in two scenarios:
```

**Why this text and not a weaker or stronger one.** It makes one claim: a body-less declaration and an empty body are distinguishable, and which spelling is which. It deliberately does not say what a body-less declaration *means* — that is I-B's sentence, and keeping them apart means either can be ruled on without the other. It does not say an empty body is an error, which would be a governance claim [Minimal Legislation](../../../../modules/computer/khayyam/khayyam.md) sends to a rule, nor that an empty body is ever what an author meant. It does not claim the parser is right; it states the language's answer and leaves the parser to follow. The alternative text — ruling that `{}` *is* the body-less form — leaves a declaration with nothing in it unspellable, which is the state [`modules-plugable/computer/ui/gui/initialize.kh:6`](../../../../modules-plugable/computer/ui/gui/initialize.kh) and [`navigator.kh:13,18`](../../../../modules-plugable/computer/ui/gui/navigator.kh) are in today and which three corpus comments already record as doubtful. A weaker text that merely says "the two are different" would leave the fifty conversions unclassified.

**What it would unblock.** [`modules/computer/host-interface/model.md`](../../../../modules/computer/host-interface/model.md)'s finding that a body-less method is indistinguishable from an empty one, which its handoff carries as its second open question and which it calls the concept's "sharpest tooling finding"; the Rule that I-B's enforcement needs, since a rule cannot say what to look for while two spellings are one; and I-K, which is server-only rather than grammar-scope unless this sentence is written first.

**What it would change elsewhere.** A follow-up edit, not a design change, in four places: [`modules-plugable/computer/ui/gui/initialize.kh:8`](../../../../modules-plugable/computer/ui/gui/initialize.kh) and [`navigator.kh:21,23`](../../../../modules-plugable/computer/ui/gui/navigator.kh) carry three `TODO(go-migrate)` comments asking this question and would be retired; [`target.md:55`](./target.md#the-three-kinds-of-body-less-method) and [`program.ts`](./src/program.ts) already implement this reading and need no change, but [`target.md`](./target.md) would gain a sentence citing it as the language's rather than the target's; and the fifty declarations in `modules/math/` and `modules/time/duration/` become a real design question — under this ruling each is a `supplied` method whose host supplies nothing, which is a corpus problem for those folders' owners and not for this document.

**Language, protocol, or toolchain.** The **language**. Which spelling a declaration uses is what a program's well-formedness turns on, which is [Minimal Legislation](../../../../modules/computer/khayyam/khayyam.md)'s own test.

#### I-B — Whose name a body-less method carries
**The gap.** [`modules/computer/khayyam/khayyam.md:91`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations) and [`modules/computer/khayyam/khayyam.md`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations) say that a body-less method on a capsule signals that "the implementation will be provided externally during the linking phase" and stop there, so nothing states whether the *declaration's* name belongs to the program or to whoever supplies the body.

**Document and anchor.** The same two as I-A — [`khayyam.md`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations) section **Method**, appended to the `Foreign Function Interface (FFI)` bullet, and [`Khayyam`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations) section **Body-less Methods (FFI and Contracts)**, appended to item 2. The enforcement is a second artifact: a new Rule at `modules/khayyam/rules/provision-record/provision-record.md` in the shape of [`scope-placement`](../../../khayyam/rules/scope-placement/scope-placement.md), whose normative claim is the sentence drafted here — which is what [`Linter → A rule's home is its subject's document`](../../../../modules/computer/linter/linter.md#a-rules-home-is-its-subjects-document) requires.

**Proposed text.** For [`khayyam.md`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations), appended to the FFI bullet:

```
  The declaration is a provision: its name, its signature, and its meaning belong to the program that declares it, and only its execution is supplied. A name the supplying environment uses for the same capability is not a name this method may carry. Where the correspondence between a provision and a facility is to be recorded, it is recorded as a checkable declaration and not as a coincidence of spelling; where a rule requires that record, the rule is this repository's own.
```

For [`Khayyam`](../../../../modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations), appended to item 2:

```
   A body-less method on a capsule is a provision, and the provision's name is the program's. A name the supplying environment uses for the same capability is not a name this method may carry: a name with two owners has no owner for a rule to point at, which `Khayyam → Type Inclusion (`in`)` names as an architecture error.
```

**Why this text and not a weaker or stronger one.** It makes one claim — the name is the program's, and only the execution is supplied — which is the minimum the host-interface model's central claim needs. It deliberately does not name the term "provision" as a new Memar concept with a definition of its own; it uses the word in its ordinary sense of an arrangement made in advance, which is what [Terminology → The Default Meaning of an Unreferenced Term](../../../../modules/mind/terminology/terminology.md#the-default-meaning-of-an-unreferenced-term) already licenses, and which is what makes it safe in a language document that must not adopt a protocol's definitions. It does not say a provision *may* not be implemented in Khayyam — a body-less method whose implementation a later target supplies is still a provision, and closing that would forbid the toolchain's own path. It does not say how the correspondence is recorded; it says a rule requiring the record is the repository's own, which leaves the Rule's content to its author. A stronger text would name the host's mechanism, which is a toolchain fact and would put a claim in the language that I-A's neighbour cannot keep.

**What it would unblock.** [`modules/computer/host-interface/model.md`](../../../../modules/computer/host-interface/model.md)'s first open question, which its handoff records as "Blocks continuation: yes. No facility interface can be declared without it, and no rule may cite the separation until a document states it"; the Rule that its handoff lists as anticipated work; and the owner's requirement that a host's interface and the language's own future method never share one name, which until now is a modeling decision no rule can cite.

**What it would change elsewhere.** A follow-up edit in [`modules/computer/host-interface/model.md`](../../../../modules/computer/host-interface/model.md) and its handoff, which would move from carrying the separation as an unbacked decision to citing it; a new Rule folder with the accept/report shape of the existing catalog; and a real design change for the corpus, since [`modules-plugable/computer/ui/gui/protocol/element-status.kh:86`](../../../../modules-plugable/computer/ui/gui/protocol/element-status.kh), [`element.kh:166,214,338,386,470,632`](../../../../modules-plugable/computer/ui/gui/protocol/element.kh) and [`modules/process/error/protocol/error.kh:116,311`](../../../../modules/process/error/protocol/error.kh) carry nine commented occurrences of `HTMLAudioElement.Beep` that this sentence makes inadmissible as method names — they are archived source, so no edit is forced, but the owner's own example appears in two live protocol files under a comment.

**Language, protocol, or toolchain.** The **language** states the position, because the separation between a host's vocabulary and the program's is the condition under which reaching a facility is consumption rather than structure acquisition ([Runtime → A runtime does not establish structure](../../../../modules/computer/runtime/runtime.md#a-runtime-does-not-establish-structure)). Its *enforcement* is a **toolchain** decision, by [Minimal Legislation](../../../../modules/computer/khayyam/khayyam.md): whether a name is the program's or the host's changes what a reader and a rule may assume, not what any program means. The two halves belong in different documents and are drafted separately.

#### I-C — Whether an Abstraction signature may name Scope
The existing abstraction contract rule permits an Abstraction signature to name other Abstractions. `Scope` is an Abstraction, so a Method contract may name `Scope` directly while preserving the rule that a Capsule is not named in an Abstraction-owned contract. A declared Scope Type can be supplied at a call position when the receiving contract admits that type-level argument. The specific control-flow protocol still owns the meaning and execution of its scope operations.

#### I-D — What follows from the capsule rule for obtaining an instance
**Scope.** An abstraction-owned signature names abstractions. That restriction does not establish whether or how a runtime realization supplies a conforming concrete instance to a caller. Instance delivery requires the applicable runtime and library contract; the language documents prescribe no constructor declaration form or universal per-Type acquisition method. The reference and result-contract boundary is stated in [Variable runtime boundary](../../../../modules/math/type-variable/type-variable.md#definition-and-runtime-boundary) and [Covariant Return Types](../../../../modules/math/type-abstraction/type-abstraction.md#result-position-compatibility).

#### I-E — How a scope contract is named
Khayyam Method groups list direct Type references. A Method that accepts a code scope names the `Scope` Abstraction in its contract; the caller may supply a declared Scope Type whose role is `sc` when the receiving contract admits that type-level argument. The signature does not contain a separate parameter name or a category keyword.

This resolves the signature spelling without changing grammar. It does not determine whether a particular control-flow operation can fail, how it evaluates a condition, or how a target executes a scope.
#### I-F — What a call writes, and where a produced instance arrives
**Scope.** The boundary between method argument grouping and a checked delivery contract is stated in [Callable contract](../../../../modules/math/type-method/type-method.md#callable-contract), [Variable runtime boundary](../../../../modules/math/type-variable/type-variable.md#definition-and-runtime-boundary) and [Covariant Return Types](../../../../modules/math/type-abstraction/type-abstraction.md#result-position-compatibility). A reference argument alone does not specify how a fresh instance reaches a caller or how a pre-existing reference is treated. These are library and toolchain contract requirements, not a new argument-group permission rule.

#### I-H — What a generic condition is, and that the preferred form has none
**The gap.** [`docs/protocols/process/control-flow.md:64`](../../../../modules/process/control-flow/control-flow.md#the-preferred-form-domain-specific-conditional-methods) states only that `IF`/`ELSE` are a last resort, and nothing states what a condition takes; meanwhile the protocol's own preferred form at `:100` calls `saveErr.OnAbsent(PaymentRecorded)` on a receiver that carries the condition, so the generic form's condition parameter is a signature only the generic family needs.

**Document and anchor.** [`docs/protocols/process/control-flow.md`](../../../../modules/process/control-flow/control-flow.md), section **The Generic Form: IF/ELSE** — a paragraph added after the example at `:39`–`:57` and before the sentence at `:59`.

**Proposed text.**

```
The condition the generic form tests is a named type of the realization, never a primitive: a language with no primitive types wraps even a truth value in a named capsule, so what the generic form passes is a name and not a truth. Which named type it is belongs to the realization, and the realization states it where the library is declared rather than in this document — this document fixes the shape, which is that the condition is carried as a value the call hands over and the branch as a value the call names back.

The preferred form below tests no condition parameter at all: the receiver *is* the condition, so a method on it carries the fact its own name states. A generic condition parameter is therefore the signature this family needs and the preferred form does not, which is a further reason the family is a default and not the rule.
```

**Why this text and not a weaker or stronger one.** It makes two claims, both derivable and neither new: no primitive is admissible as a condition (from the language's own no-primitive-types realization), and the preferred form needs no condition parameter (from the protocol's own example at `:100`). It deliberately does not name the type — that is the realization's choice and `modules/process/control-flow/model.handoff.md:18` has already refused `Condition` as this library's name, which is a modeling decision about one module and not a protocol claim. It does not say whether the generic form is declared at all; [`control-flow.md:37`](../../../../modules/process/control-flow/control-flow.md) is permissive and this sentence leaves it permissive. A stronger text would fix the type and foreclose the naming; a weaker one would only restate `:64`.

**What it would unblock.** The generic form's signature, in [`modules/process/control-flow/`](../../../../modules/process/control-flow), to the extent that the shape is what blocks it rather than the owner question; and [`docs/protocols/process/error.md:81`](../../../../modules/process/error/error.md#optional-capability-interfaces), whose worked example calls `yes.OnTrue(WaitAndRetry)` and `yes.OnFalse(ReturnErr)` on a `Boolean` that no abstraction in the corpus declares that pair on — a defect this paragraph makes visible as a *preferred-form* example rather than a generic one.

**What it would change elsewhere.** A follow-up edit: the two `IF`/`ELSE` examples at [`control-flow.md:44`–`:56`](../../../../modules/process/control-flow/control-flow.md) and `:68`–`:88` carry no owner and no influenced group by the document's own admission at `:61`, and this paragraph does not change that — it changes what a reader expects to find in them. `docs/protocols/math/math.md:26` already splits the capsule of a truth value from the concept of Boolean truth, which is the split a realization's condition type has to respect.

**Language, protocol, or toolchain.** The **protocol**. Which named type a realization uses is the realization's, and the protocol states the shape; a primitive cannot be one because [`khayyam.md:171`](../../../../modules/computer/khayyam/khayyam.md) refuses protocol semantics and the language has no primitives to adopt.

#### I-N — What makes an operation fallible
**The gap.** [`docs/protocols/process/control-flow.md:143`](../../../../modules/process/control-flow/control-flow.md#error-propagation) requires every fallible operation to expose its error path "as an ordinary, named part of the call contract" and `:141` already says "a method that can fail", but no document in this repository defines what makes an operation fallible, so four separate sessions asked whether their own operation is one and none could answer.

**Document and anchor.** [`docs/protocols/process/control-flow.md`](../../../../modules/process/control-flow/control-flow.md), section **Error Propagation** — a paragraph added after the sentence at `:141` that introduces "can fail", and before the three bullets.

**Proposed text.**

```
An operation is fallible when an input that is legitimate for it may still leave it unable to produce its result. Which of a realization's operations are fallible is the realization's to state, and a fallible one exposes that error path as an ordinary, named part of the call contract, below.

What a failure means for a process that sees one is a separate question that this document does not take up: `Process → Failure` lists the responses a process may choose among and expressly declines to prescribe one. Nothing here states that a branch decision, a halt, or a call into the environment is fallible; each of those is the realization's to state, and the three bullets below say what follows for a halt once it is stated.
```

**Why this text and not a weaker or stronger one.** It defines a predicate and nothing else. Four sessions asked whether *their* operation is fallible — a branch decision, obtaining an instance, a host call, and a halt — and the definition does not answer any of them; it gives them a sentence to apply and a place to record the application. It deliberately cites `process.md` rather than restating it, because a second definition of failure would be the second authority [`docs/process.md`](../../../../modules/process/process.md) is written to prevent. It deliberately names the three operations that are open, so a reader of the document knows the definition does not settle them — this is the one place in this draft where naming the open questions in the body is correct, because the definition's own scope is what is being stated. A stronger text would decide one of the three and would be a decision taken by a definition.

**What it would unblock.** The shared predicate behind three open questions: `modules/process/control-flow/answers.md:92` asks whether a form carries an influenced `err`; `modules/process/construction/model.handoff.md:30` asks whether obtaining an instance can fail; and `modules/computer/host-interface/model.handoff.md:45` asks whether a host call can fail. The second and third share one answer and its handoff already says they should be answered together.

**What it would change elsewhere.** No inconsistency is created. What it changes is where each of the three answers is recorded: [`control-flow.md:143`](../../../../modules/process/control-flow/control-flow.md#error-propagation) is the wrong home for "a host call is fallible" — a host is outside the process, so that one belongs to the runtime protocol, which is I-J's neighbourhood. And if a halt is ruled fallible, [`docs/protocols/process/error.md:68`](../../../../modules/process/error/error.md#optional-capability-interfaces) would have to connect a capability to a control path, which it currently does not.

**Language, protocol, or toolchain.** The **protocol**. [`khayyam.md:171`](../../../../modules/computer/khayyam/khayyam.md) declines protocol semantics entirely, so no sentence about fallibility belongs in `modules/computer/khayyam/`, and a language document saying "a fallible operation" without a definition would be borrowing a protocol's definition.

#### I-J — Where the rule about a facility the environment does not offer belongs
**The gap.** Nothing in the language, the compiler protocol, the runtime protocol, or the link map decides what a program does about a capability its host does not offer, so [`modules/computer/host-interface/model.md:183`](../../../../modules/computer/host-interface/model.md) records the rule as having no owner rather than as misplaced — while [`Runtime → A runtime does not establish structure`](../../../../modules/computer/runtime/runtime.md) blesses consuming another system's services through interfaces this system's definition already names, without saying what happens when the interface resolves to nothing.

**Document and anchor.** [`docs/protocols/computer/runtime.md`](../../../../modules/computer/runtime/runtime.md), a new topic **A facility the environment does not offer**, placed after **A runtime does not establish structure** and before **Boot and lifecycle are configuration, not grammar**.

**Proposed text.**

```
### A facility the environment does not offer
An interface a system's definition names need not resolve in the environment that runs it. What a system does about a capability its environment does not offer is that environment's to state, because the environment is what constrains, and this document does not state it for the environment: a refusal at build time, a failure at run time through an error, and undefined behaviour are three different contracts and choosing among them is a decision about the environment rather than about the language.

Reaching a capability through an interface the system's own definition names remains consumption and not structure acquisition either way. The rule above is about establishing structure at execution time, and an absent capability establishes none — what a system loses is a capability it was depending on, not a part of itself.
```

**Why this text and not a weaker or stronger one.** It makes one claim, which is the one that is not the decision: the constraint is the environment's to state, and its being unstated is not a defect in the rule that consumes other systems' services. That is [Modeling → Constraints Belong to the Constraining Concern](../../../../modules/mind/modeling/modeling.md)'s own position applied where the model applies it, and it is what lets the rest of the answer be deferred without anything being wrong in the meantime. It deliberately names the three candidate outcomes and declines all three, which is the honest form: each is a legitimate contract and the choice binds the environment. A stronger text would pick one and would foreclose the others; a weaker one would only point at the modelling document and would leave a reader unable to tell whether the silence was noticed.

**What it would unblock.** [`modules/computer/host-interface/model.md:127`](../../../../modules/computer/host-interface/model.md)'s relation "A Host Facility may be absent, and no concern in this repository decides what follows", which currently has no document to point at; and the Rule that host-interface's handoff lists as needing a subject statement first.

**What it would change elsewhere.** A follow-up edit in [`docs/protocols/computer/compiler.md`](../../../../modules/computer/compiler/compiler.md) only if the owner rules for a build-time refusal, since a build-time refusal is the compiler's check and this document would then be naming the compiler's obligation. Nothing in this repository becomes inconsistent, because nothing currently claims the rule exists.

**Language, protocol, or toolchain.** The **protocol**, and specifically the one that owns the environment. It is not a language claim — nothing about what a program *means* changes with the answer — and it is not a toolchain claim, because two hosts may answer differently and the protocol is what both would be measured against.

#### I-I — That this realization declares the jump
**The gap.** [`docs/protocols/process/control-flow.md:32`](../../../../modules/process/control-flow/control-flow.md) leaves the packaging of the branch-grouping primitive to the realization and `:134` makes a `GOTO`-style jump "exactly as valid, and exactly as unprivileged, as an `IF`/`ELSE` pair", but no document outside this target's own handoff states which packaging this repository uses, so the corpus's [`protocol/if.kh`](../../../../modules/process/control-flow/protocol/if.kh) and the toolchain's recorded decision answer different questions.

**Document and anchor.** [`docs/protocols/process/control-flow.md`](../../../../modules/process/control-flow/control-flow.md), section **Structured and Unstructured Flow as Libraries** — a paragraph added after the sentence at `:134`.

**Proposed text.**

```
In this repository's Khayyam realization the jump a branch is built on is a body-less method on a concrete capsule: the declaration is in the language, and the jump itself is supplied when the program is linked and run (`Khayyam → Body-bearing and body-less declarations`). The compiler lowers a `sc`-driven branch to an internal jump and recognizes no library name as an intrinsic (`Compiler → The compiler recognizes language primitives, not library names`), so declaring the jump in the library rather than leaving it to the grammar is what keeps the library replaceable. Which type the branch forms themselves attach to is a separate question, carried in this document's handoff.
```

**Why this text and not a weaker or stronger one.** It makes one claim — how this realization packages the jump — and deliberately points at the grammar's own lowering sentence rather than restating it, because [`khayyam.md:131`](../../../../modules/math/type-scope/type-scope.md) already states that a compiler of this language lowers `sc`-driven branches to internal jumps and the two must not become two authorities. It says nothing about the branch forms' owner, which is open at `control-flow.handoff.md:9`, and says so in its last sentence so a reader does not mistake this for that decision. It deliberately records a decision this toolchain has already taken (`target.handoff.md:37` and `:42`) rather than proposing one; the sentence is a record, and the record's value is that the protocol stops leaving the question open for this realization. A stronger text would commit the realization to a library before the owner question is answered.

**What it would unblock.** [`protocol/jump.kh`](../../../../modules/process/control-flow/protocol) and the conditional's own implementation, which `modules/process/control-flow/answers.md:168` says the toolchain owner must rule; and the retired library's shape, whose source is gone (`target.changelog.md:57`) and whose only surviving statement is this one.

**Current source.** The Control Flow protocol presently declares `IF` on `CF` with direct Type groups for `bool`, `Scope`, and `Error`. Questions about the breadth of its Boolean contract, its error behavior, and its runtime realization are separate from scope-argument spelling.

**Language, protocol, or toolchain.** A **toolchain** decision, recorded in the protocol's own realization paragraph because the protocol is what a second host is measured against. Not a language claim: [`khayyam.md:131`](../../../../modules/math/type-scope/type-scope.md) already states the lowering, and stating it again would put a toolchain's mechanism in the language.

#### I-L — What does not belong under `modules/math/`
**The gap.** `modules/math/boolean/protocol/conditional.kh:4` declares `tp Conditional ab` with no method and no `in` line, while its commented Go block at `:6`–`:22` enumerates `Conditional_Then`, `Conditional_ActionAndContinue`, `Conditional_Continue`, `Conditional_Break`, and `Conditional_Return` — a mix of logical conditionality and process-control outcomes. The Math category now includes mathematical relations and operations; the open issue is whether this abstraction combines two owners and needs to be split.

**Document and anchor.** `modules/math/boolean/protocol/conditional.kh` and `modules/process/control-flow/control-flow.md`. The Math category boundary is already broad enough; the unresolved design is which concept owns the conditional relation and which owns branch actions.

**Proposed text.**

```
- an outcome of a control-flow decision — whether a branch is taken, continued, or left — which is a question about a program's progression and not about a truth value (`Control Flow → Library-Defined Control Flow`).
```

**Why this text and not a weaker or stronger one.** It adds a case to a list that exists for exactly this purpose, which is what the section at `:35` is doing for spans, positions, and addresses. It deliberately does not say where such a declaration *does* belong, because that is the membership question the owner answers by ruling the file's subject, and a sentence that named the destination would be that ruling written by a drafter. It deliberately does not touch `modules/math/boolean/protocol/conditional.observers.kh`, which includes the file at `:3` and declares `Observer_Conditional` with `GetConditional` — the pair moves together, and which of them is the wrong home is the same question. A stronger text would name the destination module and would settle the collision [`khayyam.md:62`](../../../../modules/math/type-include/type-include.md) makes an architecture error; a weaker one would add nothing the file's own comment does not already say.

**What it would unblock.** The Flow Decision declaration's name and site in [`modules/process/control-flow/`](../../../../modules/process/control-flow), which its handoff records as "Blocks: the Flow Decision declaration's name and site" — a second declaration of one concept would be the collision [`modules/khayyam/rules/qualified-names/qualified-names.md:23`](../../../khayyam/rules/qualified-names/qualified-names.md) answers with one declaration the other module includes.

**What it would change elsewhere.** A real change in a folder this document does not own: `modules/math/boolean/protocol/conditional.kh` and `conditional.observers.kh` move or are deleted, and an `Observer_Conditional` follows whatever they land on. It also touches the observer and mutator rule's own inventory, since `Observer_Conditional` is governed by [`modules/math/type/rules/observer-mutator/observer-mutator.md`](../../../../modules/math/type/rules/observer-mutator/observer-mutator.md).

**Language, protocol, or toolchain.** The **protocol** — a framework-level placement rule, language-independent. Not the language: the language says nothing about which module a declaration lives in, and [`khayyam.md`](../../../../modules/computer/khayyam/khayyam.md#language-and-realization-boundaries) sends exactly this kind of convention to the rules catalog.

#### I-M — The current scope-argument contract
The current Khayyam contract allows a Scope Type or Method Type as a type-level argument where the receiving Method admits it. A scope contract is written as a direct Type reference to `Scope`; the caller supplies its declared Scope Type at the admitted position. The scope-parameter spelling is settled, and no target handoff should treat it as an open language question.

#### I-K — A display role for a provision
**The gap.** [`modules/khayyam/display/display.json`](../../../khayyam/display/display.json) declares twenty-one roles, each naming what an identifier *is*, and none distinguishes a declaration whose execution the environment supplies from one the repository implements — so a reader cannot be told which declarations are provisions, because the vocabulary that would let them be told does not exist.

**Document and anchor.** [`modules/khayyam/display/display.json`](../../../khayyam/display/display.json), in `roles` — one role object added, its two attributes and its scope drawn from the `method` role; and one sentence added to `classification` alongside the `variable`/`method-local` pair, which is the contract's existing precedent for two roles sharing one kind.

**Proposed text.** The role object:

```json
{
  "name": "provision",
  "kind": {
    "standardType": "method",
    "statement": "A Method whose declaration ends at its third group, so nothing in the source says what its execution is and what arrives instead. It is a kind of Method and not a Method of its own: the name is the program's and only the execution is supplied (modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations)."
  },
  "origin": "proposed (the language distinguishes a body-less declaration from an empty body; modules/computer/khayyam/khayyam.md#body-bearing-and-body-less-declarations)",
  "identity": "A Method: a callable Type whose execution a provision supplies.",
  "appliesTo": "The name in `tp {name} mt (...)` where nothing follows the third group. The name is the same text a `method` role takes, and the two are told apart by what follows the third group, not by where the name is valid.",
  "implementedBy": "grammar-scope",
  "scopes": ["entity.name.function.khayyam"],
  "attributes": {
    "color": "khayyam.method.color",
    "fontStyle": "khayyam.method.fontStyle"
  }
}
```

And, beside the sentence that describes `variable` against `method-local` in `classification`:

> Two roles may share a kind and be told apart by what the syntax establishes about the declaration beyond where the name is valid: `variable` and `method-local` by validity, `method` and `provision` by whether the declaration carries a body. A consumer that can only read identity from the shape of one line answers what it can and leaves the rest; the residue is named here so that a consumer knows what it is not answering.

**Why this text and not a weaker or stronger one.** It makes one claim: a provision is a Method distinguishable from another Method by what its declaration carries. It deliberately reuses `method`'s colour and font, because a reader should not see the same name in two colours and infer two things — which is the reason the `method` role itself exists ([`display.json`](../../../khayyam/display/display.json)'s note on the owner listing a declaration and a call site as two items). It deliberately does not give the role its own colour, because nothing in the language says a provision is a different *kind* of thing. It cannot be `server-only`, and that is the point: it is only `grammar-scope` because I-A has said that an empty body and a body-less declaration are different texts, and a reader who takes this role before I-A has nothing to distinguish. A stronger role — one with its own colour — would assert a distinction the language has not drawn.

**What it would unblock.** [`modules/computer/host-interface/model.md:200`](../../../../modules/computer/host-interface/model.md)'s finding that "the vocabulary that would let them be told does not exist yet", and the three corpus comments at [`modules-plugable/computer/ui/gui/initialize.kh:8`](../../../../modules-plugable/computer/ui/gui/initialize.kh) and [`navigator.kh:21,23`](../../../../modules-plugable/computer/ui/gui/navigator.kh) being answerable in an editor rather than only in a compiler's refusal.

**What it would change elsewhere.** A follow-up edit to every realization of the display contract — the TextMate grammar and the language server each need to emit the role — and a bump of the contract's `version`, which is `3.0.0` and whose shape changes with a new role. Nothing in `modules/computer/khayyam/` changes; the contract's own `scope` states that it "does not govern the language's syntax, semantics, or governance - it governs only the reading of what the language already states", so this role is downstream of I-A and I-B and never a source for them.

**Language, protocol, or toolchain.** The **toolchain**, and specifically the display contract, which is a consumer of the language rather than a statement about it. A role can only name what the language has stated, which is why this is last.

### Where no document is silent
**The capsule life-cycle abstraction is one declaration, `Capsule_LifeCycle`.** Two once stood in the same folder, one word apart. The duplicate was retired and the remaining declaration lives in [`modules/math/type-capsule/protocol/life_cycle.kh`](../../../../modules/math/type-capsule/protocol/life_cycle.kh); current imports name that contract.

There is a separate unresolved question about `Deinit` on two different owners, which `modules/khayyam/rules/receiver-method-names/receiver-method-names.handoff.md` holds open; it is not a duplicate life-cycle contract.

The duplicate contract issue is resolved. This language note keeps the independent `Deinit` question open without claiming the corpus still has two lifecycle declarations.

## Implications
The research document is a set of historical measurements and proposed interventions, not an active implementation sequence. The current Scope signature boundary is recorded in I-C, I-E, and I-M and is supported by the current Khayyam guide's direct-Type and type-level-argument sections. Earlier claims that this spelling requires a category keyword, frontend category support, or an unresolved signature decision are superseded. The remaining proposals and measurements are not revalidated in this pass; consult their owning sources before treating any as current.

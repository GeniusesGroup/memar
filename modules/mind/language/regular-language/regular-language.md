---
Title: "Regular Language"
Labels: Draft
Start Date: 2026-12-14
---
# Regular Language

## Abstract
This mathematical module defines regular formal languages: regular sets of finite symbol sequences over a fixed finite alphabet. It gives two equivalent mathematical forms for them, deterministic finite automata and classical regular expressions. The alphabet is represented by finite ordinals so the mathematics does not depend on a symbol's carrier or encoding.

## Introduction

### Motivation
Finite automata and classical regular expressions describe the same class of regular formal languages. A shared mathematical contract lets each user choose an alphabet and a realization without changing that meaning.

### Methodology
The term Regular_Language is retained as the standard automata-theory name for this mathematical object. Here, a “language” is a set of finite sequences, and a “word” is one such sequence; neither term implies natural-language words or a text representation.

Khayyam has no Type-parameter lists, and the general Math ElementIndex has no universal numeric representation. This module therefore represents each finite alphabet as the ordinal domain [0,m), where m is its cardinality. A user maps its chosen alphabet bijectively to those ordinals. Automaton states use a separate ordinal domain [0,n). Neither role is a general container ElementIndex.

## Explanation

### Alphabet and finite sequence
An alphabet of size m is the finite ordinal domain [0,m). The model permits m=0. A Regular_Language_Symbol denotes an ordinal. A Regular_Language_Sequence exposes a finite element count and a symbol at each valid position. The language supplies the alphabet bound when checking membership. In formal language theory a finite sequence of symbols is also called a word. The empty sequence is valid.

Alphabet symbols can be any members of the selected finite domain. They need not be bytes, characters, glyphs, or textual units. The ordinal mapping represents identity within this contract; it does not decode or normalize a source representation. The same bijection must be used by the sequences, languages, expressions, and automata that share an alphabet.

### Regular formal language
A formal language over alphabet A is a set of finite sequences from A, written A*. A Regular_Language value denotes a regular subset of A*: one accepted by a deterministic finite automaton. Contains tests membership of the entire supplied sequence. It does not search for a matching substring or prefix. A symbol outside [0,m) yields an error.

### Deterministic finite automaton
A deterministic finite automaton over alphabet size m has a nonempty finite state ordinal [0,n), one initial state, an accepting-state predicate, and a total transition function [0,n) × [0,m) → [0,n). For a sequence b0…bk−1 over that alphabet, the machine starts at its initial state, applies GetNextState to each symbol in order, and accepts iff the final state is accepting. The DFA's inherited Regular_Language.Contains result equals this run's acceptance result; a sequence containing an out-of-alphabet symbol returns an error. The empty sequence is accepted iff the initial state is accepting. The empty alphabet is allowed; then its only sequence is empty.

DFA is the public automaton form because it has one exact transition for every state and alphabet symbol and recognizes every regular formal language. Other equivalent automaton forms may be used internally. No determinization, minimization, indexing, compilation, or matching algorithm is prescribed.

### Classical regular expression
A classical regular expression is a finite formal term over one fixed finite alphabet. The algebra has these constructors:
- Empty language: ∅
- Empty sequence: ε
- One symbol: a, where a is in [0,m)
- Union: r ∪ s
- Concatenation: r · s
- Kleene star: r*

The denotation is recursive: ∅ denotes no sequences; ε denotes the singleton containing the empty sequence; a denotes the singleton containing the one-symbol sequence a; union denotes set union; concatenation denotes all xy where x belongs to the left denotation and y to the right; and star denotes the union of all finite concatenations, including zero copies. These terms denote exactly the regular formal languages. Complement is not a classical constructor here. The regular sets are closed under complement relative to the fixed alphabet; a total DFA represents complement by reversing its accepting predicate, and a classical expression with the same denotation exists.

A regular expression is not inherently a string of text. Its abstract form is built from symbols and constructors over the chosen alphabet. Regular_Expression denotes a finite term and composes Regular_Language for whole-sequence membership. Exactly one of IsEmptyLanguageTerm, IsEpsilonTerm, IsLiteralTerm, IsUnionTerm, IsConcatenationTerm and IsKleeneStarTerm is true. GetOperandAt observes ordered children from position zero. The first three forms have no children, union and concatenation have two, and star has one. An invalid position returns err. GetLiteral returns the symbol for a literal term and err for every other form. Terms are finite and acyclic. Every child uses the same alphabet mapping as its parent. The algebra preserves the requested term structure even when another term denotes the same language. Equal alphabet cardinalities alone cannot detect different symbol mappings, so callers must use the same mapping for all operands and membership inputs. Syntax serialization remains outside this contract.

There is no textual pattern grammar in this module, so there are no textual escape rules or malformed-pattern errors here. A future textual syntax must define its own concrete spelling, escaping, parsing, and errors. A range is shorthand for a finite union of selected symbols, not a constructor in this algebra. Backreferences, lookaround, and other engine-specific features are outside the classical grammar.

### Errors and resource limits
The mathematical constructors and membership relation are total on valid inputs. The Khayyam methods use an error result where an input may violate the stated domain, such as an out-of-alphabet symbol, an out-of-range sequence position, or expression operands with different alphabet cardinalities, and where a realization cannot complete because of resource limits. An error never means that membership is false. This contract sets no numeric resource ceiling and chooses no algorithm or provider; a realization that imposes limits states them at its own boundary.

### Scope
This module specifies mathematical finite-sequence objects and acceptance semantics. It does not define source segmentation, a mapping from carrier regions to symbols, a transduction that returns symbols and positions, or interpretation of structured objects. If a caller encodes another structure as a finite sequence, this contract describes only the encoded sequence and the selected decoding remains outside this module.

## References
- [Automata theory](https://en.wikipedia.org/wiki/Automata_theory)
- [Regular expression](https://en.wikipedia.org/wiki/Regular_expression)
- [University of Pennsylvania, Introduction to the Theory of Computation, Chapter 2](https://www.cis.upenn.edu/~cis511/notes/tcbook.pdf)
- [Brown University, Automata Theory and Formal Languages, §2.5](https://cs.brown.edu/courses/csci1810/fall-2024/resources/ch2_readings/automata_theory_and_formal_languages.pdf)

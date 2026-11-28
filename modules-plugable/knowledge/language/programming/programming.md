# Programming Language

## Scope

This optional capability specializes `Language` for systems used to express programs or computations. It covers named programming languages such as Python or Khayyam as language identities; source code is an expression written in one of them, not the language itself.

A programming language's rules can include how expressions are formed and what those expressions specify. Lexing, parsing, compilation, interpretation, execution, and a software product's choice of source language are separate responsibilities; they must not be folded into the identity of a programming language.

## Boundaries

- A programming language can have its own `Language` identifier from the beginning, before its parser or execution model is represented in detail.
- A software's implementation language is distinct from the human language of its interface or documentation. A software may use several programming languages and support several human languages.
- Programming languages are members of the broader Language domain. Their formal rules distinguish this capability; they do not make human languages less of a language.
- This module does not claim that every sequence of symbols or every configuration format is a programming language. Such candidates can be recorded and classified as understanding grows.

## Model boundary

A programming language can use the core `Language_Identifier` before a parser, compiler, or interpreter exists in the model. This extension currently defines the family boundary in documentation; a protocol belongs here when a programming-language-specific responsibility has a common, checkable contract. Parsing and execution remain separate capabilities rather than fields on every language identity.

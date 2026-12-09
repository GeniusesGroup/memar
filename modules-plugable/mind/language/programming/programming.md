# Programming Language

## Abstract

A **programming language** is a language whose conventions let people express computations in forms that a defined execution system can interpret or translate. A program is an expression in that language; the language itself is not the source file, compiler, interpreter, or running program.

## Form, meaning, and execution

The syntax of a programming language constrains which expressions are well formed. Its semantics specifies what those expressions mean or do. An implementation may compile, interpret, or otherwise execute an expression, but implementation behavior is answerable to the language's semantics only to the extent that the implementation conforms to them.

This separates three questions that are often collapsed: whether a character sequence parses, what the language says it denotes, and what a particular implementation does when it runs. A program can be syntactically valid yet fail at runtime; two implementations can differ in behavior where the language leaves a choice open or where one does not conform.

## Source forms and execution

Source code is one representation of a programming-language expression. A language definition and a particular implementation are separate: the former states what expressions mean, while the latter is assessed by how well it conforms to that definition.

Not every structured file is a programming language. A configuration or data format may have syntax and interpretation without providing a way to express computation. The classification depends on the conventions and capabilities the system actually defines, not on its file extension or the fact that software can read it.

# Python Language

Python is a programming language with expressions, statements, functions, classes and a defined execution model. Its language reference describes syntax and core semantics. Implementations and the standard library have their own contracts.

## Written form

Python lexical analysis operates on decoded source characters. Indentation contributes to the structure of statements, and logical lines can span physical lines. Names, keywords, literals, operators and delimiters have distinct lexical rules. Some distinctions depend on context and the selected Python version.

## Scope

This descriptor identifies the language family. A recognizer must specify the Python version and the source view it accepts. It must preserve source coordinates when decoding or joining lines changes the view. This module does not supply an executable recognizer.

The [Python Language Reference](https://docs.python.org/3/reference/) and its [lexical analysis chapter](https://docs.python.org/3/reference/lexical_analysis.html) specify the language and its lexical rules.

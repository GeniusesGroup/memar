# Musical Language

## Scope

This optional capability describes identifiable systems used to represent or interpret musical structure, including a notation system or a named musical vocabulary with conventions. A concrete system can receive its own `Language` identifier before all of its rules have been modeled.

## Boundaries

- Music as a whole is not automatically one language. A composition, performance, instrument, recording, or sound is not the language system that may be used to create or interpret it.
- A notation is a representation of musical structure; paper, audio, or a digital score is a medium that carries a representation.
- Some musical systems may function as languages because their signs and conventions support structured interpretation. The module records those systems without claiming that every musical experience has a grammar or a single agreed meaning.
- Music theory, composition practice, performance, audio representation, and musical language are related concerns with their own boundaries. This capability does not absorb all of them.

## Model boundary

A named notation or musical vocabulary can use the core `Language_Identifier` before its full conventions are modeled. This extension currently defines the family boundary in documentation; a protocol belongs here when a musical-language responsibility has a common, checkable contract. A notation-specific representation can be added without claiming that every performance or sound is itself a language.

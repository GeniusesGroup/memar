# Type Abstraction

## Abstract

An Abstraction is a Type role that identifies a behavioral contract other Types may satisfy. It names requirements without owning the state or executable behavior that fulfills them.

## Contract and satisfaction

An Abstraction and a Type that satisfies it have distinct Type identities. Satisfaction relates a Type's available behavior to the contract; it does not merge identities or establish that two conforming Types are identical.

Abstraction composition accumulates contract requirements. It is distinct from Type inheritance: composition combines contract surfaces, while inheritance relates Type identities and inherited structure. Contract-based substitution follows when a Type satisfies the contract required at a position and the applicable signature-compatibility rules hold.

The Abstraction role is declared in [abstraction.kh](protocol/abstraction.kh); the shared collection contract is in [abstractions.kh](protocol/abstractions.kh). Khayyam's source restrictions and structural satisfaction model are described in [Khayyam](../khayyam/khayyam.md#abstraction).

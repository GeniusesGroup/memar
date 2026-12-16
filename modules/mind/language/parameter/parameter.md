# Parameter

## Abstract

A Parameter is an identified Token participating in a Learning Model State. Its identity, its correspondence to another Parameter, and the state in which it participates are separate from the value a particular realization stores or updates.

## Contract

The [Parameter abstraction](protocol/parameter.kh) composes Token and the Learning Model State observer. The [correspondence](protocol/parameter-relation.kh) identifies its source and target by Token identifiers. This contract does not establish a numeric value, shape, optimizer, or storage layout. A realization that needs these capabilities must identify their owning contracts.

## Boundary

Token provides the shared identity of a discrete unit. A Parameter is the Learning-specific use of that identity. Changing a learned value need not change its Token identity. A Parameter is not automatically a linguistic Sign and does not identify a spelling or source extent. A correspondence does not assert equality or a particular transformation of values.

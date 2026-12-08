---
Title: "Number"
Labels: Draft
Start Date: 2026-12-08
ID: "497411"
---
# Number

## Abstract

`modules/math/number/` owns number domains, numeric structures, arithmetic contracts, and concrete numeric capsules. `Number` is the representation-selected abstraction for a number value. A value or result typed `Number` has no fixed machine-width bound: the implementation widens or promotes it, or reports a defined resource/domain failure. It never wraps, saturates, or truncates silently.

## Domains and structures

### Standard number domains

- [`Whole`](protocol/whole.kh) is `N = {0, 1, 2, ...}`: unbounded and ordered, closed under addition and multiplication; subtraction and division are not always in-domain.
- [`Integer`](protocol/integer.kh) is `Z = {..., -1, 0, 1, ...}`: unbounded and ordered, closed under addition, subtraction, and multiplication; integer division need not be exact.
- [`Rational`](protocol/rational.kh) is `Q = {p/q : p,q in Z; q != 0}`: an exact field with reduced denominator positive and coprime to its numerator.
- [`Real`](protocol/real.kh) is the complete ordered field `R`; it includes rationals and irrational reals.
- [`Complex`](protocol/complex.kh) is `C = {a + bi : a,b in R; i² = -1}`: an algebraically closed field with no compatible total order.
- [`Hyperreal`](protocol/hyperreal.kh) is an ordered-field extension of `R` containing infinitesimal and infinitely large values; its construction requires a chosen model.
- [`Surreal`](protocol/surreal.kh) is a proper-class ordered field containing the reals and ordinals; a runtime implementation must choose a set-sized universe or representation bound.

The names match the conventional sets in ISO 80000-2. The natural-number/Whole convention includes zero here. `Unsigned` is a nonnegative-number property, not a synonym for a fixed-width integer; it can mark non-integral nonnegative numbers too. `Signed` means a domain/representation can express values on both sides of zero; it also is not limited to integral values. `Integral` is the independent property that a value has no fractional part. `Whole` composes `Unsigned` with `Integral`, while `Integer` composes `Signed` with `Integral`.

### Exact and computational representations

- [`Finite_Decimal`](protocol/finite-decimal.kh) is the exact rational set whose reduced denominator contains only factors 2 and 5. It is closed under `+`, `-`, and `*`, but division may leave the set (for example, 1/3).
- [`Binary_Floating_Point`](protocol/binary-floating-point.kh) and [`Decimal_Floating_Point`](protocol/decimal-floating-point.kh) are finite computational formats approximating real values. Primitive capsules include IEEE binary16/32/64/128 (`R16`/`R32`/`R64`/`R128`) and decimal32/64/128 (`D32`/`D64`/`D128`). Their precision, rounding, exponent range, signed zero, infinities, NaNs, inexactness, overflow, and underflow are format/operation contracts. NaNs are unordered, so these formats do not claim the ordinary total-order contract. These names avoid treating `Float` as one unambiguous mathematical domain.
- [`Fixed_Point`](protocol/fixed-point.kh) is a scaled-integer representation with explicit scale and bounded range. It is distinct from exact finite decimals and floating-point formats.
- A concrete width such as `W64` is a capsule in `primitive/`: its values belong to Whole, but it represents only a finite portion and is not a substitutable implementation of the unbounded Whole domain. Operations whose destination is a bounded capsule must return an out-of-range error when the exact result does not fit. Likewise, `R32` and `R64` are finite binary floating-point formats that approximate Real; they are not complete Real domains.

### Number-theory domains and refinements

- [`Residue_Class`](protocol/residue-class.kh) gives the ring `Z/nZ` for a selected positive modulus. It is a field only for prime `n`; [`Finite_Field`](protocol/finite-field.kh) also includes extension fields of order `p^k`.
- [`P_Adic_Integer`](protocol/p-adic-integer.kh) and [`P_Adic_Number`](protocol/p-adic-number.kh) model the p-adic completions for a prime `p`, distinct from the real completion.
- [`Prime`](protocol/prime.kh), [`Composite`](protocol/composite.kh), [`Even`](protocol/even.kh), and [`Odd`](protocol/odd.kh) classify subsets; they are not separate closed fields or general-purpose numeric representations.
- [`Algebraic_Number`](protocol/algebraic-number.kh), [`Transcendental_Number`](protocol/transcendental-number.kh), and [`Irrational_Real`](protocol/irrational-real.kh) classify values. These refinements are not generally closed under arithmetic.
- [`Quaternion`](protocol/quaternion.kh) and [`Octonion`](protocol/octonion.kh) are distinct real algebras. Quaternion multiplication is associative and noncommutative; octonion multiplication is nonassociative. They must not inherit field laws or a total order that they do not satisfy.

## Arithmetic and error contracts

[`Number_Operations`](protocol/operations.kh) is one cohesive contract. Addition, subtraction, multiplication, division, remainder, negation, absolute value, power, divisibility, and comparison declare their inputs, outputs, and failure behavior together. `Number`-typed outputs are unbounded in range; a finite receiver/destination reports range errors when that destination cannot represent a result. The operation's domain specifies exact arithmetic or an explicit approximation/rounding rule. A bounded format's overflow must not be confused with mathematical overflow: it is a destination-capacity failure.

[`Number_Theory_Operations`](protocol/number-theory-operations.kh) groups the whole/integer algorithms: gcd, lcm, extended gcd, primality, modular exponentiation, factorial, and binomial coefficients. These return unbounded values; reaching an implementation resource limit returns a resource error instead of changing the answer.

Each fixed-width capsule exposes `ToNumber` and checked `FromNumber` conversions. `ToNumber` preserves the represented value in an unbounded Number result. `FromNumber` reports range/domain failure for integer formats and follows its declared rounding and inexactness policy for floating formats. Same-type integer division returns an error for a nonintegral quotient rather than truncating; generic Number division may promote to an exact Rational result when the selected domain supports it.

Errors distinguish division by zero, a result outside the selected mathematical domain, an out-of-range bounded destination, inexact rounding, underflow, invalid operations, and resource exhaustion. Resource exhaustion is a computational limitation, not a value outside a mathematical range. For a single cause, return its concrete numeric error; for simultaneous causes, return the general `Error` according to the shared error convention.

Comparison is a partial capability of number domains: `Real` is ordered; `Complex` has equality but no compatible total order. Operations that request ordering on an unordered domain report a domain error rather than inventing an order.

## Standards alignment

- ISO 80000-2:2019 presents the conventional symbols and sets `N`, `Z`, `Q`, `R`, `C`, and primes. This model uses `Whole` for zero-inclusive `N` and `Integer` for `Z`.
- ISO/IEC 10967-1:2012 distinguishes bounded and unbounded integer/floating arithmetic and describes conditions including overflow, underflow, inexactness, invalid operation, and resource exhaustion. The contracts here keep destination range failure separate from mathematical domain failure.
- IEEE 754-2019 specifies binary and decimal floating-point formats and operations; those computational formats are not identified with the full mathematical Real domain.

References: [ISO 80000-2](https://www.iso.org/standard/64973.html), [ISO/IEC 10967-1](https://www.iso.org/standard/51317.html), [IEEE 754-2019](https://standards.ieee.org/ieee/754/6210/).

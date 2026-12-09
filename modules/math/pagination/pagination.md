---
Title: "Pagination"
Labels: Draft
Start Date: 2026-12-07
---
# Pagination

## Abstract
Pagination describes successive finite portions of a selected ordered enumeration. A portion is named by a boundary and a cardinality bound, or by an opaque continuation and a cardinality bound.

## Introduction

### Motivation
Mathematical and query domains need a common meaning for taking finite portions from an enumeration whose order has already been selected.

### Methodology
Pagination is a mathematical relation over an ordered enumeration. It does not supply an order to an unordered domain.

## Explanation

### Ordinal path
Offset is the number of enumeration elements preceding the start of a portion. It is a boundary, not an ElementIndex: it may equal or exceed the enumeration's cardinality. Limit is the maximum number of elements returned in one portion. Both compose the shared finite NumberOfElement measure from Math/Container, but they have distinct roles. Zero Limit denotes an empty portion. The abstractions live under `protocol/`; the value roles that realize them are `offset` and `limit` under `primitive/`, so callers can name a concrete Offset or Limit value without inventing a second measure.

Pagination_Offset_Request observes Offset and Limit. If Offset is at or beyond the enumeration's cardinality, the requested portion is empty. Offset equal to the cardinality denotes the terminal boundary.

Pagination_Offset_Response may report the cardinality of the same ordered enumeration. Get__Total_Number returns NumberOfElement and a Boolean that says whether the total is available. The total may be zero or exceed Limit; a domain need not compute it.

### Continuation path
Cursor is an opaque continuation in the selected enumeration. The domain that creates a Cursor owns its meaning, including order, scope, revision, permission and integrity. Pagination_Cursor_Request observes Limit and an optional Cursor. A zero Limit requests zero elements. A domain requiring forward progress may reject zero; if it accepts zero, it preserves the continuation while elements remain so a later positive Limit can advance. An absent next Cursor means the enumeration has ended. This path does not require a total.

### Portion meaning
Offset counts elements skipped before a portion, Limit bounds the portion's cardinality, and Cursor continues within the enumeration selected by its domain. None of these concepts defines an ElementIndex for a bare Set or Graph.


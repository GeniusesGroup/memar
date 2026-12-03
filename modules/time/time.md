---
Title: "Time"
Labels: Draft
Start Date: 2026-09-06
ID: 496871
---
# Time
## Abstract
Temporal values and the mechanisms that interpret or schedule them have distinct owners. Time_Point represents a point on a timeline, Duration represents a span, and Timer arranges a trigger using those values. A module can depend on the temporal contract its behavior requires.

## Introduction
### Motivation
Temporal points, spans, calendar interpretation, and scheduling answer different questions. Giving each a distinct owner lets a contract depend on the values it uses without also depending on a calendar or a scheduling policy.

## Explanation
### Separate concerns
A temporal point is identified relative to an Epoch; a Duration describes a span. A timer relates a requested span to a scheduled trigger and its temporal point. Calendar systems interpret temporal values according to domain-specific conventions, while concrete clock sources produce readings. These responsibilities can be used independently: a component that handles an instant depends on Time_Point, and one that schedules a trigger also depends on Timer. Calendar interpretation and clock sources remain separate capabilities.

### A contract states a duration, not a unit
Timer and Ticker express spans with Duration. Their contracts do not prescribe a unit or a conversion policy; those choices belong to the realization that implements them.

### Realization membership
The `time` category groups modules whose subject is a temporal point, span, epoch, or scheduling capability. Calendar systems and concrete time scales attach as optional capabilities to the temporal contracts they interpret. Timer belongs here because its contract arranges triggers using temporal values; the process that reacts to a trigger does not own that scheduling contract.

A mathematical representation used by a temporal module remains owned by its mathematical module.

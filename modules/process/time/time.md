---
Title: "Process Time"
Labels: Draft
Start Date: 2026-12-03
ID: 498972
---
# Process Time
## Abstract
Process Time represents distinct time facts associated with process data and requests.
## Introduction
### Motivation
Creation, access, modification, and client-declared request times describe different events. Keeping their contracts separate prevents one role from standing in for another.
## Explanation
### Retained time roles
The protocol contracts distinguish creation, access, modification, and asked-at time. Stored event times are Time_Point values; reading an observer reports the retained role value rather than sampling the current clock.
### Admission
`protocol/creation-admission.kh` expresses whether a creation point is accepted relative to another observed point and declared deviations. The admission contract does not turn client-declared request time into a trusted clock observation.

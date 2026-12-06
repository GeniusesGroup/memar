---
Title: "Code Scope Placement"
Labels: Draft
Start Date: 2026-09-26
ID: "497330"
---
# Code Scope Placement
This is an optional organization policy over source placement. Khayyam syntax admits Scope Types at source-unit level and executable Scope bodies; this policy may narrow that set for one organization. It does not alter the language form or the shared parser.

## The rule
An organization may require `sc` declarations to appear only in selected positions, such as executable bodies. A language-level grammar check accepts the Scope forms it defines; an organization that adopts this restriction applies it as a separate policy check.

## Why it exists
An organization may choose a narrower placement policy to match its module, visibility, or execution model. That choice belongs to the organization's source policy and does not define the Scope Type or the grammar.

## Keep it or drop it
An organization may adopt, refine, or omit this policy. The shared language grammar remains broader; selecting a local restriction does not make that restriction a property of Khayyam.

## What this rule does not claim
- It does not alter the source grammar or the shared parser.
- It does not prescribe one placement for every organization.
- It does not define what a Scope Type means; that is the Type Scope domain's responsibility.

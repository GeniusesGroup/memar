---
Title: "A call states the work affirmatively"
Labels: Draft, rule
Start Date: 2026-11-16
---
# A call states the work affirmatively
A rule held for [Agency](../../agency.md), for briefs that start another agent.

## The rule
- **A call names the task (or contents) the callee works on, what to read by number and reason, and what to produce** — as [A call lists what the callee reads](../a-call-lists-what-the-callee-reads/a-call-lists-what-the-callee-reads.md) already requires.
- **The call states obligations in affirmative form:** what to do, which timeline, which documents. It lists the work by inclusion. Scope is the handed task and the listed contents.
- **Foreign subjects stay out of the brief** by omission: the callee receives only the work it holds, so the brief has no need to name other tasks or topics as things to set aside.

## Why it exists
Owner correction (2026-11-16) on task `20261116-T070005Z-21344`: a brief used a negative sentence about another task the callee had never been given. The callee needed only its own task id and plan. Naming foreign work by denial confuses the callee and fights Memar's preference for affirmative instruction.

## How a check would run
Search agent briefs, sub-agent prompts, and `conversation_get_new_chats_ask` handovers for sentences that deny unrelated work when the denied subject is absent from the call's listed contents; each is a defect unless the denial is itself the examined claim of a critique.

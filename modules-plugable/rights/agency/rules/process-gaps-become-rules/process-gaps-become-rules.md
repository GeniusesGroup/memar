---
Title: "Process Gaps Become Rules"
Labels: Draft
Start Date: 2026-11-10
ID: 498421
---
# Process Gaps Become Rules
A rule of this repository for what an agent does when a process defect appears, so a missing or unfollowed process rule does not recur on the next task — and so the agent does not wait for the owner to ask again for a root cause.

## The rule
- **When a process defect is discovered — by the owner’s correction or by the agent’s own recognition — the agent runs the gap check then,** not only when ending the task and not only after the owner asks for a root cause. Ending the task (with its report and Status, as [A task ends with its report and Status](../../../task/rules/task-ends-with-report-and-status/task-ends-with-report-and-status.md) requires) is a second, mandatory pass of the same check.
- **A process gap** is a step that Memar’s rules or service help should have made automatic or obligatory, but that only the owner’s correction or an agent’s after-the-fact recall supplied — including a governing rule that already existed and was not followed.
- **If a suitable rule or service help already governs the gap**, the agent **cites that path**, states how this instance violated it, and closes the instance (repair the work, and upgrade the help or the rule only when the existing text did not make the obligation findable). Verbal apology without that citation is not the check.
- **If no suitable rule already governs it**, the agent **adds the needed rule** in the module that owns the subject ([Which Module a Rule Belongs To](../../../../../modules/process/rule/rule.md#which-module-a-rule-belongs-to)), Draft unless the owner has ratified, and links it from that module’s rules index. Recording is not gated; removal is ([Documentation → Recording Is Not Gated; Removal Is](../../../../knowledge/documentation/documentation/documentation.md#recording-is-not-gated-removal-is)). Prefer upgrading the verb’s own help when [Memar Git](../../../../../bundles/memar_adaptor/git/git.md) or another adaptor says the explanation lives in the tool.
- **The lesson is also a content of the task** — typically `decision`, `changelog`, or `message` that states the gap and the rule or help path — so the timeline carries the lesson even if a later reader never opens the new rule file. The report’s left-open part names the rule path when one was added or is still owed.
- **A gap that is only this task’s instance** (no reusable process) is posted as task content and does **not** invent a rule. Prefer asking when the scope is unclear ([Ask rather than assume](../../../../../modules/mind/cognition/cognition.md#ask-rather-than-assume)).
- **Types and contracts the gap implied are declared in code** when the subject is software ([Document Restates No Code](../../../../knowledge/documentation/documentation/rules/document-restates-no-code/document-restates-no-code.md)): prose alone is not the closing of a process gap that needed a type or service surface.

## Why it exists
Owner (2026-11-10), from task `20261110-T102002Z-25056`: an agent stopped at prose for Format Adjuncts and waited for the owner to name missing types, manifest keys, and generator services. Later tasks must not depend on that recall. The same class of failure is a missing *process* rule about ending work itself. Owner (2026-12-08), from task `20261206-T082012.112408200Z-E2740C21B3C02407`: an agent answered a process defect only when asked for the root cause, instead of running this check on discovery.

## How a check would run
A task whose report or timeline records an owner correction of the form “you should have known / added a rule” — or the agent’s own recognition of a process defect — and that continues or ends without a new or cited rule or help path (or an explicit left-open that the rule is still owed) breaks this rule. No automatic check runs today.

# Relations between Tasks
Status: Draft

## The rule
- **Task-to-Task relations are those with a trigger.** Each is an edge to a target task, declared by the domain that owns it. A task may hold many, including several of one edge when the edge allows it. They are read as the sides of the task's vertex, not as a single parent field, a project reference or a lens of the task.
- **Decided kinds:** Task's `part_of` (includes what was once stored as a single parent) and `blocks` ([Task → Edges](../../../../../modules/management/task/task.md#edges)), and Thing's `supersedes` ([supersedes](../../../../../modules/identity/thing/edges/supersedes/supersedes.md)), which also says that a task is a duplicate of the task that supersedes it. More are wanted and their names are open: a task that does more than the task it closes needs a relation to it, and a task closed because a new decision conflicts with an earlier one needs a relation to that decision.
- **A mention, a follow-up and a related-to are not Task relations.**
- **“Which project?” is a query**: a project is a task carrying the label `project`, and a task belongs to the project it reaches by `part_of`; no relation kind and no second stored edge says it.

## Why it exists
A relation with no trigger is vocabulary.

## How a check would run
Each relation names who creates and removes it and what it triggers. The statement is the owner's, recorded in the Task handoff; this repository runs no automatic check of it today.

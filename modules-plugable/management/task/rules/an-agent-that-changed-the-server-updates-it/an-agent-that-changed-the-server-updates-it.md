---
Title: "An Agent That Changed the Server Updates It"
Start Date: 2026-11-08
---
# An Agent That Changed the Server Updates It
A rule of this repository for the end of a task whose change is to the code of the Memar server. The statement is the owner's, 2026-11-07 (rulings 2 and 3 of the decision on task 20261105-T112743Z-5676, content 14).

## The rule
- **A change reaches a running chat only when `memar memar_update` is called.** The server a chat started with is the release it keeps; an edit of the checkout, even a finished one, changes no running chat.
- **An agent whose change needs a release to take effect calls `memar memar_update` itself, at the end of its work,** after it is sure the change is right and not while the change is half made.
- **A task that changes no code the server runs calls no update,** and says in its report that none was needed. Documents, task records and `.kh` files the server only reads need none.
- **A task on Memar itself ends the same way as any other.** No switch makes the checkout the running code for its developer.

## Why it exists
Every chat once ran on the live checkout, so one chat's half-made edit stopped the server for all the others. A release changed only by a deliberate act makes the moment of change the changing agent's, taken once it is sure.

## Keep it or drop it
An organization may let a running server follow its checkout, and then every edit reaches every chat at once, finished or not.

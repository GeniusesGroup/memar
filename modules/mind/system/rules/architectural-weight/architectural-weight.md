# Architectural Weight
A rule held for [System](../../system.md), for allocating attention to a decision by its architectural impact.

## The rule
- **Evaluate a decision's architectural weight by its impact on the System's behavior, evolvability, or properties.**
- **Scale deliberation, documentation, and review in proportion to that impact.** A local variable name carries negligible architectural weight; a consistency model, communication pattern, or module boundary can carry substantial weight.
- **Keep the evaluation standard equally strict at every weight.** Weight determines how much attention a decision receives, not the standard against which it is judged. Do not examine a low-impact decision more leniently because its consequences are small.

## Why it exists
If every decision is architectural in the trivial sense that it is part of System development, the term risks becoming vacuous. Treating architectural weight as a spectrum retains the broad lifecycle definition while directing proportionate attention to decisions with larger consequences. The standard remains the same so that “low impact” does not become an excuse for weak reasoning.

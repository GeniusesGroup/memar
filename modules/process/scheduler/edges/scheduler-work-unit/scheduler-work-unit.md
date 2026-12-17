# Scheduler Work Unit

A registration connects a scheduler to one work unit over an admission interval. It starts on successful registration and ends on safe removal or confirmed terminal completion. The end and end state are absent while ownership is live or uncertain. The end state is terminal on completion and nonterminal on safe removal, preserving the reason for ending the interval without introducing a separate state type. Re-registration creates a distinct edge. Both endpoints can participate in many intervals.

The scheduler owns the interval facts. A graph realization retains each ended edge with its own identifier when historical graph queries are required. The graph binds the endpoints to their existing identities.

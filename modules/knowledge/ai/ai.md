# Artificial Intelligence

## Scope

Artificial intelligence concerns computational systems whose organization enables behavior associated with intelligent activity: perceiving input, learning from experience, reasoning, planning, communicating, or acting toward a purpose. These capacities are not one indivisible property. A system may exhibit some of them, rely on others supplied by people or its environment, and fail at them under different conditions.

An AI system is the organized whole operating in an environment. A model is one component that transforms an input into an output according to a learned or specified structure. Neither the model's name nor one convincing output establishes that the whole system understands, reasons, remembers, or acts reliably. Such claims require an explicit capability, setting, and evidence.

## A system is made of distinct things

The source material from which a system learns, a prepared representation of that material, a trained model, a model release, a particular execution, and the state accumulated during that execution have different identities and lifecycles. A source remains the authority for what it says. Preparation creates a derived artifact. Training changes or selects a model artifact. Execution uses an artifact under particular inputs and conditions. Runtime state records part of that situated execution.

These distinctions prevent a compressed or generated representation from silently becoming its own source. They also prevent a model release from being confused with the family it belongs to, or a runtime state from being treated as a generally portable memory. Each relationship should identify the specific things connected and preserve the lineage needed to inspect how a result came about.

Knowledge, memory, reasoning, and computation name different responsibilities within an AI system. Knowledge may be held in source material or derived representations; memory describes what information is retained and made available over time; reasoning concerns operations that transform or relate information; computation is the execution of those operations. One model can combine several responsibilities, but the system should still make their boundaries visible wherever they have different owners, lifecycles, access rules, or evaluation needs.

## Developing an AI system

Development begins by stating the capability the system is meant to provide, who or what uses it, the environment in which it operates, and the failure conditions that matter. This defines the system boundary before a particular model is selected. A capability is then assigned to components with explicit inputs, outputs, responsibilities, and limits.

Each component boundary should preserve the identity of its implementation and the evidence about its behavior. Data preparation records which source material it derived from and which preparation process produced it. Training associates a prepared artifact with the resulting model artifact. Evaluation concerns an exact model artifact under a stated task and conditions, and its report remains addressable as evidence. A result without its tested artifact and conditions cannot establish the behavior of a later release.

When a capability needs multiple steps, orchestration is a system responsibility with its own policy: it can select a component, provide context, request follow-up work, manage budgets, handle uncertainty, and decide when to stop. A model call is one operation within that process. This separation makes it possible to change the orchestration policy or an individual model without pretending that either change preserves the whole system's behavior automatically.

Components are replaceable only when their contracts are compatible and evidence supports the replacement for the intended role. Evaluation should reflect the capability and conditions being claimed, including relevant quality, failure, safety, resource, and access constraints. Comparisons between releases should make changed behavior visible. Passing one evaluation does not prove general intelligence or guarantee performance in a different setting.

## Learning, memory, and state

Learning is a change in a model or system based on experience or supplied material. The resulting model artifact is distinct from both the material and the process that produced it. Keeping those identities separate allows a system to rebuild, audit, compare, or replace a learned component without losing its sources or falsely attributing their authority to the model.

Memory is the retention and later availability of information. It can be implemented in model parameters, external content, a purpose-built learned component, runtime state, or a combination of these. These forms have different costs, update paths, access controls, and guarantees. A system should name which form it uses and what retrieval or recall behavior it promises rather than treating every model as a memory store.

Runtime state is conditioned by a particular model, execution, and history. Reusing it with another model is a transfer between a producer and a receiver, not a default property of model replacement. Compatibility must be established for the specific pair and state representation, and the receiving system's behavior must be evaluated. Similar names or matching dimensions do not by themselves show that two states have the same meaning.

## Language and other representational systems

Language models are not defined by human prose alone. A model can learn patterns in human languages, programming languages, mathematical notation, or other structured representations. Its ability to predict or transform such sequences does not by itself show that it executes a program, follows a formal rule, or interprets a representation as a human does. The relevant capability depends on the data, objective, interface, and evidence for that use.

An AI system can use several representational systems and components without making them the same kind of thing. A text input is a representation; a language is the conventional system that gives expressions structure; a model is a computational transformation; and an answer is an output whose correctness depends on the task and evidence. Keeping these distinctions clear makes claims about language, knowledge, and intelligence more precise.

## What modularity provides

Modularity makes responsibilities, dependencies, and evidence explicit. It allows a system to retain sources and accumulated information while replacing a model, to use different models for different tasks, and to improve components at different rates. It does not promise that every component is interchangeable or that accumulated information will remain useful after a change. That depends on preserved contracts, lineage, rights, compatibility, and evaluation.

An AI system is therefore developed as a set of related but independently identifiable models, data, processes, states, and interfaces, joined by explicit relationships and evaluated as both components and a whole. The architecture can evolve as new capabilities are understood; its claims remain bounded by what has actually been modeled and demonstrated.

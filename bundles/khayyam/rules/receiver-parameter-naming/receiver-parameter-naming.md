# Receiver Binding
This rule states how a Method identifies its owner and how an executing method reaches its receiver value. The Khayyam guide defines the declaration form; this rule records the binding that the target implements.

## The rule
The owner group directly names the owning Type, as in `(Resolver)`. Each method activation binds its receiver value under that Type's name. It uses the same Type-name binding rule as the other signature groups; there is no special receiver keyword or parameter name.

```khayyam
tp Resolve mt (Resolver) (Request_URI) (Resolved_URI, err)
```

The owner may be any Type permitted in that owner position. This rule does not make the owner group a Variable declaration, allocation, singleton, or lifetime policy.

## Why it exists
The owner Type already identifies the method's receiver contract. Repeating a separate parameter name adds a second name to track and makes examples disagree with the activation binding. Binding the value under the owner Type name makes the receiver visible through the same name the signature declares.

## What this rule does not claim
- It does not impose casing, separators, or a naming convention on Type identifiers.
- It does not say that a Type name denotes one runtime object. Each invocation has its own activation and receiver binding unless a separate realization says otherwise.
- It does not change the language's independent restrictions on which Type roles may own a method or appear in an Abstraction-owned signature.
- It does not govern method names on the receiver; those are the [method verb phrases rule](../method-verb-phrases/method-verb-phrases.md) and [receiver method names rule](../receiver-method-names/receiver-method-names.md).

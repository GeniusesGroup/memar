---
Title: "Declaration Order"
Labels: Draft
Start Date: "2026-10-04"
ID: "497527"
---
# Declaration Order
This is the rule for where a method stands relative to the Type it belongs to, and where Variable Types that belong with that Type may stand. It is a repository convention, not a grammar requirement. The [Khayyam guide](../../../../modules-plugable/mind/language/programming/khayyam/khayyam.md#declaration-and-call-groups) states the declaration form and owner group without setting declaration order; this rule adds the local ordering policy. The [file layout rule](../file-layout/file-layout.md) orders contracts before bodies, but does not decide where a Type declaration stands relative to its Method declarations. The Variable-Type clause below is applied by `abstraction_bridge.py tidy --rule declaration-order` in [`targets/go/`](../../targets/go/abstraction_bridge.py).

## The rule
- **A method is declared after the Type it belongs to.** The receiver position names its owner Type ([Khayyam → Declaration and call groups](../../../../modules-plugable/mind/language/programming/khayyam/khayyam.md#declaration-and-call-groups)), so a method standing above its owner's declaration meets a reader with a name the file has not introduced:

  ```khayyam
  tp W32 in "modules/math/number/primitive/w32.kh"
  tp Event_Sequence vr { W32 }
  tp Event_Time vr { W32 }
  tp Event cp {
      Event_Date
      Event_Time
  }

  tp GetSequence mt (Event) () (W32)
  ```

- **The order binds each method to its own owner, and nothing else.** A file may declare several owners, and a method's place is fixed by where the owner Type is declared, not by where the file's other declarations stand. A method is also free of any order against a type it does not name.
- **An owner the file brings in with `in` is outside this rule.** `tp Type in "modules/math/type/protocol/type.kh"` puts the owner in another file, so no ordering of this one can place a method before it; the inclusion is where the reader meets the declaration.
- **An accessor on a capsule follows the observer abstraction's accessor of the same operation.** On the `Observer_X` / `Mutator_X` families ([observer and mutator rule](../../../../modules/math/type/rules/observer-mutator/observer-mutator.md)), `tp Observer_X ab` is followed by its accessors, and each capsule that holds the state declares its own accessor after its own declaration. This is the first clause applied to the families rather than a rule of its own, and the sources already keep it.
- **A Variable Type that belongs with a Type does not stand between that Type and its methods.** Owner-adjacent roles — Variable Types whose parent in the same unit is that Type (for example `R32_value vr { R32 }` beside `R32`) — are declared immediately before the Type, or after every method of that Type. They are never interleaved between the Type declaration and the methods that name it as owner. The same unit may forward-reference the Type name in a Variable Type written above it. Source rewrite moves an intervening role before its Type:

  ```khayyam
  tp R32_value vr { R32 }

  // R32 is the IEEE 754 binary32 computational format.
  tp R32 cp {
  }

  tp Addition mt (R32) (number, number) (R32_value, err)
  ```

## Why this exists
The reader of a `.kh` file meets declarations in the order the file writes them, and the owner group names a Type the reader needs to recognize. A method above its owner inverts that: the reader arrives at `(Event)` holding a type they have not been shown, and has to look downward to learn what the method is attached to. A Variable Type sitting between the Type and its methods breaks the same reading: the Type opens, a role interrupts, then methods resume — the Type–method block is no longer one contiguous introduction. The [import address rule](../import-address/import-address.md) makes this repository's files addressable units, and a file that cannot be read from its top without jumping is a file whose address does not tell the reader what it costs to read.

The sources are close to unanimous and not unanimous, which is why the rule is stated as a rule and not as a description. Of the 752 `mt` declarations under `modules/`, 745 name an owner their own file declares, and 734 of those put the owner first. The eleven that do not are named in this rule's handoff, because a governance rule that cannot say where its own sources stand is asserting rather than holding.

The observer and mutator families are the clearest case: across the 125 `mt` declarations in the `*.observers.kh` and `*.mutators.kh` companion files, none stands above its owner.

## Keep it or drop it
An organization may write every method before every type, or may let a tool's ordering decide, and remain conformant to the language — nothing in the grammar reads this rule's condition. What an organization may not do is read the language as requiring it, and this rule is what keeps that from happening here; see [What this rule does not claim](#what-this-rule-does-not-claim).

## What this rule does not claim
- It does not claim the grammar requires this order. Both orders analyze in the current realization; the [Khayyam guide](../../../../modules-plugable/mind/language/programming/khayyam/khayyam.md#declaration-and-call-groups) states the Method form without prescribing order, and the [file layout rule](../file-layout/file-layout.md) says the grammar does not require declaration order.
- It does not claim the grammar checks method-before-Type order. Satisfaction in this language is structural and by method name ([Abstraction → Abstraction Realization](../../../../modules/math/type-abstraction/type-abstraction.md#structural-satisfaction)), so a method resolves its owner from the Type reference in its owner group, not from where the owner was written. The Variable-Type clause is rewritten by `tidy --rule declaration-order`; method-before-Type order remains a reader convention without an automatic rewrite in that pass.
- It does not claim a method may not be declared before a type it does not name, nor that a file's declarations fall into two blocks. Each method is ordered against its own owner.
- The order of a type's **composition block** against its own methods, which the sources do not agree on, and of a method attached to a method, are not stated by this rule, because stating either would state a condition the sources do not hold themselves to.
- It does not replace the [file layout rule](../file-layout/file-layout.md), whose contracts-first order this one refines rather than restates: that rule is about contracts against bodies and about file size, and it stops at the declaration.

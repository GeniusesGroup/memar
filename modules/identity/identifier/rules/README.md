# Identifier Rules (`modules/identity/identifier/rules/`)
Rules for the shared identity a domain's subject follows. The general Memar concept of Rule is defined in [`modules/process/rule/rule.md`](../../../process/rule/rule.md); a Rule is held by the module that owns its subject ([Rule → Which Module a Rule Belongs To](../../../process/rule/rule.md#which-module-a-rule-belongs-to)).

| Rule | Subject | Tier | What it is |
| --- | --- | --- | --- |
| [A Domain Identifier Composes Identifier](./domain-identifier-composes-identifier/domain-identifier-composes-identifier.md) | How a domain names a retained subject | Governance | `<Subject>_Identifier` composes `Identifier`. A foreign subject alias is that domain's model on this domain's model (`GroupModel`), not its identifier observer |
| [Alternate Spellings Live Under URI](./alternate-spellings-under-uri/alternate-spellings-under-uri.md) | Earlier or alternate spellings of an Identifier | Governance | Mint only via `<Subject>_Identifier`; URN and other spellings live under `modules-plugable/identity/uri/edges/`, not Thing legacy edges |

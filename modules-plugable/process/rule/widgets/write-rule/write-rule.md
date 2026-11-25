---
Title: "Write Rule"
Labels: Draft
Start Date: 2026-11-22
---
# Write Rule
A widget of the pluggable part of [Rule](/modules/process/rule/rule.md). One call keeps a rule's title on its identifier and attaches the labels the caller supplies on that same identifier. It asks [Get_Has_Text](/modules/knowledge/content/services/get-has-text/protocol/get-has-text.kh) whether the content already has a text. When it has none, the call asks the text service to create the text and then links it. When it has one, this call does not write. A later change of that text is another call. The stored text is the source from which the rule's own services are developed; this call does not run them. The contract is [`write-rule.kh`](protocol/write-rule.kh).

The title is [Title_Keep](/modules-plugable/uri/title/services/keep-title/protocol/keep-title.kh), the existing text is [Get_Has_Text](/modules/knowledge/content/services/get-has-text/protocol/get-has-text.kh), the text is [Write_Text](/modules/knowledge/text/services/write-text/protocol/write-text.kh), the link from the content to that text is [Add_Has_Text](/modules/knowledge/content/services/add-has-text/protocol/add-has-text.kh), and each label is [Label_Attach](/modules/knowledge/label/services/attach-label/protocol/attach-label.kh). Joining those calls is this widget's work ([Widget Aggregates](/modules/computer/ui/rules/widget-aggregates/widget-aggregates.md)). The rule module does not define the text or the content.

The title and the labels sit on the rule's identifier. The caller passes that identifier, the content the text is linked to, the title, the text and the labels. Which labels those are is the caller's choice ([Kernel Neutrality](/modules/knowledge/modularity/rules/kernel-neutrality/kernel-neutrality.md)), so this call lives with the pluggable module.

The order is the title, the read of whether the content has a text, then the create and the link only when it has none, then each label. Between the create and the link the widget holds the text identifier the text service returns. A refusal is the refusal of the service that refused. A call that already succeeded remains.

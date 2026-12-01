---
Title: "Write Rule"
Labels: Draft
Start Date: 2026-11-22
---
# Write Rule
A widget of the pluggable part of [Rule](/modules/process/rule/rule.md). One call keeps the title on the Rule identifier, attaches the Rule and Module `Type_Is` facets to that same identifier, and ensures that an explanatory Content has Text. Labels are not attached to the Rule or Module identifier; labels belong to Content. The contract is [`write-rule.kh`](protocol/write-rule.kh).

The title is [Title_Keep](/modules-plugable/identity/uri/edges/title/services/keep-title/protocol/keep-title.kh). Type facets are recorded through [Put_Type_Is](/modules/computer/type/services/put-type-is/protocol/put-type-is.kh). The existing Text relation is read through Content's [Get_Has_Text](/modules/knowledge/content/services/get-has-text/protocol/get-has-text.kh); new stored text goes through [Write_Text](/modules/knowledge/text/services/write-text/protocol/write-text.kh), then the Content-to-Text relation through [Add_Has_Text](/modules/knowledge/content/services/add-has-text/protocol/add-has-text.kh). Joining those calls is this widget's work ([Widget Aggregates](/modules/computer/ui/rules/widget-aggregates/widget-aggregates.md)).

The caller passes the Rule identifier, explanatory Content identifier, title, and text. This widget gives the one identifier both the Rule and Module facets; it does not take a label list.

The order is to add the Type_Is facets, keep the title, read whether the Content already has Text, then create and link it only when absent. Between the create and the link the widget holds the Text identifier the Text service returns. A refusal is the refusal of the service that refused. A call that already succeeded remains.

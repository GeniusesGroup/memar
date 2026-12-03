---
Title: "Identity URI"
Labels: Draft
---
# URI

## Meaning
A URI value is Text that satisfies the URI syntax defined by RFC 3986. The shared value contract is [URI](../../net/uri/protocol/uri.kh), which composes [Text](../../../modules/knowledge/text/protocol/dt-text.kh). Parse_URI turns Text into a URI only when it satisfies the absolute URI syntax; arbitrary Text remains a Text value.

## URI identity
[URI_Identifier](./protocol/identifier.kh) identifies the URI node. [URI_Model](./protocol/model.kh) carries that node's typed URI value through the Text-owned URI edge. A spelling has one URI identity; the same spelling does not create another URI node.

The URI node is distinct from any node that refers to it or is referred to by it. A relation between a URI and Content, Type, or another subject belongs to the domain that owns that relation. URI services do not accept or return that other subject's Identifier.

## Services
[Parse_URI](./services/parse-uri/protocol/parse-uri.kh) accepts Text and returns a typed URI only when its syntax is valid. [Register_URI](./services/register-uri/protocol/register-uri.kh) registers a validated URI node and returns its URI_Identifier. [Get_URI_Identifier](./services/get-uri-identifier/protocol/get-uri-identifier.kh) retrieves the URI node identity for a validated spelling. [List_URI_Identifiers](./services/list-uri-identifiers/protocol/list-uri-identifiers.kh) pages through URI node identities.

## URI edge
The URI node carries one immutable, typed URI value through [edges/uri](./edges/uri/uri.md). The edge uses Text-domain storage and requires URI syntax. URI spellings and subject relations remain separate concerns.

## URI edges
Optional URI forms, schemes, and presentations live under [edges/](./edges/). Each edge owns its particular relation and validation; subject modules use their own Identifier contracts and model their own relation to a URI node. A preview link is an optional presentation ([preview-link widget](./widgets/preview-link/preview-link.md)).

---
Title: "Process Services — Get_Service"
Start Date: 2026-11-27
Labels: Draft
---
# Process Services — Get_Service
## Abstract
Returns one typed Service registration detail by exact Service_Identifier: the executable Service and its matching immutable Service_Registration metadata, selected from one registry entry. It does not invoke Do or return a collection.

## Contract
- [protocol/get-service.kh](protocol/get-service.kh)
- [protocol/get-service.metadata.eng.kh](protocol/get-service.metadata.eng.kh)
- [protocol/request.kh](protocol/request.kh)
- [protocol/response.kh](protocol/response.kh)

## Status
Khayyam Draft. The response composes the retrieved Service and its Process-owned Service_Registration from the same registry entry.

---
Title: "Process Service Go Generator"
Labels: Draft
---
# Go Generator

## Boundary

This pluggable module owns Go-targeted tools that transform Process Service declarations or source into Go service and SDK artifacts. Go syntax, Go HTTP adaptation, and Go-file transformations live here. Process Service owns the shared Service contract. Each service owns its behavior, and these tools generate the corresponding language-specific client artifacts.

## Services

The moved Go service folders are incomplete source-port drafts. Their contracts do not claim a working Go generator or runtime adapter until a realization and focused tests exist.

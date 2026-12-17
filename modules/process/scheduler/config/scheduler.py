# For license and copyright information please see the LEGAL file in the code repository
"""Artifact configuration. Changes require rebuilding the artifact."""

MAX_TIME_SLICE = 1.0
UNFINISHED_QUEUE_POLICY = "tail"

SELECTION_POLICY = "weight"

# Preserve registration order across waits for work sharing an exclusive resource.
PRESERVE_RESOURCE_ORDER = False

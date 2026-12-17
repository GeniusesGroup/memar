# For license and copyright information please see the LEGAL file in the code repository
"""Local service invocation SDK entry points."""
from modules.process.scheduler.adapters.service_invocation import (
    current_weight, invoke_service, management_invocation, service_invocation,
    service_scheduler, service_weight, use_scheduler,
)

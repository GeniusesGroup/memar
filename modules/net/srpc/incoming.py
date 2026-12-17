# For license and copyright information please see the LEGAL file in the code repository
"""Bind an authorized incoming sRPC call to work in the consuming runtime."""
from modules.process.scheduler.adapters.service_invocation import schedule_service_call


def invoke_incoming(service, socket, request, *, call_identifier=None):
    """The ingress handler owns the socket and the HandleIncoming invocation."""
    return schedule_service_call(
        service, request, lambda: service.HandleIncoming(socket, request),
        incoming=True, identifier=call_identifier,
        driver=getattr(service.Invoke, "__service_driver__", None),
    )

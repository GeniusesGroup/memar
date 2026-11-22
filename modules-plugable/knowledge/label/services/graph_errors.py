#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository


class GraphLabel_Error_Changed(Exception):
    pass


class GraphLabel_Error_Refused(Exception):
    pass


class GraphOpen_Error_NoProject(Exception):
    pass


class GraphOpen_Error_NotBound(Exception):
    pass


class GraphOpen_Error_Refused(Exception):
    pass


class ThingStores_Error_NoProjectPath(Exception):

    def __init__(self, message: str = 'a thing that is a UUID lives in the graph of a project; give --project-path') -> None:
        super().__init__(message)

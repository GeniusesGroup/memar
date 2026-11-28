#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import os
from bundles.memar_adaptor.fs.services.storage import Host_Path, URI_Path, host_path_at
from machine.console import note, step

KHAYYAM_ICON = URI_Path(".agents/vscode/extensions/khayyam-language/images/khayyam-file-icon.ico")

class MemarMachineFileIcon:
    def __init__(self, root: Host_Path):
        self.root = root

    def get_extension(self) -> str:
        return "kh"

    def get_icon(self) -> str:
        return host_path_at(self.root, KHAYYAM_ICON).resolve().as_uri()

def install_khayyam_file_icon(root: Host_Path) -> bool:
    if os.name != "nt":
        return False
    icon_path = host_path_at(root, KHAYYAM_ICON)
    if not icon_path.is_file():
        note(f"no Khayyam file icon to install: {icon_path} is not there")
        return False
    from machine.windows_file_icon import register_file_icon
    icon = MemarMachineFileIcon(root)
    changed = register_file_icon(icon.get_extension(), icon.get_icon())
    if changed:
        step("Khayyam file icon")
        note(f"registered the .{icon.get_extension()} icon -> {icon_path}")
    else:
        note(f"the .{icon.get_extension()} icon is already current")
    return changed

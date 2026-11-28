# For license and copyright information please see the LEGAL file in the code repository

"""Install the per-user login start for the resident HTTP gateway."""

from __future__ import annotations

import os
import plistlib
import shutil
import subprocess
from pathlib import Path
from bundles.memar_adaptor.fs.services.storage import Host_Path, URI_Path, Storage_Directory, Storage_File, host_path_at


def _launcher(root: Host_Path) -> Host_Path:
    return host_path_at(root, URI_Path("memar.cmd" if os.name == "nt" else "memar"))


def ensure(root: Host_Path) -> str:
    launcher = _launcher(root)
    if not Storage_File(launcher).exists():
        raise FileNotFoundError(f"the stable Memar launcher is missing: {launcher}")
    if os.name == "nt":
        import winreg
        command = f'"{launcher}" resident_serve'
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,
                                r"Software\Microsoft\Windows\CurrentVersion\Run", 0,
                                winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE) as key:
            try:
                existing, _ = winreg.QueryValueEx(key, "MemarResident")
            except OSError:
                existing = None
            if existing != command:
                winreg.SetValueEx(key, "MemarResident", 0, winreg.REG_SZ, command)
        return "registered the Memar resident to start at this user's Windows sign-in"
    if sys_platform() == "darwin":
        folder = host_path_at(Host_Path(Path.home()), URI_Path("Library/LaunchAgents"))
        Storage_Directory(folder).ensure()
        destination = host_path_at(folder, URI_Path("group.memar.resident.plist"))
        data = {
            "Label": "group.memar.resident",
            "ProgramArguments": [str(launcher), "resident_serve"],
            "RunAtLoad": True,
            "KeepAlive": True,
        }
        Storage_File(destination).replace_bytes(plistlib.dumps(data, sort_keys=True))
        subprocess.run(["launchctl", "bootstrap", f"gui/{os.getuid()}", str(destination)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        return f"registered the Memar resident in {destination}"
    systemctl = shutil.which("systemctl")
    if systemctl:
        folder = host_path_at(Host_Path(Path.home()), URI_Path(".config/systemd/user"))
        Storage_Directory(folder).ensure()
        destination = host_path_at(folder, URI_Path("memar-resident.service"))
        content = "\n".join((
            "[Unit]", "Description=Memar resident gateway", "",
            "[Service]", f"ExecStart=\"{launcher}\" resident_serve", "Restart=on-failure", "",
            "[Install]", "WantedBy=default.target", "",
        ))
        Storage_File(destination).replace_bytes(content.encode("utf-8"))
        subprocess.run([systemctl, "--user", "daemon-reload"], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=False)
        subprocess.run([systemctl, "--user", "enable", "--now", "memar-resident.service"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        return f"registered the Memar resident in {destination}"
    return "automatic resident startup is not configured on this system; run `memar resident_serve` after sign-in"


def sys_platform() -> str:
    import sys
    return sys.platform

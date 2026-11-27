# For license and copyright information please see the LEGAL file in the code repository

"""Install the per-user login start for the resident HTTP gateway."""

from __future__ import annotations

import os
import plistlib
import shutil
import subprocess
from pathlib import Path


def _launcher(root: Path) -> Path:
    return Path(root) / ("memar.cmd" if os.name == "nt" else "memar")


def ensure(root: Path) -> str:
    launcher = _launcher(root)
    if not launcher.is_file():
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
        folder = Path.home() / "Library" / "LaunchAgents"
        folder.mkdir(parents=True, exist_ok=True)
        destination = folder / "group.memar.resident.plist"
        data = {
            "Label": "group.memar.resident",
            "ProgramArguments": [str(launcher), "resident_serve"],
            "RunAtLoad": True,
            "KeepAlive": True,
        }
        with destination.open("wb") as stream:
            plistlib.dump(data, stream, sort_keys=True)
        subprocess.run(["launchctl", "bootstrap", f"gui/{os.getuid()}", str(destination)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        return f"registered the Memar resident in {destination}"
    systemctl = shutil.which("systemctl")
    if systemctl:
        folder = Path.home() / ".config" / "systemd" / "user"
        folder.mkdir(parents=True, exist_ok=True)
        destination = folder / "memar-resident.service"
        content = "\n".join((
            "[Unit]", "Description=Memar resident gateway", "",
            "[Service]", f"ExecStart=\"{launcher}\" resident_serve", "Restart=on-failure", "",
            "[Install]", "WantedBy=default.target", "",
        ))
        destination.write_text(content, encoding="utf-8", newline="\n")
        subprocess.run([systemctl, "--user", "daemon-reload"], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=False)
        subprocess.run([systemctl, "--user", "enable", "--now", "memar-resident.service"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        return f"registered the Memar resident in {destination}"
    return "automatic resident startup is not configured on this system; run `memar resident_serve` after sign-in"


def sys_platform() -> str:
    import sys
    return sys.platform

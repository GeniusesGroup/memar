#!/usr/bin/env python3
# For license and copyright information please see the LEGAL file in the code repository
from __future__ import annotations
import ctypes
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import url2pathname
try:
    import winreg
except ImportError:
    winreg = None

SHCNE_ASSOCCHANGED = 0x08000000
SHCNF_IDLIST = 0x0000

def native_icon_path(icon_uri: str) -> str:
    parsed = urlparse(icon_uri)
    if parsed.scheme != "file" or parsed.netloc not in ("", "localhost"):
        raise ValueError("the icon must be a local file URI")
    return str(Path(url2pathname(parsed.path)).resolve(strict=True))

def notify_shell() -> None:
    ctypes.windll.shell32.SHChangeNotify(SHCNE_ASSOCCHANGED, SHCNF_IDLIST, None, None)

def register_file_icon(extension: str, icon_uri: str) -> bool:
    if not extension or extension.startswith(".") or any(mark in extension for mark in ("/", "\\")):
        raise ValueError("the extension must be a suffix without a separator")
    if winreg is None:
        raise OSError("Windows registry access is unavailable")
    icon = native_icon_path(icon_uri)
    registry_path = rf"Software\Classes\.{extension}\DefaultIcon"
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, registry_path, 0, winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE) as key:
        try:
            current, _ = winreg.QueryValueEx(key, "")
        except FileNotFoundError:
            current = None
        if current == icon:
            return False
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, icon)
    notify_shell()
    return True

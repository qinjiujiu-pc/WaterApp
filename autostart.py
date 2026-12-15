"""Per-user autostart: HKCU Run on Windows, LaunchAgent plist on macOS."""
from __future__ import annotations

import plistlib
import sys
from pathlib import Path

# Windows
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
VALUE_NAME = "WaterApp"

# macOS
LAUNCH_LABEL = "com.waterapp.reminder"


def main_script() -> Path:
    return Path(__file__).resolve().parent / "main.py"


def launch_agent_args() -> list[str]:
    if getattr(sys, "frozen", False):
        return [sys.executable, "--minimized"]
    return [sys.executable, str(main_script()), "--minimized"]


def launch_agent_plist(args: list[str]) -> bytes:
    data = {
        "Label": LAUNCH_LABEL,
        "ProgramArguments": [str(a) for a in args],
        "RunAtLoad": True,
        "LimitLoadToSessionType": "Aqua",
    }
    return plistlib.dumps(data)


def launch_agent_path() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"{LAUNCH_LABEL}.plist"


def startup_command() -> str:
    if sys.platform == "darwin":
        args = launch_agent_args()
        return " ".join(f'"{a}"' if " " in a else a for a in args)
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" --minimized'
    python = Path(sys.executable)
    pythonw = python.with_name("pythonw.exe")
    interpreter = pythonw if pythonw.exists() else python
    return f'"{interpreter}" "{main_script()}" --minimized'


def _apply_windows(enabled: bool) -> bool:
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, VALUE_NAME, 0, winreg.REG_SZ, startup_command())
            else:
                try:
                    winreg.DeleteValue(key, VALUE_NAME)
                except FileNotFoundError:
                    pass
        return True
    except OSError:
        return False


def _apply_mac(enabled: bool) -> bool:
    path = launch_agent_path()
    try:
        if enabled:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(launch_agent_plist(launch_agent_args()))
        else:
            try:
                path.unlink()
            except FileNotFoundError:
                pass
        return True
    except OSError:
        return False


def apply(enabled: bool) -> bool:
    """Write or remove the per-user autostart entry. False means the OS refused."""
    if sys.platform == "win32":
        return _apply_windows(enabled)
    if sys.platform == "darwin":
        return _apply_mac(enabled)
    return True


def current_entry() -> str | None:
    if sys.platform == "win32":
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_QUERY_VALUE) as key:
                value, _ = winreg.QueryValueEx(key, VALUE_NAME)
                return value
        except OSError:
            return None
    if sys.platform == "darwin":
        try:
            data = plistlib.loads(launch_agent_path().read_bytes())
            return " ".join(str(arg) for arg in data.get("ProgramArguments", []))
        except (OSError, plistlib.InvalidFileException, ValueError):
            return None
    return None

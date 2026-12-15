"""Platform tray facade: Windows uses tray_win, macOS uses tray_mac."""
from __future__ import annotations

import sys

if sys.platform == "darwin":
    from tray_mac import TrayIcon
else:
    from tray_win import TrayIcon

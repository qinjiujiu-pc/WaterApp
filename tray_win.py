"""System tray icon on its own Windows message-pump thread (pywin32)."""
from __future__ import annotations

import queue
import threading
from typing import Callable

import win32api
import win32con
import win32gui

WM_TRAY = win32con.WM_APP + 1
WM_STOP = win32con.WM_APP + 2
WM_SETTIP = win32con.WM_APP + 3

MENU = {
    1001: "open",
    1010: "toggle:eye",
    1011: "toggle:water",
    1012: "toggle:stand",
    1020: "pause:15",
    1021: "pause:30",
    1022: "pause:60",
    1023: "resume",
    1099: "quit",
}


class TrayIcon:
    def __init__(self, icon_path: str, commands: "queue.Queue[str]",
                 feature_state: Callable[[], dict[str, bool]], tooltip: str = "健康提醒"):
        self.icon_path = icon_path
        self.commands = commands
        self.feature_state = feature_state
        self.tooltip = tooltip
        self.hwnd: int | None = None
        self._ready = threading.Event()
        self._thread = threading.Thread(target=self._run, name="tray", daemon=True)
        self._hicon: int | None = None

    def start(self) -> None:
        self._thread.start()
        self._ready.wait(3)

    def stop(self) -> None:
        if self.hwnd:
            try:
                win32gui.PostMessage(self.hwnd, WM_STOP, 0, 0)
            except Exception:
                pass
        self._thread.join(2)

    def set_tooltip(self, text: str) -> None:
        self.tooltip = text
        if self.hwnd:
            try:
                win32gui.PostMessage(self.hwnd, WM_SETTIP, 0, 0)
            except Exception:
                pass

    # -- tray thread -------------------------------------------------------
    def _run(self) -> None:
        hinst = win32api.GetModuleHandle(None)
        wc = win32gui.WNDCLASS()
        wc.hInstance = hinst
        wc.lpszClassName = "WaterAppTrayWindow"
        wc.lpfnWndProc = self._wndproc
        atom = win32gui.RegisterClass(wc)
        hwnd = win32gui.CreateWindow(atom, "WaterAppTrayWindow", 0, 0, 0, 0, 0, 0, 0, hinst, None)
        self.hwnd = hwnd
        self._hicon = win32gui.LoadImage(
            0, self.icon_path, win32con.IMAGE_ICON, 0, 0,
            win32con.LR_LOADFROMFILE | win32con.LR_DEFAULTSIZE,
        )
        nid = (hwnd, 0, win32gui.NIF_ICON | win32gui.NIF_MESSAGE | win32gui.NIF_TIP,
               WM_TRAY, self._hicon, self.tooltip)
        win32gui.Shell_NotifyIcon(win32gui.NIM_ADD, nid)
        self._nid = nid
        self._ready.set()
        win32gui.PumpMessages()

    def _update_tip(self) -> None:
        try:
            win32gui.Shell_NotifyIcon(
                win32gui.NIM_MODIFY,
                (self.hwnd, 0, win32gui.NIF_TIP, WM_TRAY, self._hicon, self.tooltip),
            )
        except Exception:
            pass

    def _wndproc(self, hwnd, msg, wparam, lparam):
        if msg == WM_TRAY:
            if lparam == win32con.WM_LBUTTONUP:
                self.commands.put("open")
            elif lparam == win32con.WM_RBUTTONUP:
                self._show_menu(hwnd)
        elif msg == WM_STOP:
            try:
                win32gui.Shell_NotifyIcon(win32gui.NIM_DELETE, (hwnd, 0))
            except Exception:
                pass
            win32gui.DestroyWindow(hwnd)
            return 0
        elif msg == WM_SETTIP:
            self._update_tip()
        elif msg == win32con.WM_COMMAND:
            cmd = MENU.get(win32api.LOWORD(wparam))
            if cmd:
                self.commands.put(cmd)
        elif msg == win32con.WM_DESTROY:
            win32gui.PostQuitMessage(0)
        return win32gui.DefWindowProc(hwnd, msg, wparam, lparam)

    def _show_menu(self, hwnd) -> None:
        menu = win32gui.CreatePopupMenu()
        state = self.feature_state()
        win32gui.AppendMenu(menu, win32con.MF_STRING, 1001, "打开主界面")
        win32gui.AppendMenu(menu, win32con.MF_SEPARATOR, 0, "")
        for item_id, key, label in (
            (1010, "eye", "护眼提醒"),
            (1011, "water", "喝水提醒"),
            (1012, "stand", "久坐提醒"),
        ):
            flags = win32con.MF_STRING | (win32con.MF_CHECKED if state.get(key) else win32con.MF_UNCHECKED)
            win32gui.AppendMenu(menu, flags, item_id, label)
        win32gui.AppendMenu(menu, win32con.MF_SEPARATOR, 0, "")
        win32gui.AppendMenu(menu, win32con.MF_STRING, 1020, "暂停 15 分钟")
        win32gui.AppendMenu(menu, win32con.MF_STRING, 1021, "暂停 30 分钟")
        win32gui.AppendMenu(menu, win32con.MF_STRING, 1022, "暂停 60 分钟")
        win32gui.AppendMenu(menu, win32con.MF_STRING, 1023, "恢复提醒")
        win32gui.AppendMenu(menu, win32con.MF_SEPARATOR, 0, "")
        win32gui.AppendMenu(menu, win32con.MF_STRING, 1099, "退出")
        x, y = win32api.GetCursorPos()
        win32gui.SetForegroundWindow(hwnd)
        cmd = win32gui.TrackPopupMenu(
            menu, win32con.TPM_RIGHTBUTTON | win32con.TPM_RETURNCMD, x, y, 0, hwnd, None
        )
        if cmd:
            command = MENU.get(cmd)
            if command:
                self.commands.put(command)
        win32gui.PostMessage(hwnd, win32con.WM_NULL, 0, 0)
        win32gui.DestroyMenu(menu)

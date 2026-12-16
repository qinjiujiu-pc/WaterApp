"""WaterApp entry point: single instance, tray, timer loop."""
from __future__ import annotations

import copy
import os
import queue
import subprocess
import sys
import time
import tkinter as tk
import traceback
from tkinter import messagebox

import autostart
import config
import reminders
import tray
import ui

MUTEX_NAME = "Local\\WaterApp_SingleInstance"


def _is_active(now: float, cfg: dict) -> bool:
    lt = time.localtime(now)
    return reminders.is_active(lt.tm_hour * 60 + lt.tm_min, cfg)


def _acquire_mutex():
    if sys.platform == "win32":
        try:
            import win32api
            import win32event
            import winerror

            handle = win32event.CreateMutex(None, False, MUTEX_NAME)
            already = win32api.GetLastError() == winerror.ERROR_ALREADY_EXISTS
            return handle, already
        except Exception:
            return None, False
    # macOS/Linux: hold an exclusive lock on a file for the process lifetime.
    try:
        path = config.config_dir() / "app.lock"
        path.parent.mkdir(parents=True, exist_ok=True)
        handle = open(path, "a+")
        try:
            import fcntl

            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            handle.close()
            return None, True
        return handle, False
    except OSError:
        return None, False


def _play_sound() -> None:
    if sys.platform == "win32":
        import winsound

        winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)
    elif sys.platform == "darwin":
        subprocess.Popen(
            ["afplay", "/System/Library/Sounds/Glass.aiff"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


class App:
    def __init__(self, root: tk.Tk, mutex=None):
        self.root = root
        self.mutex = mutex
        self.cfg = config.load_config()
        icon_file = "tray.png" if sys.platform == "darwin" else "app.ico"
        self.icon_path = ui.resource_path(os.path.join("assets", icon_file))
        self.commands: "queue.Queue[str]" = queue.Queue()
        self.popup = None
        self.settings_dialog = None

        now = time.time()
        self.engine = reminders.Engine(
            {k: self.cfg[k]["interval_min"] * 60 for k in reminders.FEATURES},
            {k: self.cfg[k]["enabled"] for k in reminders.FEATURES},
            now,
        )
        # Default on: keep the Run entry pointing at the current executable.
        autostart.apply(self.cfg["autostart"])

        self.window = ui.MainWindow(root, self)
        self.tray = tray.TrayIcon(self.icon_path, self.commands, self.feature_state)
        self.tray.start()
        self._tray_paused = False
        self._sync_tray_tip(now)
        root.after(100, self._poll_commands)
        root.after(200, self._tick)

    # -- commands from tray -------------------------------------------------
    def feature_state(self) -> dict[str, bool]:
        return {k: bool(self.cfg[k]["enabled"]) for k in reminders.FEATURES}

    def _poll_commands(self) -> None:
        while True:
            try:
                cmd = self.commands.get_nowait()
            except queue.Empty:
                break
            self._handle_command(cmd)
        self.root.after(100, self._poll_commands)

    def _handle_command(self, cmd: str) -> None:
        if cmd == "open":
            self.window.show()
        elif cmd.startswith("toggle:"):
            key = cmd.split(":", 1)[1]
            if key in reminders.FEATURES:
                new_cfg = copy.deepcopy(self.cfg)
                new_cfg[key]["enabled"] = not new_cfg[key]["enabled"]
                self.apply_settings(new_cfg)
        elif cmd.startswith("pause:"):
            self.pause(int(cmd.split(":", 1)[1]))
        elif cmd == "resume":
            self.resume()
        elif cmd == "quit":
            self.quit()

    # -- timer loop ---------------------------------------------------------
    def _tick(self) -> None:
        try:
            now = time.time()
            active = _is_active(now, self.cfg)
            fired = self.engine.next_fire(now, active, self.popup is not None)
            if fired:
                self._show_reminder(fired)
            self.window.refresh(now, self.cfg, self.engine, active)
            self._sync_tray_tip(now)
        except Exception:
            traceback.print_exc()
        finally:
            self.root.after(200, self._tick)

    def _sync_tray_tip(self, now: float) -> None:
        paused = self.engine.is_paused(now)
        if paused != self._tray_paused:
            self._tray_paused = paused
            self.tray.set_tooltip("健康提醒 · 已暂停" if paused else "健康提醒")

    # -- reminders ----------------------------------------------------------
    def _show_reminder(self, key: str) -> None:
        if self.cfg["sound"]:
            try:
                _play_sound()
            except Exception:
                pass
        try:
            self.popup = ui.ReminderPopup(
                self.root, key, self.cfg,
                on_close=self._popup_closed, on_snooze=self._snooze,
            )
        except Exception:
            self.popup = None
            traceback.print_exc()

    def _popup_closed(self) -> None:
        self.popup = None

    def _close_popup(self) -> None:
        popup = self.popup
        if popup is not None:
            try:
                popup.close()
            except Exception:
                self.popup = None

    def _snooze(self, key: str) -> None:
        self.engine.snooze(key, time.time(), 600)

    # -- user actions -------------------------------------------------------
    def set_feature(self, key: str, enabled: bool) -> None:
        new_cfg = copy.deepcopy(self.cfg)
        new_cfg[key]["enabled"] = bool(enabled)
        self.apply_settings(new_cfg)

    def pause(self, minutes: int) -> None:
        now = time.time()
        self.engine.pause(now, minutes * 60)
        self._close_popup()
        self._sync_tray_tip(now)
        self.window.refresh(now, self.cfg, self.engine, _is_active(now, self.cfg))

    def resume(self) -> None:
        now = time.time()
        self.engine.resume(now)
        self._sync_tray_tip(now)
        self.window.refresh(now, self.cfg, self.engine, _is_active(now, self.cfg))

    def apply_settings(self, new_cfg: dict) -> None:
        now = time.time()
        old = self.cfg
        for key in reminders.FEATURES:
            old_interval = old[key]["interval_min"] * 60
            new_interval = new_cfg[key]["interval_min"] * 60
            if new_interval != old_interval:
                self.engine.set_interval(key, new_interval, now)
            if bool(new_cfg[key]["enabled"]) != bool(old[key]["enabled"]):
                self.engine.set_enabled(key, new_cfg[key]["enabled"], now)
        if new_cfg["autostart"] != old["autostart"]:
            if not autostart.apply(new_cfg["autostart"]):
                messagebox.showwarning(
                    "健康提醒", "无法写入开机自启设置，请检查系统权限。", parent=self.root
                )
        self.cfg = new_cfg
        self.window.set_topmost(new_cfg["topmost"])
        try:
            config.save_config(new_cfg)
        except OSError:
            messagebox.showwarning("健康提醒", "保存设置失败，请检查磁盘空间。", parent=self.root)
        self.window.refresh(now, self.cfg, self.engine, _is_active(now, self.cfg))

    def open_settings(self) -> None:
        dlg = self.settings_dialog
        if dlg is not None:
            try:
                if dlg.winfo_exists():
                    dlg.lift()
                    dlg.focus_set()
                    return
            except tk.TclError:
                pass
        self.settings_dialog = ui.SettingsDialog(self.root, self)

    def quit(self) -> None:
        self._close_popup()
        try:
            if self.settings_dialog is not None and self.settings_dialog.winfo_exists():
                self.settings_dialog.destroy()
        except tk.TclError:
            pass
        try:
            self.tray.stop()
        except Exception:
            pass
        try:
            self.root.destroy()
        except tk.TclError:
            pass


def main() -> None:
    ui.enable_dpi_awareness()
    ui.init_scale()
    mutex, already_running = _acquire_mutex()
    if already_running:
        root = tk.Tk()
        root.withdraw()
        hint = "屏幕右上角的菜单栏" if sys.platform == "darwin" else "屏幕右下角的托盘"
        messagebox.showinfo("健康提醒", f"程序已在运行，可在{hint}中找到它。")
        root.destroy()
        return

    minimized = "--minimized" in sys.argv
    root = tk.Tk()
    if minimized:
        root.withdraw()
    app = App(root, mutex)
    if sys.platform == "darwin":
        try:
            root.createcommand("tk::mac::ReopenApplication", app.window.show)
            root.createcommand("tk::mac::Quit", app.quit)
        except tk.TclError:
            pass
    root.mainloop()


if __name__ == "__main__":
    main()

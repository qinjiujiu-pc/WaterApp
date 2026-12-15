"""macOS GUI smoke check: Tk mainloop + NSStatusItem creation + menu actions.

Run on macOS only: python tests/mac_smoke.py
"""
import os
import sys
import time
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main() -> None:
    if sys.platform != "darwin":
        print("macOS GUI smoke: skipped (not macOS)")
        return

    import autostart
    import main
    import ui

    autostart.apply = lambda enabled: True  # avoid touching LaunchAgents on CI
    ui.enable_dpi_awareness()
    ui.init_scale()
    root = tk.Tk()
    app = main.App(root, mutex=None)
    state = {"ok": False}

    def check() -> None:
        assert app.tray._status_item is not None, "menu bar item was not created"
        menu = app.tray._menu
        handler = app.tray._handler
        handler.menuWillOpen_(menu)

        # First item is "Open": its action must enqueue "open".
        handler.menuAction_(menu.itemAtIndex_(0))
        assert app.commands.get_nowait() == "open"

        # The Pause 15 min item must enqueue "pause:15".
        pause_item = next(i for i in menu.itemArray() if i.tag() == 1020)
        handler.menuAction_(pause_item)
        cmd = app.commands.get_nowait()
        assert cmd == "pause:15", cmd
        app._handle_command(cmd)
        assert app.engine.is_paused(time.time())
        app.resume()

        app.tray.set_tooltip("健康提醒 · 已暂停")
        state["ok"] = True
        root.after(200, app.quit)

    root.after(800, check)
    root.mainloop()
    assert state["ok"], "smoke checks did not run"
    assert app.tray._status_item is None, "menu bar item was not removed"
    print("macOS GUI smoke OK")


if __name__ == "__main__":
    main()

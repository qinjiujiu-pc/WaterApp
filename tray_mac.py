"""macOS menu bar icon (NSStatusItem via PyObjC)."""
from __future__ import annotations

import queue
from typing import Callable

import AppKit
import objc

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

FEATURE_ITEMS = (
    (1010, "eye", "护眼提醒"),
    (1011, "water", "喝水提醒"),
    (1012, "stand", "久坐提醒"),
)


class _MenuHandler(AppKit.NSObject):
    def initWithOwner_(self, owner):
        self = objc.super(_MenuHandler, self).init()
        if self is None:
            return None
        self._owner = owner
        return self

    def menuAction_(self, sender):
        command = MENU.get(int(sender.tag()))
        if command:
            self._owner.commands.put(command)

    def menuWillOpen_(self, menu):
        state = self._owner.feature_state()
        for key, item in self._owner.toggle_items.items():
            item.setState_(1 if state.get(key) else 0)


class TrayIcon:
    def __init__(self, icon_path: str, commands: "queue.Queue[str]",
                 feature_state: Callable[[], dict[str, bool]], tooltip: str = "健康提醒"):
        self.icon_path = icon_path
        self.commands = commands
        self.feature_state = feature_state
        self.tooltip = tooltip
        self.toggle_items: dict[str, object] = {}
        self._status_item = None
        self._menu = None
        self._handler = None

    def start(self) -> None:
        AppKit.NSApplication.sharedApplication()
        image = AppKit.NSImage.alloc().initWithContentsOfFile_(self.icon_path)
        if image is not None:
            image.setTemplate_(True)
            image.setSize_((20.0, 20.0))

        self._handler = _MenuHandler.alloc().initWithOwner_(self)
        menu = AppKit.NSMenu.alloc().init()
        menu.setAutoenablesItems_(False)
        menu.setDelegate_(self._handler)
        self._add_item(menu, "打开主界面", 1001)
        menu.addItem_(AppKit.NSMenuItem.separatorItem())
        for item_id, key, label in FEATURE_ITEMS:
            self.toggle_items[key] = self._add_item(menu, label, item_id)
        menu.addItem_(AppKit.NSMenuItem.separatorItem())
        self._add_item(menu, "暂停 15 分钟", 1020)
        self._add_item(menu, "暂停 30 分钟", 1021)
        self._add_item(menu, "暂停 60 分钟", 1022)
        self._add_item(menu, "恢复提醒", 1023)
        menu.addItem_(AppKit.NSMenuItem.separatorItem())
        self._add_item(menu, "退出", 1099)
        self._menu = menu

        item = AppKit.NSStatusBar.systemStatusBar().statusItemWithLength_(
            AppKit.NSVariableStatusItemLength
        )
        item.setMenu_(menu)
        button = item.button()
        if image is not None:
            button.setImage_(image)
        button.setToolTip_(self.tooltip)
        self._status_item = item

    def _add_item(self, menu, title: str, item_id: int):
        item = AppKit.NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
            title, "menuAction:", ""
        )
        item.setTarget_(self._handler)
        item.setTag_(item_id)
        menu.addItem_(item)
        return item

    def stop(self) -> None:
        if self._status_item is not None:
            AppKit.NSStatusBar.systemStatusBar().removeStatusItem_(self._status_item)
            self._status_item = None

    def set_tooltip(self, text: str) -> None:
        self.tooltip = text
        if self._status_item is not None:
            self._status_item.button().setToolTip_(text)

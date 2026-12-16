"""Tkinter UI: modern flat cards, custom toggles, toast popups and settings."""
from __future__ import annotations

import copy
import ctypes
import math
import os
import sys
import time
import tkinter as tk
from tkinter import messagebox
from typing import Optional

from PIL import Image, ImageDraw, ImageTk

from reminders import FEATURES, parse_hhmm

# ---------------------------------------------------------------- theme ----
BG = "#F4F6FB"
CARD = "#FFFFFF"
BORDER = "#E6EAF2"
TEXT = "#1B2430"
MUTED = "#7A8494"
SOFT = "#F1F4F9"
ACCENT = "#4F7CFF"
DANGER = "#E5484D"
TRACK = "#E8ECF4"
FONT = "PingFang SC" if sys.platform == "darwin" else "Microsoft YaHei UI"

FEATURE_STYLE = {
    "eye": {"accent": "#6366F1", "soft": "#EEF1FF", "title": "护眼提醒", "icon": "eye"},
    "water": {"accent": "#0EA5E9", "soft": "#E5F5FD", "title": "喝水提醒", "icon": "water"},
    "stand": {"accent": "#10B981", "soft": "#E4F8F1", "title": "久坐提醒", "icon": "stand"},
}

S = 1.0


def enable_dpi_awareness() -> None:
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def init_scale() -> None:
    global S
    if sys.platform != "win32":
        S = 1.0
        return
    dpi = 96
    try:
        dpi = int(ctypes.windll.user32.GetDpiForSystem())
    except Exception:
        pass
    S = max(1.0, min(3.0, dpi / 96.0))


def px(value: float) -> int:
    return int(round(value * S))


def resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return os.path.join(base, rel)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), rel)


def work_area(screen_w: int = 1920, screen_h: int = 1080) -> tuple[int, int, int, int]:
    if sys.platform != "win32":
        return 0, 0, screen_w, screen_h
    from ctypes import wintypes

    rect = wintypes.RECT()
    try:
        if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
            return rect.left, rect.top, rect.right, rect.bottom
    except Exception:
        pass
    return 0, 0, screen_w, screen_h


def fmt_mmss(seconds: float) -> str:
    seconds = max(0, int(round(seconds)))
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def shade(color: str, factor: float) -> str:
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02X%02X%02X" % (max(0, min(255, int(r * factor))),
                              max(0, min(255, int(g * factor))),
                              max(0, min(255, int(b * factor))))


# ------------------------------------------------------- generated images --
_photo_cache: dict = {}


def rounded_image(w: int, h: int, radius: int, fill: str,
                  outline: Optional[str] = None, outline_width: int = 0) -> ImageTk.PhotoImage:
    key = ("round", w, h, radius, fill, outline, outline_width)
    if key in _photo_cache:
        return _photo_cache[key]
    ss = 3
    img = Image.new("RGBA", (max(1, w) * ss, max(1, h) * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle(
        (0, 0, max(1, w) * ss - 1, max(1, h) * ss - 1),
        radius=max(0, radius) * ss, fill=fill, outline=outline,
        width=max(0, outline_width) * ss,
    )
    img = img.resize((max(1, w), max(1, h)), Image.Resampling.LANCZOS)
    photo = ImageTk.PhotoImage(img)
    _photo_cache[key] = photo
    return photo


def _toggle_photo(w: int, h: int, on: bool, accent: str) -> ImageTk.PhotoImage:
    key = ("toggle", w, h, on, accent)
    if key in _photo_cache:
        return _photo_cache[key]
    ss = 4
    W, H = w * ss, h * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    bg = accent if on else "#C9D1DE"
    draw.rounded_rectangle((0, 0, W - 1, H - 1), radius=H // 2, fill=bg)
    pad = 3 * ss
    d = H - 2 * pad
    x = (W - pad - d) if on else pad
    draw.ellipse((x, pad, x + d, pad + d), fill="#FFFFFF")
    img = img.resize((w, h), Image.Resampling.LANCZOS)
    photo = ImageTk.PhotoImage(img)
    _photo_cache[key] = photo
    return photo


_icon_cache: dict = {}


def feature_icon(kind: str, accent: str, soft: str, size: int) -> ImageTk.PhotoImage:
    key = ("icon", kind, accent, soft, size)
    if key in _icon_cache:
        return _icon_cache[key]
    ss = 4
    n = size * ss
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((0, 0, n - 1, n - 1), fill=soft)
    cx = n / 2
    if kind == "eye":
        hw, hh = n * 0.27, n * 0.165
        cy = n * 0.5
        points = []
        for i in range(41):
            t = -1 + 2 * i / 40
            points.append((cx + t * hw, cy - hh * math.sqrt(max(0.0, 1 - t * t))))
        for i in range(41):
            t = 1 - 2 * i / 40
            points.append((cx + t * hw, cy + hh * math.sqrt(max(0.0, 1 - t * t))))
        d.polygon(points, fill=accent)
        r = n * 0.10
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=soft)
        r2 = n * 0.055
        d.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=accent)
    elif kind == "water":
        r = n * 0.205
        cy = n * 0.585
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=accent)
        d.polygon(
            [(cx, n * 0.20), (cx - r * 0.80, cy - r * 0.35), (cx + r * 0.80, cy - r * 0.35)],
            fill=accent,
        )
        hr = n * 0.05
        d.ellipse((cx - r * 0.55 - hr, cy - r * 0.15 - hr, cx - r * 0.55 + hr, cy - r * 0.15 + hr),
                  fill="#FFFFFF")
    else:  # stretch / stand up figure
        line = n * 0.075
        head_r = n * 0.085
        d.ellipse((cx - head_r, n * 0.20, cx + head_r, n * 0.20 + 2 * head_r), fill=accent)
        points = [
            ((cx, n * 0.40), (cx, n * 0.63)),
            ((cx, n * 0.44), (n * 0.27, n * 0.30)),
            ((cx, n * 0.44), (n * 0.73, n * 0.30)),
            ((cx, n * 0.63), (n * 0.36, n * 0.82)),
            ((cx, n * 0.63), (n * 0.64, n * 0.82)),
        ]
        for p1, p2 in points:
            d.line((p1, p2), fill=accent, width=int(line))
            for (x, y) in (p1, p2):
                r = line / 2
                d.ellipse((x - r, y - r, x + r, y + r), fill=accent)
    img = img.resize((size, size), Image.Resampling.LANCZOS)
    photo = ImageTk.PhotoImage(img)
    _icon_cache[key] = photo
    return photo


# -------------------------------------------------------------- widgets ----
_btn_counter = __import__("itertools").count()


class CanvasButton:
    def __init__(self, canvas: tk.Canvas, x: int, y: int, w: int, h: int, text: str,
                 command, *, fill: str = ACCENT, fg: str = "#FFFFFF",
                 hover: Optional[str] = None, border: Optional[str] = None,
                 radius: Optional[int] = None, font_px: int = 13, bold: bool = False):
        self.canvas = canvas
        self.command = command
        r = radius if radius is not None else h // 2
        ow = max(1, int(round(S))) if border else 0
        self._normal = rounded_image(w, h, r, fill, border, ow)
        self._hover = rounded_image(w, h, r, hover or shade(fill, 0.94), border, ow)
        self.tag = f"button{next(_btn_counter)}"
        self.img = canvas.create_image(x, y, anchor="nw", image=self._normal, tags=(self.tag,))
        self.text = canvas.create_text(
            x + w // 2, y + h // 2, text=text, fill=fg, tags=(self.tag,),
            font=(FONT, -int(font_px), "bold" if bold else "normal"),
        )
        canvas.tag_bind(self.tag, "<Enter>", self._enter)
        canvas.tag_bind(self.tag, "<Leave>", self._leave)
        canvas.tag_bind(self.tag, "<Button-1>", self._click)

    def _enter(self, _event=None):
        if not self.is_visible():
            return
        self.canvas.itemconfigure(self.img, image=self._hover)
        self.canvas.config(cursor="hand2")

    def _leave(self, _event=None):
        self.canvas.itemconfigure(self.img, image=self._normal)
        self.canvas.config(cursor="")

    def _click(self, _event=None):
        if self.is_visible() and self.command:
            self.command()

    def is_visible(self) -> bool:
        return self.canvas.itemcget(self.img, "state") != "hidden"

    def set_visible(self, visible: bool) -> None:
        self.canvas.itemconfigure(self.tag, state="normal" if visible else "hidden")


class Toggle:
    def __init__(self, canvas: tk.Canvas, x: int, y: int, w: int, h: int, on: bool,
                 accent: str, command=None):
        self.canvas = canvas
        self.w, self.h = w, h
        self.accent = accent
        self.command = command
        self.on = bool(on)
        self.tag = f"toggle{id(self)}"
        self.img = canvas.create_image(
            x, y, anchor="nw", image=_toggle_photo(w, h, self.on, accent), tags=(self.tag,)
        )
        canvas.tag_bind(self.tag, "<Button-1>", self._click)
        canvas.tag_bind(self.tag, "<Enter>", lambda e: canvas.config(cursor="hand2"))
        canvas.tag_bind(self.tag, "<Leave>", lambda e: canvas.config(cursor=""))

    def _click(self, _event=None):
        self.set(not self.on)
        if self.command:
            self.command(self.on)

    def set(self, on: bool) -> None:
        on = bool(on)
        if on == self.on:
            return
        self.on = on
        self.canvas.itemconfigure(self.img, image=_toggle_photo(self.w, self.h, self.on, self.accent))


# ----------------------------------------------------------- main window ----
class MainWindow:
    def __init__(self, root: tk.Tk, controller):
        self.root = root
        self.controller = controller
        base_w, base_h = 420, 618
        W, H = px(base_w), px(base_h)
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        x = max(0, (sw - W) // 2)
        y = max(0, (sh - H) // 2 - px(20))
        root.title("健康提醒")
        root.configure(bg=BG)
        root.geometry(f"{W}x{H}+{x}+{y}")
        root.resizable(False, False)
        if controller.cfg.get("topmost"):
            root.attributes("-topmost", True)
        if sys.platform != "darwin":
            try:
                root.iconbitmap(resource_path(os.path.join("assets", "app.ico")))
            except Exception:
                pass
        root.protocol("WM_DELETE_WINDOW", self.hide)

        c = tk.Canvas(root, width=W, height=H, bg=BG, highlightthickness=0)
        c.pack(fill="both", expand=True)
        self.canvas = c
        self.base_w, self.base_h = base_w, base_h

        # header
        c.create_text(px(24), px(22), anchor="nw", text="健康提醒", fill=TEXT,
                      font=(FONT, -px(23), "bold"))
        c.create_text(px(24), px(60), anchor="nw", text="照顾好自己，从每一次休息开始",
                      fill=MUTED, font=(FONT, -px(12)))

        # status pill
        pill_x, pill_y, pill_w, pill_h = 312, 30, 84, 28
        c.create_image(px(pill_x), px(pill_y), anchor="nw",
                       image=rounded_image(px(pill_w), px(pill_h), px(14), CARD, BORDER,
                                           max(1, int(round(S)))))
        self.pill_dot = c.create_oval(px(pill_x + 12), px(pill_y + 10), px(pill_x + 20),
                                      px(pill_y + 18), fill="#22C55E", outline="")
        self.pill_text = c.create_text(px(pill_x + 27), px(pill_y + 14), anchor="w",
                                       text="工作中", fill="#4B5563", font=(FONT, -px(11)))

        # reminder cards
        card_x, card_w, card_h = 24, 372, 98
        self.cards: dict[str, dict] = {}
        for index, key in enumerate(FEATURES):
            style = FEATURE_STYLE[key]
            y0 = 94 + index * (card_h + 12)
            c.create_image(px(card_x), px(y0), anchor="nw",
                           image=rounded_image(px(card_w), px(card_h), px(20), CARD, BORDER,
                                               max(1, int(round(S)))))
            icon = feature_icon(style["icon"], style["accent"], style["soft"], px(46))
            c.create_image(px(card_x + 18), px(y0 + 26), anchor="nw", image=icon)
            title = c.create_text(px(card_x + 78), px(y0 + 21), anchor="nw", text=style["title"],
                                  fill=TEXT, font=(FONT, -px(16), "bold"))
            sub = c.create_text(px(card_x + 78), px(y0 + 47), anchor="nw", text="",
                                fill=MUTED, font=(FONT, -px(12)))
            nxt = c.create_text(px(card_x + 78), px(y0 + 68), anchor="nw", text="",
                                fill=style["accent"], font=(FONT, -px(11)))
            toggle = Toggle(c, px(card_x + card_w - 18 - 46), px(y0 + 36), px(46), px(26), True,
                            style["accent"],
                            command=lambda on, k=key: self.controller.set_feature(k, on))
            self.cards[key] = {"title": title, "sub": sub, "next": nxt, "toggle": toggle}

        # pause card
        self.pause_x, self.pause_y, self.pause_w, self.pause_h = 24, 424, 372, 108
        px0, py0 = self.pause_x, self.pause_y
        c.create_image(px(px0), px(py0), anchor="nw",
                       image=rounded_image(px(self.pause_w), px(self.pause_h), px(20), CARD, BORDER,
                                           max(1, int(round(S)))))
        c.create_text(px(px0 + 20), px(py0 + 18), anchor="nw", text="全局暂停", fill=TEXT,
                      font=(FONT, -px(14), "bold"))
        self.pause_status = c.create_text(px(px0 + self.pause_w - 20), px(py0 + 20), anchor="ne",
                                          text="未暂停", fill=MUTED, font=(FONT, -px(12)))
        self.resume_btn = CanvasButton(
            c, px(px0 + self.pause_w - 20 - 56), px(py0 + 13), px(56), px(28), "恢复",
            self.controller.resume, fill="#EEF2FF", fg=ACCENT, hover="#E0E8FF",
            font_px=px(12), bold=True,
        )
        self.resume_btn.set_visible(False)
        btn_w, btn_h, gap = 105, 34, 8
        for i, minutes in enumerate((15, 30, 60)):
            bx = px0 + 20 + i * (btn_w + gap)
            CanvasButton(c, px(bx), px(py0 + 46), px(btn_w), px(btn_h), f"{minutes} 分钟",
                         lambda m=minutes: self.controller.pause(m),
                         fill=SOFT, fg=TEXT, hover="#E7ECF5", font_px=px(12))

        # footer
        footer_y = 552
        CanvasButton(c, px(24), px(footer_y), px(181), px(42), "设置",
                     self.controller.open_settings, fill=CARD, fg=TEXT, hover="#F7F9FC",
                     border="#DDE3EF", font_px=px(13))
        CanvasButton(c, px(215), px(footer_y), px(181), px(42), "退出",
                     self.controller.quit, fill=CARD, fg=DANGER, hover="#FFF5F5",
                     border="#F1D6D8", font_px=px(13))

    # -- window visibility --------------------------------------------------
    def hide(self) -> None:
        self.root.withdraw()

    def show(self) -> None:
        self.root.deiconify()
        self.root.lift()
        self.root.attributes("-topmost", True)
        if not self.controller.cfg.get("topmost"):
            self.root.after(150, self._drop_topmost)

    def set_topmost(self, on: bool) -> None:
        self.root.attributes("-topmost", bool(on))

    def _drop_topmost(self) -> None:
        try:
            self.root.attributes("-topmost", False)
        except tk.TclError:
            pass

    # -- periodic refresh ---------------------------------------------------
    def refresh(self, now: float, cfg: dict, engine, active: bool) -> None:
        c = self.canvas
        paused = engine.is_paused(now)
        for key in FEATURES:
            style = FEATURE_STYLE[key]
            enabled = bool(cfg[key]["enabled"])
            card = self.cards[key]
            card["toggle"].set(enabled)
            c.itemconfigure(card["title"], fill=TEXT if enabled else "#A6AEBC")
            c.itemconfigure(card["sub"], fill=MUTED if enabled else "#BAC2CE")
            if key == "eye":
                sub = f"每 {cfg['eye']['interval_min']} 分钟 · 远眺 {cfg['eye']['duration_sec']} 秒"
            elif key == "water":
                sub = f"每 {cfg['water']['interval_min']} 分钟 · 喝一杯水"
            else:
                sub = f"每 {cfg['stand']['interval_min']} 分钟 · 活动 {cfg['stand']['duration_min']} 分钟"
            c.itemconfigure(card["sub"], text=sub)
            if not enabled:
                text, color = "已关闭", MUTED
            elif paused:
                text, color = "已暂停", MUTED
            elif not active:
                text, color = "免打扰中", MUTED
            else:
                due = engine.due[key]
                remaining = (due - now) if due is not None else 0
                text, color = f"下次提醒 {fmt_mmss(remaining)}", style["accent"]
            c.itemconfigure(card["next"], text=text, fill=color)

        if paused:
            c.itemconfigure(self.pause_status, text=f"剩余 {fmt_mmss(engine.pause_remaining(now))}",
                            fill="#D97706")
            c.coords(self.pause_status, px(self.pause_x + self.pause_w - 20 - 56 - 8),
                     px(self.pause_y + 20))
            self.resume_btn.set_visible(True)
            pill, dot = "已暂停", "#F59E0B"
        else:
            c.itemconfigure(self.pause_status, text="未暂停", fill=MUTED)
            c.coords(self.pause_status, px(self.pause_x + self.pause_w - 20), px(self.pause_y + 20))
            self.resume_btn.set_visible(False)
            if active:
                pill, dot = "工作中", "#22C55E"
            else:
                pill, dot = "休息中", "#94A3B8"
        c.itemconfigure(self.pill_text, text=pill)
        c.itemconfigure(self.pill_dot, fill=dot)


# -------------------------------------------------------------- popups ------
class ReminderPopup(tk.Toplevel):
    def __init__(self, master: tk.Tk, key: str, cfg: dict, on_close, on_snooze):
        super().__init__(master)
        self.withdraw()
        self.key = key
        self._on_close = on_close
        self._on_snooze = on_snooze
        self._closed = False
        self._after_id = None
        style = FEATURE_STYLE[key]
        if key == "eye":
            self.duration = max(1, int(cfg["eye"]["duration_sec"]))
            title = "护眼时间到"
            msg = f"看向 6 米（20 英尺）外，远眺 {cfg['eye']['duration_sec']} 秒"
            primary, secondary = "已远眺", None
        elif key == "water":
            self.duration = 60
            title = "该喝水了"
            msg = "起身喝一杯水，给身体补补水"
            primary, secondary = "喝过了", "稍后 10 分钟"
        else:
            self.duration = 60
            title = "起来活动一下"
            msg = f"站起来伸展 {cfg['stand']['duration_min']} 分钟，放松肩颈和腰背"
            primary, secondary = "知道了", None

        self.overrideredirect(True)
        self.attributes("-topmost", True)
        W, H = px(372), px(150)
        c = tk.Canvas(self, width=W, height=H, bg=CARD, highlightthickness=px(1),
                      highlightbackground=BORDER, bd=0)
        c.pack()
        self.canvas = c

        icon = feature_icon(style["icon"], style["accent"], style["soft"], px(44))
        c.create_image(px(20), px(20), anchor="nw", image=icon)
        c.create_text(px(76), px(20), anchor="nw", text=title, fill=TEXT,
                      font=(FONT, -px(15), "bold"))
        c.create_text(px(76), px(46), anchor="nw", text=msg, fill=MUTED,
                      font=(FONT, -px(12)), width=px(258))
        c.create_text(px(372 - 16), px(20), anchor="ne", text="×", fill="#9AA3B2",
                      font=(FONT, -px(18)), tags=("close",))
        c.tag_bind("close", "<Button-1>", lambda e: self.close())
        c.tag_bind("close", "<Enter>", lambda e: c.config(cursor="hand2"))
        c.tag_bind("close", "<Leave>", lambda e: c.config(cursor=""))

        bar_x, bar_y, bar_w, bar_h = px(20), px(94), px(332), px(4)
        c.create_image(bar_x, bar_y, anchor="nw",
                       image=rounded_image(bar_w, bar_h, bar_h // 2, TRACK))
        self._bar = c.create_rectangle(bar_x, bar_y, bar_x + bar_w, bar_y + bar_h,
                                       fill=style["accent"], outline="", width=0)
        self._bar_x, self._bar_y, self._bar_w, self._bar_h = bar_x, bar_y, bar_w, bar_h

        btn_y, btn_h = px(106), px(30)
        right = px(372 - 20)
        ghost_w = px(54)
        ghost_x = right - ghost_w
        CanvasButton(c, ghost_x, btn_y, ghost_w, btn_h, "关闭", self.close,
                     fill=CARD, fg=MUTED, hover="#F4F6FB", border=BORDER, font_px=px(12))
        cursor = ghost_x - px(8)
        if secondary:
            sec_w = px(112)
            cursor -= sec_w
            CanvasButton(c, cursor, btn_y, sec_w, btn_h, secondary, self._snooze,
                         fill=SOFT, fg=TEXT, hover="#E8EDF6", font_px=px(12))
            cursor -= px(8)
        pri_w = px(84)
        cursor -= pri_w
        CanvasButton(c, cursor, btn_y, pri_w, btn_h, primary, self.close,
                     fill=style["accent"], fg="#FFFFFF", hover=shade(style["accent"], 0.9),
                     font_px=px(12), bold=True)

        self._count = c.create_text(
            px(20), btn_y + btn_h // 2, anchor="w", text="",
            fill=style["accent"] if key == "eye" else MUTED, font=(FONT, -px(11)),
        )

        left, _top, _right, bottom = work_area(self.winfo_screenwidth(), self.winfo_screenheight())
        geo_x = left + px(16)
        geo_y = bottom - H - px(16)
        self.geometry(f"{W + 2}x{H + 2}+{geo_x}+{geo_y}")
        self._start = time.monotonic()
        self.deiconify()
        self._tick()

    def _tick(self) -> None:
        if self._closed:
            return
        remaining = self.duration - (time.monotonic() - self._start)
        if remaining <= 0:
            self.close()
            return
        frac = remaining / max(1, self.duration)
        self.canvas.coords(
            self._bar, self._bar_x, self._bar_y,
            self._bar_x + int(self._bar_w * frac), self._bar_y + self._bar_h,
        )
        secs = int(math.ceil(remaining))
        text = f"还剩 {secs} 秒" if self.key == "eye" else f"{secs} 秒"
        self.canvas.itemconfigure(self._count, text=text)
        self._after_id = self.after(200, self._tick)

    def _snooze(self) -> None:
        if self._on_snooze:
            self._on_snooze(self.key)
        self.close()

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except tk.TclError:
                pass
        try:
            self.destroy()
        except tk.TclError:
            pass
        if self._on_close:
            self._on_close()


# ------------------------------------------------------------- settings -----
def _read_int(widget: tk.Spinbox, lo: int, hi: int, name: str) -> int:
    raw = str(widget.get()).strip()
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"{name}需要填写整数") from None
    if not (lo <= value <= hi):
        raise ValueError(f"{name}需要在 {lo}–{hi} 之间")
    return value


class SettingsDialog(tk.Toplevel):
    def __init__(self, master: tk.Tk, controller):
        super().__init__(master)
        self.controller = controller
        self.title("设置")
        self.configure(bg=BG)
        self.resizable(False, False)
        try:
            self.transient(master)
        except tk.TclError:
            pass

        W, H = px(460), px(630)
        master.update_idletasks()
        if master.state() == "normal":
            x = master.winfo_rootx() + (master.winfo_width() - W) // 2
            y = master.winfo_rooty() + (master.winfo_height() - H) // 2
        else:
            x = (self.winfo_screenwidth() - W) // 2
            y = (self.winfo_screenheight() - H) // 2
        x = max(0, min(x, self.winfo_screenwidth() - W))
        y = max(0, min(y, self.winfo_screenheight() - H))
        self.geometry(f"{W}x{H}+{x}+{y}")
        self.protocol("WM_DELETE_WINDOW", self._close)

        c = tk.Canvas(self, width=W, height=H, bg=BG, highlightthickness=0)
        c.pack(fill="both", expand=True)
        self.canvas = c
        cfg = controller.cfg

        c.create_text(px(24), px(26), anchor="nw", text="设置", fill=TEXT,
                      font=(FONT, -px(22), "bold"))
        c.create_text(px(460 - 24), px(28), anchor="ne", text="×", fill="#9AA3B2",
                      font=(FONT, -px(18)), tags=("dlgclose",))
        c.tag_bind("dlgclose", "<Button-1>", lambda e: self._close())
        c.tag_bind("dlgclose", "<Enter>", lambda e: c.config(cursor="hand2"))
        c.tag_bind("dlgclose", "<Leave>", lambda e: c.config(cursor=""))

        # card 1: intervals
        self._card(76, 166)
        c.create_text(px(44), px(90), anchor="nw", text="提醒间隔", fill="#8A93A3",
                      font=(FONT, -px(12)))
        row = self._row(116)
        self._left_label(row, "护眼提醒")
        right = tk.Frame(row, bg=CARD)
        right.pack(side="right")
        self._unit(right, "每")
        self.sp_eye_interval = self._spin(right, cfg["eye"]["interval_min"], 1, 240, 5)
        self._unit(right, "分钟  ·  远眺")
        self.sp_eye_duration = self._spin(right, cfg["eye"]["duration_sec"], 5, 300, 5)
        self._unit(right, "秒")

        row = self._row(152)
        self._left_label(row, "喝水提醒")
        right = tk.Frame(row, bg=CARD)
        right.pack(side="right")
        self._unit(right, "每")
        self.sp_water_interval = self._spin(right, cfg["water"]["interval_min"], 1, 480, 5)
        self._unit(right, "分钟")

        row = self._row(188)
        self._left_label(row, "久坐提醒")
        right = tk.Frame(row, bg=CARD)
        right.pack(side="right")
        self._unit(right, "每")
        self.sp_stand_interval = self._spin(right, cfg["stand"]["interval_min"], 1, 480, 5)
        self._unit(right, "分钟  ·  活动")
        self.sp_stand_duration = self._spin(right, cfg["stand"]["duration_min"], 1, 30, 1)
        self._unit(right, "分钟")

        # card 2: quiet hours
        self._card(254, 132)
        c.create_text(px(44), px(268), anchor="nw", text="免打扰时段", fill="#8A93A3",
                      font=(FONT, -px(12)))
        row = self._row(292)
        self._left_label(row, "工作时段")
        self.t_work = self._toggle(row, cfg["work"]["enabled"], ACCENT)
        times = tk.Frame(row, bg=CARD)
        times.pack(side="right", padx=(0, px(8)))
        self.en_work_start = self._entry(times, cfg["work"]["start"])
        self._unit(times, "至", padx=px(6))
        self.en_work_end = self._entry(times, cfg["work"]["end"])

        row = self._row(328)
        self._left_label(row, "午休静默")
        self.t_lunch = self._toggle(row, cfg["work"]["lunch_enabled"], ACCENT)
        times = tk.Frame(row, bg=CARD)
        times.pack(side="right", padx=(0, px(8)))
        self.en_lunch_start = self._entry(times, cfg["work"]["lunch_start"])
        self._unit(times, "至", padx=px(6))
        self.en_lunch_end = self._entry(times, cfg["work"]["lunch_end"])

        # card 3: general
        self._card(398, 148)
        c.create_text(px(44), px(412), anchor="nw", text="通用", fill="#8A93A3",
                      font=(FONT, -px(12)))
        row = self._row(434, h=30)
        self._left_label(row, "开机自启")
        self.t_autostart = self._toggle(row, cfg["autostart"], ACCENT)
        row = self._row(468, h=30)
        self._left_label(row, "提示音")
        self.t_sound = self._toggle(row, cfg["sound"], ACCENT)
        row = self._row(502, h=30)
        self._left_label(row, "窗口置顶")
        self.t_topmost = self._toggle(row, cfg["topmost"], ACCENT)

        CanvasButton(c, px(24), px(566), px(201), px(40), "取消", self._close,
                     fill=CARD, fg=TEXT, hover="#F7F9FC", border="#DDE3EF", font_px=px(13))
        CanvasButton(c, px(235), px(566), px(201), px(40), "保存", self._save,
                     fill=ACCENT, fg="#FFFFFF", hover=shade(ACCENT, 0.9),
                     font_px=px(13), bold=True)

        try:
            self.grab_set()
        except tk.TclError:
            pass

    # -- helpers -------------------------------------------------------------
    def _card(self, y: int, h: int) -> None:
        self.canvas.create_image(
            px(24), px(y), anchor="nw",
            image=rounded_image(px(412), px(h), px(20), CARD, BORDER, max(1, int(round(S)))),
        )

    def _row(self, y: int, h: int = 32) -> tk.Frame:
        frame = tk.Frame(self.canvas, bg=CARD)
        self.canvas.create_window(px(44), px(y), anchor="nw", window=frame,
                                  width=px(372), height=px(h))
        return frame

    def _left_label(self, parent: tk.Frame, text: str) -> tk.Label:
        label = tk.Label(parent, text=text, bg=CARD, fg=TEXT, font=(FONT, -px(13)))
        label.pack(side="left")
        return label

    def _unit(self, parent: tk.Frame, text: str, padx: int = 0) -> tk.Label:
        label = tk.Label(parent, text=text, bg=CARD, fg=MUTED, font=(FONT, -px(12)))
        label.pack(side="left", padx=padx)
        return label

    def _spin(self, parent: tk.Frame, value: int, lo: int, hi: int, step: int) -> tk.Spinbox:
        sb = tk.Spinbox(
            parent, from_=lo, to=hi, increment=step, width=4, justify="center",
            relief="flat", bd=0, bg=SOFT, fg=TEXT, buttonbackground=SOFT,
            font=(FONT, -px(13)), highlightthickness=1, highlightbackground="#E3E8F1",
            highlightcolor=ACCENT, insertbackground=TEXT,
        )
        sb.delete(0, "end")
        sb.insert(0, str(value))
        sb.pack(side="left", ipady=px(2))
        return sb

    def _entry(self, parent: tk.Frame, value: str) -> tk.Entry:
        entry = tk.Entry(
            parent, width=5, justify="center", relief="flat", bd=0, bg=SOFT, fg=TEXT,
            font=(FONT, -px(13)), highlightthickness=1, highlightbackground="#E3E8F1",
            highlightcolor=ACCENT, insertbackground=TEXT,
        )
        entry.insert(0, value)
        entry.pack(side="left", ipady=px(2))
        return entry

    def _toggle(self, parent: tk.Frame, value: bool, accent: str) -> Toggle:
        cv = tk.Canvas(parent, width=px(46), height=px(26), bg=CARD, highlightthickness=0, bd=0)
        cv.pack(side="right")
        return Toggle(cv, 0, 0, px(46), px(26), value, accent)

    # -- actions -------------------------------------------------------------
    def _save(self) -> None:
        cfg = copy.deepcopy(self.controller.cfg)
        try:
            cfg["eye"]["interval_min"] = _read_int(self.sp_eye_interval, 1, 240, "护眼间隔")
            cfg["eye"]["duration_sec"] = _read_int(self.sp_eye_duration, 5, 300, "远眺时长")
            cfg["water"]["interval_min"] = _read_int(self.sp_water_interval, 1, 480, "喝水间隔")
            cfg["stand"]["interval_min"] = _read_int(self.sp_stand_interval, 1, 480, "久坐提醒间隔")
            cfg["stand"]["duration_min"] = _read_int(self.sp_stand_duration, 1, 30, "活动时长")
            work = cfg["work"]
            work["start"] = self.en_work_start.get().strip()
            work["end"] = self.en_work_end.get().strip()
            work["lunch_start"] = self.en_lunch_start.get().strip()
            work["lunch_end"] = self.en_lunch_end.get().strip()
            parse_hhmm(work["start"])
            parse_hhmm(work["end"])
            parse_hhmm(work["lunch_start"])
            parse_hhmm(work["lunch_end"])
            if parse_hhmm(work["start"]) == parse_hhmm(work["end"]):
                raise ValueError("工作时段的开始和结束不能相同")
            if parse_hhmm(work["lunch_start"]) == parse_hhmm(work["lunch_end"]):
                raise ValueError("午休时段的开始和结束不能相同")
            work["enabled"] = self.t_work.on
            work["lunch_enabled"] = self.t_lunch.on
            cfg["autostart"] = self.t_autostart.on
            cfg["sound"] = self.t_sound.on
            cfg["topmost"] = self.t_topmost.on
        except ValueError as exc:
            messagebox.showwarning("设置", str(exc), parent=self)
            return
        self.controller.apply_settings(cfg)
        self._close()

    def _close(self) -> None:
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()

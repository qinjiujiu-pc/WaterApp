"""Pure reminder scheduling logic: no Qt/Tk, fully unit-testable."""
from __future__ import annotations

from typing import Dict, Optional

FEATURES = ("eye", "water", "stand")


def parse_hhmm(text: str) -> int:
    """Parse 'HH:MM' into minutes since midnight. Raises ValueError when invalid."""
    parts = str(text).strip().split(":")
    if len(parts) != 2:
        raise ValueError("时间格式应为 HH:MM")
    try:
        hour, minute = int(parts[0]), int(parts[1])
    except ValueError:
        raise ValueError("时间格式应为 HH:MM") from None
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("时间超出范围")
    return hour * 60 + minute


def in_window(minutes: int, start: int, end: int) -> bool:
    """[start, end) with support for windows crossing midnight. Empty when start == end."""
    if start <= end:
        return start <= minutes < end
    return minutes >= start or minutes < end


def is_active(now_minutes: int, cfg: dict) -> bool:
    """True when reminders may fire at now_minutes (work hours and lunch considered)."""
    work = cfg.get("work", {})
    if not work.get("enabled", True):
        return True
    try:
        start, end = parse_hhmm(work["start"]), parse_hhmm(work["end"])
    except (KeyError, ValueError):
        return True
    if not in_window(now_minutes, start, end):
        return False
    if work.get("lunch_enabled", True):
        try:
            lunch_start = parse_hhmm(work["lunch_start"])
            lunch_end = parse_hhmm(work["lunch_end"])
        except (KeyError, ValueError):
            return True
        if in_window(now_minutes, lunch_start, lunch_end):
            return False
    return True


class Engine:
    """Per-feature countdown timers driven by a monotonic-ish wall clock (seconds)."""

    BLOCK_DELAY = 60.0

    def __init__(self, intervals: Dict[str, float], enabled: Dict[str, bool], now: float):
        self.intervals = {k: max(1.0, float(intervals[k])) for k in FEATURES}
        self.enabled = {k: bool(enabled.get(k, False)) for k in FEATURES}
        self.due: Dict[str, Optional[float]] = {
            k: (now + self.intervals[k] if self.enabled[k] else None) for k in FEATURES
        }
        self._pause_started: Optional[float] = None
        self._pause_until: Optional[float] = None

    # -- pause -------------------------------------------------------------
    def is_paused(self, now: float) -> bool:
        return self._pause_until is not None and now < self._pause_until

    def pause_remaining(self, now: float) -> float:
        if not self.is_paused(now):
            return 0.0
        return self._pause_until - now  # type: ignore[operator]

    def pause(self, now: float, seconds: float) -> None:
        self._expire_pause(now)
        if not self.is_paused(now):
            self._pause_started = now
        self._pause_until = now + seconds

    def resume(self, now: float) -> None:
        """Resume (early or after pause expired); timers keep their remaining time."""
        if self._pause_started is None or self._pause_until is None:
            return
        end = min(now, self._pause_until)
        elapsed = end - self._pause_started
        if elapsed > 0:
            for key, due in self.due.items():
                if due is not None:
                    self.due[key] = due + elapsed
        self._pause_started = None
        self._pause_until = None

    def _expire_pause(self, now: float) -> None:
        if self._pause_until is not None and now >= self._pause_until:
            self.resume(now)

    # -- feature settings --------------------------------------------------
    def _base(self, now: float) -> float:
        self._expire_pause(now)
        if self.is_paused(now):
            # New timers must be shifted by the whole pause once it ends.
            return self._pause_started if self._pause_started is not None else now
        return now

    def set_enabled(self, key: str, on: bool, now: float) -> None:
        self.enabled[key] = bool(on)
        self.due[key] = self._base(now) + self.intervals[key] if on else None

    def set_interval(self, key: str, seconds: float, now: float) -> None:
        self.intervals[key] = max(1.0, float(seconds))
        if self.enabled[key]:
            self.due[key] = self._base(now) + self.intervals[key]

    def snooze(self, key: str, now: float, seconds: float) -> None:
        if self.enabled[key]:
            self.due[key] = self._base(now) + seconds

    # -- firing ------------------------------------------------------------
    def next_fire(self, now: float, active: bool, blocked: bool) -> Optional[str]:
        """Return at most one feature that should fire now, else None."""
        self._expire_pause(now)
        if self.is_paused(now):
            return None
        candidates = [
            k for k in FEATURES
            if self.enabled[k] and self.due[k] is not None and self.due[k] <= now  # type: ignore[operator]
        ]
        if not candidates:
            return None
        key = min(candidates, key=lambda k: self.due[k])  # type: ignore[arg-type]
        if not active:
            self.due[key] = now + self.intervals[key]
            return None
        if blocked:
            self.due[key] = now + self.BLOCK_DELAY
            return None
        self.due[key] = now + self.intervals[key]
        return key

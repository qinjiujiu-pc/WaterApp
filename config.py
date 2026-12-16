"""JSON configuration: %APPDATA%\\WaterApp on Windows, Application Support on macOS."""
from __future__ import annotations

import copy
import json
import os
import sys
from pathlib import Path
from typing import Any

from reminders import parse_hhmm

APP_NAME = "WaterApp"


def config_dir() -> Path:
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / APP_NAME
    if sys.platform != "win32":
        base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
        return Path(base) / APP_NAME
    base = os.environ.get("APPDATA") or str(Path.home())
    return Path(base) / APP_NAME


def config_path() -> Path:
    return config_dir() / "config.json"


DEFAULT_CONFIG: dict[str, Any] = {
    "eye": {"enabled": True, "interval_min": 20, "duration_sec": 20},
    "water": {"enabled": True, "interval_min": 30},
    "stand": {"enabled": True, "interval_min": 60, "duration_min": 2},
    "work": {
        "enabled": True,
        "start": "09:00",
        "end": "18:00",
        "lunch_enabled": True,
        "lunch_start": "12:00",
        "lunch_end": "13:30",
    },
    "autostart": True,
    "sound": True,
    "topmost": False,
}


def _bool(src: Any, key: str, default: bool) -> bool:
    value = src.get(key, default) if isinstance(src, dict) else default
    return value if isinstance(value, bool) else default


def _int(src: Any, key: str, lo: int, hi: int, default: int) -> int:
    value = src.get(key, default) if isinstance(src, dict) else default
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return default
    return max(lo, min(hi, int(value)))


def _time(src: Any, key: str, default: str) -> str:
    value = src.get(key, default) if isinstance(src, dict) else default
    try:
        minutes = parse_hhmm(value)
    except (TypeError, ValueError):
        return default
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def normalize(raw: Any) -> dict[str, Any]:
    """Merge stored data over defaults and coerce invalid values."""
    cfg = copy.deepcopy(DEFAULT_CONFIG)
    if not isinstance(raw, dict):
        return cfg

    eye, raw_eye = cfg["eye"], raw.get("eye", {})
    eye["enabled"] = _bool(raw_eye, "enabled", eye["enabled"])
    eye["interval_min"] = _int(raw_eye, "interval_min", 1, 240, eye["interval_min"])
    eye["duration_sec"] = _int(raw_eye, "duration_sec", 5, 300, eye["duration_sec"])

    water, raw_water = cfg["water"], raw.get("water", {})
    water["enabled"] = _bool(raw_water, "enabled", water["enabled"])
    water["interval_min"] = _int(raw_water, "interval_min", 1, 480, water["interval_min"])

    stand, raw_stand = cfg["stand"], raw.get("stand", {})
    stand["enabled"] = _bool(raw_stand, "enabled", stand["enabled"])
    stand["interval_min"] = _int(raw_stand, "interval_min", 1, 480, stand["interval_min"])
    stand["duration_min"] = _int(raw_stand, "duration_min", 1, 30, stand["duration_min"])

    work, raw_work = cfg["work"], raw.get("work", {})
    work["enabled"] = _bool(raw_work, "enabled", work["enabled"])
    work["start"] = _time(raw_work, "start", work["start"])
    work["end"] = _time(raw_work, "end", work["end"])
    if parse_hhmm(work["start"]) == parse_hhmm(work["end"]):
        work["start"], work["end"] = DEFAULT_CONFIG["work"]["start"], DEFAULT_CONFIG["work"]["end"]
    work["lunch_enabled"] = _bool(raw_work, "lunch_enabled", work["lunch_enabled"])
    work["lunch_start"] = _time(raw_work, "lunch_start", work["lunch_start"])
    work["lunch_end"] = _time(raw_work, "lunch_end", work["lunch_end"])
    if parse_hhmm(work["lunch_start"]) == parse_hhmm(work["lunch_end"]):
        work["lunch_start"] = DEFAULT_CONFIG["work"]["lunch_start"]
        work["lunch_end"] = DEFAULT_CONFIG["work"]["lunch_end"]

    cfg["autostart"] = _bool(raw, "autostart", cfg["autostart"])
    cfg["sound"] = _bool(raw, "sound", cfg["sound"])
    cfg["topmost"] = _bool(raw, "topmost", cfg["topmost"])
    return cfg


def load_config(path: Path | None = None) -> dict[str, Any]:
    path = Path(path) if path is not None else config_path()
    raw: Any = {}
    try:
        raw = json.loads(path.read_text("utf-8"))
    except (OSError, ValueError):
        raw = {}
    return normalize(raw)


def save_config(cfg: dict[str, Any], path: Path | None = None) -> None:
    path = Path(path) if path is not None else config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), "utf-8")
    os.replace(tmp, path)

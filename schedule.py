"""Settings and reminder timing. No GUI code, so it is easy to test."""
import json
from datetime import datetime, time, timedelta
from pathlib import Path

CONFIG_DIR = Path.home() / ".sip-pet"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULTS = {
    "use_interval": True,
    "interval_min": 45,
    "active_from": "08:00",
    "active_to": "16:00",
    "goal": 8,              # sips a day
    "times": [],            # fixed times, e.g. ["10:00", "15:30"]
    "snooze_min": 10,
    "animal": "foxling",
    "color": "",           # empty = the animal's natural color
    "accessories": [],
    "message": "",          # empty = the pet picks its own lines
}
OLD_DEFAULT_MESSAGE = "Time for a sip of water!"


def parse_time(text):
    return datetime.strptime(text.strip(), "%H:%M").time()


def load_config(path=CONFIG_FILE):
    try:
        stored = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        stored = {}
    if stored.get("message") == OLD_DEFAULT_MESSAGE:     # saved by an earlier version
        del stored["message"]
    return {**DEFAULTS, **stored}


def save_config(cfg, path=CONFIG_FILE):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def _in_window(t, start, end):
    if start <= end:
        return start <= t <= end
    return t >= start or t <= end   # window spans midnight


def _next_at(after, t: time):
    """First datetime strictly after `after` with clock time t."""
    candidate = datetime.combine(after.date(), t)
    return candidate if candidate > after else candidate + timedelta(days=1)


def next_reminder(after, cfg):
    """Next reminder following `after`, or None if nothing is configured."""
    candidates = [_next_at(after, parse_time(t)) for t in cfg["times"]]
    if cfg["use_interval"]:
        due = after + timedelta(minutes=cfg["interval_min"])
        start, end = parse_time(cfg["active_from"]), parse_time(cfg["active_to"])
        if not _in_window(due.time(), start, end):
            due = _next_at(due, start)
        candidates.append(due)
    return min(candidates, default=None)

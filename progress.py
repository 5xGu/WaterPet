"""Today's sips and what they unlock. No GUI code."""
import json
import random
from datetime import datetime, time
from pathlib import Path

import schedule
import sprites

FILE = schedule.CONFIG_DIR / "progress.json"
MAX_FRIENDS = 2


def fresh(day):
    return {"day": day.isoformat(), "sips": 0, "celebrated": False}


def load(day, path=FILE):
    """Today's progress; every day starts from zero."""
    try:
        stored = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        stored = {}
    if stored.get("day") != day.isoformat():
        return fresh(day)
    return {**fresh(day), **stored}


def save(state, path=FILE):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state), encoding="utf-8")


def friend_count(sips, goal):
    """A first friend joins at a third of the goal, a second at two thirds."""
    return min(MAX_FRIENDS, sips * (MAX_FRIENDS + 1) // goal)


def friends(cfg, sips):
    """Which animals come along: picked at random every time."""
    others = [name for name in sprites.SPECIES if name != cfg["animal"]]
    return random.sample(others, friend_count(sips, cfg["goal"]))


def day_end(now, cfg):
    start, end = schedule.parse_time(cfg["active_from"]), schedule.parse_time(cfg["active_to"])
    if end <= start:                 # "00:00" or a night window: celebrate before midnight
        end = time(23, 59)
    return datetime.combine(now.date(), end)


def campfire_due(state, cfg, now):
    return (not state["celebrated"] and state["sips"] >= cfg["goal"]
            and now >= day_end(now, cfg))

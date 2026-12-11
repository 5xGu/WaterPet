"""Today's sips, the streak, and what they unlock. No GUI code."""
import json
import random
from datetime import date, datetime, time, timedelta
from pathlib import Path

import schedule
import sprites

FILE = schedule.CONFIG_DIR / "progress.json"
MAX_FRIENDS = 2
DAY_STARTS = 4       # o'clock: a late night still counts for the day before


def day_of(now):
    """The day that a moment counts for."""
    return (now - timedelta(hours=DAY_STARTS)).date()


def fresh(day, before=None):
    """A new day. The streak carries over from `before`."""
    before = before or {}
    return {"day": day.isoformat(), "sips": 0, "celebrated": False,
            "streak": before.get("streak", 0), "goal_day": before.get("goal_day", "")}


def load(day, path=FILE):
    """Today's progress; every day starts with zero sips."""
    try:
        stored = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        stored = {}
    if stored.get("day") != day.isoformat():
        return fresh(day, stored)
    return {**fresh(day), **stored}


def save(state, path=FILE):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state), encoding="utf-8")


def _unbroken(last, day):
    """Whether only weekend days lie between the two dates."""
    gap = (day - last).days
    return 0 <= gap <= 3 and all((last + timedelta(days=n)).weekday() >= 5
                                 for n in range(1, gap))


def streak(state, day):
    """How many days in a row the goal was reached. Weekends off don't break it."""
    if not state["goal_day"] or not _unbroken(date.fromisoformat(state["goal_day"]), day):
        return 0
    return state["streak"]


def record_goal(state, day):
    """Call when today's goal is reached; counts each day once."""
    if state["goal_day"] != day.isoformat():
        state["streak"] = streak(state, day) + 1
        state["goal_day"] = day.isoformat()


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
    return datetime.combine(day_of(now), end)


def campfire_due(state, cfg, now):
    return (not state["celebrated"] and state["sips"] >= cfg["goal"]
            and now >= day_end(now, cfg))

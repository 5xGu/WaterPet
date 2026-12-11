"""How the pets get on and off the screen. No GUI code.

A gait turns time t (0..1) into (progress, height, pose):
progress  how far along the way the pet is, 0..1
height    screen pixels above the floor
pose      how to draw the sprite: step, lean, squash, turn, wag, eyes
Every gait ends standing still on the floor: (1, 0, {}).
"""
from collections import namedtuple
from math import pi, sin


def _hops(t, count, height, rest):
    """`count` jumps; before each one the pet crouches for the fraction `rest`."""
    n = min(int(t * count), count - 1)
    local = t * count - n                     # 0..1 within this jump
    if local < rest:
        return n / count, 0, {"squash": 2 if local > rest / 3 else 0}
    air = (local - rest) / (1 - rest)
    return (n + air) / count, height * sin(pi * air), {}


def bound(t):
    """Three eager leaps, tail going."""
    progress, height, pose = _hops(t, 3, 55, 0.2)
    return progress, height, {**pose, "wag": int(t * 24) % 2}


def hop(t):
    """Lots of small hops."""
    return _hops(t, 5, 34, 0.35)


def leap(t):
    """Two enormous jumps."""
    return _hops(t, 2, 130, 0.4)


def sneak(t):
    """Creeps in, freezes halfway as if nobody could see, creeps on."""
    if 0.4 <= t < 0.65:
        return 0.5, 0, {"squash": 2, "eyes": "closed" if 0.5 < t < 0.56 else "open"}
    progress = t / 0.4 * 0.5 if t < 0.4 else 0.5 + (t - 0.65) / 0.35 * 0.5
    return progress, 0, {"squash": 2, "step": 1 if int(t * 18) % 2 else -1}


def stomp(t):
    """Slow, heavy steps."""
    n = int(t * 6)
    local = t * 6 - n
    progress = (n + min(1, local / 0.7)) / 6
    if local < 0.7:
        return progress, 14 * sin(pi * local / 0.7), {"step": 1 if n % 2 else -1}
    return progress, 0, {"squash": 1}


def waddle(t):
    """Rocks from one foot to the other."""
    side = 1 if int(t * 10) % 2 else -1
    return t, 8 * sin(pi * (t * 10 % 1)), {"lean": 3 * side, "step": -side}


def swim(t):
    """Floats in on a wave."""
    arc = sin(pi * t)
    wave = sin(4 * pi * t)
    return (1 - (1 - t) ** 2, arc * (70 + 28 * wave),
            {"lean": round(3 * wave), "wag": int(t * 14) % 2})


def roll(t):
    """Two somersaults, then a proud little jump."""
    if t < 0.75:
        return t / 0.75, 0, {"turn": int(t / 0.75 * 8) % 4}
    return 1.0, 45 * sin(pi * (t - 0.75) / 0.25), {"eyes": "happy"}


# name: (function, duration in ms)
GAITS = {
    "bound": (bound, 1800), "hop": (hop, 2400), "leap": (leap, 2300),
    "sneak": (sneak, 3200), "stomp": (stomp, 2800), "waddle": (waddle, 2800),
    "swim": (swim, 2800), "roll": (roll, 2200),
}


def move(name, t):
    if t >= 1:
        return 1.0, 0, {}
    return GAITS[name][0](max(0.0, t))


def duration(name):
    return GAITS[name][1]


# ---- entrances and exits -------------------------------------------------------------
# Every reminder picks one of each. "walk" uses the pet's own gait from above.

# Each time, the pet picks the left or right side of the screen as "its" side.
# away     0 = at its spot, 1 = just off the screen on its side
# across   0 = at its spot, 1 = just off the screen on the far side
# edge     if set: stuck out from the edge of the screen, this fraction visible
# sky      0 = on the floor, 1 = at the top of the screen
# height   extra screen pixels above that (small jumps)
# sink     0 = fully visible, 1 = completely below the ground
# balloon  whether it is hanging from a balloon
# pose     drawn as if the pet's side were the right one; mirrored for the left
Frame = namedtuple("Frame", "away sky height sink balloon pose across edge",
                   defaults=(0.0, 0.0, 0, 0.0, False, {}, 0.0, None))
REST = Frame()


def _part(t, start, end):
    """How far t is through the stretch start..end, as 0..1."""
    return min(1.0, max(0.0, (t - start) / (end - start)))


def drop_in(t):
    """Falls out of the sky, lands with a squish, bounces."""
    if t < 0.55:
        return Frame(sky=1 - _part(t, 0, 0.55) ** 2, pose={"eyes": "happy"})
    if t < 0.7:
        return Frame(pose={"squash": 3, "eyes": "closed"})
    return Frame(height=45 * sin(pi * _part(t, 0.7, 1)), pose={"eyes": "happy"})


def balloon_in(t):
    """Drifts down under a balloon."""
    if t < 0.85:
        down = _part(t, 0, 0.85)
        return Frame(sky=(1 - down) ** 1.5, balloon=True,
                     pose={"lean": round(3 * sin(5 * pi * down)), "eyes": "happy"})
    return Frame(pose={"squash": 2 if t < 0.93 else 0})


def peek_in(t):
    """Peeks up from below, ducks, then jumps out. Surprise!"""
    if t < 0.2:
        return Frame(sink=1 - 0.45 * _part(t, 0, 0.2))
    if t < 0.45:
        return Frame(sink=0.55, pose={"eyes": "closed" if 0.32 < t < 0.37 else "open"})
    if t < 0.55:
        return Frame(sink=0.55 + 0.45 * _part(t, 0.45, 0.55))
    if t < 0.7:
        return Frame(sink=1.0)
    return Frame(sink=1 - _part(t, 0.7, 0.78), height=100 * sin(pi * _part(t, 0.7, 1)),
                 pose={"eyes": "happy"})


def dash_in(t):
    """Races in, overshoots and skids back."""
    if t < 0.55:
        run = _part(t, 0, 0.55)
        return Frame(away=1 - 1.15 * run, pose={"lean": -3, "step": 1 if int(t * 30) % 2 else -1})
    back = _part(t, 0.55, 1)
    return Frame(away=-0.15 * (1 - back), pose={"lean": 3, "squash": 2} if back < 0.4 else {})


def side_peek_in(t):
    """Peeks around the edge of the screen, hides, then hops in."""
    if t < 0.15:
        return Frame(edge=0.45 * _part(t, 0, 0.15), pose={"lean": -3})
    if t < 0.4:
        return Frame(edge=0.45, pose={"lean": -3, "eyes": "closed" if 0.27 < t < 0.32 else "open"})
    if t < 0.5:
        return Frame(edge=0.45 * (1 - _part(t, 0.4, 0.5)), pose={"lean": -3})
    if t < 0.6:
        return Frame(edge=0.0)
    progress, height, pose = _hops(_part(t, 0.6, 1), 3, 50, 0.2)
    return Frame(away=1 - progress, height=height, pose={**pose, "eyes": "happy"})


def cross_out(t):
    """Skips all the way across the screen and out the other side."""
    return Frame(across=t, height=40 * abs(sin(9 * pi * t)),
                 pose={"eyes": "happy", "lean": -2, "wag": int(t * 30) % 2})


def dash_out(t):
    """Revs up, then zooms off."""
    if t < 0.4:
        return Frame(pose={"squash": 2, "lean": 2 if int(t * 40) % 2 else 1})
    return Frame(away=_part(t, 0.4, 1) ** 2,
                 pose={"lean": 3, "step": 1 if int(t * 30) % 2 else -1})


def balloon_out(t):
    """Floats away, waving goodbye."""
    return Frame(sky=t ** 1.7, balloon=True,
                 pose={"lean": round(3 * sin(4 * pi * t)), "eyes": "happy"})


def dig_out(t):
    """A little jump, then digs itself into the ground."""
    if t < 0.3:
        return Frame(height=60 * sin(pi * _part(t, 0, 0.3)), pose={"eyes": "happy"})
    wiggle = 3 if int(t * 24) % 2 else -3
    return Frame(sink=_part(t, 0.3, 1), pose={"lean": wiggle, "eyes": "closed"})


# name: (function, duration in ms); None means the pet's own gait
ENTRANCES = {"walk": None, "drop": (drop_in, 1800), "balloon": (balloon_in, 3200),
             "peek": (peek_in, 3000), "dash": (dash_in, 1500),
             "side peek": (side_peek_in, 3400)}
EXITS = {"walk": None, "dash": (dash_out, 1400), "balloon": (balloon_out, 3000),
         "dig": (dig_out, 2000), "cross": (cross_out, 4500)}


def enter(name, gait, t):
    if t >= 1:
        return REST
    if name == "walk":
        progress, height, pose = move(gait, t)
        return Frame(away=1 - progress, height=height, pose=pose)
    return ENTRANCES[name][0](max(0.0, t))


def leave(name, gait, t):
    t = min(1.0, max(0.0, t))
    if name == "walk":
        progress, height, pose = move(gait, t)
        return Frame(away=progress, height=height, pose=pose)
    return EXITS[name][0](t)


def enter_duration(name, gait):
    return ENTRANCES[name][1] if ENTRANCES[name] else duration(gait)


def leave_duration(name, gait):
    return EXITS[name][1] if EXITS[name] else duration(gait)

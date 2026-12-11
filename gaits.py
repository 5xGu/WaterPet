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
# jump     screen pixels the pets rise while things on the ground (a puddle) stay put
# sink     0 = fully visible, 1 = completely below the ground
# props    ((name, amount), ...) things to draw with each pet, see props.PROPS
# pose     drawn as if the pet's side were the right one; mirrored for the left
Frame = namedtuple("Frame", "away sky height sink pose across edge jump props",
                   defaults=(0.0, 0.0, 0, 0.0, {}, 0.0, None, 0, ()))
REST = Frame()


def _part(t, start, end):
    """How far t is through the stretch start..end, as 0..1."""
    return min(1.0, max(0.0, (t - start) / (end - start)))


def _ease(x):
    """Fast at first, gentle at the end."""
    return 1 - (1 - x) ** 2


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
        return Frame(sky=(1 - down) ** 1.5, props=(("balloon", 0),),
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


def umbrella_in(t):
    """Drifts down under an umbrella, swaying like a leaf."""
    if t < 0.85:
        down = _part(t, 0, 0.85)
        return Frame(sky=(1 - down) ** 1.2, away=0.12 * sin(3 * pi * down) * (1 - down),
                     props=(("umbrella", 0),),
                     pose={"lean": round(2 * sin(4 * pi * down)), "eyes": "happy"})
    return Frame(pose={"squash": 2 if t < 0.93 else 0})


def bubble_in(t):
    """Floats in inside a soap bubble, which goes pop."""
    if t < 0.75:
        return Frame(away=1 - _ease(_part(t, 0, 0.65)), jump=70 + 14 * sin(7 * pi * t),
                     props=(("bubble", 1),),
                     pose={"lean": round(2 * sin(5 * pi * t)),
                           "eyes": "happy" if t < 0.65 else "wow"})
    fall, pop = _part(t, 0.75, 0.87), _part(t, 0.75, 0.95)
    pose = {"eyes": "wow"} if fall < 1 else {"squash": 2 if t < 0.93 else 0, "eyes": "happy"}
    return Frame(jump=70 * (1 - fall ** 2), props=(("pop", pop),) if pop < 1 else (), pose=pose)


def box_in(t):
    """A very suspicious cardboard box slides in. Surprise!"""
    box = (("box", 0),)
    if t < 0.3:
        return Frame(away=1 - _ease(_part(t, 0, 0.3)), sink=0.55, props=box)
    if t < 0.45:                                                   # it rattles
        return Frame(away=0.006 * (-1) ** int(t * 60), sink=0.55, props=box)
    if t < 0.68:                                                   # two eyes peek out
        peek = min(_part(t, 0.45, 0.5), 1 - _part(t, 0.63, 0.68))
        return Frame(sink=0.55 - 0.52 * peek, props=box,
                     pose={"eyes": "closed" if 0.55 < t < 0.58 else "open"})
    return Frame(sink=0.55 * (1 - _part(t, 0.7, 0.74)), jump=100 * sin(pi * _part(t, 0.7, 0.92)),
                 props=(("box", _part(t, 0.86, 1)),), pose={"eyes": "happy"})


def splash_in(t):
    """A puddle appears, and out leaps your pet."""
    if t < 0.3:
        return Frame(sink=1.0, props=(("puddle", _part(t, 0, 0.2)),))
    if t < 0.75:
        return Frame(sink=1 - _part(t, 0.3, 0.36), jump=120 * sin(pi * _part(t, 0.36, 0.72)),
                     props=(("puddle", 1), ("splash", _part(t, 0.3, 0.62))),
                     pose={"eyes": "happy"})
    shake = 2 if int(t * 36) % 2 else -2                           # shakes itself dry
    return Frame(props=(("puddle", 1 - _part(t, 0.78, 1)),),
                 pose={"lean": shake, "eyes": "closed"} if t < 0.92 else {})


def poof_in(t):
    """Appears in a puff of smoke, like a very small magician."""
    cloud = _part(t, 0, 0.8)
    scenery = (("poof", cloud),) if cloud < 1 else ()
    if t < 0.35:
        return Frame(sink=1.0, props=scenery)
    return Frame(jump=40 * sin(pi * _part(t, 0.75, 1)), props=scenery, pose={"eyes": "happy"})


def poof_out(t):
    """Closes its eyes, concentrates... and is gone."""
    cloud = _part(t, 0.25, 1)
    scenery = (("poof", cloud),) if 0 < cloud < 1 else ()
    if t < 0.57:
        return Frame(props=scenery,
                     pose={"squash": 1 if t < 0.12 else 2, "eyes": "closed"} if t else {})
    return Frame(sink=1.0, props=scenery)


def splash_out(t):
    """Hops up and dives into a puddle."""
    if t < 0.25:
        return Frame(props=(("puddle", _part(t, 0, 0.2)),),
                     pose={"squash": 2} if t > 0.15 else {})
    if t < 0.6:
        return Frame(jump=130 * sin(pi * _part(t, 0.25, 0.6)), props=(("puddle", 1),),
                     pose={"eyes": "happy"})
    scenery = (("puddle", 1 - _part(t, 0.82, 1)),)
    splash = _part(t, 0.62, 0.95)
    if 0 < splash < 1:
        scenery += (("splash", splash),)
    return Frame(sink=_part(t, 0.6, 0.68), props=scenery, pose={"eyes": "closed"})


def bubble_out(t):
    """Blows a bubble around itself and drifts away."""
    if t < 0.3:
        return Frame(props=(("bubble", _part(t, 0.05, 0.28)),), pose={"eyes": "closed"})
    up = _part(t, 0.3, 1)
    return Frame(sky=up ** 1.6, away=0.1 * sin(3 * pi * up), jump=30 * _part(t, 0.3, 0.45),
                 props=(("bubble", 1),),
                 pose={"lean": round(2 * sin(5 * pi * up)), "eyes": "happy"})


def rocket_out(t):
    """Three, two, one... liftoff!"""
    flame = (("flame", int(t * 36) % 2),)
    if t < 0.15:
        return Frame(pose={"squash": 2} if t else {})
    if t < 0.45:
        return Frame(sink=-0.14 * _part(t, 0.15, 0.3), away=0.004 * (-1) ** int(t * 60),
                     props=flame, pose={"squash": 2, "eyes": "closed"})
    return Frame(sky=_part(t, 0.45, 1) ** 2, sink=-0.14, props=flame, pose={"eyes": "happy"})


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
    return Frame(sky=t ** 1.7, props=(("balloon", 0),),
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
             "side peek": (side_peek_in, 3400), "umbrella": (umbrella_in, 3600),
             "bubble": (bubble_in, 3600), "box": (box_in, 4200),
             "splash": (splash_in, 2800), "poof": (poof_in, 1700)}
EXITS = {"walk": None, "dash": (dash_out, 1400), "balloon": (balloon_out, 3000),
         "dig": (dig_out, 2000), "cross": (cross_out, 4500), "poof": (poof_out, 1700),
         "splash": (splash_out, 2400), "bubble": (bubble_out, 3600),
         "rocket": (rocket_out, 2600)}


def open_sides(screen, others):
    """Sides of the screen with no monitor next to them: 1 = right, -1 = left.

    Pets walking off the other sides would show up on the neighbouring monitor.
    Rectangles are (left, top, width, height). With neighbours on both sides, use both.
    """
    left, top, width, height = screen

    def taken(x):
        return any(l <= x < l + w and t < top + height and top < t + h
                   for l, t, w, h in others)

    return [side for side, x in ((1, left + width), (-1, left - 1)) if not taken(x)] or [1, -1]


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

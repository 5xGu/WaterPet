"""Little things pets do while they are on screen. No GUI code.

Each one is a list of poses (arguments for sprites.compose), shown one per tick,
a tenth of a second.
"""
import random


def _hold(ticks, **pose):
    return [pose] * ticks


# what a waiting pet does now and then
IDLE = {
    "look around": _hold(9, look=-2) + _hold(3) + _hold(9, look=2),
    "ear twitch": (_hold(2, twitch=1) + _hold(2) + _hold(2, twitch=1) + _hold(3)
                   + _hold(2, twitch=-1)),
    "yawn": (_hold(3, eyes="sleepy") + _hold(11, eyes="closed", mouth="yawn", lift=1)
             + _hold(4, eyes="sleepy")),
    "wiggle": (_hold(2, lean=-2, eyes="happy", wag=1) + _hold(2, lean=2, eyes="happy")) * 3,
    "wave": (_hold(3, wave=True, eyes="happy") + _hold(2, eyes="happy")) * 3,
    "hops": (_hold(2, squash=2) + _hold(2, lift=3, eyes="happy")
             + _hold(2, lift=5, eyes="happy") + _hold(2, lift=2, eyes="happy")) * 2,
    "wink": _hold(8, eyes="wink"),
    "pleading": _hold(16, eyes="wow"),
}


def idle():
    return list(random.choice(list(IDLE.values())))


def drink():
    """Lifts the glass, gulps it down, beams."""
    gulps = [{"drink": i / 18, "eyes": "open" if i < 5 else "closed",
              "squash": 1 if i > 6 and i % 4 < 2 else 0} for i in range(19)]
    return gulps + _hold(4, drink=1.0, eyes="happy")


def petted():
    return [{"eyes": "love", "hearts": i, "squash": 2 if i % 8 < 4 else 0, "wag": i % 2}
            for i in range(20)]


def startled():
    return _hold(3, squash=2, eyes="wow") + _hold(6, lift=5, eyes="wow") + _hold(3, eyes="wow")


def asleep(tick):
    """Slow breathing and rising Z's."""
    return {"eyes": "closed", "squash": 2 if tick % 24 < 12 else 1, "zzz": tick // 2}


def dangling(tick):
    """Picked up by the mouse: legs kicking."""
    return {"eyes": "wow", "step": 1 if tick // 2 % 2 else -1, "wag": tick // 3 % 2}

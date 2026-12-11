# Sip Pet

A cute pixel pet that hops onto your screen and reminds you to drink.

Pets: foxling, cat, bunny, bear, frog, penguin, axolotl, red panda, in any color.
Accessories: party hat, glasses, bow tie, flower.

Each pet has its own personality and its own way of walking:

| Pet       | Personality              | Arrives by                      |
|-----------|--------------------------|---------------------------------|
| foxling   | excitable and very loyal | bounding in, tail wagging       |
| cat       | aloof, but secretly cares| sneaking, with a sudden freeze  |
| bunny     | shy and sweet            | lots of little hops             |
| bear      | cozy, calm and caring    | slow, heavy steps               |
| frog      | a water expert with puns | two enormous leaps              |
| penguin   | a perfect gentleman      | waddling                        |
| axolotl   | dreamy and a bit silly   | swimming through the air        |
| red panda | very, very dramatic      | somersaults and a final jump    |

Press "I drank!" and it celebrates. Press "Later" and it gets sad, and comes back
with something more pleading. To use one fixed reminder of your own, type it into
"Own line" in the settings.

Besides walking, they like to surprise you, from the left or the right side of the
screen: they may fall from the sky, drift down on a balloon, peek up from below or
around the edge, or race in. They leave by dashing off, skipping across the whole
screen, floating away or digging into the ground.

## Presentation mode

Giving a talk or sharing your screen? Right-click the tray icon and tick
"Presentation mode". Anything on screen vanishes at once and nothing appears until you
untick it. The tray icon shows a pause sign meanwhile. It is off again after a restart.

## Daily progress

Set a daily goal in the settings (default: 8 sips). Every "I drank!" counts:

- a drop in the speech bubble fills up, and a new flower grows under your pet
- at a third of your goal a friend comes along, at two thirds a second one
  (picked at random each time, and they sit just behind your pet)
- if you reach the goal, all eight pets meet around a campfire at your "Until" time
  (default 16:00)

"Later" costs you nothing. Progress starts over every day. To peek at the campfire
without earning it: `.venv/bin/python main.py --campfire`

## Run

Ubuntu:

    sudo apt install python3-venv libxcb-cursor0
    python3 -m venv .venv
    .venv/bin/pip install PySide6
    .venv/bin/python main.py

Windows (PowerShell):

    py -m venv .venv
    .venv\Scripts\pip install PySide6
    .venv\Scripts\python main.py

The first start opens the settings. After that the app lives in the tray.
Settings are stored in `.sip-pet/config.json` in your home folder.

## Tests

    python -m unittest

## Files

- `schedule.py`: settings and timing
- `sprites.py`: the pixel art, drawn as text (one letter per pixel), so it is easy to edit
- `personality.py`: everything the pets say; add your own lines here
- `gaits.py`: how each pet walks on and off the screen
- `pet.py`: animation and pop-up window
- `progress.py`: today's sips and what they unlock
- `campfire.py`: the end-of-day reward
- `theme.py`: pixel-style buttons, panels and speech bubble
- `main.py`: tray icon and settings dialog
- `fonts/`: VT323 pixel font (SIL Open Font License, see `fonts/OFL.txt`)

## Limits

- The campfire only appears if the app is running that day.
- No autostart, installer or single-instance check yet.

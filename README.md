# Sip Pet

A tiny pixel pet that wanders onto your screen and asks you to drink some water.
Keep drinking, and it brings friends.

![A pet bounds in, asks for a sip, drinks along and floats away on a balloon](docs/hello.gif)

Runs on Linux, macOS and Windows and lives in your system tray. Everything stays on your
computer: no account, and the app never goes online.

- [Install](#install)
- [A day with Sip Pet](#a-day-with-sip-pet)
- [Grand entrances and exits](#grand-entrances-and-exits)
- [Meet the pets](#meet-the-pets)
- [When it should stay out of the way](#when-it-should-stay-out-of-the-way)
- [For tinkerers](#for-tinkerers)

## Install

You need Python 3.9 or newer. The installer puts everything in your own user folder, no
administrator rights needed. It downloads PySide6 (about 100 MB) the first time.

**Ubuntu / Linux**

```sh
git clone https://github.com/5xGu/WaterPet.git sip-pet
cd sip-pet
./install.sh --autostart      # leave out --autostart to start it yourself
```

If something is missing: `sudo apt install python3-venv libxcb-cursor0`

**macOS** (in Terminal)

```sh
git clone https://github.com/5xGu/WaterPet.git sip-pet
cd sip-pet
./install-mac.sh --autostart  # leave out --autostart to start it yourself
```

If Python is missing or too old: `brew install python`, or get it from
[python.org](https://www.python.org/downloads/).

**Windows** (in PowerShell)

```powershell
git clone https://github.com/5xGu/WaterPet.git sip-pet
cd sip-pet
powershell -ExecutionPolicy Bypass -File install.ps1 -Autostart
```

Then start **Sip Pet** from your app menu (on a Mac, with Spotlight). The first start
opens the settings; after that, look for the little face in your system tray, or in the
menu bar on a Mac.

To update, pull and run the installer again. To remove it:

- Linux: `./install.sh --uninstall`
- macOS: `./install-mac.sh --uninstall`
- Windows: `powershell -ExecutionPolicy Bypass -File install.ps1 -Uninstall`

Your settings are kept in the `.sip-pet` folder in your home directory.

## A day with Sip Pet

<table>
<tr>
<td width="50%" valign="top">
<img src="docs/first-visit.png" alt="A fox-like pet with a glass of water and a speech bubble"><br>
<b>The first visit.</b> Your pet comes in and asks nicely. The drops are today's goal,
all still empty. Press <b>I drank!</b> or <b>Later</b>.
</td>
<td width="50%" valign="top">
<img src="docs/cheers.png" alt="Two pets drinking from their glasses"><br>
<b>Cheers!</b> When you drink, they drink with you. A drop fills up and a flower sprouts
in the grass. From a third of your goal, a friend comes along.
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/later.png" alt="A pet with teary eyes"><br>
<b>"Later."</b> No penalty, but look at that face. It comes back after ten minutes (you
choose how long) and pleads a little harder.
</td>
<td valign="top">
<img src="docs/nap.png" alt="A cat sleeping next to its glass"><br>
<b>Stuck in a meeting?</b> Ignore it, and after a minute and a half it dozes off. Click
to wake it. Let it sleep, and it tiptoes away to try again later.
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/petting.png" alt="A bunny with heart eyes"><br>
<b>You can pet it.</b> Click any of them. Hearts happen.
</td>
<td valign="top">
<img src="docs/carried.png" alt="A red panda being carried through the air"><br>
<b>In the way?</b> Drag it somewhere else. It kicks its little legs, drops back to the
floor and tells you what it thought of the flight.
</td>
</tr>
<tr>
<td valign="top">
<img src="docs/friends.png" alt="Three pets together with a butterfly"><br>
<b>Early afternoon.</b> At two thirds there are three of you. The friends are picked at
random, so you never know who shows up. A butterfly has been visiting since you got
halfway.
</td>
<td valign="top">
<img src="docs/goal.png" alt="Three happy pets under a rainbow"><br>
<b>Goal reached!</b> A rainbow appears, with an invitation for tonight.
</td>
</tr>
</table>

### The campfire

If you reached your goal, everybody meets around a campfire at the end of your day
(16:00 unless you change it).

![All ten pets hop in and sit down around a campfire under the moon](docs/campfire.gif)

Reach your goal several days in a row, and more fireflies come out each time. Weekends
off don't break the streak. Stay a while and the pets nod off. In winter, it snows:

![The campfire in the snow, with all the pets asleep](docs/campfire-winter.png)

## Grand entrances and exits

Every visit starts and ends differently, from the left or the right side of the screen.
Some ways in:

![Pets arriving by balloon, umbrella, soap bubble, cardboard box, puddle and puff of smoke](docs/entrances.gif)

And some ways out:

![Pets leaving by rocket, balloon, soap bubble, puddle, digging and puff of smoke](docs/exits.gif)

There are more: they also drop from the sky, peek over the bottom edge or around the side
of your screen, race in, skip all the way across, or simply walk, each in their own way.
While they wait for you they look around, yawn, wiggle, wave and wink.

## Meet the pets

![The ten pets, and a few of them dressed up](docs/pets.png)

Each has its own personality, its own lines and its own way of walking.

| Pet       | Personality                | Walks by                       |
|-----------|----------------------------|--------------------------------|
| foxling   | excitable and very loyal   | bounding, tail wagging         |
| cat       | aloof, but secretly cares  | sneaking, with a sudden freeze |
| bunny     | shy and sweet              | lots of little hops            |
| bear      | cozy, calm and caring      | slow, heavy steps              |
| frog      | a water expert, loves puns | two enormous leaps             |
| penguin   | a perfect gentleman        | waddling                       |
| axolotl   | dreamy and a bit silly     | swimming through the air       |
| red panda | very, very dramatic        | somersaults and a final jump   |
| duckling  | tiny, curious and brave    | waddling                       |
| otter     | playful and generous       | somersaults                    |

Pick one, give it any color, and dress it up with a party hat, crown, headphones,
glasses, bow tie, scarf or flower.

![The settings window](docs/settings.png)

You choose when it visits (every so many minutes between two times of day, at fixed
times, or both) and your daily goal. If you prefer your own reminder text, type it into
"Own line".

Your sips start over at 4 a.m., so a late night still counts for the day before.

## When it should stay out of the way

Right-click the tray icon (on a Mac, click it in the menu bar):

- **Presentation mode**, for talks and screen sharing. Anything on screen vanishes at
  once, and nothing appears until you switch it off again. The tray icon shows a pause
  sign meanwhile. A campfire that was interrupted comes back afterwards.
- **Quiet for 1 hour**, for a call or when you are deep in something.
- **Show pet now**, for when you miss it.

With monitors side by side, the pets come and go over an outer edge where they can, so
they don't wander onto your other screen.

## For tinkerers

Run it straight from the source:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
.venv/bin/python main.py --campfire     # a sneak peek, without earning it
.venv/bin/python -m unittest            # tests
```

All the art is drawn by code from simple rounded shapes, so there are no sprite files to
edit. The pictures in this README are rendered from the real app:

```sh
.venv/bin/pip install pillow
.venv/bin/python tools/make_media.py
```

| File             | What's in it                                    |
|------------------|-------------------------------------------------|
| `main.py`        | tray icon, settings window, reminder loop       |
| `pet.py`         | the pop-up window: animation, petting, carrying |
| `campfire.py`    | the end-of-day reward                           |
| `sprites.py`     | the pets, their faces and accessories           |
| `props.py`       | balloons, boxes, rainbows and other things      |
| `raster.py`      | turns shapes into pixel art with outlines       |
| `gaits.py`       | how pets walk, arrive and leave                 |
| `antics.py`      | what they do while standing around              |
| `personality.py` | everything they say; add your own lines here    |
| `progress.py`    | sips, friends and streaks                       |
| `schedule.py`    | settings and reminder times                     |
| `theme.py`       | pixel-style buttons, panels and speech bubble   |

## Limits

- The campfire only appears if the app is running that day.
- On Wayland the app runs through XWayland, because Wayland doesn't let apps place their
  own windows.
- Developed on Ubuntu. The macOS and Windows installers haven't been tried on a real
  machine yet.

## License and credits

Sip Pet is released under the [MIT License](LICENSE).

Pixel font: [VT323](https://fonts.google.com/specimen/VT323), under the SIL Open Font
License (see `fonts/OFL.txt`).

# Testing and playing by script

`tools/play` builds, tests and plays the game on a hidden screen. Each command prints one JSON object and exits with 0 when all is well, so that scripts and AI
agents can use it. `check` needs no game files, and passes over every installed recipe if it finds the game; the parity report needs the local installation and inspector. Scripted gameplay also needs Xvnc, xdotool and xwd.

| Before | Run |
| --- | --- |
| every commit | `tools/play check` |
| every pull request | `tools/play smoke` |
| a change to what is done over and over, loaded or freed | `tools/play leaks` |

## Compare installed data with the checkout

Build the inspector with `./forest build inspector`. Run `tools/play parity` for all measured facts or
`tools/play parity physics` for one group. For another library use `tools/play parity --install "/path/to/The Forest" world`.
`--binary` selects an alternate inspector. No display or game process is needed.

| Group | What is compared |
| --- | --- |
| format | Serialized version and Unity family accepted by runtime preflight |
| physics | Fixed timestep in the installation against the loose-object settling step |
| world | Availability of the new game level and each file in the world loader's list |
| crafting | Every recipe of the installation, laid on the mat and made by the game's own rules |

Each percentage is matches divided by measured facts in that group, including missing facts.
100% only covers the named checks. It says nothing about unmeasured gameplay, item counts, menus or animations.
The inspector reads installed data. The report reads the corresponding declarations from this source tree
and fails if it cannot find them. Rebuild after editing the engine. The guesses list indexes explicitly
marked source comments across systems, outside the score. Unmarked assumptions need manual review.

The crafting group lays out each recipe in several ways: exactly, again, with more than it takes, one short, with something that
doesn't belong, with a full bag, on a weapon that has parts, and with the bag closed meanwhile. `tools/crafting.py` reads the recipe
book by itself, works out what the original's cog leaves, and compares what is spent, made, improved and kept. Its head lists where
the game differs from the original on purpose. It doesn't see pictures, sounds or titles. `matches` is a count there.

Exit 0 means all selected checks passed, 1 indicates missing or differing data and 2 indicates an invalid
request or unavailable input. An unsupported format limits the report to format checks.
`python3 tests/parity_command.py` exercises a wrong timestep, missing files and incompatible data using a temporary inspector.

## Every plan of the survival book

`tools/play plans` needs the inspector and the installation; without the game it says `skipped` and exits with 0. For every
plan it compares the ingredients with the installation's own bytes, which `tools/plans.py` reads apart from the engine. Each
plan that can be placed is put down in memory, filled piece by piece, saved and loaded, half full and finished. The numbers
that drawn plans go by are compared with the original's scripts.

`missing` and `partly` come from two lists in `tools/plans.py`, with the issue that each waits for. A plan that can't be
placed and isn't listed fails the check, and so does one that is listed and can. Not seen: what it looks like, where the
original would refuse a place, and how many logs a drawn plan of some length takes there.
`python3 tests/plans_command.py` tests the comparison with made-up data, and is part of `check`.

## Smoke performance limits

Run `tools/play smoke` with the matching viewer build. The JSON includes measurements under
`runs` and identifies each violation under `failed`. Two games can share the machine during a run.

| Measurement | Maximum | Scope |
| --- | ---: | --- |
| peak_mb | 3500 MiB | Linux process high-water mark over the entire run |
| load_ms | 15000 ms | Final selection through the first completed until:world step |
| frame_ms | 33.33 ms (1000/30) | Mean full world redraw time after the first draw |
| idle | 5% by default | One second of process CPU, with explicit idle:15 steps for active worlds |

The load measurement includes input handling and the first world draw. Frame samples start after
the limiter's wait and end after presentation. They exclude simulation, HUD-only updates and
idle time. The mean is a rendering cost, not a displayed frame rate. Check `frames` for the sample
count. Menu-only runs do not require world timings. Missing required measurements fail the run.

Use `python3 tests/smoke_budgets.py` to test the gates without graphics or a local installation.
Use `tools/play leaks` separately to measure growth across repeated interactions. Staying below
a peak memory limit does not establish that memory is released.

For #29, run both commands against the same release build.

```sh
tools/play leaks screens sizes walking
tools/play leaks --double screens sizes walking
```

The second run doubles the rounds to 16, 16 and 14. The thresholds stay at 2, 1 and 2 MiB per
round respectively. Both runs exclude only the first round from the growth estimate. Compare
the process and graphics memory arrays separately. The mixer still decodes sounds when muted.
Its recent PCM pages share an 8 MiB cache, so initial playback may increase resident memory.
The title redraw releases free allocator pages after the background worker returns.

## Everything it can do

```text
Play and test Forest Blood without a desktop. Made for AI agents and scripts: every command prints one JSON object.

  tools/play run STEP...        start the built viewer on a private screen, do the steps, report what happened
  tools/play smoke              play the standard scenarios side by side and check them
  tools/play plans              every plan of the survival book: its ingredients against the installation's, placed, filled, saved and
                                loaded, or on the list of missing ones. Without the game it passes over
  tools/play check              types, lint, unit tests and the build, side by side
  tools/play leaks [--double] [NAME...]   repeat actions and fail on excess CPU or GPU memory growth
  tools/play all                check, then smoke
  tools/play doctor             will the game run on this screen? What is wrong and how to mend it; shows no window
  tools/play view X Y Z YAW PITCH [FILE.png]   a picture of the world from there on the real graphics card. Y below 0 is
                                metres over the ground; 9000+N is beside the place of waking at crash site N
  tools/play live               a real window on the desktop whose code can change while it is played. Then, after every change:
  tools/play live push          build this folder's code and put it into that window, without ending the game (live status: how
                                it is). See docs/LIVE.md
  tools/play compare A.png B.png   how far two pictures differ (0 = same)

Steps for run, in order:
  KEY          press a key: Return Escape Up Down Left Right space a..z F1 (X key names)
  hold:KEY:S   hold a key for S seconds          type:TEXT    type letters
  body:KEYS:WHAT:LEAST:MOST   hold keys (w, shift+w) and see a number of the trace's body between two
  move:X,Y     put the mouse there               click[:X,Y]  left click (rclick: the right)
  at:THING     in the bag: put the mouse on an item's number, mat:NUMBER for one on the crafting mat, or cog
  down:B up:B  press or let go mouse button B (1 left, 3 right)        press:B:S    hold it for S seconds
  look:DX,DY   move the mouse by that much       size:WxH     resize the window
  goto:ITEM    face the nearest thing to take with that item's number, and walk until it's in reach
  face:WHAT    walk to the nearest of what a tool works on, by its name in the trace's "wood" (case), and aim at it
  stem:WHAT    the same for what can be cut: tree, bush, or the item number of a log or stick that lies
  strike:TEXT  swing what is in hand until the trace shows TEXT
  wait:S       wait S seconds                    until:TEXT   wait (20 s at most) until the trace shows TEXT
  shot:NAME    save a PNG, and the state beside it
  give:ID:N,.. put items in a new game's bag (FOREST_GIVE), wherever in the steps it stands
  stand:X:Z:YAW      begin a new game at that place on the map, looking that way (FOREST_STAND), wherever in the steps it stands
  built:KIND:X:Z,..  finished buildings in a new game (FOREST_BUILT), wherever in the steps it stands
  plan:KIND    take that plan from the survival book
  idle[:MAX]   measure CPU for a second          expect:TEXT  fail unless the latest state contains TEXT
  site:N       wake at crash site N (FOREST_SITE), wherever in the steps it stands; else any of them
  intro        play a new game's opening (else FOREST_SKIP_INTRO leaves it out), wherever in the steps it stands
  mem          memory in use now and at most, in MB
               (idle: smoke fails above MAX %, 5 if not given; the open world lives on while you stand still)

FOREST_SOUND=file:PATH.wav writes down what would be heard; otherwise games started here are silent.

Options (before the steps): --level N (0 = title), --out DIR, --binary PATH, --install DIR, --saves DIR (kept between
runs; else a fresh folder), --size WxH, --gl software (don't borrow the desktop's graphics card). Exit code 0 = all well, 1 = something failed, 2 = could not start.

Example: tools/play run until:OPTIONS Return Return Return until:world shot:start hold:w:2 shot:walked
Needs Xvnc, xdotool and xwd. It never opens a window on your own screen.

```

## Fire visibility at night

After building the viewer, run `python3 tests/firelight.py` with a local installation.
This repeats the first part of the building smoke scenario at site 3. It measures a
patch of ground to the left of the fire before and after lighting it. The red channel
must increase by at least five levels out of 255. The first log must gain at least
150 warm red pixels when a portion is placed. The trace must also report one
meal in the draw list. The full building smoke checks the meal again after loading.

`FOREST_NIGHT=1` starts a new traced game at midnight. It leaves normal launches
and saved times alone. The light pass uses the eight nearest lit fires within
80 metres and fades each light to zero at six metres. It uses the depth of
visible surfaces and does not cast additional shadows. Meal shapes and rack
positions are procedural approximations.

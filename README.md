# Forest Blood: a fan-made, open-source engine for The Forest, in Blood

[![check](https://github.com/4cecoder/forest-blood/actions/workflows/check.yml/badge.svg)](https://github.com/4cecoder/forest-blood/actions/workflows/check.yml) [![MIT](https://img.shields.io/badge/licence-MIT-blue)](LICENSE)

Forest Blood is a re-creation of the engine of **The Forest** (2018, Unity 5.6) in the [Blood programming language](https://blood-lang.org/).
It reads the copy of the game that you own, draws the island with OpenGL 4.6, and plays natively on Linux without Unity, Mono, Wine or Proton.

**No game files are included.** There are no models, pictures, sounds, music or code of the original here, and no installed file is changed. You need your own
desktop copy of the game. This is an unofficial fan project, not made, endorsed or supported by Endnight Games. The Forest is their trademark: please
[buy it](https://store.steampowered.com/app/242760/The_Forest/).

## What works

| System | State |
| --- | --- |
| Title, options, key bindings, save slots, pause | drawn from your game's own scenes and fonts |
| The island | land, trees with levels of detail, plants, rocks, water, sky, sun and moon, shadows, film look |
| The crashed plane | every crash site, the cabin, items to take, loose things that fall |
| The opening | the flight, the crash and waking in the wreck, without people so far; luggage and debris round the wreck |
| Movement | the original's speeds, jump, crouch, slopes, swimming and head movement |
| Inventory and crafting mat | items, recipes, equipping |
| Survival | health, energy, fullness, thirst, cold, saving and loading |
| Survival guide and story | the book, to-do list, passengers, clues |
| Trees | felling, logs to carry and build with, bushes |
| Building | plans with ghosts, filling them, shelters, fires, storage, walls, floors, roofs and stairs |
| Sound | the FMOD banks, decoded and mixed in Blood |
| Live coding | new code goes into the running game without closing it |

**Not there yet:** enemies and animals, network play, rain, caves, people in the opening, working traps, and many
smaller things: [docs/GAPS.md](docs/GAPS.md). Loading peaks at about 3 GB of memory. Only Steam build 20229486 on Linux x86-64 has been tested; macOS and Windows have no window yet.

## Play

You need Linux with X11 or XWayland (Hyprland, GNOME, KDE Plasma, Sway), OpenGL 4.6, [Blood 0.0.28](https://github.com/anomalyco/blood/releases/tag/v0.0.28)
in `~/.blood`, Clang 22, the Xlib, Xrender and GL development files, and The Forest installed.

```sh
git clone https://github.com/4cecoder/forest-blood
cd forest-blood
tools/inspector.sh build viewer.main --release -o "$PWD/forest-view"
./forest-view                    # finds the game in your Steam libraries, or give its folder
tools/play doctor                # if something doesn't work: what is missing, and how to mend it
```

If Blood warns about your Clang, name another with `BLOOD_CC=/path/to/clang`.

| Default key | Action |
| --- | --- |
| W A S D, mouse | Walk and look |
| Space, Left Shift, Left Control | Jump, run, crouch |
| E | Take, use |
| I | Inventory |
| B | Survival guide |
| C | Save |
| Esc | Pause, or back |

Every key can be changed under OPTIONS. Saves and settings are in `~/.local/share/forest-blood`, never in the game's folder.

## Help build it

The [roadmap](ROADMAP.md) has five steps, and [issue 21](https://github.com/4cecoder/forest-blood/issues/21) lists the work. Pick an issue, read
[docs/WIRING.md](docs/WIRING.md), and run:

```sh
tools/play check                 # types, lint, tests and the build; needs no game files
tools/play smoke                 # plays the game by script on a hidden screen
tools/play live                  # a window to play in, which takes new code while you play
```

| To find | See |
| --- | --- |
| Everything, by what you want to do | [docs](docs/README.md) |
| How the code is divided | [docs/SYSTEMS.md](docs/SYSTEMS.md) |
| What is missing | [docs/GAPS.md](docs/GAPS.md) |
| The original's folders and levels | [docs/original/FILES.md](docs/original/FILES.md) |
| What changed lately | [CHANGELOG.md](CHANGELOG.md) |
| How to write good Blood, and when to port | [docs/BLOOD.md](docs/BLOOD.md), [docs/PORTING.md](docs/PORTING.md) |
| What a change needs, and what never goes in | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Credits

Maths and the software rasterizer come from [Blood Engine](https://github.com/4cecoder/bloodengine). Parts are ported from UnityPy, AssetStudio, AssetsTools.NET,
Crunch, FModBankParser, libvorbis and Unity's Post Processing Stack: [the full list with licences](docs/reference/credits.md).

## Licence

[MIT](LICENSE) for this project's own code. Ported and vendored parts keep their licences, in `licenses/` and `vendor/bloodengine/`. The licence covers
nothing of The Forest itself, which belongs to Endnight Games.

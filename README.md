# Forest Blood: a fan-made, open-source engine for The Forest, in Blood

[![check](https://github.com/4cecoder/forest-blood/actions/workflows/check.yml/badge.svg)](https://github.com/4cecoder/forest-blood/actions/workflows/check.yml) [![MIT](https://img.shields.io/badge/licence-MIT-blue)](LICENSE)

Forest Blood is a from-scratch re-creation of the engine of **The Forest** (2018, Unity 5.6) in the [Blood programming language](https://blood-lang.org/).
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
| Building | plans with ghosts, filling them, first shelters, fires and storage |
| Sound | the FMOD banks, decoded and mixed in Blood |
| Live coding | new code goes into the running game without closing it |

**Not there yet:** enemies and animals, network play, rain, caves, chopping trees, people in the opening, roofs and floors of your own design, and a few hundred
smaller things. Loading peaks at about 3 GB of memory. Only Steam build 20229486 on Linux x86-64 has been tested; macOS and Windows have no window yet.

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

## Work on it

```sh
tools/play check                 # types, lint, unit tests and the build. Needs no game files but for the last steps of play
tools/play smoke                 # plays menus, a new game, saving, building on a hidden screen
tools/play leaks                 # does things over and over; fails if memory grows
tools/play live                  # a window to play in, whose code can change meanwhile:
tools/play live push             # build this folder and put it into that window
tools/play help                  # every step and option; each command prints JSON, for scripts and AI agents
```

| Folder | Holds |
| --- | --- |
| `src` | readers for Unity 5.6 files: bytes in, facts out |
| `rules` | what the game does: numbers in, numbers out |
| `runtime` | the installation, read into what the game needs; saves |
| `viewer` | window, graphics card, sound, screens, the loop |
| `live` | the small program that keeps the window while the code changes |
| `cli` | `unity`, an inspector of Unity files |

Each system (`care`, `building`, `story`, `world`, `sound` and so on) has its own folder in `rules`, `runtime` and `viewer/systems`, so that several people can
work at once: [docs/SYSTEMS.md](docs/SYSTEMS.md). More: [live coding](docs/LIVE.md) · [inspecting Unity files](docs/INSPECT.md) ·
[mods](docs/mods.md) · [finding and keeping an installation](docs/desktop-host.md).

Pull requests are welcome: the [roadmap](https://github.com/4cecoder/forest-blood/issues/21) lists what is missing and in which order,
[docs/WIRING.md](docs/WIRING.md) shows how to build and join a system, and [CONTRIBUTING.md](CONTRIBUTING.md) says what goes in and what never does.
Report security faults [privately](SECURITY.md).

## Credits

Maths and the software rasterizer are from [Blood Engine](https://github.com/4cecoder/bloodengine) ([MIT](vendor/bloodengine/LICENSE)). The readers of Unity
files follow the layouts in [UnityPy](https://github.com/K0lb3/UnityPy), [AssetStudio](https://github.com/Perfare/AssetStudio)
([MIT](licenses/UnityReaders-MIT.txt)) and [AssetsTools.NET](https://github.com/nesrak1/AssetsTools.NET) ([MIT](licenses/AssetsTools-MIT.txt)).

The game's sounds are read from its FMOD banks: what each event plays and how (after [FModBankParser](https://github.com/Masusder/FModBankParser), [Apache 2.0](licenses/FModBankParser-Apache-2.0.txt)) and the Vorbis samples, decoded by Blood code written from the public Vorbis I specification. FMOD leaves the codebooks out of its samples; the twelve sets that the game names were made with [libvorbis](https://github.com/xiph/vorbis) ([BSD](licenses/libvorbis-BSD.txt)). Sound goes to PulseAudio or PipeWire, else to ALSA, each opened while the game runs. `FOREST_SOUND=off` plays nothing, `FOREST_SOUND=file:PATH.wav` writes the mix down instead. Echoes, equalizers, snapshots and sends are not read.

Crunched textures are unpacked by a Blood port of [Crunch](https://github.com/Unity-Technologies/crunch) ([licence](licenses/Crunch-LICENSE.txt)). The title's and the world's film look follows the formulas of Unity's [Post Processing Stack v1](https://github.com/Unity-Technologies/PostProcessing/tree/v1) ([MIT](licenses/PostProcessingStack-MIT.txt)) and the Academy's ACES 1.0.3, with the settings in your installed game. Edges are smoothed in the way of Timothy Lottes' FXAA.

## Licence

[MIT](LICENSE) for this project's own code. Ported and vendored parts keep their licences, in `licenses/` and `vendor/bloodengine/`. The licence covers
nothing of The Forest itself, which belongs to Endnight Games.

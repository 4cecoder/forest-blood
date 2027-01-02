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
./forest build viewer
./forest                         # finds the game in Steam libraries
./forest play "/path/to/The Forest"
./forest doctor --plain
```

The Linux launcher runs the standalone `forest-view` binary. It uses Steam library
manifests, including Flatpak and Snap locations. An explicit install folder wins.
The inspector has a separate build and runs without opening a game window.

```sh
./forest build inspector
./forest inspect preflight
./forest inspect skin-report "/path/to/The Forest/TheForest_Data/resources.assets"
```

For development, `./forest live` delegates to `tools/play live`, which builds
its own host and reloadable viewer. See [live development](docs/LIVE.md).
Run `python3 tests/launcher.py` to check dispatch and `python3 tests/linux_steam.py`
after building the inspector to check Steam discovery with temporary libraries.

If Blood warns about your Clang, name another with `BLOOD_CC=/path/to/clang`.

| Default key | Action |
| --- | --- |
| W A S D, mouse | Walk and look |
| Space, Left Shift, Left Control | Jump, run, crouch |
| E | Take, use |
| G | Drop one carried log per press |
| P | Toggle HUD gauges |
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

### Animation inventory

Build the inspector and run `python3 tools/clip_report.py "/path/to/TheForest_Data" > clips.csv`.
This scans top-level serialized levels and assets. It leaves the installation
untouched. Asset bundles and mods in subdirectories are outside the scan.

Filter by `engine_mapping` for configured actions or unmapped clips. Filter
`closest_avatars` by rig name and compare `overlap` with `transform_paths`.
A full match means every non-root transform path was found. Multiple avatars
can share those paths. This cannot establish the intended actor or action.
A false `parsed` flag means the name was readable but the clip decoder failed.

The installed clip list is separate from the live `figure-report.json`.
Check `seat_cycles` for seated rigs and `hand_actions` for successfully bound
additional clips. The front-seat mover uses the flight controller. Other
passengers alternate among three idle variants by renderer order and use a
different loop during the fall. Phase offsets and action timing are approximate.

The F9 Clips flag includes supported hand poses even where the item still
uses an icon or has no dedicated model. Carrying logs takes priority over
equipped items. Run
`python3 tests/figure_links.py` and `python3 tests/hand_actions.py` after
building the viewer to check bindings and equipment changes in private saves.

### Hunting and survival

| Action | Default controls |
| --- | --- |
| Crafted bow (79) or modern bow (279) | Hold left mouse to draw and release to shoot. Right mouse cancels. Look down and press R to cycle available arrow types (83). |
| Crossbow (306) | Hold right mouse to aim. Click left mouse to fire a bolt (307). Reload follows the shot. |
| Chainsaw (261) | Hold left mouse to cut. Release to idle. Cutting uses fuel. |
| Rabbit trap | Build a small animal trap on land where rabbits travel. Approach a captured rabbit and tap E. Left mouse kills, G releases, C places it in an empty rabbit cage. Reset the trap with E and one stick. |
| Harvest and cook | Approach a carcass and press E. Hold E to light a fire. Face the fire, press R until the food is selected, then C. Wait for the eat prompt and hold E. |
| Light | L toggles the last equipped lighter (48) or flashlight (51). With a cloth-wrapped melee weapon and the lighter out, hold L to ignite it. |
| Stats | F6 shows strength, athleticism, sprint and dive time, weight, sanity, food and battery. F7 toggles aiming help. |

Swinging a melee weapon uses stamina and trains strength, up to two points a day. In Hard Survival, a calorie deficit can reverse the gain.
Sprinting and holding your breath underwater build athleticism. A working air tank prevents breath training.

For private installed-game checks run `python3 tests/hunting.py`, `python3 tests/rabbit.py`,
`python3 tests/archery.py` and `python3 tests/hand_lights.py` from the repository root.
The first two tests use a finished fire and follow the food through to a change in fullness.
Live rabbits, trap occupancy and unharvested carcasses last for the current session. Harvested items use the normal inventory save.
The shot speeds, damage, contact intervals and handheld lighting are approximations. Specialized arrow effects and projectile recovery are incomplete.

### Night and held equipment checks

Press F9, type 306, press Enter and close F9 to inspect the crossbow.
The crossbow uses its own string, limb and bolt attachments. Give yourself
bolts with F9, 307, Enter before testing. The last shot leaves an empty rail.
Run `python3 tests/crossbow.py` to check a two-shot cycle in a private save.
Aim at an embedded bolt within reach and press E to recover it. Solid hits
remain in the world across saves until collected. A full inventory leaves the
bolt in place. Water and wildlife hits do not create pickups. Run
`python3 tests/bolt_pickup.py` to exercise recovery. Other bows and internal
weapon parts currently keep their rest pose. Some tools share generic
swing clips. An icon is used when no 3D model is submitted.

Run `python3 tests/night_equipment.py` after building the viewer. It compares
inventory brightness for the same loadout at one daytime and one nighttime
start. It also checks the crossbow draw and active ambient events. In a
`tools/play` trace, inspect `wood.model_drawn` and `sound.emitters` to check
a particular location. A closer audible lake or surf source takes priority
over a river or pond. Waterfalls remain independent.

### Item diagnostics

Press **F9** in the world to browse the installed catalog. Left and Right change categories. Tab advances a category.
Home returns to all items. Press / to search by name. Backspace clears search text. Use Up/Down, Page Up/Down or type an ID in the
current filter. Backspace clears the number. Escape or F9 closes the panel.

**Enter changes the current inventory.** It equips a copy, granting one if
needed, or adds one non-equipment item. Carry limits apply. Use a test save.
The world keeps running. Close the panel and click to try a swing.

Opening F9 writes `item-report.json` beside the saves. Each row includes
the catalog ID, name, slot and binding flags. I101 means no inventory view,
I102 means no dedicated right-hand rig, I103 means no icon reference and
C101 means missing grip clips. Some items intentionally lack views or icons.
The weapon flag checks decoded melee data. A successful equip does not imply
that an item's model, animation or use action is implemented.

Run `python3 tests/item_panel.py` with a built viewer and local installation
to browse, equip, add an item and swing in an isolated save.

### Figure diagnostics

A world load writes `figure-report.json` in the save directory, normally
`~/.local/share/forest-blood/`. A brief warning appears when links are missing.
Press **F8** during play to toggle the details. The cabin counter compares
submitted passengers with loaded passenger rigs. Each renderer uses its own
scene skeleton. Empty seatbelt markers do not create occupants.

Run `python3 tests/cabin.py` with a local install and built viewer to check
passenger draws, cabin effects, skip cleanup and outdoor audio after waking.

The report checks the weapon socket and the attendant placement in the wreck.
It also counts pickup markers linked to wreck props. The equipped axe uses five
installed player clips for windup, impact, miss and the two recoveries. The
hands and weapon socket share one pose. Camera pitch and clip timing are
approximate. C101 indicates fallback to a procedural grip.

The animal counter shows bound species and dry spawn positions. Within 180
world units, rabbits, deer and turtles alternate between rest and roaming.
They turn away on approach. Each species shares an idle pose and a moving
pose sampled from local clips. The movement rules are engine defaults. They
check slopes and water, but do not navigate around solid obstacles or save
individual positions. The wildlife trace lists the closest instance of each
species as `[rig index, x, y, z, moving]`.

Each entry in `links` identifies the owning object, source archive and mesh,
vertex and material counts, and how many renderer bones were linked.
The report covers the first-person arm rig, axe, cabin passengers and the
rabbit, deer and tortoise prefabs. Other scene objects are outside this audit.

| Code | What to check |
| --- | --- |
| A101 | Archive availability or hierarchy decoding |
| R101 | Enabled skinned renderer under the prefab root |
| M101 | Missing local or external mesh reference |
| M102 | Mesh reference, vertex layout and material slots |
| B103 | Renderer bone order and local transform references |
| B104 | Bind, transform and vertex counts disagree |
| T101 | Material for a submesh is unavailable |
| N101 | No passenger meshes loaded for a requested flight |
| N102 | Attendant missing from the wreck placement list |
| N103 | Adjacent seat companion rig is missing or incomplete. Background passengers are counted separately. |
| N104 | The post-impact aisle sequence is missing one or both actor rigs. |
| P103 | Right-hand weapon joint missing |
| P101, P102 | Player arms or held axe model unavailable |
| Z101 | No dry terrain at the animal's zone markers |
| C101, C102 | Missing animation binding for the grip or animal |
| G101 | No graphics card available for figure rendering |
| D101 | Save directory cannot receive the diagnostic report |

Run `python3 tests/figure_links.py` with a local install and built viewer to
check the report against a new game and the transition out of the opening.
The test uses a temporary save directory.
Run `python3 tests/wildlife.py` to check approaches to all three species.
Run `python3 tests/red_paint.py` to check the village bucket prompt and paint state.

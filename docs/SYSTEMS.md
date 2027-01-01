# Systems

How the code is divided, so that several people or agents can build different systems at once without editing the same file.

## Layers

Each layer may use the ones above it, never those below.

| Package | Folder | Holds | May not |
|---|---|---|---|
| `forest.unity` | `src/` | readers for Unity 5.6 files: bytes in, facts out | open files, decide rules |
| `forest.rules` | `rules/` | what the game does: numbers in, numbers out. The same on every machine | read files or clocks, draw, sound |
| `forest.host` | `runtime/` | the installation read into what the game needs; pictures drawn by the processor; saves | touch the window, the card or the speakers |
| `viewer` | `viewer/` | window, input, graphics card, sound, screens and the loop | hold a rule or a number of the original's |

All files of a package share one namespace whatever their folder, so a name must be new in its whole package. Give a system's names its own word:
`step_building`, `read_plans`.

## Systems

A system NAME has up to three folders: `rules/NAME/`, `runtime/NAME/` and `viewer/systems/NAME/`. Each subsystem is a file of its own there.

| System | What it does |
|---|---|
| `world` | land, trees, rocks, wreck, water, grass, sky, light and what is solid |
| `care` | health, energy, stamina, fullness, thirst, cold, battery, air, sleep, days, difficulty |
| `bag` | what is carried, the mat, crafting, holding and wearing |
| `book` | the survival book |
| `things` | what can be picked up, hit or felled, and using what is in hand |
| `wood` | swinging the axe, luggage, and small things scattered about |
| `trees` | cutting, falling, logs and sticks |
| `building` | plans, ghosts, bringing pieces, finished buildings, fire |
| `figures` | bones and clips: animals, people, the player's arms |
| `scene` | the flight, the crash, standing up |
| `story` | the to-do list, passengers, clues and pages, the maps' progress, gates and endings |
| `sound` | the original's sounds, mixed and played |
| `hud` | the gauges |

Outside the systems: `viewer/window` (X11, fonts, painting), `viewer/screens` (title, options, saves, pause), `viewer/play` (the loop, the hands, beginning
a game), `runtime/level` (the older level viewer, movement and collision), `runtime/system` (archives, saves, Steam).
How the running game takes new code, and which parts change most often: [LIVE.md](LIVE.md).

## Joints

Only these files know about more than one system. Keep them short; a system changes its own folders and leaves these alone.

- `viewer/systems/systems.blood`: the order of `begin_`, `step_`, `draw_`, `escape_`, `save_` and `trace_` for each system.
- `viewer/play/game.blood`: `Game`, with one field for each system's state.
- `open_outdoors` in `runtime/world`: calls each system's `read_` while the level loads, so that its models reach the card.
- `play_cue(mut ui,.Take)`: how anything makes a sound. The cues and the original's events for them are in `viewer/systems/sound/cues.blood`. The mixer has
  a thread of its own, and takes orders (`runtime/sound/mixer.blood`); what places, trees and feet sound like is in `noises.blood`.
- `tell_story(mut ui,mut g,.Built { kind })`: how anything says that something happened. The kinds are in `rules/story/tale.blood`.

Each system saves its own JSON beside the slot (`solo-1.things.json`), with a version, and starts afresh if it can't read it. It adds its state to the trace,
so that `tools/play` can expect it.

## Tests first

1. Find the original's rule and numbers: its scripts' code and serialized fields. Write where each came from beside it. A guess says so.
2. Write the test in the rule's own file and see it fail.
3. Write the rule. Then the reader, the drawing and the keys, each with what can be tested.
4. Plant a bug or two in a scratch copy and see the tests catch them.
5. Add steps to `tools/play smoke` that use the system as a player would, and look at the pictures.
6. Whatever a system makes, it frees: pictures and buffers on the card, sounds, threads, files. Add what the player can do over and over to `LEAKS` in
   `tools/play`, and see it fail while the freeing is missing.

`tools/play check`, `tools/play smoke` and `tools/play leaks` must pass.

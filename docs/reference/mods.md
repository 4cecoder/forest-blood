# Forest Blood mod files

A mod is a local UTF-8 JSON document up to 1 MiB. Pass the file explicitly. Neither Steam data nor a save is patched. Launch again without it to remove the changes. No native hooks, executable scripts, network requests or file includes are permitted by this format.

```sh
INSTALL="$HOME/.local/share/Steam/steamapps/common/The Forest"
./forest-view "$INSTALL" 27 tests/mod-example.json
./unity navigate "$INSTALL" 27 "g$(printf '%059d' 0 | tr 0 .)" tests/mod-example.json
```

The [example](../../tests/mod-example.json) starts two original messages on successive milestones and scales gravity by half. The second command enables gravity and advances 60 steps. Expect `events_completed` to reach 2 and the final message to read “Sensors calibrated”. In an unobstructed view with the installed 60 Hz timestep and gravity of −16 on Y, this camera drops about 4.07 units. A controlled character may have different physics.

## Format

The root requires `events`, an array of up to 512 entries. The optional `mod` object requires all six fields in the example.

| Field | Meaning |
| --- | --- |
| version | 1 |
| level | Exact numbered level. Check this against the build you are targeting. |
| gravity_scale | Multiplier from 0 through 10. Press G to activate camera gravity. |
| step_scale | Movement multiplier from 0.01 through 10. |
| preview | Start in reduced-detail preview mode. |
| tints | Array of material overrides. Each contains a string `owner`, zero-based `slot` and `rgb` with three numbers from 0 through 1. |

Find a drawable owner with `./unity navigate "$INSTALL" 27 ''` and read `focus_owner`. Each owner and slot pair can be overridden once. IDs are local to the scene and can change across builds. This format overrides material color, not the original shader. Invalid targets reject the entire change.

## Events

Each marker has a unique `name` and exactly one location rule. Supply either `position` as three world coordinates and a positive `radius`, or a `trigger` string from the output of `unity triggers LEVEL_FILE`. A trigger owner may have multiple active box, sphere or capsule volumes. Overlap uses the same camera envelope as collision. Only tick-end positions are checked, so rapid passage can miss small volumes.

Optional `after` lists up to 32 prerequisite names. Cycles and unknown names are rejected. A prerequisite takes effect on the next tick. `delay` counts consecutive additional ticks inside the region. Leaving resets that countdown. Events fire once per session. The latest nonempty `message` appears in the window title. This original event system does not execute the game's managed story scripts.

The host runs the same simulation in the viewer and headless replay. A period advances one tick in a replay. Movement keys also consume a tick. In the window, held movement and continuous simulation run at the installed fixed step with bounded catch-up. The original files remain untouched.

# Wiring a system into the game

From nothing to a system that loads, runs, draws, saves, is heard and is tested. Read [SYSTEMS.md](SYSTEMS.md) first for the layers. The example is a
system called `embers`; use your own word, and put it in every name, since all files of a package share one namespace.

## 1. Find out what the original does

`./unity` ([inspector.md](reference/inspector.md)) lists the objects, components and scripts in your own copy. The scripts are .NET, so a .NET
disassembler reads their rules; no native reverse engineering is needed. Keep dumps out of the repository. Note facts only: this field, this
number, this order.

## 2. The rule: `rules/embers/embers.blood`

Numbers in, numbers out. No files, clocks or drawing, so that it's the same on every machine and quick to test.

```blood
namespace forest.rules

// How long an ember glows.

/// Seconds that an ember glows. From the field `duration`. (Say where each number is from, or that it's a guess.)
pub const EMBER_LASTS:f32 = 4.0

@derive(Copy, Eq)
pub struct Ember { pub left:f32 = EMBER_LASTS }

/// Let `dt` seconds pass. False when it has gone out.
pub fn cool(mut e:Ember,dt:f32) -> bool {
    e.left = be.core.max(e.left-dt,0.0)
    e.left > 0.0
}

test "an ember goes out after its time and not before" {
    let e = Ember {}
    assert cool(mut e,3.9) && !cool(mut e,0.2)
}
```

## 3. What the installation says: `runtime/embers/embers.blood`

Skip this if the system needs nothing from the game's files. Otherwise a `read_embers(s,mut w,c,casts,names,index)` is called from `furnish` in
`runtime/world/outdoors.blood` while the loading screen shows, and fills a field of `Outdoors`.

- `s` holds the open archives, `c` is level 2, `casts` are the objects of every archive.
- `index.components` lists components; `names.lookup("$k/${one.script.path}")` gives a script's name. `runtime/story/places.blood` is a short example.
- `prefab_model` asks for a model; it reaches the graphics card with the rest. Shapes of models can only be measured here: the list is given to the card afterwards.
- Damaged files end in `fail`, never in a crash.

## 4. In the game: `viewer/systems/embers/embers.blood`

```blood
namespace viewer

// Embers in play.

struct Embers { one:forest.rules.Ember = forest.rules.Ember {} }

fn begin_embers(mut ui:Ui,mut g:Game,base:str) { }

/// True when the world has to be drawn again.
fn step_embers(mut ui:Ui,mut g:Game,dt:f32) -> bool {
    let was = g.embers.one.left > 0.0
    was && !forest.rules.cool(mut g.embers.one,dt)
}

fn trace_embers(g:Game) -> str { ",\"embers\":{\"left\":${g.embers.one.left}}" }
```

Then the joints, one line each:

| File | Line |
|---|---|
| `viewer/play/game.blood` | `embers:Embers = Embers {}` in `Game` |
| `viewer/systems/systems.blood` | `begin_embers` in `begin_systems`, `step_embers` in `step_systems`, `trace_embers` in `trace_systems` |

As needed: `draw_embers` for words and pictures over the world, `save_embers`, and `escape_embers` if Escape should end something of yours before it opens the pause menu.

## 5. The rest of the wires

| To | Do |
|---|---|
| Make a sound | `play_cue(mut ui,.Take)`. Cues and the events behind them: `viewer/systems/sound/cues.blood` |
| Say that something happened | `tell_story(mut ui,mut g,.Built { kind })`. Kinds: `rules/story/tale.blood` |
| Hurt, feed or warm the player | the functions in `rules/care`; `viewer/systems/care` shows their use |
| Give or take an item | `rules/bag/satchel.blood` |
| Ask for a key | `bound(ui.set,ACT_...,event)`; actions are in `viewer/play/binds.blood`. Remove your action from those that do nothing |
| Draw in the world | move, hide or add `Thing`s in `Outdoors.things`, which is read again for each picture; a model number of -1 hides one |
| Draw with a shader of your own | a card struct in `Card`, made with `noted_shade(mut made,...)`, and every buffer noted with `note(...)`, so that it's freed |
| Be solid | add to `Outdoors.solids` while loading |
| Save | `$base.embers.json` with a `version`, written in `save_embers`, read in `begin_embers`. Start afresh if it can't be read |
| Add an option | a field in `Settings` or `Looks` (`runtime/system/slots.blood`), a `ROW_` in `viewer/screens/options.blood`, and its use |

What `rules/` decides must not depend on clocks, addresses or the order of a map. For sines and roots use `be.core`, not the system's.

## 6. Try it

```sh
tools/play check                                 # after every step
tools/play run intro until:SINGLE\ PLAYER ...    # press keys on a hidden screen; `tools/play help` lists every step
tools/play live                                  # play in a window; then, after each change:
tools/play live push
```

Add a scenario to `SMOKE` in `tools/play` that uses the system as a player would and expects its trace (`expect:"left": 0`). What the player can do over and over goes
into `LEAKS` too.

## When the compiler says no

- `duplicate_definition`: another file of the package has that name. Put your system's word in it.
- `unhandled_failure`: a call can fail. Use `?`, or `try` and `??` or `match`.
- A missing entry in `needs { ... }`: list every service that the functions you call list.
- A closure that captures can only be passed straight into a call, not kept in a name.
- A changed field in a kept struct makes the live window open the game again (7 s) instead of swapping at once. That's expected.

### Check skin buffers in a local archive

Build the inspector with `tools/inspector.sh build inspector.main -o "$PWD/unity"`.
Run `./unity skin-report "$DATA/resources.assets"` with DATA set to the installation's data directory.
The JSON counts all meshes, meshes with weights, and weighted vertices. The rejected array lists zero-based
directory indices that failed skin decoding. An empty array says nothing about rig matching or playback.

Use `forest.unity.mesh_skin_at` with a Unity 5.6 mesh entry to read inverse bind matrices, bone path hashes,
the root hash and up to four influences per vertex. Static meshes can return an empty vertex list.
The ordinary geometry path skips these buffers to avoid allocating a palette for every static mesh.

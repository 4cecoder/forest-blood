# Good habits: architecture, commands, automation

What worked while building this, and what went wrong without it.

## Architecture

- **Split by system, then by layer.** A system owns `rules/NAME`, `runtime/NAME` and `viewer/systems/NAME`. Somebody can finish one without reading the others.
- **Dependencies point one way:** `viewer` uses `runtime`, which uses `rules` and `src`. A rule that needs a file or the screen is in the wrong layer.
- **Rules are plain functions:** numbers in, numbers out. They need no game, no window and no clock, so a thousand of them are tested in seconds.
- **Few joints.** Systems meet in the files that [SYSTEMS.md](SYSTEMS.md) lists, one line for each system. If a change touches many shared files, the cut is wrong.
- **Tell, don't reach in.** A system says `tell_story(.Built ...)` or `play_cue(.Take)`. It doesn't change another system's state.
- **Sort by how often things change.** What changes all day must be swappable while the game runs; what never changes may need a restart. See [LIVE.md](LIVE.md).
- **Whoever makes it frees it.** Every picture, buffer, thread and file has one owner.
- **Each system saves its own file, with a version.** Save by a lasting name or place, not by position in a list: our litter's numbers changed once, and old saves then meant other things.
- **Errors are values.** A damaged file ends in an error with a place, never in a crash or in silence.
- **Names carry the system's word.** A package is one namespace, and two helpers will both think of `Act`.
- **Write where a number is from,** or that it's a guess. Guesses are the first thing to check when something feels wrong.

## Commands

`tools/play` follows these. New commands should too.

- **One entry point,** with `help` that is complete enough to work from alone.
- **JSON on standard output,** one object, with `ok` first. Talk for people goes to standard error.
- **Exit codes mean something:** 0 well, 1 failed, 2 couldn't start.
- **Say what to do about it.** `doctor` names what is missing and how to mend it.
- **Wait for a state, not for a time:** `until:world` instead of `wait:20`. Sleeps are too long on a fast machine and too short on a busy one.
- **Every wait ends.** A limit on each step, and everything started is closed, also after an interruption.
- **Leave no trace.** A fresh folder for saves, a hidden screen, no sound, nothing on the desktop.
- **The same input gives the same run.** Fix the crash site and the seed, so that a failure can be repeated.
- **Make it safe to run twice.** A script that creates issues or folders skips what is there.
- **Side by side where parts don't depend on each other,** with a limit on how many, so that the machine stays usable.

## Automation

Let a machine do what it can judge, and keep people for what only people can.

| Step | Who |
| --- | --- |
| Types, lint, unit tests, build | `tools/play check`, and GitHub on every push |
| Does it play? | `tools/play smoke` |
| Does memory grow? | `tools/play leaks` |
| Will it run on this desktop? | `tools/play doctor` |
| New code into the running game | `tools/play live push` |
| Does it look and feel right? | a person, in the live window |

- **Test the state, then the picture.** The game writes its state as a trace, and scripts expect words in it. That is quicker and steadier than comparing pictures.
- **Plant a bug.** A test that has never failed proves nothing. Break the rule in a scratch copy and watch.
- **A mended bug gets a test first,** so that it can't return.
- **A check that sometimes fails is a bug.** Find the race; don't run it again until it passes.
- **Make a number of what matters:** peak memory, loading time, frame time. What has no limit gets worse.
- **Small pieces, merged often.** Long-lived copies of the code drift apart and clash.

### With AI helpers

1. One helper, one system, its own copy of the code. Nobody shares files.
2. The brief says the goal, the folders it may change, what is known, and which command proves that it's done.
3. Ask for a report of what works, **how that was checked**, what wasn't, and which numbers are guesses.
4. Merge one at a time, and run `check` and `smoke` on the merged code. Two pieces that pass alone can fail together.
5. Read the change yourself. A confident report isn't proof.
6. Work that is found and not done becomes an issue at once, with a "Done when".

## Still done by hand

- Merging helpers' copies, and choosing what goes into the live window.
- Running `smoke` and `leaks` before a release: GitHub's machines don't have the game.
- `tools/play parity` and `tools/play plans` measure how near we are to the original. Keys, menus and items are not compared yet.
- Budgets for speed and memory: [issue 27](https://github.com/4cecoder/forest-blood/issues/27).

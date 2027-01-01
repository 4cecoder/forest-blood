# Changing the game while it is played

`tools/play live` opens the game in a window on your desktop. After changing any code, `tools/play live push` builds it
and the same window goes on with it. Code that doesn't compile never reaches the window.

## Layers, from what never changes to what changes all day

| Layer | Folder | How a change gets in |
|---|---|---|
| Host: owns the process, loads images, hands the game on | `live/` | start again |
| The window's own struct, and the numbers between host and image | `viewer/window/display.blood`, `AT_` in `viewer/live/swap.blood` | start again |
| Shape of what is kept: any field of `Ui`, `Game`, a system's struct, `Session`, `Outdoors`, `Card` | everywhere | the game is saved, and opened again in the same window: about 7 s |
| Reading the world, and shaders | `src/`, `runtime/world/`, `viewer/systems/world/`, files with GLSL | the same |
| Everything else: rules, systems, menus, controls, HUD | `rules/`, `runtime/`, `viewer/` | between two frames: about 0.2 s |

So put new numbers and rules in code, not in kept structs, where either will do.

## How it works

The whole viewer is one image, a shared library with one function, `forest_live` (`viewer/live/image.blood`). `play_on`
runs until the player leaves or a file called `next` lies in the live folder. Then it puts what it was playing in a
`std.hot` box and returns. The host loads the image that `next` names and asks whether it can read the box. If so it goes
on. If not, the old image saves the game to a slot of its own, and the new one opens that.

Every swap saves the game as well. When new code crashes, the tool opens that save with the code from before.

## What doesn't work

- The swap waits for the title screen, or for play without a menu open.
- Each image stays in memory (about 4 MB), since words in the kept state may point into it.
- All images and the host must be built by the same version of Blood.
- What a system did when the game began (`begin_`) isn't done again after a quick swap.
- After a crash you go back to the last swap, not to the moment of the crash.

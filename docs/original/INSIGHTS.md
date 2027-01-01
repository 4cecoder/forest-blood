# How the original works

What we learned while rebuilding it, in our own words. Numbers are from build 20229486. Each rule's own file says where its numbers are from and what is a guess.

## Reading its files

- **Path IDs link everything.** An object names another by archive and path ID. Archive 0 is its own file; others count from one in its list of externals.
- **Script fields come without names.** They follow the order of the class, after owner, switch, script and name. One field wrong and all after it are.
- **Switched off doesn't mean unused.** Much is saved off and turned on by scripts: the inventory mat, the inside of a suitcase, things far from where the level was last saved.
- **Rows of models by distance.** Plants and rocks name a near, a middling and a far prefab. Some names of scripts look alike and aren't such rows.
- **Left-over values mislead.** The plants' material keeps a black colour that its shader never reads. Use it and trees turn black.
- **Crunched textures** need unpacking first, and pixels are often in the `.resS` beside the archive.

## World

- The map reaches from about x -1305 to 1443 and z -1179 to 1471. Snow lies only south of z -300.
- The crash site differs by game. The wreck is one prefab put at the site, and plants near five points along the hull's path are cleared, 15 from each.
- Time runs in degrees: 0 is noon, 90 dusk, 180 midnight, 270 dawn. Nights are lit by the sky, as the moon's light is black.
- Small things are laid out by zones, each with a radius, a count, chances and a seed, with Unity's random numbers (xorshift128, shifts 11, 8 and 19). Every seed
  saved in the manager is -1; what the original does then is an open question.
- Level 2 has few zones with sticks. Saplings are probably the main source.

## Player

- A capsule moved in fixed steps of 1/60 s, with the eyes on the animated head.
- A swing of the axe costs about 6 stamina, more or less by fitness, and a sliver of energy. Without stamina there is no swing.
- Fullness falls by 1.35 a day. Starving does harm after two days.
- Air under water lasts 20 s. The rebreather changes that.
- A strike that fells needs a blow of at least 4 on one side of the trunk.

## Building

- A plan is a ghost with a list of ingredients. Each ingredient has its pieces, which appear by share as it is filled.
- Walls, fences, floors, roofs and stairs are drawn from point to point, and logs are laid along the lines by rule.
- Floors snap to the edge below and close their ring near the first point. Roofs go up from both sides to one ridge.
- Breaking a building up gives back under half, plus one, at most ten of each.
- A simple fire burns 400 s. Meat is done after 25 s and burnt after 90.

## Light and picture

- Deferred lighting with Disney diffuse and GGX. The film look follows Unity's Post Processing Stack v1, with settings saved in the game, and its colours go through a 32-step table.
- Fog lies between two heights, with a glow about the sun.
- The opening is a set of clips, each moving its own joints at its own time. Animator controllers say which clip plays when, and the sounds must keep the same clock.

## Sound

- Events have names in the strings bank and GUIDs elsewhere. Curves, maps and chance decide what plays and how loud.
- Vorbis samples lack their codebooks; each sample names its set by a checksum.
- Steps depend on the ground under the feet, and on speed.

## Traps for whoever tests

- A thing that hangs in the air in the file may be meant to fall when the game starts.
- Two games with the same crash site have the same wreck, so test at a fixed site (`FOREST_SITE`).
- A level seen in a viewer isn't the game: scripts hide, move and switch much of it at the start.

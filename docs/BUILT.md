# Using completed structures

## Small Cabin

In The Forest, [players describe walking into the door to open it](https://www.reddit.com/r/TheForest/comments/12qd35h/). A [community building guide](https://steamcommunity.com/sharedfiles/filedetails/?id=2157165645) describes a reusable shelter for sleep, saving and protection from cold and rain. These are behavioral references. Exact door timing, locking, enemy access and weather effects have not been compared side by side.

In Forest Blood with default controls, press B, choose Shelters and select Small Cabin at bottom right. Aim at clear ground. R rotates and E places the plan. Fell trees, pick up logs with E and return to the plan. Carry up to two and press E for each contribution. Step clear of the footprint to finish. G drops a log and holding C cancels an unfinished plan.

After all 13 logs, walk up to the doorway from either side. The three panels swing together around the loaded hinge. The doorway collider releases during passage and returns when the door closes. Other walls stay solid. The cabin interior gives warmth and shields against rain. At the shelter prompt press C to save or hold Z to sleep. Nearby enemies and sleep cooldown can prevent resting. The cabin remains after sleeping.

## Other interaction prompts

| Structure | Default controls and result |
| --- | --- |
| Fires | Hold E to light. C adds a leaf or selected food. R changes the choice on cooking fires. Hold E to eat cooked food. |
| Holders | C deposits the matching item. E takes one. The counter shows occupancy and capacity. |
| Water collector | Wait for rain. Hold E to drink when water is available. |
| Drying rack | C hangs suitable food. Hold E to eat when ready. |
| Beds and shelters | C saves. Hold Z to sleep when permitted. A temporary leaf shelter is consumed on use. |

## Checking coverage

Run `tools/play parity crafting` for modeled inventory combinations and `tools/play plans` for construction and known gaps. Run `./unity plans "$assets"` with the installed data directory to see each finished prefab label, solid count, interactions and door piece indices. An empty interaction list means no special handler was identified by this audit. Structural pieces may still support walking or block movement.

With a built viewer and local data, run `python3 tests/small_cabin.py`. It supplies 13 logs, opens the book, places and finishes the plan, crosses the threshold and exits. For a full gathering check, collect logs from trees in a fresh game, save after the last delivery and reload. Confirm the building persists and try the door again from both sides. Repeat on a rotated site and check that walking against a side wall cannot open a path through it.

# Changelog

What changed for players and contributors, newest first. There are no numbered releases yet. Add your line under **Unreleased** in the pull request that makes the change.

## Unreleased

### Added
- Garden beds, docks, bridges, rock paths, braces for spiked walls and holes cut in floors and roofs. They are saved and come back.
- `tools/play plans`: tries every plan of the survival book and compares its ingredients with the installation's. Steps `plan:`, `stand:` and `built:` for playing by script.
- Floors, roofs, stairs and rock walls, drawn from point to point. They are saved and come back.
- Small things scattered over the island, the same on every visit. Suitcases give their cloth and stay open after loading.
- Trees, bushes and saplings can be cut. Trees fall and leave logs to carry, put down and build with; they stay felled after loading.
- Steps `face:`, `site:`, `stem:` and `strike:` for `tools/play`, and play-throughs for luggage and trees.
- GAPS.md: plans drawn from points and hidden keys added; #23 moved to step 2 (Wood and shelter).
- Documentation in order: an index, the original's files and how it works, gaps, testing, good habits, Blood, porting, and a roadmap.

### Changed
- A bone fence takes eight bones, and platforms, floors and stairs take as many logs as the original's measures say. Half-finished ones from before may ask for a few more or less.
- Small things are numbered anew. A save from before may show the wrong ones as taken.

### Known faults
- Memory grows while walking and opening screens: [issue 29](https://github.com/4cecoder/forest-blood/issues/29).
- Plans on walls and ceilings, and plans that change by where you look, have only been tested as rules.

## 1 January 2027

The first day in a repository of its own, in four steps.

### Added
- MIT licence, security policy, contributor and wiring guides, templates, and a check on GitHub.
- The bag: held things leave the mat, holding to eat or use, crafting and equipping with the original's timing.
- The opening flight and crash, without people. Luggage and debris round the wreck. An axe that swings.
- Movement by the original's numbers: speeds, jump, crouch, slopes, swimming and the head's motion.
- Graphics options that change the picture and are kept.
- Title, options, key bindings, saves, the island, the wreck, survival, the survival book, first buildings, sound, and live coding.

### Fixed
- Some trees were drawn black.
- Loose things in the wreck hung in the air; they fall now.

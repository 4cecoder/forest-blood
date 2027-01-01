# Inspecting Unity 5.6 files with Blood

`unity` is a command-line reader for Unity 5.6 player files and UnityFS bundles, written in Blood. It prints JSON, raw objects, textures and meshes from
files that you own. It never runs or changes the game.

```sh
tools/inspector.sh build inspector.main -o "$PWD/unity"
python3 tests/roundtrip.py
INSTALL="$HOME/.local/share/Steam/steamapps/common/The Forest"
```

## Inspect and unpack

```sh
./unity inspect sample.bundle
./unity unpack sample.bundle 0 > first.assets
./unity inspect first.assets
./unity unpack first.assets 2 > object.bin
```

These examples assume the first node contains a SerializedFile with at least three objects. Select a zero-based index from the JSON `entries` array. The CLI writes binary bytes to stdout and never uses embedded names as filesystem paths. Choose a fresh destination because shell redirection truncates existing files before validation. Check the exit status before using the result.

* **UnityFS 6–8** supports combined block and directory tables at the front or end, stored blocks, raw LZMA1 and LZ4/LZ4HC, version 7+ header alignment and flagged data padding. Offsets refer to the concatenated decompressed data. Entries expose node names and flags. Split tables and variant layouts are unsupported.
* **SerializedFile 17–22** supports both metadata byte orders, optional inline type trees and version 22 wide offsets. Entries use decimal signed path IDs as names, absolute file offsets and class IDs. Other header versions supported by `read_header` have no object extraction here. Object payloads remain in their original binary encoding. Basic inspection stops after the object table. Use deps for dependency tables.

Sizes are bytes. Unused flags or class IDs are zero. The CLI reads the entire input into memory. Bundle inspection also expands all blocks, with limits of 256 MiB expanded data and 32 MiB expanded table. Lists of entries and serialized types are limited to 250,000 each and NUL-terminated text to 4096 UTF-8 bytes. Bundle hashes are not verified. Unsupported layouts and invalid ranges can both report `Malformed`.

## The Forest installation

Use a trusted, unmodified desktop installation and a fresh output directory outside it. The [public depot inventory](https://steamdb.info/depot/242761/apps/) and [Project Peninsula](https://github.com/XHYN-PH/project-peninsula) informed the desktop layout. The scanner targets the standard TheForest_Data tree only. It skips symbolic links and never runs the player, DLLs or plugins.

```sh
./unity forest "$INSTALL" > inventory.json
./unity scene "$INSTALL/TheForest_Data/level0" > scene.json
./unity extract "$INSTALL/TheForest_Data/globalgamemanagers" managers
./unity forest-extract "$INSTALL" unpacked
```

* `forest` inventories files by path and extension. These labels are hints. `forest-extract` tries globalgamemanagers, level files, .assets files, .bundle files and AssetBundles candidates. It records all paths relative to TheForest_Data in sources.json. The array index is the output directory number. Use the emitted inventory for each run since enumeration order can vary.
* `extract` writes numbered .bin files and index.json. For UnityFS nodes flagged as serialized, a successful parse also produces a numbered .objects directory. Unrecognized nested payloads remain raw. Each directory's index.json is written last. Batch failures report source indices, continue and exit nonzero. Partial files remain on disk. Budget for many files and up to twice the expanded bundle size on disk, plus filesystem overhead. Use single-file inspection first. Bulk extraction rejects aggregate entry sizes above the backing buffer length.
* `scene` targets Unity 5.6 player data with format 17, based on a [historical version report](https://steamcommunity.com/app/242760/discussions/1/1743355067111101340/). It reports GameObject names, component references, local transforms, parent references, MonoBehaviour links and MonoScript identities. A file index of zero refers to the same file. External references remain unresolved. This is a partial reader, with no rendering or gameplay execution.
* Keep .resS and .resource streams alongside the originals. Mesh and texture data may reside there. Audio banks, managed assemblies and native plugins are inventoried only. MonoScript records identify types. Compiled methods live in managed assemblies. [ILSpyCmd](https://github.com/icsharpcode/ILSpy) is a separate cross-platform option for inspecting authorized .NET assemblies. Neither ILSpy nor UnityPy was installed or tested here.

Run the same build and fixture commands on macOS with its native Blood installation and compiler. macOS parity remains unverified.

## Blood Engine world positions

```sh
./unity world "$INSTALL/TheForest_Data/level0" > positions.json
```

The CLI builds against the unmodified `be.core` package from the local 4cecoder/bloodengine commit `4e0671ea30756c9df8f06eb79e63f5dd5664f9bc`. Sources and [engine license](../../vendor/bloodengine/LICENSE) are under vendor/bloodengine with the [Cheetah notice](../../vendor/bloodengine/licenses/PurrNet-Cheetah-MIT.txt). 

The loader normalizes local rotations and composes translation, rotation and scale matrices along each parent chain. Output preserves file order, transform IDs, owner IDs and positions in Unity coordinates. RectTransform positions reflect serialized values before UI layout. Missing, external or cyclic parents cause an error.

On Linux x86-64 the loader returned 90,920 positions across all 31 numbered levels in Steam build 20229486. This verifies traversal and finite output. The systems test below also checks the coordinates with an independent transform calculation. No game data is bundled.

## Texture decoding and host comparison

The CLI includes the unmodified Blood Engine `be.raster` package at the same revision as `be.core`, with the [VROOOM license](../../vendor/bloodengine/licenses/VROOOM-Apache-2.0.txt). Its block decoder handles BC1, BC3, BC5 and BC7. RGB24 and RGBA32 use the raw channel bytes. Crunch compression is unsupported.

```sh
asset="$INSTALL/TheForest_Data/sharedassets1.assets"
./unity texture "$asset" 41
./unity rgba "$asset" 41 "$asset.resS" > sample.rgba
python3 tests/parity.py "$INSTALL" --compare tests/linux-20229486.json
```

Use a Texture2D entry index from inspect. The example is for Steam build 20229486. Omit the last input for embedded data. Stream paths are never opened automatically. Supply the matching file yourself since bounds checks cannot identify a wrong stream of sufficient length. Output is the base mip in stored row order, four bytes per pixel, with no gamma conversion. The decoder reads the full file and stream into memory and limits decoded output to 67,108,864 pixels (256 MiB).

After building locally on each host, run the comparison against identical game data. The baseline stores lengths and SHA-256 digests of world position JSON for 31 levels and decoded bytes for the first supported sample per available format in sharedassets1.assets. This checks byte equality across hosts. It does not measure visual fidelity, frame rate or gameplay.

## Dependency and mesh readers

```sh
python3 tests/readers.py
./unity deps "$INSTALL/TheForest_Data/level0"
./unity mesh "$INSTALL/TheForest_Data/sharedassets1.assets" 135
```

The Blood dependency reader adapts [UnityPy's SerializedFile layout](https://github.com/K0lb3/UnityPy/blob/70e56f276431fda6ee8fc37b094e49c1e50fdc63/UnityPy/files/SerializedFile.py) for versions 17–22. It lists script IDs and external files with one-based file indices and raw GUID bytes. File zero denotes the local file. No referenced path is opened.

The mesh reader adapts [AssetStudio's Mesh layout](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/Mesh.cs) for Unity 5.6 player files. JSON includes positions, 16-bit indices and submesh ranges in index units with raw topology. It supports ordinary and packed Unity 5.6 geometry, normals, tangents, colors and up to four UV sets. Materials and skinning are outside this command. The example index is specific to build 20229486. See [MIT notices](../../licenses/UnityReaders-MIT.txt).

## System parity checks and inventory simulation

```sh
./unity components "$INSTALL/TheForest_Data/globalgamemanagers.assets"
./unity inventory-replay tests/inventory.json
python3 tests/systems.py "$INSTALL" --compare tests/systems-20229486.json
```

The transform check uses the loader's directory offsets, reads the raw little-endian Unity 5.6 transform fields with Python and applies ancestor translations, rotations and scales directly in double precision. The comparison permits a maximum Euclidean discrepancy of 0.002 Unity units for this baseline. It does not compare rendered frames, runtime layout or positions after scripts run. Mesh coverage measures successful decoding.

The headless inventory replay uses synthetic IDs and caller-supplied per-item capacity and equipment slots. Slot zero is non-equippable. Actions are collect, consume, equip, store, retrieve and craft. Equipment stays in the bag until consumed or transferred. Failed recipes and transfers leave quantities unchanged. Each replay reports accepted events and the final carried, stored and equipped state. These are independent test mechanics, with no connection to live saves, input or rendering. Game-specific limits, recipes and timing have not been verified.

## Diagnostic viewer of single levels

Give a level's number to look at its bare geometry. Build the X11 client with the Xlib development files installed. The standalone inspector runs without X11. The two programs share the `forest.host` Blood package in `runtime/`.

```sh
INSTALL="$HOME/.local/share/Steam/steamapps/common/The Forest"
tools/inspector.sh build viewer.main -o "$PWD/forest-view"
./forest-view "$INSTALL" 27
```

Start with level 27 for a small scene or level 7 for collision checks. The viewer retains the level in memory and starts facing the drawable instance with the most triangle indices. Rendering uses a 640 × 360 CPU framebuffer, a perspective camera, shared local mesh buffers, per-instance transforms, frustum culling and flat lighting. This is a diagnostic view of static geometry.

| Keys | Action |
| --- | --- |
| W S, A D, Q E | Forward/back, strafe, down/up |
| I K, J L | Pitch and yaw |
| + and - | Double or halve movement step |
| [ and ] | Focus previous or next drawable instance |
| R, 0 | Reset selected view or return to initial focus |
| C | Toggle solid camera and free flight |
| G | Toggle gravity from the installed physics settings |
| P | Toggle reduced-detail preview |
| V, B | Save or restore the current viewer checkpoint in the working directory |
| Esc or X | Exit |

Movement uses the installed fixed step (60 Hz on the tested build), bounded to four per update. Display throughput varies independently. Focus changes reposition the camera directly. Normal movement sweeps a 15 cm sphere against active solid boxes, spheres, capsules and resolved nonconvex mesh triangles. Contact stops motion. Initial overlaps may be exited. Optional camera gravity uses the installed acceleration. User-authored events can bind to primitive triggers. Sliding, convex hull cooking, dynamic bodies and managed gameplay scripts remain unsupported.

### Headless navigation checks

```sh
./unity coverage "$INSTALL/TheForest_Data/level7"
./unity physics "$INSTALL/TheForest_Data/level7"
./unity navigate "$INSTALL" 7 ''
./unity navigate "$INSTALL" 7 wwj
./unity navigate "$INSTALL" 7 wwjr
./unity view-benchmark "$INSTALL" 27 60
```

`navigate` accepts up to 4,096 lowercase key presses, renders the final perspective frame and reports counts and a deterministic hash. The first and third hashes above should agree. `view-benchmark` warms up once and times 1–3,600 camera turns and draws, excluding loading and display. The older `render` and `benchmark` commands use a separate orthographic diagnostic path.

The camera starts near the most detailed mesh, so it may face a wall or start against a collider. Press C to reposition freely. On level 1, the following test compares solid movement with free flight. The collision run recorded 40 blocked steps and the free-flight run recorded none.

```sh
./unity navigate "$INSTALL" 1 '++wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww'
./unity navigate "$INSTALL" 1 'c++wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww'
```

Only active objects with an enabled MeshRenderer and supported geometry are drawn. `hidden` counts filters on active owners with no enabled renderer. `missing_surfaces` counts unresolved mesh references or undecodable shapes among eligible nonconvex colliders. The viewer needs at least one drawable instance. On Steam build 20229486, 26 levels produced nonempty perspective frames. Levels 0, 5, 6, 9 and 10 reported no drawable geometry. All 31 levels support scene inspection.

## Replacement runtime

The goal is an independent Blood host for an existing installation. The current `boot` command performs a headless scene load. It reads the selected level directly, calculates world transforms, binds owners by local object ID and propagates activation through the hierarchy. It runs without launching the Unity player. No installed file is changed.

```sh
INSTALL="$HOME/.local/share/Steam/steamapps/common/The Forest"
./unity boot "$INSTALL" 0

```

`active_behaviours` counts enabled records attached to active objects. A null owner is counted separately under `ownerless`. Other owner links without a local match count toward `unbound_behaviours`. The command discards the scene after reporting. It does not execute scripts, render the level or simulate play. The fixture records observed loader counts, with one line per level in order. It is a regression check, not a comparison to a running player.

Architecture references include [OpenKH](https://github.com/OpenKH/OpenKh), [OpenMW](https://github.com/OpenMW/openmw), [Mudcrab](https://github.com/Mudcrab-Team/mudcrab) and [nv-rs](https://github.com/slaterain/nv-rs). These projects are references only. The scene loader uses original Blood code and Blood Engine math.

### Render and benchmark installed geometry

```sh
./unity render "$INSTALL" 27 > level27.ppm
./unity benchmark "$INSTALL" 27 120
```

The renderer outputs a binary P6 image at 640 × 360. It reads active GameObjects with MeshFilters, resolves local geometry, supported sibling archives and validated built-in resources, applies complete parent transforms and draws triangle sections with Blood Engine's CPU rasterizer. It uses a fitted orthographic camera, flat directional shading and a depth buffer. No Unity installation or graphics driver is needed. Keep generated images local.

The benchmark warms up once, then rotates the camera for 1–3600 timed frames. Measurements include clearing, projection and rasterization. They exclude loading, static geometry preparation, display, image encoding and gameplay. The JSON reports frame times in milliseconds and the number of frames within 16.67 ms. Samples count shading operations, including overdraw.

Compare `filters` with `instances`. Inactive owners, null references, built-in meshes, unsupported archives and undecodable meshes can reduce coverage. The renderer also skips complete instances that would exceed four million vertices or twelve million indices and reports those under `over_budget`. It needs at least one nondegenerate mesh extent. Auto-fitting dispersed geometry can leave only a few pixels visible. This view ignores renderer enable flags, original cameras, materials, animation, terrain and scripts.


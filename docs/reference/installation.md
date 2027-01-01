# Desktop compatibility and preservation

Forest Blood reads a local, unprotected installation. Keep source files, manifests, generated exports and mod files in separate locations. A verified backup should remain usable with the toolchain version that created it. No Unity Editor, player or game DLL is launched by these commands.

## Find an installation

```sh
./unity preflight
INSTALL="$HOME/.local/share/Steam/steamapps/common/The Forest"
./unity preflight "$INSTALL"
./forest-view "$INSTALL" 27
```

With no arguments the viewer checks Steam roots and opens the first drawable level. Automatic discovery reads library folders under the home directory, including the Linux Flatpak layout. For another store, a backup, or a nonstandard installation, pass the directory containing the player, its data folder, or an application bundle with `Contents/Resources/Data`. Layout detection is separate from running the host on another OS. Linux x86-64 is the tested host.

A shared installation can contain several players. The desktop `TheForest_Data` directory is preferred. `choose_data_directory` asks for a specific path. Inspect the JSON status, even when the diagnostic command exits successfully. `data_found` means the host recognized Unity 5.6 player metadata and found numbered levels. It makes no claim that every subsystem works. The host checks for an assembly file but never executes it.

## Verify files

```sh
./unity manifest "$INSTALL" > desktop-files.json
./unity verify "$INSTALL" desktop-files.json
```

Keep the manifest **outside the installation**. Version 1 uses SHA-256 over each regular file under the selected data directory and sorts relative filenames. Symbolic links, the player executable outside the data directory, user profiles and saves are excluded. Verification recomputes the entire manifest and requires an exact byte match, including formatting and the trailing newline. A nonzero exit indicates a mismatch or read failure. Keep a trusted copy of the manifest with your backup. It detects file changes and does not prove publisher authenticity.

## Inspect and export

```sh
./unity bindings "$INSTALL" 2
./unity navigate "$INSTALL" 2 ''
./unity triggers "$INSTALL/TheForest_Data/level2"
./unity view-suite "$INSTALL" 10 > frame-samples.jsonl
```

`bindings` groups component references by assembly and activation state. `resolved` indicates a matching MonoScript record. The report always distinguishes metadata from code execution. `navigate` reports the camera position, selected owner ID, event status, material coverage and categorical filter exclusions. `colored` counts instances with at least one resolved material slot. The shader applies a material color and directional light. It does not sample the original textures or run Unity shaders.

Use a mesh entry index from the inspected directory, not a path ID. These examples use the first entry of a user-provided fixture. Replace 0 if needed.

```sh
./unity inspect sample.assets
./unity mesh sample.assets 0 > geometry.json
./unity obj sample.assets 0 > geometry.obj
```

OBJ retains local coordinates, winding and supported vertex channels. It contains no material library, animation or scene graph. The existing binary unpacker and RGBA export remain available. Keep all exports private unless you have the appropriate rights to redistribute them.

## Roadmap and boundaries

1. **Desktop behavior.** Validate component lifecycles, physics contacts, materials, animation, navigation, saves and audio against recorded observations. A successful metadata scan alone cannot establish gameplay compatibility.
2. **Portability.** Keep scene loading, simulation and user-authored events independent of windowing. Build native Windows and macOS adapters, then compare the same synthetic fixtures and installed-data counts per platform.
3. **Rendering.** Compare accelerated output to the CPU reference, count missing geometry, and measure present-to-present frame times only after the representative gameplay workload is running.
4. **Standalone Quest is an important deferred target.** The eventual test is local execution on a headset without a tether or remote rendering. Track a separate versioned asset reader, ARM64 builds, on-device storage and memory, stereo views, tracked input, comfort and sustained thermal performance. Test cross-platform play separately through protocol, state and save compatibility. No VR backend is implemented.

## Desktop preview v0.1.0

The headless CLI and X11 viewer share checkpoint format 1. A checkpoint restores camera position, focus, velocity, collision, gravity, preview mode and event progress. Load the same level and mod first. A compatibility fingerprint checks the scene and event definitions. A checkpoint is specific to the viewer and cannot load the original game's saves.

Press V to atomically replace `forest-view-levelN.json` in the current working directory, where N is the level number. Press B to restore it. Run from a writable directory outside the installation. These commands demonstrate saving and resuming from the terminal.

```sh
./unity checkpoint "$INSTALL" 27 wwj tests/mod-example.json > checkpoint.json
./unity resume "$INSTALL" 27 checkpoint.json .. tests/mod-example.json
./unity audio-info "$INSTALL/TheForest_Data/resources.assets"
```

The audio inspector lists AudioClip metadata and stream references without opening the streams or decoding sound.

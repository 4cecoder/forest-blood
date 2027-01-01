# What was ported from where

Maths and the software rasterizer are from [Blood Engine](https://github.com/4cecoder/bloodengine) ([MIT](../../vendor/bloodengine/LICENSE)). The readers of Unity
files follow the layouts in [UnityPy](https://github.com/K0lb3/UnityPy), [AssetStudio](https://github.com/Perfare/AssetStudio)
([MIT](../../licenses/UnityReaders-MIT.txt)) and [AssetsTools.NET](https://github.com/nesrak1/AssetsTools.NET) ([MIT](../../licenses/AssetsTools-MIT.txt)).

The game's sounds are read from its FMOD banks: what each event plays and how (after [FModBankParser](https://github.com/Masusder/FModBankParser), [Apache 2.0](../../licenses/FModBankParser-Apache-2.0.txt)) and the Vorbis samples, decoded by Blood code written from the public Vorbis I specification. FMOD leaves the codebooks out of its samples; the twelve sets that the game names were made with [libvorbis](https://github.com/xiph/vorbis) ([BSD](../../licenses/libvorbis-BSD.txt)). Sound goes to PulseAudio or PipeWire, else to ALSA, each opened while the game runs. `FOREST_SOUND=off` plays nothing, `FOREST_SOUND=file:PATH.wav` writes the mix down instead. Echoes, equalizers, snapshots and sends are not read.

Crunched textures are unpacked by a Blood port of [Crunch](https://github.com/Unity-Technologies/crunch) ([licence](../../licenses/Crunch-LICENSE.txt)). The title's and the world's film look follows the formulas of Unity's [Post Processing Stack v1](https://github.com/Unity-Technologies/PostProcessing/tree/v1) ([MIT](../../licenses/PostProcessingStack-MIT.txt)) and the Academy's ACES 1.0.3, with the settings in your installed game. Edges are smoothed in the way of Timothy Lottes' FXAA.

# Object tools

The Blood script catalog adapts the lookup in [AssetsTools.NET AssetHelper.GetAssetsFileScriptInfo](https://github.com/nesrak1/AssetsTools.NET/blob/main/AssetTools.NET/Extra/AssetHelper.cs) under the [MIT license](AssetsTools-MIT.txt). It indexes the local MonoScript objects once and stores zero-based indices for resolved script table entries. External files remain unopened. Use `deps` to inspect their paths.

The object readers use the player layouts from AssetStudio's [TextAsset](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/TextAsset.cs) and [MonoScript](https://github.com/Perfare/AssetStudio/blob/master/AssetStudio/Classes/MonoScript.cs) under the [MIT license](UnityReaders-MIT.txt). They expect standard player objects with aligned names, no editor-only prefix and SerializedFile formats 17–22. The synthetic tests cover format 17 in both byte orders.

* `./unity textasset FILE INDEX` writes the complete binary payload of class 49, including NUL bytes, without its name or length field.
* `./unity monoscript FILE INDEX` writes JSON with the class 115 name, execution order, class name, namespace (`scope`) and assembly. This object carries metadata only.
* `./unity script-refs FILE` writes a local `scripts` array and a `targets` array in script table order. Each target preserves its file index and decimal path ID. The `script` field is null for external, missing or null targets.

Use the zero-based index from `inspect`.

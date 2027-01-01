# The original's files

Steam build 20229486, desktop version, Unity 5.6.5p4. Your own copy is read where it lies and never changed. Other builds may number things
differently. Nothing here is a copy of the game: only names, sizes and where things are.

## Folders

```text
The Forest/
├── TheForest.exe, TheForest32.exe, TheForestVR.exe   the Windows players, which we never run
├── UnityPlayer.dll, steam_api*.dll                   likewise
├── TheForest_Data/            everything that we read, apart from lang/
│   ├── globalgamemanagers     project settings: list of scenes, input, physics, quality, tags
│   ├── globalgamemanagers.assets   script names, and assets used everywhere
│   ├── level0 … level30       the scenes (table below)
│   ├── sharedassetsN.assets   models, pictures and materials first used by level N
│   ├── resources.assets       prefabs and assets loaded by name while playing
│   ├── *.resS, *.resource     the pixels and sound bytes of the archive of the same name
│   ├── AssetBundles/          sets of extra models and clothes; the viewer doesn't read these yet
│   ├── StreamingAssets/       FMOD sound banks
│   ├── Managed/               the game's and its libraries' .NET assemblies
│   ├── Plugins/, Mono/        native libraries, which we never load
│   ├── Resources/             Unity's built-in meshes and shaders
│   └── GI/                    baked light of level 30
├── TheForest32_Data/, TheForestVR_Data/   folders for the other two players
├── lang/                      the texts, one JSON file for each language
├── actions.json, binding*.json   VR controllers
└── folders named by date      crash reports of the Windows player, if there were any
```

## Levels

The number is the scene's place in the list in `globalgamemanagers`.

| Level | Scene | What it is |
| --- | --- | --- |
| 0 | SteamDedicatedBootstrapScene | start of a dedicated server |
| 1 | TitleScene | the title and its menus |
| 2 | ForestMain_v08 | **the island**: land, plants, wreck, player, HUD, book, story, plans. About 250,000 objects |
| 3, 4, 5 | SteamStartScene… | starting and joining network games |
| 6 | TitleSceneLoader | goes to the title |
| 7 | endgame_streaming | the laboratory |
| 8, 9 | epilogue_v01, EpilogueLoader | the epilogue |
| 10 | MainSceneGreebles | small things scattered over the island: 1,578 zones, loaded beside level 2 |
| 11 | MainSceneWorldStorySpots | story places on the island |
| 12, 13 | endgame_animPrefabs, endscene_sting | the ending |
| 14 | CreditsScene | the credits |
| 15 to 24 | Cave_01 … Cave_10 _Props_Streaming | what stands in each cave |
| 25, 26 | Cave_HC, Cave_Snow | two more caves |
| 27, 28 | CaveProps, Cave_Junk | shared props and junk |
| 29, 30 | Cave_IE, Cave_IW | two more caves |

The viewer opens `level2`, `sharedassets2.assets`, `globalgamemanagers.assets`, `resources.assets`, `sharedassets1.assets`, `level10` and
`sharedassets10.assets` for a game (`runtime/world/archives.blood`), and level 1 for the title.

## Sound banks

| Bank | By its name, holds |
| --- | --- |
| `Master Bank.strings.bank` | the names of all events; open it first |
| `Master Bank.bank` | buses and the mixer |
| `plane_start.bank` | the opening flight |
| `player_high`, `player_med` | the player |
| `sfx_high`, `sfx_med`, `sfx_low` | effects |
| `world_high`, `world_low`, `caves` | the island and caves |
| `mutants`, `end_boss` | enemies |
| `streamed.bank`, `endgame/` | long sounds, and the ending |

One bank may play samples that are in another.

## Where to look for

| What | Where |
| --- | --- |
| Screens of the title | level 1, pictures in `sharedassets1.assets` |
| HUD, survival book, inventory mat | level 2, in the player's own prefab |
| What can be built | level 2, the script `Constructions`; models in the shared archives |
| Crash sites | level 2, with the wreck's prefab in `sharedassets2.assets` |
| Opening and crash | level 2, under `planecrash_ANIM_crash` |
| Suitcases | prefabs in `resources.assets` |
| Passengers' bodies | level 2, the script `PassengerView` |
| Time of day, wind, clouds | level 2, `TheForestAtmosphere` |
| Saplings and cut forms | `sharedassets2.assets`, `CutSappling` and `CutBush2` |
| Rules of any script | `Managed/Assembly-CSharp.dll`, which is .NET |

## Look for yourself

Build the inspector as [inspector.md](../reference/inspector.md) says, then:

```sh
D="$HOME/.local/share/Steam/steamapps/common/The Forest/TheForest_Data"
./unity inspect "$D/level11" | head              # the objects of a level
./unity deps "$D/level2"                          # which archives it leans on
./unity components "$D/globalgamemanagers.assets" # scripts by name
./unity world "$D/level11"                        # where everything stands
./unity mesh "$D/sharedassets1.assets" 135        # one model, by its place in the list
```

Keep what these print out of the repository. Write down facts in your own words: names, numbers, rules.

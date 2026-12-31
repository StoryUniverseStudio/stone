# Stone

One adjustable stone for Blender: pebbles, river cobbles, fieldstones, flat slabs, broken rock and boulders.

![Stones made from the same model](images/shapes.jpg)

- **Any age:** from freshly broken, with sharp edges, to worn smooth by a river
- **Flat ones too:** for hearths, steps and baking stones
- **Ready for a fire:** a soot setting blackens the side that faces the flames
- **Real geometry:** chips, cracks and layers are modelled, not painted on
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Stone.blend`, or append the **Stone** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
3. **For a common size,** use the settings under [Common sizes](#common-sizes).
4. Replace the placeholder **Stone** material with [Weathered stone](https://github.com/StoryUniverseStudio/stone-weathered), which is what the pictures here show, or with your own.

The origin is in the middle of the stone.

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length, Width, Height | The size, before small bumps |
| Seed | A different stone for each number |
| Roundness | 0 is freshly broken, 1 is worn smooth by a river |
| Flat faces | Flattens the top and the underside |
| Lumps | Broad, uneven swellings |
| Roughness | Small, gritty bumps |
| Chips | Pieces knocked off the edges |
| Cracks | Not shown at Background |
| Soot | Smoke black on the +X side, which should face the fire |
| Stone | The material |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "fieldstone-220:Hero"
```

| Piece | Length | Shape |
|---|---|---|
| Fieldstone 220 | 22 cm | Slightly worn |
| Fieldstone 260 | 26 cm | More angular |
| Cobble 170 | 17 cm | Smooth, from a river |
| Pebble 50 | 5 cm | Smooth |
| Broken rock 240 | 24 cm | Sharp and cracked |
| Flat stone 380 | 38 cm | A slab 5 cm thick |
| Fire ring stone 200, 230, 180 | 18 to 23 cm | Sooty on the +X side |
| Boulder 1200 | 1.2 m | Large and lumpy |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Fieldstone 220 |
||---|---|
| Hero | About 196,600 |
| Standard | 2,166 |
| Background | 150 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own stone

- [Weathered stone](https://github.com/StoryUniverseStudio/stone-weathered) is wrapped on from all sides, so it has no seams and doesn't use the UV map.
- For other materials there's a simple UV map called `UVMap`, projected from six sides, where one unit is 1 metre. It has seams.
- Three point attributes, from 0 to 1, are there for your material to use: `wear` on the edges, `cavity` in cracks, and `soot`.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use other repositories, made from the textures below with their colours adjusted.

All textures were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Stone, in the pictures | Rock 050 | [ambientCG](https://ambientcg.com/a/Rock050) | [CC0 Textures](https://cc0-textures.com/t/cc0t-rock-050) | [8K JPG](https://ambientcg.com/get?file=Rock050_8K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.1:** adds tags and a thumbnail to asset.json. The Blender files are the same
- **1.0.0:** first version

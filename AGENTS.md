# Stone: notes for AI agents

An adjustable stone, from pebble to boulder. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Stone.blend` | The adjustable model. The node group is called `Stone` |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Stone.blend", link=False) as (src, dst):
    dst.node_groups = ["Stone"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Stone", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Length": 0.3, "Roundness": 0.8, "Soot": 0.5, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Position:** the origin is in the middle, not underneath. To rest a stone on the ground, raise it by about half its height, and sink it a little so it looks settled.
- **Soot** is on the +X side, so turn that side towards the fire.
- **Size:** the finished stone is within a few millimetres of Length, Width and Height at 20 cm, and proportionally more on a boulder.
- **Material:** one slot, set through the **Stone** socket.
- **Attributes:** `wear`, `cavity` and `soot`, all on points, 0 to 1.
- **UVs:** `UVMap`, where 1 unit is 1 metre, box-projected with seams.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.

## Change it

The script is `stone/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.

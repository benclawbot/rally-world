import bpy
from pathlib import Path
p=Path.cwd()/'source'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(p/'mountainside_1k.gltf'))
o=next(o for o in bpy.context.scene.objects if o.type=='MESH');bpy.context.view_layer.objects.active=o;o.select_set(True);m=o.modifiers.new('Retain source UV mapped geometry','DECIMATE');m.ratio=.14;bpy.ops.object.modifier_apply(modifier=m.name);bpy.ops.export_scene.gltf(filepath=str(p/'scan-low.gltf'),export_format='GLTF_SEPARATE',export_apply=True);print(len(o.data.vertices),len(o.data.polygons))

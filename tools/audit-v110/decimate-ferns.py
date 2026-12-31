import bpy,json,os
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path('../rally-assets/fern_02_source/fern_02_1k.gltf').resolve()))
out={}
for name,target in [('fern_02_a','deer-fern'),('fern_02_d','lady-fern')]:
 o=bpy.data.objects.get(name)
 if o is None: raise Exception([x.name for x in bpy.data.objects])
 out[target]={}
 for lod,ratio in [('near',.49 if target=='deer-fern' else .45),('medium',.151 if target=='deer-fern' else .132)]:
  v=o.copy();v.data=o.data.copy();bpy.context.collection.objects.link(v);bpy.context.view_layer.objects.active=v
  mod=v.modifiers.new('lod','DECIMATE');mod.ratio=ratio
  bpy.ops.object.modifier_apply(modifier=mod.name)
  mesh=v.data;mesh.calc_loop_triangles()
  uv=mesh.uv_layers.active.data
  a=[]
  lo=min(z.co.z for z in mesh.vertices)
  for t in mesh.loop_triangles:
   for l in t.loops:
    idx=mesh.loops[l].vertex_index;co=mesh.vertices[idx].co;n=mesh.corner_normals[l].vector;u=uv[l].uv
    a.append([co.x,co.y,co.z-lo,n.x,n.y,n.z,u.x,1-u.y,1.,1.,1.,89 if target=='deer-fern' else 90])
  out[target][lod]=a
  print(target,lod,len(a)//3,flush=True)
  bpy.data.objects.remove(v,do_unlink=True)
Path('fern-lods.json').write_text(json.dumps(out,separators=(',',':')))

import sys
from lib import *
import home
R='/tmp/claude-0/s/435436836531/scratchpad/'+sys.argv[1]+'/';bpy.ops.wm.open_mainfile(filepath=R+'home.blend')
for n in('fixed_lm','fixed_nolm'):
    me=bpy.data.objects[n].data;bm=bmesh.new();bm.from_mesh(me);q=[f for f in bm.faces if home.in_ledge([v.co for v in f.verts])];print('STRIP',n,len(q));
    names=[m.name for m in me.materials];src=[i for i,k in enumerate(names) if k=='ceil|bath2'];dst=names.index('ceil|main') if 'ceil|main' in names else None
    move=[f for f in bm.faces if f.material_index in src and home.leaves_bath([v.co for v in f.verts])];print('MOVE',n,len(move),[[round(v.co.x/S+278),round(1525-v.co.y/S),round(v.co.z,3)] for f in move for v in f.verts])
    for f in move:f.material_index=dst
    bmesh.ops.delete(bm,geom=q,context='FACES');bm.to_mesh(me);bm.free()
bpy.ops.export_scene.gltf(filepath=R+'raw.glb',export_materials='EXPORT',export_yup=True,export_apply=False,export_attributes=False,export_animations=False,export_skins=False)

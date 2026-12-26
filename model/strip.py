import sys
from lib import *
import home
home.fixed();home.loose();inkit=home.kitchen_faces()
import json
COLS=list(COL);OBJS.clear()
R='/tmp/claude-0/s/435436836531/scratchpad/'+sys.argv[1]+'/';bpy.ops.wm.open_mainfile(filepath=R+'home.blend')
for n in('fixed_lm','fixed_nolm'):
    me=bpy.data.objects[n].data;bm=bmesh.new();bm.from_mesh(me);q=[f for f in bm.faces if home.in_ledge([v.co for v in f.verts])];print('STRIP',n,len(q));
    names=[m.name for m in me.materials];src=[i for i,k in enumerate(names) if k=='ceil|bath2'];dst=names.index('ceil|main') if 'ceil|main' in names else None
    move=[f for f in bm.faces if f.material_index in src and home.leaves_bath([v.co for v in f.verts])];print('MOVE',n,len(move),[[round(v.co.x/S+278),round(1525-v.co.y/S),round(v.co.z,3)] for f in move for v in f.verts])
    for f in move:f.material_index=dst
    kit=[f for f in bm.faces if inkit(names[f.material_index].split('|')[0],f)];kn=sorted({names[f.material_index] for f in kit});print('KITCHEN',n,len(kit),kn)
    for k in kn:m=bpy.data.materials[k].copy();m.name=k+'|kit';me.materials.append(m);names.append(k+'|kit')
    for f in kit:f.material_index=names.index(names[f.material_index]+'|kit')
    bmesh.ops.delete(bm,geom=q,context='FACES');bm.to_mesh(me);bm.free()
STONE=dict(bathdark='slatewall',bathlight='palewall',bathfloor='palefloor')
for o in bpy.data.objects:
    if o.type!='MESH':continue
    me=o.data;names=[m.name for m in me.materials]
    if 'bathlight|bath1' in names and 'bathdark|bath1' in names:
        a,b=names.index('bathlight|bath1'),names.index('bathdark|bath1');q=[p for p in me.polygons if p.material_index==a and p.normal.x<-.9 and X(1200)<p.center.x<X(1400)];print('PILLAR',len(q),round(sum(p.area for p in q),2))
        for p in q:p.material_index=b
for k,n in STONE.items():
    if k+'|bath1' in bpy.data.materials:bpy.data.materials[k+'|bath1'].name=n+'|bath1'
d=json.load(open(R+'scene.json'));d['mats'].update({n:MATS[n] for n in STONE.values()});k={tuple(round(v,4) for v in c[:4]) for c in COLS if c[4]=='loose'};d['col']=[(*c[:4],'loose' if tuple(round(v,4) for v in c[:4]) in k else c[4]) for c in d['col']];json.dump(d,open(R+'scene.json','w'));json.dump(d,open(R+'site/scene.json','w'))
bpy.ops.export_scene.gltf(filepath=R+'raw.glb',export_materials='EXPORT',export_yup=True,export_apply=False,export_attributes=False,export_animations=False,export_skins=False)

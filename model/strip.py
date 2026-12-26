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
def clean_edges(me):
    names=[m.name for m in me.materials];bm=bmesh.new();bm.from_mesh(me);uv=bm.loops.layers.uv['LM'];seen=set();k=0
    for v0 in bm.verts:
        if v0 in seen or not names[v0.link_faces[0].material_index].startswith('doorframe'):continue
        st=[v0];isl=[];seen.add(v0)
        while st:
            v=st.pop();isl.append(v)
            for e in v.link_edges:
                w=e.other_vert(v)
                if w not in seen:seen.add(w);st.append(w)
        size=[max(v.co[i] for v in isl)-min(v.co[i] for v in isl) for i in range(3)];a=min(range(3),key=lambda i:size[i])
        if size[a]>.03:continue
        faces={f for v in isl for f in v.link_faces};big=sorted((f for f in faces if abs(f.normal[a])>.9),key=lambda f:-f.calc_area())[:2]
        if len(big)<2:continue
        wall=lambda f:min(abs(f.calc_center_median()[a]-p) for p in PLANES[a])
        front=max(big,key=wall);mid=sum((l[uv].uv for l in front.loops),Vector((0,0)))/len(front.loops)
        for f in faces-set(big):
            for l in f.loops:
                n=min(front.loops,key=lambda q:(q.vert.co-l.vert.co).length);l[uv].uv=n[uv].uv.lerp(mid,.04);k+=1
    print('EDGES',k);bm.to_mesh(me);bm.free()
PLANES={0:[X(p) for p in(1057,1080,839,862,980,1197)],1:[Y(p) for p in(1408,1428,681,701,843,863,947,966)],2:[9]}
clean_edges(bpy.data.objects['fixed_lm'].data)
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

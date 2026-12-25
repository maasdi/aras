from lib import *
import home,json,time
NOLM=('glass','emit','probe','mirror','frost','sheer','cap')
def unwrap_pillows(o):
    bm=bmesh.from_edit_mesh(o.data);pl=bm.faces.layers.int.get('pillow')
    if pl is None or not any(f[pl] for f in bm.faces):return
    bpy.ops.mesh.select_all(action='DESELECT')
    for f in bm.faces:f.select=f[pl]==1
    bmesh.update_edit_mesh(o.data);bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=0);bpy.ops.mesh.select_all(action='SELECT')
if __name__=='__main__':
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    home.fixed();home.loose()
    RUG={k:None for k in('rugl','rugm','rugb')}
    for o in OBJS:
        if o.name in RUG:
            uv=o.data.uv_layers[0].data;bb=[v.co for v in o.data.vertices];x0=min(c.x for c in bb);x1=max(c.x for c in bb);y0=min(c.y for c in bb);y1=max(c.y for c in bb)
            for l in o.data.loops:c=o.data.vertices[l.vertex_index].co;uv[l.index].uv=((c.x-x0)/(x1-x0),(c.y-y0)/(y1-y0))
    for o in OBJS:
        if o.name.split('.')[0]=='art':
            uv=o.data.uv_layers[0].data;c_=[v.co for v in o.data.vertices];y0,y1=min(c.y for c in c_),max(c.y for c in c_);z0,z1=min(c.z for c in c_),max(c.z for c in c_)
            for l in o.data.loops:c=o.data.vertices[l.vertex_index].co;uv[l.index].uv=((c.y-y0)/(y1-y0),(c.z-z0)/(z1-z0))
    def join(os,name):
        bpy.ops.object.select_all(action='DESELECT')
        for o in os:o.select_set(True)
        bpy.context.view_layer.objects.active=os[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;o.data.name=name;return o
    by={}
    for o in OBJS:
        k=MATS[o.name.split('.')[0]]['kind'];by.setdefault((o['g'],'nolm' if k in NOLM else 'lm'),[]).append(o)
    for (g,l),os in by.items():
        o=join(os,g+'_'+l)
        if l=='lm':
            t=time.time();o.data.uv_layers.new(name='LM');o.data.uv_layers.active_index=1
            bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=0,area_weight=0,scale_to_bounds=False)
            unwrap_pillows(o)
            bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale()
            bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0018 if g=='fixed' else .0011,shape_method='AABB')
            bpy.ops.object.mode_set(mode='OBJECT')
            uv=o.data.uv_layers['LM'].data;A=0;W=0
            for p in o.data.polygons:
                q=[uv[i].uv for i in p.loop_indices];A+=abs(sum(q[i].x*q[(i+1)%len(q)].y-q[(i+1)%len(q)].x*q[i].y for i in range(len(q)))/2);W+=p.area
            print(g,'fill',A,'m2',W,'px/m@2k',2048*(A/W)**.5,'t',time.time()-t)
    def room(c):
        x=c.x/S+278;y=1525-c.y/S
        for n,a,b,d,e in(('bath2',850,853,1068,1190),('bath1',1068,956,1432,1190),('master',1068,190,1432,956),('bed2',731,190,1068,691),('hall',845,691,1068,853),('main',290,314,731,1520),('main',731,691,945,1520)):
            if a<=x<=d and b<=y<=e:return n
        return 'out'
    for o in list(bpy.context.scene.objects):
        if o.type!='MESH':continue
        me=o.data;names=[m.name for m in me.materials];slot={};new=[];idx=[]
        for p in me.polygons:
            k=names[p.material_index]+'|'+room(p.center)
            if k not in slot:slot[k]=len(slot)
            idx.append(slot[k])
        me.materials.clear()
        for k in slot:
            m=bpy.data.materials.get(k) or bpy.data.materials[k.split('|')[0]].copy();m.name=k;me.materials.append(m)
        me.polygons.foreach_set('material_index',idx)
    json.dump(dict(mats=MATS,col=COL,lights=len(home.LIGHTS)),open('../scene.json','w'))
    bpy.ops.wm.save_as_mainfile(filepath='/tmp/claude-0/s/435436836531/scratchpad/home.blend')
    bpy.ops.export_scene.gltf(filepath='/tmp/claude-0/s/435436836531/scratchpad/raw.glb',export_materials='EXPORT',export_yup=True,export_apply=False,export_attributes=False,export_animations=False,export_skins=False)

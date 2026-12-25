import sys,time,json,numpy as np
from lib import *
import mats,light,home
from math import pi
from pack import NOLM
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ROOT='/tmp/claude-0/s/435436836531/scratchpad/wet/';jobs=sys.argv[1:]
if __name__=='__main__':
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    home.fixed();nfix=len(home.LIGHTS);home.loose();LS=list(home.LIGHTS)
    bx=lambda c:850<=c.x/S+278<=1068 and 853<=1525-c.y/S<=1190
    lm,nolm=[],[]
    for o in list(OBJS):
        me=o.data;n=o.name.split('.')[0];bath=[bx(p.center) and not(n=='ceil' and home.leaves_bath([me.vertices[i].co for i in p.vertices])) for p in me.polygons];ledge=[home.in_ledge([me.vertices[i].co for i in p.vertices]) for p in me.polygons]
        no=MATS[n]['kind'] in NOLM
        for f,room in((bath,'|bath2|'),(ledge,'|out|')):
            if not any(f):continue
            d=o.copy();d.data=me.copy();bpy.context.scene.collection.objects.link(d);bm=bmesh.new();bm.from_mesh(d.data);bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm,geom=[bm.faces[i] for i,q in enumerate(f) if not q],context='FACES')
            pier=[q.index for q in bm.faces if n=='bathlight' and abs(q.calc_center_median().y-Y(1065))<.02];
            if n=='ceil':
                for v in {v for q in bm.faces if all(X(861)<v.co.x<X(1058) and Y(1182)<v.co.y<Y(862) for v in q.verts) for v in q.verts}:v.co.z-=.0008
            bm.to_mesh(d.data);bm.free()
            d.data.materials.clear()
            def mt(k):
                k=k+room+o['g'];m=bpy.data.materials.get(k)
                if not m:m=bmat(k.split('|')[0]).copy();m.name=k
                return m
            d.data.materials.append(mt(n));d.data.materials.append(mt('bathdark'))
            d.data.polygons.foreach_set('material_index',[int(i in pier) for i in range(len(d.data.polygons))])
            (nolm if no else lm).append(d)
        f=[a or b for a,b in zip(bath,ledge)]
        if any(f):
            if all(f):bpy.data.objects.remove(o);continue
            bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.faces[i] for i,q in enumerate(f) if q],context='FACES');bm.to_mesh(me);bm.free()
        if no:bpy.data.objects.remove(o)
    def join(os,name):
        bpy.ops.object.select_all(action='DESELECT')
        for o in os:o.select_set(True)
        bpy.context.view_layer.objects.active=os[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;return o
    W=join(lm,'wet_lm');N=join(nolm,'wet_nolm')
    W.data.uv_layers.new(name='LM');W.data.uv_layers.active_index=1
    bpy.ops.object.select_all(action='DESELECT');W.select_set(True);bpy.context.view_layer.objects.active=W
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=0,area_weight=0,scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.002,shape_method='AABB');bpy.ops.object.mode_set(mode='OBJECT')
    if 'geo' in jobs:
        me=W.data;me.calc_loop_triangles();L=len(me.loops);uv=np.empty(L*2,'f4');me.uv_layers['LM'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);vi=np.empty(L,'i4');me.loops.foreach_get('vertex_index',vi)
        t=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',t);t=t.reshape(-1,3);k=np.column_stack([vi,np.round(uv*20000).astype('i4')]);_,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.ravel()
        a=np.concatenate([inv[t[:,0]],inv[t[:,1]]]);b=np.concatenate([inv[t[:,1]],inv[t[:,2]]]);m=inv.max()+1;_,lab=connected_components(coo_matrix((np.ones(len(a)),(a,b)),(m,m)),directed=False)
        np.savez(ROOT+'isl_wet.npz',uv=uv[t],lab=lab[inv[t[:,0]]])
        names={m.name.split('|')[0] for o in(W,N) for m in o.data.materials};hits=[c for c in COL if X(850)<=(c[0]+c[2])/2<=X(1068) and Y(1190)<=(c[1]+c[3])/2<=Y(853)]
        json.dump(dict(mats={k:MATS[k] for k in names},col=hits),open(ROOT+'scene.json','w'))
        bpy.ops.object.select_all(action='DESELECT');W.select_set(True);N.select_set(True)
        bpy.ops.export_scene.gltf(filepath=ROOT+'raw.glb',use_selection=True,export_materials='EXPORT',export_yup=True,export_apply=False,export_attributes=False,export_animations=False,export_skins=False);print('GEO',len(me.polygons),len(hits),sorted(names))
    N.hide_render=True;s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.use_adaptive_sampling=False;c.max_bounces=7;c.diffuse_bounces=6;c.glossy_bounces=1;c.sample_clamp_indirect=4;c.caustics_reflective=False;c.use_light_tree=True
    home.LIGHTS[:]=LS+[('point',X(450),Y(262),2.0,.25,0,9,(1,.80,.58),0)];A,D=light.setup();x0,x1=X(563),X(717);light.lamp('sky',(x0+x1)/2,Y(214)-.004,1.45,x1-x0,2.6,48*(x1-x0)*2.6,(.80,.90,1.0),(-pi/2,0,0),D);light.lamp('point',X(585),Y(236),2.45,.12,0,7,(1,.80,.58),0,A);W.data.uv_layers.active=W.data.uv_layers['LM'];W.data.uv_layers['UVMap'].active_render=False;W.data.uv_layers['LM'].active_render=True
    for j in jobs:
        if j=='geo':continue
        kind,mode,res,spp=j.split('_');res=int(res);c.samples=int(spp)
        for o in A:o.hide_render=mode=='D'
        for o in D:o.hide_render=mode=='L'
        light.world((0,0,0) if mode=='L' else(.55,.65,.78))
        if kind=='empty':
            bm=bmesh.new();bm.from_mesh(W.data);sl=[m.name.endswith('|loose') for m in W.data.materials];bmesh.ops.delete(bm,geom=[f for f in bm.faces if sl[f.material_index]],context='FACES');bm.to_mesh(W.data);bm.free()
        im=bpy.data.images.new('lm',res,res,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color'
        for m in W.data.materials:
            n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;m.node_tree.nodes.active=n
        bpy.ops.object.select_all(action='DESELECT');W.select_set(True);bpy.context.view_layer.objects.active=W;t=time.time()
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,margin_type='EXTEND',use_clear=True)
        a=np.empty(res*res*4,np.float32);im.pixels.foreach_get(a);np.save(ROOT+f'lm_{kind}_{mode}.npy',a.reshape(res,res,4)[::-1,:,:3].astype(np.float16));print('BAKE',j,round(time.time()-t),flush=True)

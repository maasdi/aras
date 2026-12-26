import sys,time,numpy as np
from lib import *
import mats,light,home
tgt,mode,res,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
pull=home.LIGHTS
class _N:pass
# rebuild only the light list, then load the packed scene
home.fixed();nfix=len(home.LIGHTS);inkit=home.kitchen_faces();home.loose();LS=list(home.LIGHTS)
if tgt=='empty':LS=[l for i,l in enumerate(LS[:nfix]) if i not in home.KITCHEN['lights']]
OBJS.clear();bpy.ops.wm.open_mainfile(filepath='/tmp/claude-0/s/435436836531/scratchpad/home.blend')
home.LIGHTS[:]=LS;A,D=light.setup()
for o in (D if mode=='L' else A):o.hide_render=True
light.world((0,0,0) if mode=='L' else (.55,.65,.78))
ob=bpy.data.objects
for n in('fixed_nolm','loose_nolm'):ob[n].hide_render=True
if tgt=='empty':
    ob['loose_lm'].hide_render=True;me=ob['fixed_lm'].data;bm=bmesh.new();bm.from_mesh(me);q=[f for f in bm.faces if inkit(me.materials[f.material_index].name.split('|')[0],f)]
    print('BAKE without',len(q),'kitchen faces of',len(bm.faces));bmesh.ops.delete(bm,geom=q,context='FACES');bm.to_mesh(me);bm.free()
o=ob['loose_lm' if tgt=='loose' else 'fixed_lm'];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
im=bpy.data.images.new('lm',res,res,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color'
for m in o.data.materials:
    n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;m.node_tree.nodes.active=n
o.data.uv_layers.active=o.data.uv_layers['LM'];o.data.uv_layers['UVMap'].active_render=False;o.data.uv_layers['LM'].active_render=True
s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.samples=spp;c.use_adaptive_sampling=False;c.max_bounces=7;c.diffuse_bounces=6;c.glossy_bounces=1;c.sample_clamp_indirect=4;c.caustics_reflective=False;c.use_light_tree=True
t=time.time()
bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=6,margin_type='EXTEND',use_clear=True)
a=np.empty(res*res*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(res,res,4)[::-1,:,:3]
np.save(f'../lm_{tgt}_{mode}.npy',a.astype(np.float16));print('BAKE',tgt,mode,time.time()-t,'pct',np.percentile(a.max(2)[a.max(2)>0],[5,50,95,99,99.9]),flush=True)

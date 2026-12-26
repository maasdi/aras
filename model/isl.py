import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/tmp/claude-0/s/435436836531/scratchpad/home.blend')
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
for n in('fixed_lm','loose_lm'):
    me=bpy.data.objects[n].data;me.calc_loop_triangles();L=len(me.loops)
    uv=np.empty(L*2,'f4');me.uv_layers['LM'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
    vi=np.empty(L,'i4');me.loops.foreach_get('vertex_index',vi)
    t=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('loops',t);t=t.reshape(-1,3)
    k=np.column_stack([vi,np.round(uv*20000).astype('i4')]);_,inv=np.unique(k,axis=0,return_inverse=True);inv=inv.ravel()
    a=np.concatenate([inv[t[:,0]],inv[t[:,1]]]);b=np.concatenate([inv[t[:,1]],inv[t[:,2]]]);m=inv.max()+1
    c,lab=connected_components(coo_matrix((np.ones(len(a)),(a,b)),(m,m)),directed=False)
    np.savez('../isl_%s.npz'%n[:5],uv=uv[t],lab=lab[inv[t[:,0]]],node=inv[t].astype('i4'),vert=vi[t],nor=np.array([q.normal for q in me.loop_triangles],'f4'));print(n,c,len(t))

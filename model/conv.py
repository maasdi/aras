import numpy as np,sys,time
from PIL import Image,ImageDraw
from dn import denoise
from scipy.ndimage import binary_dilation,map_coordinates,distance_transform_edt as edt,gaussian_filter as gf,find_objects,label
from concurrent.futures import ThreadPoolExecutor
S=8.
def labels(g,res):
    d=np.load(f'../isl_{g}.npz');im=Image.new('I',(res,res),0);dr=ImageDraw.Draw(im);p=d['uv'].copy();p[...,1]=1-p[...,1];p=p*res-.5
    for q,l in zip(p.reshape(-1,6).tolist(),d['lab'].tolist()):dr.polygon(q,fill=l+1)
    return np.array(im)
def nb(x,c,s):
    w=gf(c.astype('f4'),s);r=gf(x*c[...,None],(s,s,0))/np.maximum(w,1e-4)[...,None]
    i=edt(w<.02,return_distances=False,return_indices=True);return r[i[0],i[1]]
def fill(x,c,s):return nb(x,c,s*1.5)
def stitch(out,g):
    """Match the light across chart joins on smooth surfaces."""
    d=np.load(f'../isl_{g}.npz');res=out.shape[0];T=d['node'];uv=d['uv'].copy();uv[...,1]=1-uv[...,1];uv=uv*res-.5;K=T.max()+1
    n=np.zeros((K,3),'f4');cen=np.zeros((K,2));cnt=np.zeros(K);pos=np.zeros((K,2));vert=np.zeros(K,'i8');mid=uv.mean(1)
    for j in range(3):np.add.at(n,T[:,j],d['nor']);np.add.at(cen,T[:,j],mid);np.add.at(cnt,T[:,j],1);pos[T[:,j]]=uv[:,j];vert[T[:,j]]=d['vert'][:,j]
    n/=np.maximum(np.linalg.norm(n,axis=1),1e-6)[:,None];p=pos+(cen/cnt[:,None]-pos)*.4
    val=np.stack([map_coordinates(out[...,c],[p[:,1],p[:,0]],order=1,mode='nearest') for c in range(3)],1)
    q=uv;ar=np.abs((q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,1,1]-q[:,0,1])*(q[:,2,0]-q[:,0,0]))/2;flat=np.zeros(K,bool);flat[T[ar>75].ravel()]=True
    o=np.argsort(vert,kind='stable');cut=np.flatnonzero(np.diff(vert[o]))+1;corr=np.zeros((K,3));seam=np.zeros(K,bool)
    for q in np.split(o,cut):
        if len(q)<2:continue
        q=q[~flat[q]]
        if len(q)<2:continue
        near=n[q]@n[q].T>.78
        for i,k in enumerate(q):
            w=near[i]
            if w.sum()>1:lim=.35*val[k].max();corr[k]=np.clip(val[q[w]].mean(0)-val[k],-lim,lim);seam[k]=True
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);deg=np.maximum(np.bincount(e[:,0],minlength=K),1)[:,None];x=corr.copy()
    for _ in range(40):
        a=np.stack([np.bincount(e[:,0],x[e[:,1],c],minlength=K) for c in range(3)],1)/deg*.9;x=np.where(seam[:,None],corr,a);x[flat]=0
    big=np.abs(x[T]).max((1,2))>.004;add=np.zeros_like(out)
    for q,k in zip(uv[big],T[big]):
        x0,y0=np.floor(q.min(0)).astype(int)-1;x1,y1=np.ceil(q.max(0)).astype(int)+2;x0=max(x0,0);y0=max(y0,0)
        gx,gy=np.meshgrid(np.arange(x0,min(x1,res)),np.arange(y0,min(y1,res)));(ax,ay),(bx,by),(cx,cy)=q;D=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(D)<1e-6:continue
        u=((by-cy)*(gx-cx)+(cx-bx)*(gy-cy))/D;v=((cy-ay)*(gx-cx)+(ax-cx)*(gy-cy))/D;w=1-u-v;g=abs(D)/1.3;m=(u*g>=-np.hypot(bx-cx,by-cy))&(v*g>=-np.hypot(cx-ax,cy-ay))&(w*g>=-np.hypot(ax-bx,ay-by))
        u,v,w=(np.clip(q,0,1) for q in(u,v,w));q=u+v+w;u,v,w=u/q,v/q,w/q
        add[gy[m],gx[m]]=u[m][:,None]*x[k[0]]+v[m][:,None]*x[k[1]]+w[m][:,None]*x[k[2]]
    print('STITCH',int(seam.sum()),int(big.sum()),float(np.abs(add).max()));return np.maximum(out+add,0)
def run(f):
    g=f.split('_')[0];a=np.nan_to_num(np.load(f'../lm_{f}.npy').astype('f4'));res=a.shape[0];lab=labels('loose' if g=='loose' else 'fixed',res);out=np.zeros_like(a);done=np.zeros((res,res),bool);n=0
    for l,sl in enumerate(find_objects(lab),1):
        if sl is None:continue
        m=lab[sl]==l;h,w=m.shape;x=np.minimum(a[sl],S);pm=np.pad(m,1);e=edt(pm)[1:-1,1:-1]
        thick=e.max();core=m&(e>1.5) if thick>3 else m
        v=x.max(2);lit=np.median(v[core]) if core.any() else 0;hid=core&(v<.04*lit)
        if hid.any():k,_=label(hid,np.ones((3,3)));hid&=np.bincount(k.ravel())[k]>=16
        seen=core
        if hid.any() and hid.sum()<.85*core.sum():
            keep=core&~binary_dilation(hid,iterations=3)
            if keep.sum()>8:seen=keep
        pad=16 if thick>4 else 6;x=np.pad(x,((pad,pad),(pad,pad),(0,0)));c=np.pad(core,pad);s=np.pad(seen,pad)
        if x[c].max()<=0:continue
        if thick>4:
            bgd=fill(x,c,2.);x=np.where(c[...,None],x,bgd);H,W=c.shape
            y=np.pad(x,((0,max(0,96-H)),(0,max(0,96-W)),(0,0)),mode='edge') if min(H,W)<96 else x
            x=denoise(y)[:H,:W];x=nb(x,s,1.3);n+=1
        else:x=nb(x,s,3.)
        x=x[pad:-pad,pad:-pad];out[sl][m]=x[m];done[sl]|=m
    if g=='loose':out=stitch(out,g)
    i=edt(~done,return_distances=False,return_indices=True);out=out[i[0],i[1]]
    b=np.clip(out/S,0,1);e=np.where(b<=.0031308,b*12.92,1.055*np.maximum(b,1e-6)**(1/2.4)-.055)
    e=e*255+np.random.default_rng(1).uniform(-.35,.35,e.shape)
    Image.fromarray(np.clip(e+.5,0,255).astype('uint8')).save(f'../site/lm_{f}.webp',quality=93,method=4);print(f,n,flush=True)
if __name__=="__main__":
    for f in sys.argv[1:]:run(f)

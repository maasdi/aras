import numpy as np,sys,time
from PIL import Image,ImageDraw
from dn import denoise
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf,find_objects,median_filter
from concurrent.futures import ThreadPoolExecutor
S=8.
def labels(g,res):
    d=np.load(f'../wet/isl_wet.npz');im=Image.new('I',(res,res),0);dr=ImageDraw.Draw(im);p=d['uv'].copy();p[...,1]=1-p[...,1];p=p*res-.5
    for q,l in zip(p.reshape(-1,6).tolist(),d['lab'].tolist()):dr.polygon(q,fill=l+1)
    return np.array(im)
def nb(x,c,s):
    w=gf(c.astype('f4'),s);r=gf(x*c[...,None],(s,s,0))/np.maximum(w,1e-4)[...,None]
    i=edt(w<.02,return_distances=False,return_indices=True);return r[i[0],i[1]]
def fill(x,c,s):return nb(x,c,s*1.5)
def run(f):
    g=f.split('_')[0];a=np.nan_to_num(np.load(f'../wet/lm_{f}.npy').astype('f4'));res=a.shape[0];lab=labels('loose' if g=='loose' else 'fixed',res);out=np.zeros_like(a);done=np.zeros((res,res),bool);n=0
    for l,sl in enumerate(find_objects(lab),1):
        if sl is None:continue
        m=lab[sl]==l;h,w=m.shape;x=np.minimum(a[sl],S);pm=np.pad(m,1);e=edt(pm)[1:-1,1:-1]
        thick=e.max();core=m&(e>1.5) if thick>3 else m
        pad=16 if thick>4 else 6;x=np.pad(x,((pad,pad),(pad,pad),(0,0)));c=np.pad(core,pad)
        if x[c].max()<=0:done[sl]|=m;continue
        if thick>4:
            bgd=fill(x,c,2.);x=np.where(c[...,None],x,bgd);H,W=c.shape
            y=np.pad(x,((0,max(0,96-H)),(0,max(0,96-W)),(0,0)),mode='edge') if min(H,W)<96 else x
            x=denoise(y)[:H,:W];x=nb(x,c,1.3);n+=1
        else:x=nb(x,c,3.)
        x=x[pad:-pad,pad:-pad];out[sl][m]=x[m];done[sl]|=m
    i=edt(~done,return_distances=False,return_indices=True);out=out[i[0],i[1]]
    b=np.clip(out/S,0,1);e=np.where(b<=.0031308,b*12.92,1.055*np.maximum(b,1e-6)**(1/2.4)-.055)
    e=e*255+np.random.default_rng(1).uniform(-.35,.35,e.shape)
    Image.fromarray(np.clip(e+.5,0,255).astype('uint8')).save(f'../wet/site/lm_{f}.webp',quality=93,method=4);print(f,n,flush=True)
if __name__=="__main__":
    for f in sys.argv[1:]:run(f)

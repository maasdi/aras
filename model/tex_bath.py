import numpy as np,json
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
rng=np.random.default_rng(11);N=1024;out='../site/tex/'
def nz(s):a=gf(rng.standard_normal((N,N)),s,mode='wrap');return a/a.std()
def flecks(n,lo,hi):
    a=np.zeros((N,N));yy,xx=np.mgrid[-12:13,-12:13]
    for _ in range(n):
        x,y=rng.integers(0,N,2);r=rng.uniform(lo,hi);k=rng.uniform(.35,1);t=rng.uniform(0,np.pi);u=xx*np.cos(t)+yy*np.sin(t);v=-xx*np.sin(t)+yy*np.cos(t)
        i=np.ix_((y+np.arange(-12,13))%N,(x+np.arange(-12,13))%N);a[i]=np.maximum(a[i],k*rng.uniform(.4,1)*np.clip(1.4-np.hypot(u,v/k)/r,0,1))
    return a
def tiles(name,nx,ny,base,cloud,grain,pale,dark,grout,gw,q):
    v=base+cloud*(nz(60)*.6+nz(14)*.4)+grain*nz(.9)+pale*flecks(1500,.7,2.6)-dark*flecks(1100,.6,1.7);H=np.zeros((N,N));tw,th=N//nx,N//ny;g=np.zeros((N,N),bool)
    for j in range(ny):
        for i in range(nx):v[j*th:(j+1)*th,i*tw:(i+1)*tw]+=rng.uniform(-.006,.006)
    for i in range(nx):g[:,(i*tw+np.arange(gw)-gw//2)%N]=1
    for j in range(ny):g[(j*th+np.arange(gw)-gw//2)%N]=1
    v=np.clip(np.where(g,grout,v),0,1);H[g]=-1.5;h=gf(H,1.1,mode='wrap')
    Image.fromarray((np.repeat(v[...,None],3,2)*255).astype('uint8')).save(out+name+'.webp',quality=q)
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*1.2;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*1.2;n=np.dstack([-dx,dy,np.ones_like(h)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype('uint8')).save(out+name+'_n.webp',quality=88);return [float((v**2.2).mean())]*3
m=json.load(open(out+'mean.json'))
m['slate']=tiles('slate',2,4,.56,.008,.016,.30,.20,.80,3,84)
m['paletile']=tiles('paletile',2,4,.86,.005,.006,.035,.05,.74,3,82)
m['palefloor']=tiles('palefloor',2,1,.86,.006,.007,.04,.06,.80,2,82)
json.dump(m,open(out+'mean.json','w'))

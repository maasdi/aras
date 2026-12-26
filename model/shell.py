import os
from lib import *
H=3.0;DH=2.15;CUT=2.515
W=[(278,200,301,1525),(541,200,561,220),(719,200,743,701),(1057,200,1080,1200),(743,200,1057,220),(1080,200,1421,220),(1421,200,1443,1200),
(301,304,719,323),(743,681,1057,701),(839,843,862,1200),(862,843,1057,863),(1080,947,1421,966),(839,1181,1443,1200),
(935,1200,955,1525),(494,1499,935,1525),(494,1428,514,1499),(301,1408,514,1428),(1030,1065,1057,1181),(1304,1142,1421,1181),(896,1420,935,1499)]
O=[(307,304,550,323,0,2.4,'main'),(822,200,977,220,.5,2.3,'bed2'),(1134,200,1367,220,.6,2.3,'master'),(1057,718,1080,826,0,DH,'main'),
(934,681,1038,701,0,DH,'main'),(882,843,980,863,0,DH,'main'),(1099,947,1197,966,0,DH,'main'),(961,1181,1003,1200,1.5,2.15,'bath2'),
(1213,1181,1278,1200,1.45,2.1,'bath1'),(935,1230,955,1384,1.08,2.1,'main'),(320,1408,450,1428,0,DH,'main')]
R=[('main',301,323,719,1408),('main',719,701,1057,843),('main',719,843,839,1200),('main',719,1200,935,1408),('main',514,1408,935,1499),
('bed2',743,220,1057,681),('master',1080,220,1421,947),('bath2',862,863,1057,1181),('bath1',1080,966,1421,1181),('balcony',301,220,561,304),('ledge',561,220,719,304),('foyer',301,1428,494,1525)]
xs=sorted({v for w in W+O for v in(w[0],w[2])}|{v for r in R for v in(r[1],r[3])});ys=sorted({v for w in W+O for v in(w[1],w[3])}|{v for r in R for v in(r[2],r[4])})
zs=sorted({0,H}|{z for o in O for z in o[4:6]})
def cell(px,py,z):
    for o in O:
        if o[0]<px<o[2] and o[1]<py<o[3]: return 'o:'+o[6] if o[4]<z<o[5] else 1
    for w in W:
        if w[0]<px<w[2] and w[1]<py<w[3]: return 1
    for r in R:
        if r[1]<px<r[3] and r[2]<py<r[4]: return r[0]
    return None
nx,ny,nz=len(xs)-1,len(ys)-1,len(zs)-1
G={(i,j,k):cell((xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2,(zs[k]+zs[k+1])/2) for i in range(nx) for j in range(ny) for k in range(nz)}
def wallmat(room,axis,sgn):
    r=room.replace('o:','')
    if room.startswith('o:'): return 'paint'
    if r in('bath1','bath2'): 
        dark=(axis==1 and sgn>0) if r=='bath1' else (axis==0 and sgn<0)
        return 'bathdark' if dark else 'bathlight'
    return {'main':'paint','bed2':'clad' if os.environ.get('DES')=='c' else 'wallbed2','master':'paintm'}.get(r,'ext')
def greedy(F):
    out=[];F=dict(F)
    while F:
        a,b=min(F);m=F[(a,b)];w=1
        while F.get((a+w,b))==m:w+=1
        h=1
        while all(F.get((a+q,b+h))==m for q in range(w)):h+=1
        for q in range(w):
            for r in range(h):del F[(a+q,b+r)]
        out.append((a,b,a+w,b+h,m))
    return out
Q={};SK=[]
def quad(m,v,nrm):
    a,b,c,d=map(Vector,v)
    if (b-a).cross(c-a).dot(Vector(nrm))<0:v=v[::-1]
    Q.setdefault(m,[]).append(v)
real=lambda c:isinstance(c,str)
for axis,N in((0,nx),(1,ny),(2,nz)):
    for p in range(N+1):
        for sgn in(1,-1):
            F={}
            rngs=[(ny,nz),(nx,nz),(nx,ny)][axis]
            for a in range(rngs[0]):
                for b in range(rngs[1]):
                    mk=lambda q:[(q,a,b),(a,q,b),(a,b,q)][axis]
                    s=G.get(mk(p-1 if sgn>0 else p));e=G.get(mk(p if sgn>0 else p-1))
                    if s==1 and real(e):
                        F[(a,b)]=('trim' if axis==2 else wallmat(e,axis,sgn if axis==0 else -sgn),e.replace('o:','') if axis<2 else '')
            for a0,b0,a1,b1,(m,room) in greedy(F):
                if axis==0:
                    x=X(xs[p]);y0,y1=Y(ys[a0]),Y(ys[a1]);z0,z1=zs[b0],zs[b1]
                    quad(m,[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)],(sgn,0,0))
                    if z0==0:SK.append(('x',x,min(y0,y1),max(y0,y1),sgn,room))
                elif axis==1:
                    y=Y(ys[p]);x0,x1=X(xs[a0]),X(xs[a1]);z0,z1=zs[b0],zs[b1]
                    quad(m,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],(0,-sgn,0))
                    if z0==0:SK.append(('y',y,x0,x1,-sgn,room))
                else:
                    z=zs[p]
                    quad(m,[(X(xs[a0]),Y(ys[b0]),z),(X(xs[a1]),Y(ys[b0]),z),(X(xs[a1]),Y(ys[b1]),z),(X(xs[a0]),Y(ys[b1]),z)],(0,0,sgn))
CE={'main':H,'bed2':2.845,'master':H,'bath1':2.5,'bath2':2.5,'balcony':2.8,'ledge':2.8,'foyer':2.6}
FL={'main':'tile','bed2':'walnut','master':'walnut','bath1':'bathfloor','bath2':'bathfloor','balcony':'balcfloor','ledge':'balcfloor','foyer':'tile'}
F={(i,j):G[(i,j,0)] for i in range(nx) for j in range(ny)}
f0={k:FL[v.replace('o:','')] for k,v in F.items() if real(v)}
for a0,b0,a1,b1,m in greedy(f0): quad(m,[(X(xs[a0]),Y(ys[b0]),0),(X(xs[a1]),Y(ys[b0]),0),(X(xs[a1]),Y(ys[b1]),0),(X(xs[a0]),Y(ys[b1]),0)],(0,0,1))
c0={k:v for k,v in F.items() if real(v) and not v.startswith('o:')}
for a0,b0,a1,b1,m in greedy(c0): quad('ceil',[(X(xs[a0]),Y(ys[b0]),CE[m]),(X(xs[a1]),Y(ys[b0]),CE[m]),(X(xs[a1]),Y(ys[b1]),CE[m]),(X(xs[a0]),Y(ys[b1]),CE[m])],(0,0,-1))
t0={(i,j):1 for i in range(nx) for j in range(ny) if G[(i,j,nz-1)]==1}
for a0,b0,a1,b1,m in greedy(t0): quad('cap',[(X(xs[a0]),Y(ys[b0]),CUT),(X(xs[a1]),Y(ys[b0]),CUT),(X(xs[a1]),Y(ys[b1]),CUT),(X(xs[a0]),Y(ys[b1]),CUT)],(0,0,1))
def build():
    setgroup('fixed')
    for m,qs in Q.items():
        bm=bmesh.new()
        for q in qs: bm.faces.new([bm.verts.new(v) for v in q])
        add(bm,m,smooth=0)
    for ax,c,a,b,s,room in SK:
        if room in('main','bed2','master') and b-a>.03:
            t=.012*s
            if ax=='x': box(c,a,0,c+t,b,.08,'trim',.003,1)
            else: box(a,c,0,b,c+t,.08,'trim',.003,1)
    for w in W:
        holes=[o for o in O if o[4]==0 and w[0]<=o[0] and o[2]<=w[2] and w[1]<=o[1] and o[3]<=w[3]]
        if not holes:COL.append((X(w[0]),Y(w[3]),X(w[2]),Y(w[1]),'wall'));continue
        hz=w[2]-w[0]>w[3]-w[1];cur=w[0] if hz else w[1]
        for o in sorted(holes)+[None]:
            e=(o[0] if hz else o[1]) if o else (w[2] if hz else w[3])
            if e>cur:COL.append((X(cur),Y(w[3]),X(e),Y(w[1]),'wall') if hz else (X(w[0]),Y(e),X(w[2]),Y(cur),'wall'))
            if o:cur=o[2] if hz else o[3]

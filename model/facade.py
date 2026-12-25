import json,shell
from shell import *
out=[]
f=lambda c:c is None
for axis,N in((0,nx),(1,ny)):
    for p in range(N+1):
        for sgn in(1,-1):
            F={}
            for a in range((ny if axis==0 else nx)):
                for b in range(nz):
                    mk=lambda q:(q,a,b) if axis==0 else (a,q,b)
                    if G.get(mk(p-1 if sgn>0 else p))==1 and f(G.get(mk(p if sgn>0 else p-1))):F[(a,b)]=1
            for a0,b0,a1,b1,_ in greedy(F):
                if axis==0:x=X(xs[p]);v=[(x,Y(ys[a0])),(x,Y(ys[a1]))];n=(sgn,0)
                else:y=Y(ys[p]);v=[(X(xs[a0]),y),(X(xs[a1]),y)];n=(0,-sgn)
                out.append([round(q,4) for q in(*v[0],*v[1],zs[b0],zs[b1],*n)])
json.dump(out,open('../site/facade.json','w'));print(len(out))

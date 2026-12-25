import re,sys
def data(path):
    src=open(path).read()
    grab=lambda k:eval(re.search(r"^%s=(\[.*?\)\])\n"%k,src,re.S|re.M)[1],{'DH':2.15})
    return grab('W'),grab('O')
BLOCKS={(1030,1065,1057,1181),(1304,1142,1421,1181),(896,1420,935,1499)}
BALCONY=[(True,313,290,551),(True,210,290,551)]
def strokes(W,O):
    walls,glass=[],list(BALCONY)
    for w in W:
        if w in BLOCKS:continue
        a,b,c,d=w;h=(c-a)>(d-b);lo,hi=(a,c) if h else (b,d);mid=(b+d)/2 if h else (a+c)/2;at=lo
        for o in sorted((o for o in O if o[0]<c+2 and o[2]>a-2 and o[1]<d+2 and o[3]>b-2 and ((o[2]-o[0])>(o[3]-o[1]))==h),key=lambda o:o[0 if h else 1]):
            x,y=(o[0],o[2]) if h else (o[1],o[3])
            walls.append((h,mid,at,x));at=y
            if o[4]>0:glass.append((h,mid,x,y))
        walls.append((h,mid,at,hi))
    walls=[w for w in walls if w[3]-w[2]>6]
    def end(h,mid,v):
        for g,m,p,q in walls:
            if g!=h and abs(m-v)<=24 and p-14<=mid<=q+14:return m
        return v
    return sorted(((h,m,end(h,m,p),end(h,m,q)) for h,m,p,q in walls),key=lambda s:s[1]+s[2]),glass
def path(s,cls,start,size):
    h,m,p,q=s;d=f'M{p:g} {m:g}H{q:g}' if h else f'M{m:g} {p:g}V{q:g}'
    return f'<path class="{cls}" pathLength="1" d="{d}" style="--s:{start:.3f};--l:{size:.3f}"/>'
def svg(W,O):
    walls,glass=strokes(W,O);ghost=''.join(f'M{p:g} {m:g}H{q:g}' if h else f'M{m:g} {p:g}V{q:g}' for h,m,p,q in walls)
    out=f'<path class="ghost" d="{ghost}"/>'
    for group,cls,a,b in((walls,'wall',0,.84),(glass,'pane',.84,.97)):
        total=sum(s[3]-s[2] for s in group);t=a
        for s in group:
            l=(s[3]-s[2])/total*(b-a);out+=path(s,cls,t,l);t+=l
    return f'<svg id="plan2d" viewBox="280 200 1162 1316" aria-hidden="true">{out}</svg>'
if __name__=='__main__':print(svg(*data(sys.argv[1])))

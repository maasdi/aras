import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
S=8.8/1143
X=lambda p:(p-278)*S
Y=lambda p:(1525-p)*S
random.seed(4)
OBJS=[];COL=[]
MATS={}
def M(name,rgb,rough=.6,metal=0,tex=None,rep=1,nrm=0,emit=0,kind='std',**k):
    MATS[name]=dict(color=rgb,rough=rough,metal=metal,tex=tex,rep=rep,nrm=nrm,emit=emit,kind=kind,**k)
def bmat(name):
    m=bpy.data.materials.get(name)
    if m: return m
    d=MATS[name];m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    lin=[((c/255+.055)/1.055)**2.4 if c/255>.04045 else c/255/12.92 for c in d['color']]
    p.inputs['Base Color'].default_value=(*lin,1);p.inputs['Roughness'].default_value=max(.35,d['rough'])
    p.inputs['Metallic'].default_value=0
    return m
GROUP='loose'
def setgroup(g):
    global GROUP;GROUP=g
REMAP={}
def add(bm,mat,grain='z',smooth=40,rot=None,at=None,col=False):
    mat=REMAP.get(mat,mat)
    if rot is not None: bm.transform(Matrix.Rotation(rot,4,'Z') if not isinstance(rot,Matrix) else rot)
    if at is not None: bm.transform(Matrix.Translation(Vector(at)))
    bm.normal_update()
    uv=bm.loops.layers.uv.new('UVMap')
    g={'x':0,'y':1,'z':2}[grain]
    for f in bm.faces:
        n=[abs(c) for c in f.normal];d=n.index(max(n))
        ax=[a for a in (0,1,2) if a!=d]
        v=g if g in ax else ax[1];u=[a for a in ax if a!=v][0]
        for l in f.loops: l[uv].uv=(l.vert.co[u],l.vert.co[v])
        f.smooth=smooth>0
    if smooth>0:
        t=math.radians(smooth)
        for e in bm.edges:
            if len(e.link_faces)==2 and e.calc_face_angle(0)>t: e.smooth=False
    me=bpy.data.meshes.new(mat);bm.to_mesh(me)
    if col:
        xs=[v.co.x for v in bm.verts];ys=[v.co.y for v in bm.verts]
        COL.append((min(xs),min(ys),max(xs),max(ys),GROUP))
    bm.free()
    o=bpy.data.objects.new(mat,me);me.materials.append(bmat(mat));bpy.context.scene.collection.objects.link(o)
    o['g']=GROUP;OBJS.append(o);return o
def bev(bm,b,seg=2,edges=None):
    if b>0:
        es=edges or [e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.6]
        bmesh.ops.bevel(bm,geom=es,offset=b,segments=seg,affect='EDGES',profile=.5,clamp_overlap=True)
def boxbm(x0,y0,z0,x1,y1,z1,b=.004,seg=2):
    x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1))
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
    bev(bm,min(b,(x1-x0)*.45,(y1-y0)*.45,(z1-z0)*.45),seg);return bm
def box(x0,y0,z0,x1,y1,z1,mat,b=.004,seg=2,**k): return add(boxbm(x0,y0,z0,x1,y1,z1,b,seg),mat,**k)
def rr(x0,y0,x1,y1,r,n=8):
    x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));r=min(r,(x1-x0)/2-1e-4,(y1-y0)/2-1e-4);p=[]
    for cx,cy,a in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):
        for i in range(n+1):
            t=math.radians(a+90*i/n);p.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return p
def prismbm(p,z0,z1,b=.004,seg=2):
    bm=bmesh.new()
    lo=[bm.verts.new((x,y,z0)) for x,y in p];hi=[bm.verts.new((x,y,z1)) for x,y in p];n=len(p)
    ar=sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n))
    if ar<0: lo.reverse();hi.reverse()
    bm.faces.new(hi);bm.faces.new(lo[::-1])
    for i in range(n):bm.faces.new((lo[i],lo[(i+1)%n],hi[(i+1)%n],hi[i]))
    bm.normal_update()
    if b>0:
        es=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6]
        bev(bm,b,seg,es)
    return bm
def prism(p,z0,z1,mat,b=.004,seg=2,**k): return add(prismbm(p,z0,z1,b,seg),mat,**k)
def lathe(prof,at,mat,n=28,ribs=0,flip=False,**k):
    bm=bmesh.new();rings=[]
    for r,z in prof:
        rings.append([bm.verts.new((r*(1+ribs*math.cos(i*math.pi))*math.cos(2*math.pi*i/n),r*(1+ribs*math.cos(i*math.pi))*math.sin(2*math.pi*i/n),z)) for i in range(n)] if r>1e-5 else [bm.verts.new((0,0,z))])
    for a,b in zip(rings,rings[1:]):
        for i in range(n):
            j=(i+1)%n
            q=[a[i%len(a)],a[j%len(a)],b[j%len(b)],b[i%len(b)]]
            q=list(dict.fromkeys(q))
            if len(q)>2: bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if flip:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    return add(bm,mat,at=at,**k)
def cyl(x,y,z0,z1,r,mat,n=20,**k): return lathe([(0,z0),(r,z0),(r,z1),(0,z1)],(x,y,0),mat,n,**k)
def tube(pts,r,mat,n=8,**k):
    pts=[Vector(p) for p in pts];bm=bmesh.new();rings=[];up=None
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        if up is None: up=d.orthogonal().normalized()
        up=(up-d*up.dot(d)).normalized();s=d.cross(up)
        rings.append([bm.verts.new(p+r*(math.cos(2*math.pi*j/n)*up+math.sin(2*math.pi*j/n)*s)) for j in range(n)])
    for a,b in zip(rings,rings[1:]):
        for j in range(n): bm.faces.new((a[j],a[(j+1)%n],b[(j+1)%n],b[j]))
    bm.faces.new(rings[0][::-1]);bm.faces.new(rings[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);return add(bm,mat,**k)
def sweep(path,fn,mat,**k):
    """path: 2d points; fn(t)->[(off,z)] closed profile."""
    bm=bmesh.new();rings=[];N=len(path)
    L=[0]
    for a,b in zip(path,path[1:]):L.append(L[-1]+math.dist(a,b))
    for i,(x,y) in enumerate(path):
        a=path[max(i-1,0)];b=path[min(i+1,N-1)];d=Vector((b[0]-a[0],b[1]-a[1])).normalized();n=Vector((d.y,-d.x))
        rings.append([bm.verts.new((x+n.x*o,y+n.y*o,z)) for o,z in fn(L[i]/L[-1])])
    m=len(rings[0])
    for a,b in zip(rings,rings[1:]):
        for j in range(m): bm.faces.new((a[j],a[(j+1)%m],b[(j+1)%m],b[j]))
    bm.faces.new(rings[0][::-1]);bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);return add(bm,mat,**k)
def ov(w,z0,z1,r=None,n=5):
    """rounded-rectangle profile centred on offset 0."""
    r=min(r or w/2,w/2-1e-4,(z1-z0)/2-1e-4);return rr(-w/2,z0,w/2,z1,r,n)
def uarc(w,d,r,n=10):
    """U path open toward +y: starts at right arm front, ends left arm front."""
    p=[(w/2,d)]
    for i in range(n+1):
        t=math.radians(-90*i/n);p.append((w/2-r+r*math.cos(t),r+r*math.sin(t)))
    for i in range(n+1):
        t=math.radians(-90-90*i/n);p.append((-w/2+r+r*math.cos(t),r+r*math.sin(t)))
    p.append((-w/2,d))
    q=[p[0]]
    for a,b in zip(p,p[1:]):
        k=max(1,int(math.dist(a,b)/.12))
        q+=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(1,k+1)]
    return q
def cushion(at,w,h,t,mat,yaw=0,tilt=0,pipe=True,chop=.018,**k):
    """upright pillow in local xz, thickness y, tilted back by `tilt`, turned by `yaw`."""
    s=random.random()*50;n=48;R=9;rot=Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(-tilt,4,'X');rim=[]
    for i in range(n):
        q=2*math.pi*i/n;c,d=math.cos(q),math.sin(q);u=math.copysign(abs(c)**.31,c);v=math.copysign(abs(d)**.31,d)
        x=u*w/2*(1-.05*(1-v*v));z=v*h/2*(1-.045*(1-u*u))
        if v>0:z-=chop*h*math.exp(-(u/.34)**2)*v
        rim.append((x,max(z,-h/2*.95)))
    bm=bmesh.new();edge=[bm.verts.new((x,0,z)) for x,z in rim]
    for sg in(-1,1):
        cen=bm.verts.new((0,sg*t/2,-.03*h));prev=None
        for j in range(1,R+1):
            r=math.sin(math.pi/2*j/R)
            if j==R:row=edge
            else:
                row=[]
                for i,(x,z) in enumerate(rim):
                    q=2*math.pi*i/n;px,pz=x*r,z*r-.03*h*(1-r)
                    fold=max(0,abs(math.sin(2*q))-.45)*r**3*(1-r)*3.2*math.sin(q*22+s)
                    th=t/2*(1-r**2.7)**.56*(1-.16*pz/(h/2)+.20*noise.noise(Vector((px*8+s,pz*8,sg*3)))+.5*fold)
                    row.append(bm.verts.new((px,sg*th,pz)))
            for i in range(n):
                a=(row[i],row[(i+1)%n]);bm.faces.new((cen,)+a if prev is None else (prev[i],a[0],a[1],prev[(i+1)%n]))
            prev=row
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);pl=bm.faces.layers.int.new('pillow')
    for f in bm.faces:f[pl]=1
    rimset=set(edge)
    for e in bm.edges:e.seam=e.verts[0] in rimset and e.verts[1] in rimset
    bmesh.ops.translate(bm,verts=bm.verts[:],vec=(0,0,h/2*.95));o=add(bm,mat,smooth=180,at=at,rot=rot,**k)
    if pipe:tube([(x,0,z+h/2*.95) for x,z in rim+rim[:1]],.0042,mat,5,at=at,rot=rot)
    return o
def soft(x0,y0,z0,x1,y1,z1,mat,r=.05,wr=.006,cut=16,seg=4,fr=3,drape=0,**k):
    """soft padded slab with gentle wrinkles."""
    x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1))
    bm=boxbm(x0,y0,z0,x1,y1,z1,r,seg)
    es=[e for e in bm.edges if e.calc_length()>.2]
    bmesh.ops.subdivide_edges(bm,edges=es,cuts=cut,use_grid_fill=True)
    bm.normal_update()
    for v in bm.verts:
        c=v.co*fr;d=noise.noise(c)+.5*noise.noise(c*2.3)
        if drape: d+=drape*math.sin(v.co.x*23+v.co.y*19+2*noise.noise(c))*max(0,1-abs(v.normal.z)*1.6)
        v.co+=v.normal*wr*d
    return add(bm,mat,smooth=70,**k)
def curtain(x0,x1,y,z0,z1,mat,amp=.035,wl=.11,axis='x',**k):
    bm=bmesh.new();n=max(12,int(abs(x1-x0)/wl*10));rows=[]
    ph=random.random()*9
    for r in range(7):
        z=z1+(z0-z1)*r/6;row=[]
        for i in range(n+1):
            u=x0+(x1-x0)*i/n
            a=2*math.pi*u/wl+ph+.9*noise.noise(Vector((u*3,ph,z*.25)))
            am=amp*(.75+.35*noise.noise(Vector((u*4,ph,z*.4)))+.15*r/6)
            row.append(bm.verts.new((u+.25*am*math.sin(2*a),y+am*math.sin(a),z)))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):
        for i in range(n): bm.faces.new((a[i],b[i],b[i+1],a[i+1]))
    return add(bm,mat,smooth=80,**k)
def florets(c,R,n,size,mat,squash=.8):
    bm=bmesh.new()
    for i in range(n):
        z=1-1.55*(i+.5)/n;a=i*2.39996;r=math.sqrt(max(0,1-z*z))
        d=Vector((r*math.cos(a),r*math.sin(a),z));p=Vector(c)+Vector((d.x,d.y,d.z*squash))*R*(1+random.uniform(-.1,.06))
        t=d.orthogonal().normalized();t=(Matrix.Rotation(random.random()*6,3,d)@t);b=d.cross(t)
        for q in range(4):
            u=(math.cos(q*math.pi/2)*t+math.sin(q*math.pi/2)*b);w=d.cross(u)
            v=[p,p+size*(.55*u+.4*w)+d*size*.25,p+size*u+d*size*.12,p+size*(.55*u-.4*w)+d*size*.25]
            bm.faces.new([bm.verts.new(x) for x in v[::-1]])
    return add(bm,mat,smooth=0)
def foliage(c,R,n,size,mat,up=.6):
    bm=bmesh.new()
    for i in range(n):
        d=Vector((random.gauss(0,1),random.gauss(0,1),random.uniform(-.2,1.2)+up)).normalized()
        p=Vector(c)+d*R*random.uniform(.35,1);s=d.orthogonal().normalized();s=Matrix.Rotation(random.random()*6,3,d)@s
        u=(d+s*.8).normalized();w=u.cross(d).normalized();nn=w.cross(u)
        L=size*random.uniform(.7,1.2);q=[p,p+u*L*.35+w*L*.26+nn*L*.06,p+u*L-nn*L*.12,p+u*L*.35-w*L*.26+nn*L*.06]
        v=[bm.verts.new(x) for x in q];bm.faces.new((v[0],v[1],v[2]));bm.faces.new((v[0],v[2],v[3]))
    return add(bm,mat,smooth=0)

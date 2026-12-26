from lib import *
import mats, shell, os, pickle
DES=os.environ.get('DES','a');NEW=DES!='a';RS='/tmp/claude-0/s/435436836531/scratchpad/rand.pkl'
from shell import build
P=lambda x,y:(X(x),Y(y))
pi=math.pi
LIGHTS=[]
def area(kind,x,y,z,sx,sy,w,rgb=(1,.80,.56),rot=(0,0,0)): LIGHTS.append((kind,x,y,z,sx,sy,w,rgb,rot))
WARM=(1,.80,.57)
def cove(x0,y0,z,x1,y1,w,rot,vis=True):
    a,b=(abs(x1-x0),abs(y1-y0));L=max(a,b)
    LIGHTS.append(('strip',(x0+x1)/2,(y0+y1)/2,z,L,.03,w*L,(1,.76,.48),rot))
def down(x,y,z,w=9,sp=True,rgb=WARM):
    lathe([(.034,0),(.034,-.004),(.026,-.004),(.024,.012)],(x,y,z),'chrome',18);lathe([(0,-.0015),(.024,-.0015)][::-1],(x,y,z),'down',14)
    LIGHTS.append(('spot',x,y,z-.02,.03,1.9,w,rgb,(0,0,0)))
def switch(x,y,z,nx,ny,w=.09,h=.09):
    t=.009
    if nx: box(x,y-w/2,z,x+nx*t,y+w/2,z+h,'white',.003);box(x+nx*t,y-w/2+.012,z+.014,x+nx*(t+.004),y+w/2-.012,z+h-.014,'trim',.002)
    else: box(x-w/2,y,z,x+w/2,y+ny*t,z+h,'white',.003);box(x-w/2+.012,y+ny*t,z+.014,x+w/2-.012,y+ny*(t+.004),z+h-.014,'trim',.002)
def doorset(px0,py0,px1,py1,hz):
    x0,y1,x1,y0=X(px0),Y(py0),X(px1),Y(py1);t=.045;e=.012
    if hz:
        box(x0,y0-e,0,x0+t,y1+e,2.15,'doorframe');box(x1-t,y0-e,0,x1,y1+e,2.15,'doorframe');box(x0,y0-e,2.105,x1,y1+e,2.15,'doorframe')
        for a,b in((y0-e-.004,y0+.0),(y1,y1+e+.004)):
            box(x0-.05,a,0,x0+.01,b,2.2,'doorframe',.002,1);box(x1-.01,a,0,x1+.05,b,2.2,'doorframe',.002,1);box(x0+.01,a,2.14,x1-.01,b,2.2,'doorframe',.002,1)
    else:
        box(x0-e,y0,0,x1+e,y0+t,2.15,'doorframe');box(x0-e,y1-t,0,x1+e,y1,2.15,'doorframe');box(x0-e,y0,2.105,x1+e,y1,2.15,'doorframe')
        for a,b in((x0-e-.004,x0),(x1,x1+e+.004)):
            box(a,y0-.05,0,b,y0+.01,2.2,'doorframe',.002,1);box(a,y1-.01,0,b,y1+.05,2.2,'doorframe',.002,1);box(a,y0+.01,2.14,b,y1-.01,2.2,'doorframe',.002,1)
def leaf(x0,y0,x1,y1,hside,col=True):
    box(x0,y0,.01,x1,y1,2.1,'door',.003,col=col,grain='z')
    hz=abs(x1-x0)>abs(y1-y0)
    cx,cy=hside
    for s in(-1,1):
        if hz:
            yy=(y1 if s>0 else y0);tube([(cx,yy,1.02),(cx,yy+s*.045,1.02)],.009,'steel');tube([(cx,yy+s*.045,1.02),(cx+(.12 if cx<(x0+x1)/2 else -.12),yy+s*.045,1.02)],.009,'steel')
        else:
            xx=(x1 if s>0 else x0);tube([(xx,cy,1.02),(xx+s*.045,cy,1.02)],.009,'steel');tube([(xx+s*.045,cy,1.02),(xx+s*.045,cy+(.12 if cy<(y0+y1)/2 else -.12),1.02)],.009,'steel')
def window(px0,py0,px1,py1,z0,z1,cols,tr,hz=True,frost=False):
    d=.05;x0,x1=X(px0),X(px1);y0,y1=Y(py1),Y(py0);f=.045
    def b(u0,z_0,u1,z_1,dd=d):
        if hz: yc=(y0+y1)/2;box(u0,yc-dd/2,z_0,u1,yc+dd/2,z_1,'frame',.003,1)
        else: xc=(x0+x1)/2;box(xc-dd/2,u0,z_0,xc+dd/2,u1,z_1,'frame',.003,1)
    a,c=(x0,x1) if hz else (y0,y1)
    b(a,z0,c,z0+f);b(a,z1-f,c,z1);b(a,z0+f,a+f,z1-f);b(c-f,z0+f,c,z1-f)
    for i in range(1,cols): u=a+(c-a)*i/cols;b(u-.035,z0+f,u+.035,z1-f)
    if tr: b(a+f,tr-.03,c-f,tr+.03,.056)
    m='frost' if frost else 'glass'
    if hz: yc=(y0+y1)/2;box(a+f,yc-.003,z0+f,c-f,yc+.003,z1-f,m,0,smooth=0)
    else: xc=(x0+x1)/2;box(xc-.003,a+f,z0+f,xc+.003,c-f,z1-f,m,0,smooth=0)
def aircon(x,yc,z,s):
    p=[(0,0),(0,.29),(.17,.29),(.205,.27),(.215,.2),(.2,.05),(.15,0)]
    bm=bmesh.new();L=.82
    a=[bm.verts.new((x+s*o,yc-L/2,z+h)) for o,h in p];b=[bm.verts.new((x+s*o,yc+L/2,z+h)) for o,h in p]
    n=len(p);bm.faces.new(a);bm.faces.new(b[::-1])
    for i in range(n):bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bev(bm,.008,2);add(bm,'white')
    box(x+s*.06,yc-.36,z-.004,x+s*.15,yc+.36,z+.004,'black',.001)
    box(x+s*.09,yc-.36,z-.016,x+s*.17,yc+.36,z-.010,'white',.002,rot=None)
def wc(cx,yb,s=1,rotz=0):
    """tank against y=yb wall (south), faces +y."""
    q=Matrix.Translation((cx,yb,0))@Matrix.Rotation(rotz,4,'Z')
    def A(bm,m,**k): return add(bm,m,rot=q,**k)
    A(prismbm(rr(-.19,.005,.19,.19,.04),.40,.78,.012,3),'ceramic');A(prismbm(rr(-.197,.0,.197,.198,.04),.78,.81,.01,3),'ceramic')
    A(prismbm(rr(-.035,.06,.035,.13,.034),.81,.816,.002),'chrome')
    bm=bmesh.new();rings=[]
    for z,w,l,y0 in((0,.12,.42,.02),(.02,.125,.43,.02),(.15,.13,.45,.02),(.28,.165,.55,.02),(.37,.185,.64,.02),(.40,.187,.65,.02)):
        r=[]
        for i in range(32):
            t=2*pi*i/32;c,sn=math.cos(t),math.sin(t);pw=2.6
            px=w*math.copysign(abs(c)**(2/pw),c);py=l/2*math.copysign(abs(sn)**(2/pw),sn)
            if sn>0:px*=1-.18*sn**2
            r.append(bm.verts.new((px,y0+l/2+py,z)))
        rings.append(r)
    for a,b in zip(rings,rings[1:]):
        for i in range(32):bm.faces.new((a[i],a[(i+1)%32],b[(i+1)%32],b[i]))
    bm.faces.new(rings[-1]);A(bm,'ceramic',smooth=60)
    seat=[(math.copysign(abs(math.cos(t))**.8,math.cos(t))*.19*(1-.15*max(0,math.sin(t))**2),.43+.235*math.sin(t)) for t in[2*pi*i/36 for i in range(36)]]
    A(prismbm(seat,.402,.425,.008,2),'white');A(prismbm(seat,.427,.447,.01,3),'white')
def basin(cx,cy,z,w=.46,d=.34,face=(0,1),side='x'):
    prism(rr(cx-w/2,cy-d/2,cx+w/2,cy+d/2,.05),z,z+.12,'ceramic',.012,3)
    prism(rr(cx-w/2+.02,cy-d/2+.02,cx+w/2-.02,cy+d/2-.02,.04),z+.1201,z+.1215,'trim',0)
    fx,fy=cx-face[0]*(d/2-.05 if face[0] else 0),cy-face[1]*(d/2-.05)
    tube([(fx,fy,z+.12),(fx,fy,z+.24)],.018,'chrome',12);tube([(fx,fy,z+.225),(fx+face[0]*.13,fy+face[1]*.13,z+.215)],.012,'chrome',10)
    tube([(fx,fy,z+.24),(fx-face[0]*.05,fy-face[1]*.05,z+.27)],.007,'chrome')
def shower(x,y,face,z=2.05,lat=(1,0)):
    fx,fy=face
    tube([(x+fx*.05,y+fy*.05,.95),(x+fx*.05,y+fy*.05,z)]+[(x+fx*(.05+.12*(1-math.cos(t))),y+fy*(.05+.12*(1-math.cos(t))),z+.12*math.sin(t)) for t in(.4,.8,1.2,1.57)]+[(x+fx*.42,y+fy*.42,z+.12)],.010,'chrome')
    lathe([(0,.02),(.02,.02),(.115,.004),(.115,-.004),(0,-.004)],(x+fx*.42,y+fy*.42,z+.08),'chrome',28)
    tube([(x+fx*.05,y+fy*.05,1.62),(x+fx*.17,y+fy*.17,1.72)],.012,'black');lathe([(0,.015),(.05,.01),(.05,-.01),(0,-.01)],(x+fx*.18,y+fy*.18,1.72),'black',20)
    h=[(x+fx*(.05+.1*math.sin(pi*i/12)),y+fy*(.05+.1*math.sin(pi*i/12)),1.6-.75*math.sin(pi*i/12*.95)) for i in range(13)];tube(h,.007,'black')
    lx,ly=lat
    a=(x+lx*.12,y+ly*.12);b=(x-lx*.12,y-ly*.12);tube([(a[0]+fx*.05,a[1]+fy*.05,1.0),(b[0]+fx*.05,b[1]+fy*.05,1.0)],.022,'chrome',12)
    c=(x+lx*.33,y+ly*.33)
    if lx: prism([(c[0]+px,py) for px,py in rr(-.09,y,.09,y+fy*.09,.03)],1.18,1.55,'black',.012,3)
    else: prism([(px,c[1]+py) for px,py in rr(x,-.09,x+fx*.09,.09,.03)],1.18,1.55,'black',.012,3)
def loft(rings,mat,**k):
    bm=bmesh.new();v=[[bm.verts.new((x,y,z)) for x,y in p] for p,z in rings];n=len(v[0])
    for a,b in zip(v,v[1:]):
        for i in range(n):bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.faces.new(v[0][::-1]);bm.faces.new(v[-1]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);return add(bm,mat,**k)
def bath2_fixtures():
    e=X(1057);y0,y1=Y(948),Y(863);w=X(1030);g=Y(1065)
    box(e-.48,y0,.76,e,y1,.85,'granite',.003);COL.append((e-.48,y0,e,y1,'fixed'))
    box(e-.46,y0+.01,.47,e,y1,.49,'oaklight',.002);box(e-.46,y0+.01,.49,e-.44,y1,.535,'oaklight',.002);box(e-.44,y0+.01,.49,e,y0+.03,.535,'oaklight',.002)
    a0,a1,b0,b1=e-.43,e-.02,Y(941),Y(941)+.50;q=lambda d,l=0,r=.03:rr(a0+d,b0+d,a1-d-l,b1-d,r)
    loft([(q(.035),.85),(q(.012),.93),(q(0),.985),(q(0),1.0),(q(.004),1.004),(q(.014,.085),1.004),(q(.020,.087,.028),.998),(q(.055,.10,.03),.93),(q(.085,.11,.03),.905)],'ceramic',smooth=35)
    c=(b0+b1)/2;cyl((a0+a1)/2-.03,c,.905,.909,.022,'chrome',20)
    fx=e-.065;box(fx-.022,c-.022,1.004,fx+.022,c+.022,1.115,'chrome',.008,3);box(fx-.15,c-.016,1.085,fx,c+.016,1.107,'chrome',.006,3);box(fx-.03,c-.008,1.118,fx+.055,c+.008,1.13,'chrome',.004)
    m0,m1=Y(1062),Y(865);box(e-.045,m0,1.16,e-.02,m1,2.14,'black',.002);box(e-.0465,m0+.014,1.174,e-.045,m1-.014,2.126,'mirror',0,smooth=0)
    for z,r in((1.155,(0,0,pi/2)),(2.145,(pi,0,pi/2))):LIGHTS.append(('strip',e-.022,(m0+m1)/2,z,m1-m0-.06,.03,15*(m1-m0),(1,.84,.62),r))
    k=Y(1016);wc(e,k,rotz=pi/2);COL.append((e-.68,k-.2,e,k+.2,'fixed'))
    s=k+.27;box(e-.012,s-.025,.60,e,s+.025,.65,'chrome',.004);tube([(e-.03,s,.56),(e-.03,s,.68)],.011,'chrome',12);tube([(e-.03,s,.68),(e-.075,s,.70)],.013,'chrome',12)
    tube([(e-.03,s,.56)]+[(e-.03-.02*math.sin(t),s-.05+.05*math.cos(t),.56-.22*math.sin(t)) for t in(.5,1,1.57,2.1,2.7,3.1)]+[(e-.012,s-.10,.6)],.005,'chrome')
    h=X(1043);box(h-.065,g,.93,h-.035,g+.008,.96,'chrome',.003);tube([(h-.05,g+.004,.945),(h-.05,g+.06,.945),(h+.09,g+.06,.945)],.008,'chrome',10)
    box(X(958),g-.005,.004,w,g+.005,2.12,'glass',0,smooth=0);COL.append((X(958),g-.03,e,g+.03,'fixed'))
    for z in(.45,1.7):box(w-.035,g-.011,z,w,g+.011,z+.05,'chrome',.003)
    y=g-.20;prism([(px,y+py) for px,py in rr(w-.095,-.10,w,.10,.035)],1.34,1.74,'black',.02,4)
    lathe([(0,.006),(.030,.006),(.032,0)],(0,0,0),'steel',24,rot=Matrix.Translation((w-.095,y,1.45))@Matrix.Rotation(-pi/2,4,'Y'));box(w-.0965,y-.035,1.66,w-.094,y+.035,1.675,'steel',0)
    r=g-.50;x=w-.055;tube([(x,r,1.20),(x,r,1.92)],.011,'black',14)
    for z in(1.21,1.90):box(w-.066,r-.017,z-.02,w,r+.017,z+.02,'black',.005)
    box(x-.03,r-.022,1.70,x+.02,r+.022,1.76,'black',.006);tube([(x-.02,r,1.66),(x-.055,r,1.74),(x-.17,r,1.86)],.013,'black',14)
    lathe([(0,.014),(.04,.012),(.056,.002),(.056,-.008),(0,-.008)],(0,0,0),'black',28,rot=Matrix.Translation((x-.185,r,1.868))@Matrix.Rotation(-.75,4,'Y'))
    P=[(w-.05,y-.03,1.34),(w-.06,y-.04,1.15),(w-.08,y-.09,.98),(w-.085,(y+r)/2,.93),(w-.085,r+.06,1.0),(w-.085,r+.01,1.25),(w-.08,r,1.5),(x-.02,r,1.66)]
    V=[Vector(p) for p in P];V=[V[0]]+V+[V[-1]];out=[]
    for i in range(1,len(V)-2):
        for t in(0,.25,.5,.75):out.append(tuple(.5*((2*V[i])+(V[i+1]-V[i-1])*t+(2*V[i-1]-5*V[i]+4*V[i+1]-V[i+2])*t*t+(3*V[i]-V[i-1]-3*V[i+1]+V[i+2])*t**3)))
    tube(out+[P[-1]],.0065,'black',10)
    tube([(w,y+.03,.92),(w-.05,y+.03,.92)],.014,'chrome',14);box(w-.075,y+.012,.905,w-.05,y+.048,.935,'chrome',.006);tube([(w-.03,y+.03,.93),(w-.04,y+.03,1.34)],.005,'chrome')
    dx,dy=X(1005),g-.24;prism(rr(dx-.06,dy-.06,dx+.06,dy+.06,.004),0,.003,'steel',0);prism(rr(dx-.052,dy-.052,dx+.052,dy+.052,.004),.003,.0036,'bathfloor',0)
    u0,u1,v0,v1=X(975),X(1050),Y(955),Y(885)
    for q in((u0,v0,u1,v0+.004),(u0,v1-.004,u1,v1),(u0,v0,u0+.004,v1),(u1-.004,v0,u1,v1)):box(q[0],q[1],2.498,q[2],q[3],2.5,'steel',0)
def bath2_props():
    e=X(1057);b0=Y(941);c=b0+.25
    x,y=e-.065,c-.13;lathe([(0,0),(.029,0),(.031,.01),(.031,.10),(.012,.122),(.012,.135),(0,.135)],(x,y,1.004),'white',24);tube([(x,y,1.135),(x,y,1.165),(x-.045,y,1.163)],.006,'white',10)
    for q in(.13,.215):
        a,b,d=e-.105,c+q,.076;box(a,b,1.004,a+d,b+d,1.095,'khaki',.004,3)
    lathe([(0,0),(.028,.0),(.032,.018),(.02,.034),(0,.038)],(e-.067,c+.168,1.092),'towel',16)
    k=Y(1016);prism(rr(e-.60,k-.15,e-.30,k+.15,.03),.440,.472,'towel',.012,3);prism(rr(e-.595,k-.145,e-.31,k+.14,.03),.470,.498,'towel',.012,3)
    tube([(X(1043)+q,Y(1065)+.06,.945) for q in(-.035,.065)],.045,'white',24)
def leaves_bath(vs):
    return any(not(845<=v.x/S+278<=1075 and 848<=1525-v.y/S<=1195) for v in vs)
def in_ledge(vs):
    return all(X(561)-.02<=v.x<=X(719)+.005 and Y(304)-.005<=v.y<=Y(214)+.03 for v in vs)
def outdoor_unit(xb,cy,z):
    d,w,h=.273,.658,.55;xf=xb-d;y0,y1=cy-w/2,cy+w/2
    box(xf,y0,z+.012,xb,y1,z+h-.012,'acbody',.012,3);box(xf-.005,y0-.004,z+h-.03,xb+.004,y1+.004,z+h,'acbody',.006,3);box(xf+.004,y0+.006,z,xb-.004,y1-.006,z+.02,'acbase',.003)
    for y in(y0+.09,y1-.09):box(xf-.012,y-.025,z-.012,xb+.012,y+.025,z+.004,'acbase',.003)
    fy,fz,R=y0+.255,z+.272,.222;to=lambda px:Matrix.Translation((px,fy,fz))@Matrix.Rotation(-pi/2,4,'Y')
    lathe([(R-.012,-.002),(R+.016,-.002),(R+.012,.010),(R,.016),(R-.010,.012)],(0,0,0),'acbody',56,rot=to(xf));lathe([(0,0),(R-.004,0),(R-.004,.0015),(0,.0015)],(0,0,0),'acdark',48,rot=to(xf))
    for k in range(3):
        bm=bmesh.new();rows=[]
        for i in range(9):
            t=i/8;r=.045+(R-.062)*t;row=[]
            for j in range(9):u=j/8;q=k*2*pi/3+.55*t+(.55+.75*t)*u;row.append(bm.verts.new((r*math.cos(q),r*math.sin(q),.003+.010*(1-u)+.002*math.sin(pi*u))))
            rows.append(row)
        for a,b in zip(rows,rows[1:]):
            for j in range(8):bm.faces.new((a[j],b[j],b[j+1],a[j+1]))
        add(bm,'acblade',smooth=60,rot=to(xf))
    lathe([(0,.016),(.030,.015),(.046,.008),(.048,.002),(0,.002)],(0,0,0),'acblade',28,rot=to(xf))
    g=xf-.021
    for i in range(1,12):r=.034+(R-.030)*i/11;tube([(g-.004*(1-(r/R)**2),fy+r*math.cos(q),fz+r*math.sin(q)) for q in[2*pi*j/40 for j in range(41)]],.0016,'acwire',4)
    for i in range(12):q=2*pi*i/12+.13;tube([(g-.0035,fy+.03*math.cos(q),fz+.03*math.sin(q)),(g-.002,fy+.13*math.cos(q),fz+.13*math.sin(q)),(xf-.014,fy+(R+.004)*math.cos(q),fz+(R+.004)*math.sin(q))],.0022,'acwire',5)
    lathe([(0,.0055),(.026,.005),(.034,.001),(.034,0),(0,0)],(0,0,0),'acbody',28,rot=to(g+.001))
    sx=y0+.505;box(xf-.0012,sx,z+.03,xf+.001,sx+.0025,z+h-.035,'acdark',0)
    for i in range(7):box(xf-.0014,sx+.028,z+.36+i*.018,xf+.001,y1-.024,z+.366+i*.018,'acdark',0)
    box(xf-.0016,sx+.024,z+.20,xf+.001,y1-.022,z+.30,'white',0);box(xf-.0020,sx+.030,z+.27,xf,y1-.028,z+.292,'acblue',0)
    for i in range(4):box(xf-.0020,sx+.030,z+.212+i*.013,xf,y1-.040-.012*(i%2),z+.216+i*.013,'acdark',0)
    for y,q in((sx+.012,z+.05),(y1-.014,z+.05),(sx+.012,z+h-.05),(y1-.014,z+h-.05)):cyl(0,0,0,.0025,.0042,'steel',10,rot=Matrix.Translation((xf,y,q))@Matrix.Rotation(-pi/2,4,'Y'))
    n=20
    for i in range(n):y=y0+.05+(w-.14)*i/(n-1);box(xb-.001,y,z+.05,xb+.003,y+.010,z+h-.05,'acdark',0)
    return xf,y1
def outdoor_units():
    e=X(719);s=Y(304);n=Y(214);cy=(s+n)/2;xb=e-.115;tops=(.085,.80,1.515)
    for y in(cy-.24,cy+.24):box(xb-.30,y-.045,0,xb+.03,y+.045,.045,'acrubber',.006);box(xb-.27,y-.03,.045,xb,y+.03,.073,'acrubber',.004)
    for z in(q-.012 for q in tops[1:]):
     for y in(cy-.24,cy+.24):
         box(xb-.31,y-.020,z-.040,e,y+.020,z-.036,'steel',.001);box(xb-.31,y-.020,z-.040,e,y-.016,z,'steel',.001);box(xb-.31,y-.020,z-.004,e,y+.022,z,'steel',.001);box(e-.005,y-.022,z-.30,e,y+.022,z+.02,'steel',.001)
         tube([(e-.006,y,z-.25),(xb-.12,y,z-.03)],.011,'steel',10)
         for q in(z-.25,z-.12):cyl(0,0,0,.007,.010,'steel',6,rot=Matrix.Translation((e-.005,y,q))@Matrix.Rotation(-pi/2,4,'Y'))
         for x in(xb-.24,xb-.03):cyl(x,y,z,z+.022,.008,'steel',8)
    for k,q in enumerate(tops):outdoor_unit(xb,cy,q)
    tx=e-.045;box(e-.075,s+.02,.62,e-.001,s+.095,2.8,'white',.006)
    for k,q in enumerate(tops):
        y=s+.075;zz=q+.13
        for m,(dz,r) in enumerate(((0,.013),(.055,.010))):
            tube([(xb-.03,cy-.329,zz+dz),(xb+.005,cy-.337+.004*m,zz+dz+.01),(xb+.045,s+.05,zz+dz+.05),(tx,s+.055,zz+dz+.16),(tx,s+.055,max(.64,zz+dz+.26))],r,'acpipe',10)
            cyl(xb-.045,cy-.331,zz+dz-.012,zz+dz+.012,.012,'gold',8)
    for m,q in enumerate(tops[1:]):tube([(xb-.14,cy+.10,q-.005),(xb-.14,cy+.10,q-.05),(xb-.05,cy+.20,q-.07),(e-.03,cy+.30-.02*m,q-.10),(e-.03,cy+.30-.02*m,.06),(e-.07,cy+.28-.02*m,.012)],.008,'acpipe',8)
def lowplant(x,y,z,s=1):
    lathe([(0,0),(.045*s,0),(.055*s,.09*s),(.05*s,.09*s),(.045*s,.075*s),(0,.075*s)],(x,y,z),'white',22);foliage((x,y,z+.1*s),.09*s,46,.07*s,'leaf')

KITCHEN={}
def fixed():
    setgroup('fixed');build()
    # living and dining raised ceiling slab with light slots on west and north edges
    xa=X(301);xe=X(775);yn=Y(323);ys=Y(1165);sl=.13;zc=2.85
    box(xa+sl,ys-.25,zc,xe+.3,yn-.27,3.0,'ceil',.004,1)
    xw=X(719);
    # dropped ceiling over kitchen and corridor with rounded edge
    r=.45;path=[(xe,Y(695))]+[(xe,Y(701)-(Y(701)-(ys+r))*i/14) for i in range(15)]
    path+=[(xe-r+r*math.cos(-t),ys+r-r*math.sin(t)) for t in [pi/2*i/14 for i in range(1,15)]]
    path+=[(xe-r-(xe-r-xa)*i/10,ys) for i in range(1,11)]
    zb=2.5;R=.14;prof=[(0,zc)]+[(-R*(1-math.cos(t)),zb+R-R*math.sin(t)) for t in[pi/2*i/8 for i in range(9)]]
    def offs(o):
        q=[]
        for i,(x,y) in enumerate(path):
            a=path[max(i-1,0)];b=path[min(i+1,len(path)-1)];d=Vector((b[0]-a[0],b[1]-a[1])).normalized()
            q.append((x+d.y*o,y-d.x*o))
        return q
    bm=bmesh.new();rows=[[bm.verts.new((x,y,z)) for x,y in offs(o)] for o,z in prof]
    for a,b in zip(rows,rows[1:]):
        for i in range(len(path)-1):bm.faces.new((a[i],a[i+1],b[i+1],b[i]))
    in_=offs(-R);bot=in_+[(xa,Y(1408)),(X(514),Y(1408)),(X(514),Y(1499)),(X(935),Y(1499)),(X(935),Y(1200)),(X(839),Y(1200)),(X(839),Y(843)),(X(1057),Y(843)),(X(1057),Y(701))]
    bm.faces.new([bm.verts.new((x,y,zb)) for x,y in bot]);bmesh.ops.triangulate(bm,faces=[bm.faces[-1]] if False else [f for f in bm.faces if len(f.verts)>4])
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-4)
    ref=Vector((0,0,-1))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.normal_update()
    big=max(bm.faces,key=lambda f:f.calc_area())
    if big.normal.z>0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    add(bm,'ceil',smooth=50)
    # cove emitters
    cove(xa+.05,ys+.1,2.95,xa+.05,yn-.05,9,(0,0,pi/2));cove(xa+.1,yn-.08,2.95,xw,yn-.08,10,(0,0,0))
    # bed2 ceiling border, master slot
    a,b,c,d=X(743),X(1057),Y(681),Y(220)
    for q in((a,c,a+.28,d),(b-.2,c,b,d),(a+.28,d-.3,b-.2,d),(a+.28,c,b-.2,c+.25)): box(*q[:2],2.62,*q[2:],2.85,'ceil',.004,1)
    a,b,c,d=X(1080),X(1421),Y(947),Y(220);box(a,c,2.85,b,d-.25,3.0,'ceil',.004,1);cove(a+.05,d-.08,2.95,b-.05,d-.08,8,(0,0,0))
    # openings
    doorset(934,681,1038,701,True);doorset(1057,718,1080,826,False);doorset(882,843,980,863,True);doorset(1099,947,1197,966,True);doorset(320,1408,450,1428,True)
    leaf(X(1034)-.0,Y(677),X(1034)+.04,Y(677)+.72,(0,Y(677)+.65));leaf(X(1080)+.03,Y(832)-.76,X(1080)+.07,Y(832),(0,Y(832)-.69))
    leaf(X(884),Y(865)-.68,X(884)+.04,Y(865),(0,Y(865)-.61));leaf(X(1101),Y(968)-.68,X(1101)+.04,Y(968),(0,Y(968)-.61))
    leaf(X(320)+.045,Y(1420),X(450)-.045,Y(1420)+.045,(X(450)-.13,0))
    window(822,200,977,220,.5,2.3,2,1.0);window(1134,200,1367,220,.6,2.3,3,1.08);window(935,1230,955,1384,1.08,2.1,2,None,False)
    window(961,1181,1003,1200,1.5,2.15,1,None,True,True);window(1213,1181,1278,1200,1.45,2.1,1,None,True,True)
    # balcony sliding door: fixed left, two panels stacked right, gap in the middle
    x0,x1=X(307),X(550);y0,y1=Y(323),Y(304);yc=(y0+y1)/2
    box(x0,y0,2.33,x1,y1,2.4,'frame');box(x0,y0,0,x0+.04,y1,2.33,'frame');box(x1-.04,y0,0,x1,y1,2.33,'frame');box(x0,y0+.01,0,x1,y1-.01,.012,'frame',.002)
    for a,b,o in((x0+.04,x0+.62,-.035),(x1-.64,x1-.04,.0),(x1-.68,x1-.07,.04)):
        y=yc+o
        for q in((a,.012,a+.05,2.33),(b-.05,.012,b,2.33),(a+.05,.012,b-.05,.07),(a+.05,2.27,b-.05,2.33)):box(q[0],y-.016,q[1],q[2],y+.016,q[3],'frame',.003,1)
        box(a+.05,y-.003,.07,b-.05,y+.003,2.27,'glass',0,smooth=0)
        COL.append((a,y-.03,b,y+.03,'fixed'))
    # balcony rail, ledge louvres
    yr=Y(210);a,b=X(301),X(541)
    box(a,yr-.025,1.16,b,yr+.025,1.2,'frame');box(a,yr-.02,.06,b,yr+.02,.09,'frame')
    n=17
    for i in range(1,n):u=a+(b-a)*i/n;box(u-.007,yr-.007,.09,u+.007,yr+.007,1.16,'frame',0,1)
    COL.append((a,yr-.06,b,yr+.06,'fixed'))
    for i in range(22):box(X(561),Y(214),.1+i*.12,X(719),Y(214)+.02,.17+i*.12,'frame',.003,1)
    for i in range(8):box(X(561)-.012-.0+(i*.0),Y(304)+i*.075,0,X(561)+.0,Y(304)+i*.075+.045,2.8,'frame',.003,1)
    outdoor_units()
    COL.append((X(561)-.02,Y(304),X(719),Y(220),'fixed'))
    # kitchen
    marks=len(OBJS),len(COL),len(LIGHTS)
    if NEW:REMAP.update(creamgloss='wcab',chrome='black',oaklight='wcab')
    CL=.418 if DES=='c' else 0;k0,k1,kf,kb=X(605)+CL,X(896),Y(1405),Y(1499);kx=X(845);ke=X(935)
    box(k0,kb,.09,X(935),kf-.02,.86,'creamgloss',.002,1);box(kx+.02,Y(1405)-.02,.09,ke,Y(1203),.86,'creamgloss',.002,1)
    box(k0,kb,0,X(935),kf-.07,.09,'black',0);box(kx+.07,kf-.07,0,ke,Y(1203),.09,'black',0)
    COL.append((X(514),kb,X(935),kf,'fixed'));COL.append((kx,kf,ke,Y(1200),'fixed'))
    g=.004
    def fronts(x_0,x_1,cuts,zs,y):
        us=[x_0]+cuts+[x_1]
        for a,b in zip(us,us[1:]):
            for z0,z1 in zs:
                box(a+g/2,y,z0+g/2,b-g/2,y+.02,z1-g/2,'creamgloss',.0015,1)
                if NEW:
                    if z1-z0<.3:box((a+b)/2-.09,y+.035,z1-.055,(a+b)/2+.09,y+.045,z1-.045,'gold',.002)
                    else:zz=z1-.24 if z0<1 else z0+.05;box(b-.05,y+.035,zz,b-.04,y+.045,zz+.19,'gold',.002)
    fronts(k0,X(690),[],[(.09,.84)],kf-.02);fronts(X(690),X(780),[],[(.09,.33),(.345,.58),(.595,.84)],kf-.02);fronts(X(780),kx+.0,[],[(.09,.84)],kf-.02)
    if NEW:
        o0,o1=X(692),X(778);box(o0,kf,.13,o1,kf+.012,.80,'blackgloss',.004);box(o0+.05,kf+.04,.655,o1-.05,kf+.055,.67,'steel',.004)
        for q in(.15,.33,.51):lathe([(0,0),(.018,0),(.016,.02),(0,.02)],(o0+q,kf+.012,.74),'steel',16,rot=Matrix.Translation((o0+q,kf+.012,.74))@Matrix.Rotation(-pi/2,4,'X')@Matrix.Translation((-o0-q,-kf-.012,-.74))) if False else box(o0+q-.015,kf+.012,.725,o0+q+.015,kf+.03,.755,'steel',.006)
    ycut=[kf,Y(1340),Y(1280)]
    for a,b in zip(ycut,ycut[1:]):
        box(kx,a+g/2,.09,kx+.02,b-g/2,.84,'creamgloss',.0015,1)
        if NEW:box(kx-.025,b-.06,.6,kx-.015,b-.05,.79,'gold',.002)
    # washer
    a,b=Y(1277),Y(1206);box(kx+.005,a,.03,ke,b,.85,'white',.006);box(kx-.004,a+.01,.73,kx+.006,b-.01,.84,'steel',.002)
    yc=(a+b)/2;w=Matrix.Rotation(-pi/2,4,'Y')
    for pr,m in(([(.0,0),(.19,0),(.2,.012),(.175,.022),(.15,.012)],'steel'),([(0,0),(.15,0),(.15,.012),(0,.012)],'blackgloss')):
        lathe(pr,(kx+.004,yc,.42),m,36,rot=w)
    lathe([(0,.02),(.022,.018),(.022,0)],(kx-.004,yc,.785),'chrome',20,rot=w)
    # counters with sink cutout suggested by inset
    box(k0,kb,.86,ke,kf+.012,.9,'quartz',.004);box(kx-.012,kf+.012,.86,ke,Y(1200),.9,'quartz',.004)
    sx,sy=X(884),Y(1340);prism(rr(sx-.17,sy-.24,sx+.17,sy+.24,.03),.9,.9015,'steel',0);prism(rr(sx-.155,sy-.225,sx+.155,sy+.225,.03),.9015,.902,'black',0)
    tube([(sx+.2,sy,.9),(sx+.2,sy,1.18)]+[(sx+.2-.09*(1-math.cos(t)),sy,1.18+.09*math.sin(t)) for t in[pi*i/10 for i in range(1,11)]]+[(sx+.02,sy,1.12)],.011,'chrome',10);tube([(sx+.2,sy,.96),(sx+.2,sy-.07,.99)],.006,'chrome')
    box(k0,kb,.9,X(896),kb+.008,1.5,'quartz',0);box(ke-.008,Y(1499),.9,ke,Y(1200),1.08,'quartz',0)
    # hob and hood
    hx=X(727);hy=(kf+kb)/2;prism(rr(hx-.38,hy-.22,hx+.38,hy+.22,.015),.9,.908,'blackgloss',.002)
    for s in(-1,1):
        lathe([(0,.03),(.03,.03),(.045,.012),(.06,.012),(.06,0)],(hx+s*.2,hy,.908),'black',24)
        for q in range(4):
            t=q*pi/2+pi/4;box(-.012+0,.035,.0,.012,.12,.035,'black',.004,rot=t,at=(hx+s*.2,hy,.908))
        lathe([(0,.028),(.018,.026),(.02,0)],(hx+s*.06,hy+.17,.908),'steel',16)
    ub,uf=kb,kb+.34
    box(X(514)+.0,kb,1.92,X(604),kf-.02,2.5,'creamgloss',.002);fronts(X(514),X(604),[X(559)],[(1.92,2.495)],kf-.02);box(X(604)-.0,kb,0,X(605)+.014,kf,2.5,'creamgloss',.002)
    c=[X(605)+.014,k0 if CL else X(650),X(690),X(764),X(830),X(896)]
    for i,(a,b) in enumerate(zip(c,c[1:])):
        if CL and i==0:continue
        z=1.62 if i==2 else (1.78 if i in(0,4) else 1.56)
        box(a,ub,z,b,uf,2.5,'creamgloss',.002,1);box(a+g/2,uf,z-.01,b-g/2,uf+.02,2.495,'creamgloss',.0015,1)
        if i in(0,4):
            box(a,ub,1.48,b,uf,1.5,'oaklight',.002);box(a,ub,1.76,b,ub+.03,1.775,'led',0)
            for q in range(3):lathe([(.0,.002),(.02,0),(.02,.003),(.004,.01),(.004,.06),(.028,.09),(.03,.14)],(a+.08+q*.075,ub+.17,1.5),'glassware',14)
    box(X(690)+.01,ub,1.56,X(764)-.01,uf+.03,1.615,'blackgloss',.004)
    cove(X(664) if CL else X(610),ub+.1,1.55,X(890),ub+.1,14,(0,0,0));box(X(662) if CL else X(650),ub+.02,1.552,X(690),ub+.035,1.56,'led',0);box(X(764),ub+.02,1.552,X(830),ub+.035,1.56,'led',0)
    if CL:cleaning_cupboard(X(605)+.016,X(605)+.416,kb,kf)
    # fridge
    fx0,fx1=X(514)+.012,X(604)-.005;box(fx0,kb+.02,.03,fx1,kf-.03,1.88,'black',.004)
    m=(fx0+fx1)/2
    for a,b in((fx0,m-.002),(m+.002,fx1)):
        box(a,kf-.03,.05,b,kf+.03,1.88,'steel' if NEW else 'black',.008,3)
        if NEW:xh=b-.05 if a<m-.1 else a+.05;box(xh-.01,kf+.06,.6,xh+.01,kf+.08,1.5,'steel',.006)
    if not NEW:box(m+.02,kf+.03,1.62,m+.11,kf+.032,1.78,'sticker',0)
    REMAP.clear()
    # island
    if DES=='a':
     i0,i1,i2,i3=X(504),X(757),Y(1291),Y(1200);box(i0,i2,.0,i1,i3,.86,'quartz',.003,col=True);box(i0-.01,i2-.01,.86,i1+.01,i3+.01,.9,'quartz',.004)
    # roman blind
    for i in range(5):
        z=2.32-.005-i*.045;box(X(935)-.05-.008*i,Y(1392),z-.09,X(935)-.02,Y(1222),z,'linen',.018,3)
    box(X(935)-.045,Y(1392),2.3,X(935)-.01,Y(1222),2.48,'linen',.006)
    KITCHEN.update(objs=OBJS[marks[0]:],lights=range(marks[2],len(LIGHTS)));COL[marks[1]:]=[(*c[:4],'loose') for c in COL[marks[1]:]]
    # bathrooms
    s=Y(1181)
    x0,x1=X(1080),X(1184);box(x0,s,.78,x1,s+.5,.86,'granite',.004);box(x0,s,.52,x1,s+.47,.56,'oaklight',.004);box(x0,s,.56,x0+.03,s+.47,.78,'oaklight',.003);box(x0+.25,s,.58,x1-.05,s+.4,.78,'oaklight',.003)
    COL.append((x0,s,x1,s+.5,'fixed'));basin((x0+x1)/2+.02,s+.26,.86)
    box(x0+.05,s+.012,1.1,x1-.02,s+.03,2.0,'bronze',.004);box(x0+.08,s+.03,1.13,x1-.05,s+.034,1.97,'mirror',0,smooth=0)
    box(x0+.09,s+.004,1.085,x1-.06,s+.012,1.098,'led',0);cove(x0+.06,s+.02,1.07,x1-.06,s+.02,9,(0,0,0))
    wc(X(1247),s);COL.append((X(1247)-.2,s,X(1247)+.2,s+.68,'fixed'))
    gx=X(1304);yt=Y(966);yb=Y(1142)
    box(gx-.005,yb,.01,gx+.005,yb+.62,2.05,'glass',0,smooth=0);box(gx-.015,yb,2.05,gx+.015,yt,2.085,'chrome',.003);COL.append((gx-.03,yb,gx+.03,yb+.62,'fixed'))
    box(0,-.005,.02,.66,.005,2.04,'glass',0,smooth=0,rot=pi*.82,at=(gx,yt-.02,0))
    box(gx-.02,yb,0,gx+.02,yt,.012,'bathfloor',.004)
    prism(rr(X(1360)-.06,yb+.3,X(1360)+.06,yb+.42,.01),0,.003,'steel',0)
    shower(X(1345),yb,(0,1),lat=(1,0))
    tube([(X(1300),s+.10,.7),(X(1290),s+.10,.7)],.012,'chrome')
    bath2_fixtures()
    # air conditioners
    aircon(X(719)-.035,Y(590),2.36,-1);aircon(X(1080),Y(600),2.45,1);aircon(X(1057),Y(420),2.28,-1)
    # downlights
    for px,py in((370,470),(510,470),(650,470),(370,760),(510,760),(650,760),(400,1010),(520,1130),(720,1010)):down(X(px),Y(py),zc,11)
    for px,py in((400,1270),(560,1350),(720,1350),(840,1290),(640,1240)):down(X(px),Y(py),zb,10)
    for px,py in((860,772),(985,772)):down(X(px),Y(py),zb,8)
    for px,py in((830,330),(960,330),(830,560),(960,560)):down(X(px),Y(py),2.845,13 if DES=='c' else 7)
    for px,py in((1140,330),(1140,520),(1140,740),(1300,740),(1330,330),(1150,890)):down(X(px),Y(py),2.85,9)
    for px,py in((1160,1060),(1250,1060),(1360,1060)):down(X(px),Y(py),2.5,13)
    for px,py in((925,935),(1010,985),(965,1122)):down(X(px),Y(py),2.5,17,rgb=(1,.89,.76))
    for px,py,z in((440,600,zc),(620,1300,zb),(930,772,zb),(1200,640,2.85),(900,440,2.845)):lathe([(0,0),(.04,0),(.04,-.005),(.012,-.01),(.012,-.035),(0,-.035)],(X(px),Y(py),z),'chrome',16)
    switch(X(1080),Y(845),1.25,1,0,.16);switch(X(1050),Y(880)-.0,1.25,-1,0);switch(X(870),Y(843),1.25,0,1,.0+.09);switch(X(930)-.1,Y(681),1.25,0,1);switch(X(1080),Y(560),.3,1,0,.15)

def branch(x,y,z,h,n,R,lf=.05,m=60):
    for i in range(n):
        a=i*2.4+random.random();e=(x+R*math.cos(a)*random.uniform(.6,1),y+R*math.sin(a)*random.uniform(.6,1),z+h*random.uniform(.75,1.1))
        tube([(x,y,z),(x+(e[0]-x)*.3,y+(e[1]-y)*.3,z+(e[2]-z)*.6),e],.0028,'stem',5);foliage((e[0],e[1],e[2]-h*.12),R*.55,m,lf,'leaf',.3)
def trail(x,y,z,s=1):
    lathe([(0,0),(.05*s,0),(.065*s,.1*s),(.055*s,.1*s),(0,.08*s)],(x,y,z),'pot',24);foliage((x,y,z+.12*s),.1*s,70,.05*s,'leaf')
    for i in range(4):
        dy=(i-1.5)*.05;foliage((x+.06,y+dy,z-.06-.05*(i%3)),.05,26,.045,'leaf',-.6)
def jar(x,y,z,s,m):lathe([(0,0),(.035*s,0),(.06*s,.05*s),(.055*s,.09*s),(.022*s,.13*s),(.032*s,.17*s),(0,.165*s)],(x,y,z),m,28)
def frame(x,y,z,w,h,s=1):
    box(x,y-w/2,z,x+.02*s,y+w/2,z+h,'walnutw',.002);box(x+.02*s,y-w/2+.02,z+.02,x+.022*s,y+w/2-.02,z+h-.02,'canvas',0);box(x+.022*s,y-w*.16,z+h*.3,x+.023*s,y+w*.16,z+h*.7,'ochre',0)
def shelf(x0,x1,ya,yb,z):
    box(x0,ya,z,x1,yb,z+.035,'walnutw',.003);d=x0 if abs(x0-X(301))<.1 else x1;q=.03 if d==x0 else -.03
    box(d+q,ya+.03,z-.006,d+q*1.5,yb-.03,z-.001,'led',0);LIGHTS.append(('strip',d+q*1.6,(ya+yb)/2,z-.012,yb-ya-.06,.03,13*(yb-ya),(1,.76,.48),(0,0,pi/2)))
def tv_wall(xw):
    keep=dict(REMAP);REMAP.clear();yc=Y(522);x0,x1=xw+.05,xw+.44;a,b=yc-.95,yc+.95
    box(x0,a,.16,x1,b,.56,'walnutw',.006);w=(b-a)/4
    for i in range(4):
        box(x1,a+i*w+.004,.175,x1+.014,a+(i+1)*w-.004,.545,'walnutw',.002);box(x1+.012,a+(i+.5)*w-.07,.50,x1+.017,a+(i+.5)*w+.07,.515,'black',.001)
    for x in(x0+.04,x1-.04):
        for y in(a+.08,b-.08):tube([(x,y,0),(x,y,.17)],.011,'black',10)
    COL.append((xw,a,x1+.02,b,'loose'));box(xw+.17,yc-.38,.56,xw+.27,yc+.38,.62,'black',.012,3)
    y=b-.17;lathe([(0,0),(.065,0),(.065,.012),(.012,.02),(.012,.24),(0,.24)],(xw+.24,y,.56),'dome',24);lathe([(.0,.36),(.07,.345),(.12,.29),(.13,.23),(.122,.23),(.11,.28),(.06,.33),(0,.345)],(xw+.24,y,.56),'dome',32);lathe([(0,0),(.03,.02),(.03,.06),(0,.08)],(xw+.24,y,.79),'lampshade',16);LIGHTS.append(('point',xw+.24,y,.78,.03,0,5,(1,.72,.42),0))
    lathe([(0,0),(.05,0),(.11,.06),(.12,.09),(.11,.085),(.04,.02),(0,.02)],(xw+.25,a+.22,.56),'walnutw',30)
    shelf(xw+.035,xw+.27,yc-.80,yc+.80,1.84);z=1.875;trail(xw+.17,yc+.62,z,1.1);frame(xw+.06,yc+.18,z,.30,.40);jar(xw+.16,yc-.18,z,1.1,'stone');jar(xw+.15,yc-.46,z,1.4,'dome')
    tx,ty=xw+.33,Y(692);lathe([(0,0),(.12,0),(.19,.12),(.2,.26),(.15,.36),(.13,.36),(.13,.32),(0,.32)],(tx,ty,0),'pot',36);tube([(tx,ty,.3),(tx+.02,ty+.01,.7),(tx,ty-.02,1.1)],.013,'stem',8)
    for i in range(6):
        t=i*1.05;e=(tx+.17*math.cos(t),ty+.2*math.sin(t),1.32+.1*(i%3));tube([(tx,ty-.01,.95+.03*i),e],.006,'stem',6);foliage(e,.16,75,.065,'leaf',.3)
    COL.append((tx-.18,ty-.18,tx+.18,ty+.18,'loose'));REMAP.update(keep)
def wallpiece(p,x,s,c0,c1,mat,b=.002,**k):
    to=Matrix(((0,0,s,x),(s,0,0,0),(0,1,0,0),(0,0,0,1)));add(prismbm([(s*a,c) for a,c in p],c0,c1,b),mat,rot=to,**k)
def movie_drawers(xw):
    keep=dict(REMAP);REMAP.clear();yc=7.50;x0,x1=xw+.09,xw+.47;a,b=yc-1.067,yc+1.067
    box(x0,a+.03,0,x1-.05,b-.03,.07,'black',.002);box(x0,a,.07,x1,b,.50,'walnutw',.006);w=(b-a)/4
    for i in range(4):box(x1,a+i*w+.004,.085,x1+.014,a+(i+1)*w-.004,.488,'walnutw',.002)
    COL.append((xw,a,x1+.02,b,'loose'))
    jar(xw+.28,yc+.80,.50,1.5,'pot');prism(rr(xw+.17,yc-.88,xw+.41,yc-.58,.004),.50,.53,'book',.002);prism(rr(xw+.19,yc-.86,xw+.39,yc-.61,.004),.53,.555,'canvas',.002)
    tx,ty=xw+.32,8.87;lathe([(0,0),(.145,0),(.175,.05),(.18,.40),(.165,.40),(.16,.35),(0,.35)],(tx,ty,0),'dome',36)
    tube([(tx,ty,.33),(tx+.025,ty-.01,.75),(tx-.01,ty-.02,1.15),(tx+.01,ty-.03,1.5)],.014,'stem',8);tube([(tx+.02,ty-.01,.8),(tx+.08,ty-.05,1.15),(tx+.11,ty-.09,1.5)],.009,'stem',7)
    for i in range(11):
        t=i*2.4;r=.10+.13*((i*5)%7)/6;e=(tx+.03+r*math.cos(t),ty-.07+r*.8*math.sin(t),1.32+.075*i);tube([(tx,ty-.02,1.0+.045*i),e],.005,'stem',6);foliage(e,.17,95,.05,'leaf',.35)
    COL.append((tx-.2,ty-.2,tx+.2,ty+.2,'loose'))
    gx,gy=xw+.63,8.80;lathe([(0,0),(.055,0),(.055,.12),(0,.12)],(gx,gy,0),'darkwood',24);lathe([(0,.12),(.075,.13),(.095,.17),(.09,.22),(.06,.255),(0,.265)],(gx,gy,0),'lampshade',28);LIGHTS.append(('point',gx,gy,.34,.08,0,6,(1,.72,.42),0));COL.append((gx-.09,gy-.09,gx+.09,gy+.09,'loose'));REMAP.update(keep)
def sectional(xb):
    m='olive';y0,y1=6.50,8.74;f=xb-.94;t=xb-1.50;c=y1-.88
    prism(rr(f+.03,y0+.03,xb-.02,y1-.02,.06),.016,.07,'black',0);prism(rr(t+.05,c+.04,xb-.02,y1-.03,.06),.016,.07,'black',0)
    soft(f+.02,y0+.02,.06,xb-.01,y1-.01,.29,m,.06,.004,8);soft(t,c,.06,f+.1,y1-.01,.29,m,.07,.004,8)
    a0,a1=y0+.24,c+.005;mid=(a0+a1)/2
    for p,q in((a0,mid-.004),(mid+.004,a1-.004)):soft(f,p,.285,xb-.22,q,.465,m,.065,.007,10)
    soft(t-.01,c,.285,xb-.22,y1-.20,.465,m,.07,.008,12)
    soft(xb-.27,y0+.03,.20,xb,y1,.72,m,.10,.008,12);soft(f+.18,y1-.23,.20,xb-.02,y1,.66,m,.095,.008,10);soft(f-.02,y0,.06,xb,y0+.25,.60,m,.095,.008,10)
    for p,q in((a0+.02,mid-.01),(mid+.01,a1)):soft(xb-.42,p,.44,xb-.22,q,.80,m,.085,.012,10)
    for x,y,k,s,yw,ti in((xb-.50,y1-.40,'creamb',.45,-.40,.28),(xb-.70,y1-.51,'umber',.37,-.26,.36),(xb-.55,a1-.38,'creamb',.46,-1.42,.30)):cushion((x,y,.455),s,s,.18,k,yaw=yw,tilt=ti)
    bm=bmesh.new();pth=[(y0+.60,.476),(y0+.42,.478),(y0+.285,.485),(y0+.262,.53),(y0+.245,.588),(y0+.20,.612),(y0+.12,.616),(y0+.045,.606),(y0-.004,.56),(y0-.014,.45),(y0-.018,.33),(y0-.022,.21)];n=22;u0,u1=f+.12,f+.60;rows=[]
    for i,(y,z) in enumerate(pth):
        k=i/(len(pth)-1);rows.append([bm.verts.new((u0+(u1-u0)*j/n+.05*k,y-(.012*(1+math.sin(j*1.35)) if i>7 else 0),z+(.006*(1+math.sin(j*1.35+k*3)) if i<8 else .012*math.sin(j*.5)))) for j in range(n+1)])
    for a,b in zip(rows,rows[1:]):
        for j in range(n):bm.faces.new((a[j],a[j+1],b[j+1],b[j]))
    if sum(q.normal.z for q in bm.faces)==0:bm.normal_update()
    if sum(q.normal.z for q in bm.faces)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    add(bm,'throw',smooth=80)
    for j in range(n+1):x=u0+(u1-u0)*j/n+.05;y=y0-.022-.012*(1+math.sin(j*1.35));z=.21+.012*math.sin(j*.5);tube([(x,y,z+.01),(x+random.uniform(-.008,.008),y-.004,z-.07)],.0035,'throw',5)
    COL.append((f,y0,xb,y1,'loose'));COL.append((t,c,xb,y1,'loose'))
    x,y=xb-.24,y1+.16;cyl(x,y,0,.02,.12,'black',28);tube([(x,y,.02),(x,y,1.42)]+[(x-.10+.10*math.cos(q),y,1.42+.10*math.sin(q)) for q in(.4,.8,1.2,1.57)]+[(x-.10,y,1.50)],.009,'black',10)
    lathe([(0,.17),(.06,.165),(.13,.12),(.165,.05),(.17,0),(.16,0),(.12,.10),(0,.15)],(x-.10,y-.05,1.33),'lampshade',32);LIGHTS.append(('point',x-.10,y-.05,1.30,.07,0,11,(1,.74,.46),0))
def pebble(cx,cy,rx,ry,e=2.5,k=.06,ph=.6,n=52):
    p=[]
    for i in range(n):
        t=2*pi*i/n;c,s=math.cos(t),math.sin(t);r=1+k*math.sin(2*t+ph)+k*.6*math.cos(3*t+ph);p.append((cx+rx*r*math.copysign(abs(c)**(2/e),c),cy+ry*r*math.copysign(abs(s)**(2/e),s)))
    return p
def coffee_walnut(cx,cy):
    prism(pebble(cx,cy,.335,.54),.345,.40,'darkwood',.018,4);prism(pebble(cx,cy+.03,.20,.31),.016,.35,'darkwood',.02,3)
    COL.append((cx-.36,cy-.56,cx+.36,cy+.56,'loose'));lathe([(0,0),(.05,0),(.09,.06),(.092,.11),(.06,.165),(.052,.19),(.044,.19),(0,.15)],(cx+.02,cy+.22,.40),'dome',30);branch(cx+.02,cy+.22,.57,.24,10,.17,.038,46);florets((cx+.02,cy+.22,.74),.15,34,.016,'creamb',.6)
    prism(rr(cx-.19,cy-.12,cx+.03,cy+.10,.004),.40,.424,'book',.002);prism(rr(cx-.17,cy-.10,cx+.02,cy+.09,.004),.424,.444,'greyfab',.002);lathe([(0,0),(.035,0),(.07,.035),(.076,.055),(.068,.053),(.03,.014),(0,.012)],(cx+.06,cy-.26,.40),'walnutw',28)
def artwork(x,y,z,w,h,shapes):
    q=lambda a,b,c,d,r=.002:rr(a,b,c,d,r,2);wallpiece(q(y-w/2,z,y+w/2,z+h),x,-1,0,.022,'walnutw');wallpiece(q(y-w/2+.016,z+.016,y+w/2-.016,z+h-.016),x,-1,.022,.0232,'canvas',0)
    for i,(u,v,rx,ry,m,ph) in enumerate(shapes):wallpiece(pebble(y+u*w,z+v*h,rx*w,ry*h,2.2,.09,ph,36),x,-1,.0232,.0240+.0006*i,m,0)
def projector_shelf(xs):
    yc,z=7.50,1.62;box(xs-.34,yc-.95,z,xs-.001,yc+.95,z+.04,'walnutw',.004)
    box(xs-.05,yc-.90,z-.006,xs-.035,yc+.90,z-.001,'led',0);LIGHTS.append(('strip',xs-.052,yc,z-.012,1.8,.03,18,(1,.76,.48),(0,0,pi/2)))
    x,z=xs-.17,z+.04
    for a in(-.12,.12):
        for b in(-.08,.08):cyl(x+b,yc+a,z,z+.015,.014,'black',12)
    box(x-.13,yc-.17,z+.012,x+.13,yc+.17,z+.132,'white',.03,4)
    face=Matrix.Rotation(-pi/2,4,'Y');lathe([(0,0),(.05,0),(.055,.012),(.043,.016),(.040,.006),(0,.004)],(0,0,0),'black',36,rot=Matrix.Translation((x-.128,yc-.06,z+.072))@face);lathe([(0,0),(.036,0),(.03,.010),(0,.014)],(0,0,0),'blackgloss',36,rot=Matrix.Translation((x-.130,yc-.06,z+.072))@face)
    for i in range(6):box(x-.02+i*.014,yc-.1705,z+.04,x-.013+i*.014,yc-.169,z+.105,'black',0)
    jar(xs-.17,yc+.74,z,1.5,'pot');y=yc+.36
    for i,(t,h,m) in enumerate(((.026,.21,'umber'),(.032,.19,'book'),(.022,.22,'olive'),(.03,.20,'canvas'),(.026,.18,'darkwood'),(.03,.215,'book'))):box(xs-.24,y,z,xs-.10,y+t,z+h,m,.002);y+=t+.002
    keep=random.getstate();trail(xs-.16,yc-.72,z,1.2);random.setstate(keep)
def entry_unit(xf):
    y0,y1=1.84,3.36;d=xf+.34;h=.82;m='smokedoak';box(xf+.02,y0+.05,0,d-.05,y1-.05,.10,'black',.002);box(xf,y0,.10,d-.018,y1,h-.022,m,.004);w=(y1-y0-.02)/4
    for i in range(4):box(d-.017,y0+.01+i*w+.002,.112,d,y0+.01+(i+1)*w-.002,h-.026,m,.0015,1)
    box(xf,y0,h-.022,d+.002,y1,h,m,.002);COL.append((xf-.1,y0,d,y1,'loose'))
    a,b,z0,z1=2.08,3.18,1.00,2.02;p=rr(a,z0,b,z1,.15,12);q=rr(a-.014,z0-.014,b+.014,z1+.014,.164,12)
    wallpiece(q,xf,1,0,.026,'black',.003);wallpiece(p,xf,1,.026,.030,'mirror',0,smooth=0)
    x=xf+.17;L=y0+.22
    lathe([(0,0),(.075,0),(.075,.012),(.01,.018),(.01,.30),(0,.30)],(x,L,h),'gold',28);lathe([(0,.43),(.05,.425),(.10,.39),(.13,.33),(.135,.29),(.127,.29),(.095,.375),(0,.41)],(x,L,h),'cream',36);lathe([(0,.30),(.025,.31),(.03,.345),(0,.37)],(x,L,h),'lampshade',16);LIGHTS.append(('point',x,L,h+.285,.04,0,7,(1,.74,.46),0))
    lathe([(0,0),(.036,0),(.036,.085),(0,.02)],(x+.03,L+.25,h),'amberd',22);lathe([(0,0),(.028,0),(.028,.045),(0,.045)],(x+.03,L+.25,h+.004),'lampshade',16)
    k=L+.53;lathe([(0,0),(.045,0),(.095,.04),(.112,.062),(.103,.062),(.05,.016),(0,.014)],(x,k,h),'walnutw',34)
    for i in range(5):t=i*1.3;lathe([(.028*math.sin(pi*j/8),-.028*math.cos(pi*j/8)) for j in range(9)],(x+.045*math.cos(t),k+.045*math.sin(t),h+.055),'umber' if i%2 else 'taupe',14)
    k=L+.86;prism(rr(x-.10,k-.13,x+.09,k+.13,.004),h,h+.026,'book',.002);prism(rr(x-.09,k-.12,x+.08,k+.12,.004),h+.026,h+.050,'canvas',.002);box(x-.06,k-.085,h+.05,x+.05,k+.085,h+.075,'walnutw',.004)
    k=y1-.17;lathe([(0,0),(.05,0),(.052,.27),(.046,.27),(.044,.02),(0,.015)],(x-.02,k,h),'amberd',28);branch(x+.01,k-.01,h+.22,.34,8,.15,.05,30)
def coffee(cx,cy):
    prism(rr(cx-.31,cy-.60,cx+.31,cy+.60,.30,16),.35,.42,'stone',.025,4)
    for s in(-1,1):prism(rr(cx-.20,cy+s*.30-.11,cx+.20,cy+s*.30+.11,.10,10),.016,.36,'stone',.012,3)
    COL.append((cx-.33,cy-.62,cx+.33,cy+.62,'loose'));lathe([(0,0),(.05,0),(.095,.07),(.085,.14),(.045,.18),(.05,.2),(.04,.2),(0,.16)],(cx-.02,cy+.27,.42),'pot',30);branch(cx-.02,cy+.27,.60,.24,8,.17,.05,34)
    prism(rr(cx-.15,cy-.33,cx+.13,cy-.12,.004),.42,.445,'book',.002);prism(rr(cx-.13,cy-.31,cx+.12,cy-.13,.004),.445,.467,'darkwood',.002);jar(cx,cy-.22,.467,.8,'dome');lathe([(0,0),(.035,0),(.035,.07),(0,.07)],(cx+.12,cy+.03,.42),'ceramic',20)
def seatframe(x,y,rz):
    q=Matrix.Translation((x,y,0))@Matrix.Rotation(rz,4,'Z');return q,lambda pts:[tuple((q@Vector((a,b,0))).xy) for a,b in pts],lambda a,b,c:tuple(q@Vector((a,b,c)))
def armchair_b(x,y,rz):
    q,T,V=seatframe(x,y,rz);prism(T(rr(-.235,.04,.235,.50,.09)),.425,.485,'bluegrey',.022,4,smooth=70)
    arc=[(.21*math.sin(t),.085-.085*math.cos(t)) for t in[-1.1+2.2*i/14 for i in range(15)]];sweep(T(arc),lambda t:ov(.036,.61,.61+.25*(1-abs(2*t-1)**4*.35),.017,4),'bluegrey',smooth=80)
    for s in(-1,1):
        tube([V(s*.275,.50,0),V(s*.262,.455,.44),V(s*.262,.43,.64)],.016,'walnutw',10);tube([V(s*.245,-.06,0),V(s*.215,.03,.44),V(s*.20,.03,.70)],.015,'walnutw',10);tube([V(s*.255,.45,.42),V(s*.215,.03,.42)],.012,'walnutw',8)
    tube([V(.262,.44,.645),V(.27,.36,.665),V(.27,.2,.67),V(.245,.06,.68),V(.15,-.025,.69),V(0,-.05,.695),V(-.15,-.025,.69),V(-.245,.06,.68),V(-.27,.2,.67),V(-.27,.36,.665),V(-.262,.44,.645)],.017,'walnutw',10)
    tube([V(-.25,.45,.42),V(.25,.45,.42)],.012,'walnutw',8)
def chair_c(x,y,rz):
    q,T,V=seatframe(x,y,rz);prism(T(rr(-.24,.03,.24,.50,.19,12)),.415,.49,'creamb',.034,5,smooth=70)
    arc=[(.25*math.sin(t),.12-.14*math.cos(t)) for t in[-1.15+2.3*i/16 for i in range(17)]];sweep(T(arc),lambda t:ov(.055*min(1,.55+min(t,1-t)*8),.57,.84-.07*abs(2*t-1)**2,.027*min(1,.55+min(t,1-t)*8),5),'creamb',smooth=80)
    for s in(-1,1):tube([V(s*.21,-.07,0),V(s*.195,0,.42),V(s*.19,.0,.72)],.011,'black',8);tube([V(s*.225,.50,0),V(s*.18,.42,.43)],.011,'black',8)
def around(cx,cy,R,f):
    for i in range(4):t=pi/4+i*pi/2;d=R+.28;f(cx+d*math.cos(t),cy+d*math.sin(t),t+pi/2+random.uniform(-.06,.06))
    COL.append((cx-.82,cy-.82,cx+.82,cy+.82,'loose'))
def dining_b(cx,cy):
    R=.60;lathe([(0,.715),(R-.012,.715),(R,.725),(R,.738),(R-.008,.746),(0,.746)],(cx,cy,0),'walnutw',72);lathe([(.50,.63),(.545,.63),(.545,.716),(.50,.716)],(cx,cy,0),'walnutw',64)
    for i in range(4):t=i*pi/2;x,y=cx+.525*math.cos(t),cy+.525*math.sin(t);lathe([(0,0),(.019,0),(.03,.62),(.03,.735),(0,.735)],(x,y,0),'walnutw',18)
    around(cx,cy,R,armchair_b);z=.746
    pf=[(.045,0),(.06,.03),(.085,.09),(.088,.13),(.07,.18),(.045,.215),(.055,.235)]
    for i in range(len(pf)-1):lathe([(0,pf[i][1]),pf[i],pf[i+1],(0,pf[i+1][1])],(cx+.03,cy+.05,z),'redglaze' if i%2 else 'ceramic',32)
    branch(cx+.03,cy+.05,z+.2,.42,9,.28,.045,30);jar(cx-.17,cy-.1,z,1.0,'stone');jar(cx-.05,cy-.22,z,.8,'walnutw')
    zc=2.85;lathe([(0,0),(.055,0),(.055,-.03),(0,-.03)],(cx,cy,zc),'white',24);tube([(cx,cy,zc),(cx,cy,1.95)],.003,'black',6)
    lathe([(.03,.14),(.11,.13),(.22,.09),(.30,.03),(.325,-.015),(.30,-.055),(.22,-.10),(.11,-.13),(.03,-.135)],(cx,cy,1.80),'paper',64,ribs=.012);cyl(cx,cy,1.60,1.665,.009,'redglaze',12);LIGHTS.append(('point',cx,cy,1.56,.05,0,22,(1,.82,.60),0));LIGHTS.append(('spot',cx,cy,2.3,.05,2.2,5,(1,.84,.64),(0,0,0)))
    gx=X(839);ya,yb=Y(1197),Y(846)
    box(gx-.02,ya,0,gx-.001,yb,.10,'clad',.003);box(gx-.028,ya,.98,gx-.001,yb,1.02,'clad',.005);n=4;w=(yb-ya)/n
    for i in range(n):
        a,b=ya+i*w+.07,ya+(i+1)*w-.07
        for e in((a,.18,b,.205),(a,.875,b,.90),(a,.18,a+.025,.90),(b-.025,.18,b,.90)):box(gx-.014,e[0],e[1],gx-.001,e[2],e[3],'clad',.004)
    yc=Y(1035);u,v=yc-.55,yc+.55;z0,z1=1.14,2.28;box(gx-.035,u-.02,z0-.02,gx-.001,v+.02,z1+.02,'walnutw',.003);box(gx-.037,u,z0,gx-.034,v,z1,'art',0,smooth=0)
    down(X(790),yc,2.5,9);COL.append((gx-.05,ya,gx,yb,'loose'))
def dining_c(cx,cy):
    R=.60;lathe([(0,.70),(R-.02,.70),(R,.715),(R,.735),(R-.01,.745),(0,.745)],(cx,cy,0),'darkwood',72);lathe([(0,0),(.25,0),(.25,.70),(0,.70)],(cx,cy,0),'darkwood',56,ribs=.03)
    around(cx,cy,R,chair_c);lathe([(0,0),(.05,0),(.1,.07),(.09,.15),(.05,.19),(.055,.21),(0,.17)],(cx,cy,.745),'pot',30);branch(cx,cy,.93,.34,8,.22,.05,32)
    zc=2.85;lathe([(0,0),(.06,0),(.06,-.03),(0,-.03)],(cx,cy,zc),'black',24);tube([(cx,cy,zc),(cx,cy,1.98)],.003,'black',6)
    lathe([(.02,.19),(.07,.17),(.20,.09),(.30,.0),(.295,-.004),(.19,.08),(.06,.155),(.02,.17)],(cx,cy,1.80),'dome',48);lathe([(.29,.002),(.188,.078),(.06,.153),(.0,.16)],(cx,cy,1.797),'gold',48,flip=True);bulb(cx,cy,1.88,.045);LIGHTS.append(('point',cx,cy,1.80,.05,0,22,(1,.77,.50),0))
    gx=X(839);ya,yb=Y(1068),Y(872)
    for z in(1.30,1.76):shelf(gx-.22,gx-.001,ya,yb,z)
    z=1.335;L=yb-ya;x=gx-.12
    trail(x,ya+.18,z,1.1);jar(x,ya+.46,z,1.3,'stone');jar(x,ya+.62,z,1,'dome');frame(gx-.05,ya+.98,z,.26,.34,-1);jar(x,yb-.2,z,1.4,'pot')
    z=1.795;frame(gx-.05,ya+.3,z,.34,.44,-1);jar(x,ya+.62,z,1.5,'pot');trail(x,ya+.95,z,1.2);jar(x,yb-.2,z,1.1,'dome');COL.append((gx-.23,ya,gx,yb,'loose'))
BAR=(683,839,1117,1198)
def bar_table():
    x0,x1,y1,y0=X(BAR[0]),X(BAR[1])-.002,Y(BAR[2]),Y(BAR[3]);box(x0,y0,.86,x1,y1,.9,'marble',.005,2);bx0,bx1,by1=x0+.03,x1,y0+.37
    box(bx0,y0+.035,.09,bx1,by1,.86,'wcab',.003);n=12;w=(bx1-bx0)/n
    for i in range(1,n):box(bx0+i*w-.002,by1-.001,.09,bx0+i*w+.002,by1+.0015,.86,'black',0)
    box(bx0+.02,y0+.08,0,bx1,by1-.01,.09,'black',0);COL.append((x0,y0,x1,y1,'loose'))
    xm=bx0+.64
    for a,b in((.095,.47),(.475,.855)):box(bx0+.002,y0+.015,a,xm-.002,y0+.035,b,'wcab',.0015,1);box((bx0+xm)/2-.10,y0-.005,b-.075,(bx0+xm)/2+.10,y0+.005,b-.063,'gold',.002)
    box(xm+.002,y0+.015,.095,bx1-.002,y0+.035,.44,'wcab',.0015,1);box((xm+bx1)/2-.09,y0-.005,.365,(xm+bx1)/2+.09,y0+.005,.377,'gold',.002)
    box(xm+.004,y0+.012,.46,bx1-.006,y0+.036,.84,'steel',.004);box(xm+.03,y0+.008,.50,bx1-.13,y0+.013,.80,'blackgloss',.002);box(bx1-.115,y0+.008,.50,bx1-.02,y0+.013,.80,'black',.002);box(bx1-.105,y0+.005,.74,bx1-.03,y0+.009,.775,'screen',0);box(bx1-.14,y0-.01,.52,bx1-.125,y0+.003,.78,'steel',.003)
    for i in range(2):
        x=x0+.31+.57*i;q,T,V=seatframe(x,y1+.20,pi);prism(T(rr(-.21,-.02,.21,.36,.15,10)),.60,.665,'beige',.028,5,smooth=70)
        arc=[(.225*math.sin(t),.12-.16*math.cos(t)) for t in[-1.2+2.4*k/16 for k in range(17)]];sweep(T(arc),lambda t:ov(.05*min(1,.55+min(t,1-t)*8),.76,.95-.05*abs(2*t-1)**2,.024*min(1,.55+min(t,1-t)*8),5),'beige',smooth=80)
        out=[(.262*math.sin(t),.115-.20*math.cos(t)) for t in[-1.25+2.5*k/16 for k in range(17)]];tube([V(a,b,.80) for a,b in out],.012,'walnutw',10)
        F=[]
        for s in(-1,1):tube([V(s*.215,-.09,0),V(s*.19,-.02,.6),V(s*.195,-.03,.80)],.015,'walnutw',10);tube([V(s*.215,.40,0),V(s*.18,.33,.61)],.015,'walnutw',10);tube([V(s*.207,-.066,.22),V(s*.205,.376,.22)],.010,'walnutw',8)
        tube([V(-.205,.376,.22),V(.205,.376,.22)],.010,'walnutw',8);tube([V(-.2,-.05,.32),V(.2,-.05,.32)],.010,'walnutw',8);COL.append((x-.23,y1-.05,x+.23,y1+.29,'loose'))
    for f in(.27,.73):
        x=x0+(x1-x0)*f;y=Y(1184);lathe([(0,0),(.05,0),(.05,-.025),(0,-.025)],(x,y,2.5),'black',24);tube([(x,y,2.48),(x,y,1.93)],.003,'black',6)
        lathe([(.0,.23),(.03,.22),(.035,.17),(.07,.15),(.125,.08),(.14,.0),(.134,.0),(.118,.075),(.065,.143),(0,.15)],(x,y,1.70),'dome',36);lathe([(.133,.002),(.117,.074),(.064,.141),(0,.148)],(x,y,1.698),'gold',36,flip=True);bulb(x,y,1.775,.035);LIGHTS.append(('point',x,y,1.71,.04,0,11,(1,.76,.48),0))
    tx,ty=x0+.30,(y0+y1)/2-.02;lathe([(0,0),(.16,0),(.17,.02),(.155,.012),(0,.01)],(tx,ty,.9),'darkwood',36);lathe([(0,0),(.04,0),(.075,.06),(.07,.12),(.04,.15),(0,.13)],(tx-.05,ty+.04,.91),'pot',26);branch(tx-.05,ty+.04,1.03,.22,7,.15,.05,30)
    for dx,dy,h in((.07,.05,.08),(.09,-.04,.055)):lathe([(0,0),(.03,0),(.03,h),(0,h)],(tx+dx,ty+dy,.912),'ceramic',18)
def cleaning_cupboard(a,b,kb,kf):
    box(a,kb+.005,.09,b,kf-.006,2.5,'wcab',.001);box(a,kb+.005,0,b,kf-.05,.09,'black',0)
    for z0,z1,h,l in((.092,1.888,.85,.42),(1.892,2.495,1.93,.19)):
        box(a+.002,kf-.004,z0,b-.002,kf+.016,z1,'wcab',.0015,1);box(b-.05,kf+.031,h,b-.04,kf+.041,h+l,'gold',.002)
def cook_props():
    kb=Y(1499);kf=Y(1405);ya,yb=(1322,1392);x0,x1=X(575),X(800);prism(rr(x0,Y(yb),x1,Y(ya),.01),0,.010,'juteb',.003);prism(rr(x0+.05,Y(yb)+.05,x1-.05,Y(ya)-.05,.005),.010,.012,'jute',0)
    x=X(795);box(x-.14,kb+.012,.9,x+.10,kb+.034,1.24,'walnutw',.006);lathe([(0,0),(.045,0),(.05,.13),(.042,.13),(.04,.02),(0,.02)],(X(828),kb+.16,.9),'ceramic',24)
    for i in range(4):a=i*1.6;tube([(X(828)+.01*math.cos(a),kb+.16+.01*math.sin(a),.93),(X(828)+.035*math.cos(a),kb+.16+.035*math.sin(a),1.17)],.006,'oaklight',8)
    hx,hy=X(727)+.2,(kf+kb)/2;lathe([(0,0),(.10,0),(.112,.02),(.112,.09),(0,.09)],(hx,hy,.944),'ceramic',36);lathe([(0,.115),(.02,.115),(.018,.1),(.10,.094),(.112,.09),(0,.09)],(hx,hy,.944),'ceramic',36)
    lowplant(X(905),Y(1395),.9,1.2)
    if DES=='c':
        x,y=X(893),Y(1278);box(x-.13,y-.10,.9,x+.13,y+.10,.93,'black',.008);box(x+.03,y-.10,.93,x+.13,y+.10,1.21,'black',.01);box(x-.11,y-.10,1.15,x+.13,y+.10,1.23,'steel',.01);lathe([(0,0),(.055,0),(.065,.06),(.05,.12),(.045,.125),(0,.12)],(x-.045,y,.935),'smoke',24)
        x=X(864);box(x-.07,kb+.05,.9,x+.07,kb+.13,.912,'walnutw',.002);box(x-.07,kb+.05,1.0,x+.07,kb+.13,1.01,'walnutw',.002)
        for e in(-.07,.066):box(x+e,kb+.05,.9,x+e+.004,kb+.13,1.12,'walnutw',.001)
        for z in(.912,1.01):
            for k in range(3):cyl(x-.043+.043*k,kb+.09,z,z+.055,.017,('ochre','rust','stem')[k],14);cyl(x-.043+.043*k,kb+.09,z+.055,z+.068,.018,'steel',14)
def door_wall(xw,z1,K=0):
    e=Y(1408);g0,g1,xe,t=X(320)-.05,X(450)+.05,X(514),.014;turn=Matrix(((-1,0,0,0),(0,0,1,e),(0,1,0,0),(0,0,0,1)))
    add(prismbm([(-x,z) for x,z in((xw,K),(g0,K),(g0,2.2),(g1,2.2),(g1,K),(xe,K),(xe,z1),(xw,z1))],0,t,0),'cream',rot=turn)
    for x0,x1 in((xw,g0),(g1,xe)) if K else():box(x0,e,0,x1,e+t,K,'kick',0)
    box(xw,e,2.505,xe,e+t,2.515,'cap',0)
def entry_wall(xw,z1):
    D,R,K=.11,.024,.09;a,b,c,e=Y(703),Y(768),Y(805),Y(1408)
    swell=[(xw,a),(xw+D-.004,a),(xw+D,a-.004)]+[(xw+R+(D-R)*(1+math.cos(pi*i/20))/2,b+(c-b)*i/20) for i in range(21)]+[(xw+R,e),(xw,e)]
    def slim(p0,p1,r0,r1):
        n,s=Y(p0),Y(p1);arc=lambda r,cy,t0,t1:[(xw+D-r+r*math.cos(t0+(t1-t0)*i/8),cy+r*math.sin(t0+(t1-t0)*i/8)) for i in range(9)]
        return [(xw,s)]+arc(r1,s+r1,-pi/2,0)+arc(r0,n-r0,0,pi/2)+[(xw,n)]
    box(xw,Y(706),0,xw+.002,Y(697),z1,'black',0)
    for p in(swell,slim(626,702.2,.05,.004),slim(352,418,.004,.05)):
        prism(p,0,K,'kick',0,smooth=50);prism(p,K,z1,'cream',0,smooth=50);prism(p,2.505,2.515,'cap',0)
    door_wall(xw,z1,K)
    box(xw,Y(626),0,xw+.037,Y(418),K,'kick',.001);COL.append((xw,Y(805),xw+D+.01,Y(352),'loose'))
def loose():
    setgroup('loose');T=.03
    if NEW:REMAP.update(oak='clad',cream='clad',bronze='clad',orange='rust' if DES=='b' else 'taupel',armchair='creamb')
    xw,yn=X(301),Y(323)
    # west feature wall: cream panels around an oak TV niche
    z1=2.88
    def cream(a,b,t,lean=0): 
        ys=sorted((Y(a),Y(b)));p=[(x+lean*(y<ys[0]+.06),y) for x,y in rr(xw-.1,ys[0],xw+t,ys[1],.05)];box(xw,ys[0],0,xw+.002,ys[1],z1,'bronze',0);prism([(max(x,xw),y) for x,y in p],.0,z1,'cream',0,smooth=50)
    for a_,b_ in(() if DES=='a' else ((352,418),(626,700),(703,900),(903,1100),(1103,1330))):box(xw,Y(b_),2.505,xw+.085,Y(a_),2.515,'cap',0)
    if DES=='c':cream(352,1416,.09,.007);door_wall(xw,z1);box(xw,Y(1408),2.505,xw+.085,Y(1330),2.515,'cap',0)
    elif DES=='a':entry_wall(xw,z1)
    else:cream(352,418,.09);cream(626,700,.09);cream(703,900,.09);cream(903,1100,.09);cream(1103,1330,.09)
    if DES!='c':box(xw,Y(626),0,xw+.035,Y(418),z1,'oak',.002)
    COL.append((xw,Y(1330),xw+.1,Y(352),'loose'))
    if NEW:(movie_drawers if DES=='c' else tv_wall)(xw)
    y0,y1=Y(700),Y(352)
    if not NEW:
     p=rr(xw-.1,y0,xw+.36,y1,.12);prism([(max(x,xw+.03),y) for x,y in p],.42,.47,'marble',.006);prism([(max(x,xw+.03),y) for x,y in rr(xw-.1,y0+.02,xw+.34,y1-.02,.1)],.27,.418,'bronze',.004);
    for i in range(0 if NEW else 3):a=y0+.14+(y1-y0-.28)*i/3;box(xw+.335,a+.01,.285,xw+.345,a+(y1-y0-.28)/3-.01,.405,'cream',.002)
    if not NEW:COL.append((xw,y0,xw+.37,y1,'loose'))
    yc=Y(522)
    if DES!='c':box(xw+.035,yc-.4,.85,xw+.06,yc+.4,1.45,'black',.004);box(xw+.06,yc-.62,.78,xw+.085,yc+.62,1.49,'black',.006);box(xw+.085,yc-.612,.79,xw+.087,yc+.612,1.482,'screen',0,smooth=0)
    if not NEW:box(xw+.17,Y(436)-.05,.47,xw+.27,Y(436)+.05,.72,'cream',.012,3);lathe([(0,.12),(.03,.1),(.035,.05),(.02,0)],(xw+.22,Y(436),.72),'gold',18)
    # oak cladding, wrapping the corner into the corridor
    xs=X(719);yk=Y(701);R=.10
    pth=[(xs,Y(352)-(Y(352)-(yk+R-.0))*i/12) for i in range(13)];pth=[(xs-.035,y) for _,y in pth]
    arc=[(xs-.035+R-R*math.cos(t),yk-.035+R-R*math.sin(t)) for t in[pi/2*i/10 for i in range(11)]]
    end=[(xs-.035+R+(X(925)-xs+.035-R)*i/6,yk-.035) for i in range(1,7)]
    def clad(a,b): 
        pts=[a,b] if isinstance(a[0],float) else a
        sweep(pts,lambda t:[(0,0),(0,zt),(-.03,zt),(-.03,0)],'oak',smooth=30)
    yy=[Y(352),Y(352)-.62,Y(352)-1.24,Y(352)-1.86,yk-.035+R+.22];zt=2.85
    for a,b in zip(yy,yy[1:]):
        if a-b>.05:clad((xs-.035,a-.002),(xs-.035,b+.002))
    clad([(xs-.035,yy[-1]-.002)]+arc+[(arc[-1][0]+.2,yk-.035)],None)
    xx=[arc[-1][0]+.2,arc[-1][0]+.8,X(925)]
    for a,b in zip(xx,xx[1:]):clad((a+.002,yk-.035),(b-.002,yk-.035))
    box(xs-.02,Y(352),0,xs-.001,yk+.1,zt,'black',0);box(xs+.1,yk-.02,0,X(925),yk-.001,zt,'black',0)
    COL.append((xs-.04,yk-.04,X(925),Y(352),'loose'))
    switch(X(752),yk-.035,1.2,0,-1,.15)
    # living curtains
    yq=yn-.16
    if DES=='c':REMAP['curtain']='curtainl'
    ys=yn-.07
    if DES=='c':yq=yn-.18;ys=yn-.105;REMAP['curtain']='curtaind';curtain(X(366),X(396),yn-.045,.01,2.99,'curtain',.028);curtain(X(464),X(508),yn-.045,.01,2.99,'curtain',.028);REMAP['curtain']='curtainl'
    curtain(X(301)+.02,X(352),yq,.01,2.99,'curtain',.05);curtain(X(606),X(716)-.02,yq,.01,2.99,'curtain',.05)
    curtain(X(340),X(388),ys,.01,2.99,'sheer',.022,.075);curtain(X(478),X(625),ys,.01,2.99,'sheer',.022,.075)
    COL.append((X(301),yq-.06,X(375),yq+.1,'loose'));COL.append((X(490),yq-.0,X(719),yq+.1,'loose'))
    REMAP.pop('curtain',None)
    # rug
    x0,x1,y0,y1=X(395),X(700),Y(745),Y(372);
    if DES=='c':prism(pebble(1.93,7.42,1.16,1.22,3.2,.035),0,.018,'rugc',.007,2);REMAP.clear();sectional(xs-.045);projector_shelf(xs-.036);coffee_walnut(1.50,7.16);entry_unit(xw+.092)
    else:prism(rr(x0,y0,x1,y1,.03 if NEW else .28,14),0,.016,'jute' if NEW else 'rugl',.006,2)
    if DES!='c':
     # sofa facing west
     sc=(X(655),Y(535));w=1.78
     def at(bm,m,**k):return add(bm,m,rot=Matrix.Translation((sc[0]+.42,sc[1],.0))@Matrix.Rotation(pi/2,4,'Z'),**k)
     pth=uarc(w-.2,.72,.36,14)
     q=Matrix.Translation((sc[0]+.40,sc[1],0))@Matrix.Rotation(pi/2,4,'Z')
     pq=[tuple((q@Vector((x,y,0))).xy) for x,y in pth]
     def pf(t):
         e=min(t,1-t);h=.60+.11*min(1,max(0,(e-.12)/.2))**1.0;c=min(1,.55+e*9);z0=.05
         return ov(.21*c,z0+(1-c)*.12,h-(1-c)*.12,.095*c,6)
     sweep(pq,pf,'sofa',smooth=80)
     p=[tuple((q@Vector((x,y,0))).xy) for x,y in rr(-w/2+.12,.05,w/2-.12,.80,.2)]
     prism(p,.06,.30,'sofa',.03,3);prism(p,.305,.455,'sofa',.055,5,smooth=70);prism([( (a-sc[0])*.92+sc[0],(b-sc[1])*.94+sc[1]) for a,b in p],0.016,.06,'black',0)
     COL.append((sc[0]-.42,sc[1]-w/2,sc[0]+.5,sc[1]+w/2,'loose'))
     for dy,dx,m,s,yw,ti in((.60,.13,'orange',.46,-1.25,.28),(.42,-.03,'taupe',.42,-1.5,.3),(-.24,.10,'taupel',.40,-1.75,.3),(-.36,-.02,'taupe',.40,-1.95,.35),(-.62,.06,'orange',.43,-2.1,.3)):
         cushion((sc[0]+dx,sc[1]+dy,.45),s,s,.17,m,yaw=yw+pi,tilt=-ti)
     # armchair
     ac=(X(455)+.42,Y(385)-.02);q=Matrix.Translation((ac[0],ac[1]+.36,0))@Matrix.Rotation(pi-.25,4,'Z')
     def Tq(pts):return [tuple((q@Vector((x,y,0))).xy) for x,y in pts]
     sweep(Tq(uarc(.66,.52,.32,12)),lambda t:ov(.13*min(1,.6+min(t,1-t)*8),.12,.60+.10*min(1,min(t,1-t)/.3),.06*min(1,.6+min(t,1-t)*8),5),'armchair',smooth=80)
     prism(Tq(rr(-.30,.03,.30,.62,.2)),.12,.28,'armchair',.03,3);prism(Tq(rr(-.29,.05,.29,.63,.2)),.285,.43,'armchair',.05,5,smooth=70);prism(Tq(rr(-.24,.08,.24,.55,.2)),.016,.12,'black',.004)
     c=q@Vector((0,.13,.42));cushion(tuple(c),.42,.40,.15,'greyfab',yaw=pi-.25+pi,tilt=-.25);COL.append((ac[0]-.36,ac[1]-.3,ac[0]+.36,ac[1]+.36,'loose'))
     # side table
     sx,sy=X(608),Y(395);cyl(sx,sy,.016,.40,.17,'darkwood',36);lathe([(0,0),(.19,0),(.195,.01),(.19,.022),(0,.022)],(sx,sy,.40),'marble',36)
     for i in range(3):lathe([(.0,-.012),(.03,-.01),(.034,0),(.03,.01),(0,.012)],(sx-.03+.03*i,sy+.02*(i%2),.437+.022*i),'steel',14)
     COL.append((sx-.2,sy-.2,sx+.2,sy+.2,'loose'))
     # floor lamp
     lx,ly=X(690),Y(372);cyl(lx,ly,.0,.02,.13,'black',28);cyl(lx,ly,.02,1.32,.011,'black',12)
     lathe([(.0,1.33),(.055,1.33),(.045,1.44),(.06,1.56),(.0,1.56)],(lx,ly,0),'lampshade',26);lathe([(.03,1.31),(.12,1.36),(.135,1.44),(.12,1.54),(.09,1.58)],(lx,ly,0),'smoke',28)
     LIGHTS.append(('point',lx,ly,1.45,.06,0,9,(1,.74,.46),0))
    if DES=='b':REMAP.clear();coffee(X(520),Y(560))
    elif DES=='a':
        # two-lobe coffee table
        cx,cy=X(520),Y(560)
        def lobe(cx,cy,rx,ry,a,n=44):return [(cx+rx*(1+.08*math.cos(3*t+a))*math.cos(t),cy+ry*(1+.08*math.cos(3*t+a))*math.sin(t)) for t in[2*pi*i/n for i in range(n)]]
        prism(lobe(cx+.12,cy-.16,.36,.31,.4),.40,.435,'marble',.012,3);prism(lobe(cx-.13,cy+.24,.34,.34,2),.345,.38,'marble',.012,3)
        def legs(cx,cy,r,h,angs):
            for a in angs:
                pt=[(cx+r*math.cos(a+u),cy+r*math.sin(a+u)) for u in[-.62+1.24*i/10 for i in range(11)]];sweep(pt,lambda t:ov(.045,.016,h,.02,3),'darkwood',smooth=60)
        legs(cx+.12,cy-.16,.255,.40,(-2.4,.3,-.9));legs(cx-.13,cy+.24,.25,.345,(2.2,.8,3.6))
        COL.append((cx-.45,cy-.48,cx+.46,cy+.56,'loose'))
        prism(rr(cx-.33,cy+.14,cx+.02,cy+.42,.02),.38,.392,'cream',.003);prism(rr(cx-.27,cy+.18,cx-.02,cy+.36,.004),.392,.422,'book',.002);prism(rr(cx-.25,cy+.19,cx-.03,cy+.35,.004),.4225,.444,'white',.002)
        lathe([(0,0),(.04,0),(.085,.035),(.095,.07),(.088,.07),(.0,.02)],(cx+.16,cy-.12,.435),'gold',26);florets((cx+.16,cy-.12,.51),.105,190,.026,'hydrangea',.62)
    # dining
    if DES=='a':
        tx0,tx1,ty0,ty1=X(478),X(745),Y(1048),Y(944);tcx,tcy=(tx0+tx1)/2,(ty0+ty1)/2
        ty0-=.06;ty1+=.06
        prism(rr(tx0,ty0,tx1,ty1,.09),.725,.755,'marble',.012,3);prism(rr(tx0+.35,tcy-.2,tx0+.75,tcy+.2,.19,12),0,.725,'oak',.004);prism(rr(tx1-.75,tcy-.2,tx1-.35,tcy+.2,.19,12),0,.725,'oak',.004)
        COL.append((tx0-.05,ty0-.42,tx1+.05,ty1+.42,'loose'))
    else:
        random.seed(11);tcx,tcy=(X(590),Y(1060)) if DES=='b' else (X(545),Y(905))
    def dchair(x,y,rz):
        q=Matrix.Translation((x,y,0))@Matrix.Rotation(rz,4,'Z');T2=lambda pts:[tuple((q@Vector((a,b,0))).xy) for a,b in pts]
        def pf(t):
            e=min(t,1-t);u=min(1,max(0,(e-.10)/.22));u=u*u*(3-2*u);h=.63+.19*u;c=min(1,.5+e*10);return ov(.055*c,.40,h,.027*c,4)
        sweep(T2(uarc(.52,.47,.24,12)),pf,'chair',smooth=80)
        prism(T2(rr(-.24,.03,.24,.50,.13)),.36,.42,'chair',.012,2);prism(T2(rr(-.225,.04,.225,.50,.12)),.42,.485,'chair',.025,4,smooth=70)
        for a,b in((-.2,.07),(.2,.07),(-.2,.44),(.2,.44)):
            f=q@Vector((a*1.12,b+(.03 if b>.2 else -.05),0));g_=q@Vector((a,b,.37));tube([tuple(f),tuple(g_)],.014,'black',8)
    if DES=='a':
        for px in(530,612,694):
            dchair(X(px),ty0-.30,random.uniform(-.05,.05));dchair(X(px),ty1+.30,pi+random.uniform(-.05,.05))
        for px in(530,612,694):
            for s in(-1,1):
                x=X(px);y=tcy+s*((ty1-ty0)/2-.21)
                box(x-.2,y-.145,.755,x+.2,y+.145,.757,'linen',0);z=.757
                for r,m in((.145,'taupel'),(.12,'ceramic'),(.095,'ceramic')):lathe([(0,.004),(r*.6,.003),(r,.012),(r,.016),(r*.62,.008),(0,.008)],(x,y,z),m,32);z+=.011
                tube([(x-.09,y-.02,z+.022),(x-.03,y,z+.026),(x+.04,y+.01,z+.022),(x+.09,y-.01,z+.018)],.017,'linen',10)
                for k_,dx in enumerate((-.172,.165,.185)):box(x+dx-.004,y-.1,.757,x+dx+.004,y+.09,.76,'steel',.001,1);box(x+dx-.010,y+s*.05-.03,.757,x+dx+.010,y+s*.05+.03,.7605,'steel',.004)
                gx,gy=x+.16,y-s*.17;lathe([(.0,.002),(.034,0),(.034,.003),(.005,.012),(.004,.085),(.03,.11),(.04,.15),(.034,.2)],(gx,gy,.755),'glassware',22)
    if NEW:(dining_b if DES=='b' else dining_c)(tcx,tcy)
    if DES=='c':bar_table()
    if not NEW:
        lathe([(0,0),(.05,0),(.085,.07),(.08,.14),(.045,.19),(.05,.2)],(tcx-.02,tcy,.755),'glassware',36,ribs=.02);florets((tcx-.02,tcy,1.06),.19,620,.036,'hydrangea',.72)
        for i in range(7):a=i*.9;tube([(tcx-.02+.02*math.cos(a),tcy+.02*math.sin(a),.77),(tcx-.02+.07*math.cos(a),tcy+.07*math.sin(a),1.02)],.003,'stem',5)
        # pendant
        z=2.85;lathe([(0,0),(.07,0),(.07,-.04),(0,-.04)],(tcx,tcy,z),'gold',28);
        for a in(0,2.1,4.2):tube([(tcx+.03*math.cos(a),tcy+.03*math.sin(a),z-.04),(tcx+.03*math.cos(a),tcy+.03*math.sin(a),1.80)],.0014,'gold',5)
        lathe([(0,.012),(.2,.012),(.33,-.005),(.33,-.011),(.2,.004),(0,.004)],(tcx,tcy,1.90),'white',48);lathe([(0,.05),(.12,.05),(.15,.03),(.12,.015),(0,.015)],(tcx,tcy,1.80),'lampshade',32);cyl(tcx,tcy,1.60,1.74,.014,'gold',16);tube([(tcx,tcy,1.74),(tcx,tcy,1.82)],.002,'gold',5)
        LIGHTS.append(('point',tcx,tcy,1.74,.08,0,14,(1,.80,.55),0))
        # shoji-style light wall
        gx=X(839);y0,y1=Y(1197),Y(846);z0,z1=.03,2.46;d=.11
        box(gx-.006,y0,z0,gx-.001,y1,z1,'linen',0,smooth=0)
        for q in((y0,z0,y0+.05,z1),(y1-.05,z0,y1,z1),(y0+.05,z0,y1-.05,z0+.05),(y0+.05,z1-.05,y1-.05,z1)):box(gx-d,q[0],q[1],gx-.006,q[2],q[3],'oaklight',.003)
        n=9;ya,yb=y0+.05,y1-.05
        for i in range(1,n):u=ya+(yb-ya)*i/n;box(gx-d+.002,u-.014,z0+.05,gx-d+.034,u+.014,z1-.05,'oaklight',.002,1)
        for i in range(n):u=ya+(yb-ya)*(i+.5)/n;box(gx-.05,u-.010,z0+.05,gx-.03,u+.010,z1-.05,'oaklight',.002,1)
        for i in range(1,9):z=z0+(z1-z0)*i/9;box(gx-d+.036,ya,z-.011,gx-.052,yb,z+.011,'bronze',.002,1)
        for z,r in((z0+.056,(pi,0,pi/2)),(z1-.056,(0,0,pi/2))):
            box(gx-.03,ya,z-.004,gx-.012,yb,z+.004,'led',0);LIGHTS.append(('strip',gx-.028,(ya+yb)/2,z+(.008 if z<1 else -.008),yb-ya,.03,34,(1,.80,.55),r))
        COL.append((gx-d-.02,y0,gx,y1,'loose'))
    REMAP.clear()
    if NEW:cook_props()
    # kitchen dressing
    bx,by={'a':(X(630),Y(1236)),'b':(X(644),Y(1450)),'c':(X(805),Y(1160))}[DES];bz=.9;lathe([(0,.01),(.06,0),(.10,.03),(.15,.09),(.16,.10)],(bx,by,bz),'glassware',30)
    for i in range(13):
        a=i*2.4;r=.075*math.sqrt((i%7)/6);cz=bz+.045+.045*(i//7);p=[(.031*math.sin(pi*k/9)*(1-.0),-.039*math.cos(pi*k/9)) for k in range(10)]
        lathe(p,(bx+r*math.cos(a),by+r*math.sin(a),cz),'lemon',14,rot=Matrix.Rotation(random.random()*3,4,'X'))
    vx,vy=X(895),Y(1240);lathe([(0,0),(.045,0),(.055,.1),(.04,.2),(.052,.24)],(vx,vy,.9),'glassware',24,ribs=.03)
    for i in range(9):a=i*.7;tube([(vx,vy,.92),(vx+.05*math.cos(a),vy+.05*math.sin(a),1.15),(vx+.17*math.cos(a),vy+.17*math.sin(a),1.36)],.003,'stem',5)
    foliage((vx,vy,1.30),.24,230,.085,'leaf')
    prism(rr(X(800)-.13,Y(1455)-.09,X(800)+.13,Y(1455)+.09,.06),.9,.912,'steel',.003);lathe([(0,0),(.045,0),(.05,.12),(.02,.15),(.03,.2),(.0,.2)],(X(800),Y(1455),.912),'glassware',18)
    for s in(-.08,.08):lathe([(0,0),(.028,0),(.032,.08)],(X(800)+s,Y(1455),.912),'glassware',16)
    if not NEW:lathe([(0,0),(.1,0),(.1,.012),(0,.012)],(X(655),Y(1450),.9),'oaklight',28)
    if DES=='a':pickle.dump(random.getstate(),open(RS,'wb'))
    else:random.setstate(pickle.load(open(RS,'rb')))
    if DES=='c':REMAP.update(WALNUT_BED)
    master();bed2();REMAP.clear();baths()

def bulb(x,y,z,r):lathe([(r*math.sin(pi*i/14),-r*1.1*math.cos(pi*i/14)) for i in range(15)],(x,y,z),'lampshade',24)
def bed(x0,y0,x1,y1,head,duv,pil,base='headboard'):
    """head: +1 headboard at x1, -1 at x0"""
    w=abs(y1-y0);cy=(y0+y1)/2;prism(rr(x0,y0,x1,y1,.06),.10,.30,base,.02,3);prism(rr(x0+.15,y0+.15,x1-.15,y1-.15,.02),0.012,.10,'black',0)
    soft(x0+.03,y0+.02,.30,x1-.02,y1-.02,.53,'bedwhite',.06,.004,10)
    hx=(x1 if head>0 else x0);f=(x0 if head>0 else x1);s=head
    soft(f-s*.005,y0-.03,.18,hx-s*.62,y1+.03,.585,'bedwhite',.07,.008,26,4,4,drape=.5)
    soft(f-s*.045,y0-.065,.16,hx-s*1.02,y1+.065,.622,duv,.07,.010,26,4,3.4,drape=.5)
    soft(hx-s*.86,y0-.06,.36,hx-s*.60,y1+.06,.632,'bedwhite',.05,.008,18,4,5,drape=.3)
    yaw=pi/2 if s>0 else -pi/2
    for i in(-1,1):
        cushion((hx-s*.14,cy+i*w*.24,.53),.68,.46,.18,'bedwhite',yaw=yaw,tilt=.42,pipe=False,chop=.0);cushion((hx-s*.30,cy+i*w*.24,.54),.66,.44,.17,'bedwhite',yaw=yaw,tilt=.55,pipe=False,chop=.0)
    for dy,dx,m,sz,h in pil:cushion((hx-s*dx,cy+dy,.56),sz,h,.15,m,yaw=yaw+random.uniform(-.2,.2)*(DES!='c'),tilt=.5)
WALNUT_BED=dict(bronze='walnutw',wallmaster='clad',greyfab='olive',curtain='curtainl',rugm='rugc',rugb='rugc',peony='ochre',goldfab='rust',leather='walnutw',oaklight='walnutw',cream='walnutw',headboard='walnutw',duvet='creamb',taupel='rust',fluted='walnutw',amber='dome',taupe='walnutw')
def slats(x,s,ya,yb,z):
    box(min(x,x+s*.038),ya,0,max(x,x+s*.038),yb,z,'darkwood',0);n=int((yb-ya)/.045);p=(yb-ya)/n
    for i in range(n):u=ya+(i+.5)*p;box(min(x+s*.038,x+s*.06),u-p*.33,0,max(x+s*.038,x+s*.06),u+p*.33,z,'walnutw',.004,1)
def bed_walnut(x,wall,s,y0,y1,foot,ya,yb,top,fw,fh,gap):
    keep=dict(REMAP);REMAP.clear();st=random.getstate();cy=(y0+y1)/2;slats(x,s,ya,yb,top)
    a,b=sorted((foot+s*.075,foot-s*.42));soft(a,y0-.09,.20,b,y1+.09,.650,'olive',.07,.010,20,4,4,drape=.5)
    for i in(-1,1):frame(wall,cy+i*gap,1.42,fw,fh,s)
    random.setstate(st);REMAP.update(keep)
def master():
    e=X(1421);n=Y(220);w=X(1080)
    prism(rr(X(1118),Y(690),X(1340),Y(330),.3,14),0,.014,'rugm',.005)
    y0,y1=Y(632),Y(382);bed(e-2.09,y0,e-.09,y1,1,'duvet',((.42,.46,'greyfab',.5,.48),(-.42,.46,'greyfab',.5,.48),(0,.5,'taupel',.5,.32)))
    COL.append((e-2.15,y0-.05,e,y1+.05,'loose'))
    # wall panelling
    ya,yb=Y(862),n-.28;zl=1.08
    box(e-.02,ya,0,e-.001,yb,2.85,'bronze',0);k=6
    for i in range(k):
        a=ya+(yb-ya)*i/k;b=ya+(yb-ya)*(i+1)/k;box(e-.045,a+.004,zl+.03,e-.02,b-.004,2.845,'wallmaster',.003)
        if DES!='c':box(e-.08,a+.002,.0,e-.02,b-.002,zl-.04,'headboard',.006)
    box(e-.085,ya,zl-.04,e-.02,yb,zl-.025,'bronze',.002);box(e-.062,ya,zl-.024,e-.05,yb,zl-.012,'led',0)
    LIGHTS.append(('strip',e-.056,(ya+yb)/2,zl-.008,yb-ya,.02,22,(1,.76,.48),(pi,0,pi/2)))
    for y in(Y(660)-.0,Y(352)):
        box(e-.52,y-.23,.10,e-.08,y+.23,.52,'cream',.03,4);box(e-.525,y-.215,.12,e-.518,y-.004,.30,'headboard',.004);box(e-.525,y+.004,.12,e-.518,y+.215,.30,'headboard',.004);box(e-.525,y-.215,.31,e-.518,y-.004,.49,'headboard',.004);box(e-.525,y+.004,.31,e-.518,y+.215,.49,'headboard',.004)
        prism(rr(e-.50,y-.21,e-.09,y+.21,.02),.52,.528,'blackgloss',.002);COL.append((e-.53,y-.23,e,y+.23,'loose'))
        lathe([(0,0),(.05,0),(.05,-.02),(0,-.02)],(e-.28,y,2.85),'black',22);tube([(e-.28,y,2.83),(e-.28,y,1.24)],.0022,'black',5)
        lathe([(.0,.28),(.055,.28),(.058,.26),(.058,0),(.05,0)],(e-.28,y,.96),'amber',26);lathe([(0,.18),(.018,.17),(.026,.13),(.018,.09),(0,.085)],(e-.28,y,.96),'lampshade',16);cyl(e-.28,y,1.14,1.24,.014,'gold',12)
        LIGHTS.append(('point',e-.28,y,1.09,.03,0,4.5,(1,.62,.30),0))
    fy=Y(660);box(e-.36,fy+.0,.53,e-.35,fy+.13,.70,'steel',.004,rot=None);box(e-.361,fy+.015,.545,e-.3605,fy+.115,.685,'book',0)
    # tray with tea
    bx,by=e-1.55,(y0+y1)/2-.05;prism(rr(bx-.15,by-.22,bx+.15,by+.22,.015),.622,.64,'darkwood',.004)
    for dx,dy in((-.05,-.08),(.06,.02)):lathe([(0,.003),(.055,.008),(.055,.012),(0,.008)],(bx+dx,by+dy,.64),'ceramic',22);lathe([(0,0),(.02,0),(.034,.04),(.036,.05),(.032,.05),(0,.04)],(bx+dx,by+dy,.65),'ceramic',22)
    lathe([(0,0),(.022,0),(.03,.05),(.018,.08)],(bx-.02,by+.13,.64),'glassware',16);florets((bx-.02,by+.13,.76),.06,90,.02,'peony')
    if DES=='c':bed_walnut(e-.02,e-.0445,-1,y0,y1,e-2.09,ya,yb,zl-.04,.50,.70,.42)
    # vanity
    a,b=Y(860),Y(700);prism([(min(x,e-.03),y) for x,y in rr(e-.44,a,e+.2,b,.06)],.70,.73,'marble',.006);prism([(min(x,e-.03),y) for x,y in rr(e-.42,a+.015,e+.2,b-.015,.05)],.585,.698,'cream',.006)
    box(e-.425,(a+b)/2-.002,.59,e-.418,(a+b)/2+.002,.69,'bronze',0);COL.append((e-.44,a,e,b,'loose'))
    my=(a+b)/2;p=rr(my-.52,1.0,my+.5,1.62,.12,8)
    for off,t0,t1,m in((0,-.075,-.05,'bronze'),(.012,-.079,-.0752,'mirror')):
        bm=bmesh.new();q=[(min(max(y,my-.52+off),my+.5-off),min(max(z,1.0+off),1.62-off)) for y,z in p];A=[bm.verts.new((e+t0,y,z)) for y,z in q];bm.faces.new(A[::-1])
        B=[bm.verts.new((e+t1,y,z)) for y,z in q]
        for i in range(len(q)):bm.faces.new((A[i],A[(i+1)%len(q)],B[(i+1)%len(q)],B[i]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);add(bm,m,smooth=30)
    st=(e-.52,my);prism(rr(st[0]-.17,st[1]-.24,st[0]+.17,st[1]+.24,.08),0,.36,'darkwood',.01);prism(rr(st[0]-.20,st[1]-.28,st[0]+.20,st[1]+.28,.1),.36,.46,'greyfab',.04,4,smooth=70)
    for dy in(-.42,-.32):lathe([(0,0),(.03,0),(.042,.06),(.028,.11),(.036,.13)],(e-.2,my+dy,.73),'gold',24,ribs=.05);florets((e-.2,my+dy,.93),.085,130,.026,'peony');foliage((e-.2,my+dy,.9),.09,26,.05,'leaf')
    prism(rr(e-.30,my-.06,e-.18,my+.2,.01),.73,.78,'leather',.004);cyl(e-.24,my-.18,.73,.80,.034,'book',22);cyl(e-.24,my-.18,.80,.808,.035,'steel',22)
    # wardrobe
    x0,x1=X(1217),e;y0,y1=Y(947),Y(866);z=2.50
    box(x0,y0,0,x0+.045,y1+.0,z,'fluted',.003);box(x1-.03,y0,0,x1,y1,z,'fluted',.003);box(x0+.045,y0,z-.04,x1-.03,y1,z,'fluted',.003);box(x0+.045,y0+.01,0,x1-.03,y0+.03,z-.04,'oaklight',0)
    box(x0+.045,y0+.03,.80,x1-.03,y1-.03,.83,'cream',.002);box(x0+.045,y0+.03,1.86,x1-.03,y1-.03,1.885,'cream',.002);box(x0+.045,y0+.03,0,x1-.03,y1-.02,.80,'fluted',.002);COL.append((x0,y0,x1,y1+.02,'loose'))
    W3=(x1-.03-x0-.045)/3
    for i in range(3):
        a=x0+.045+W3*i;b=a+W3
        nfl=16
        for j in range(nfl):u=a+.004+(W3-.008)*(j+.5)/nfl;box(u-(W3/nfl)*.42,y1-.02,.06,u+(W3/nfl)*.42,y1-.004,.79,'fluted',.006,2)
        for q in((a+.002,.84,a+.022,z-.045),(b-.022,.84,b-.002,z-.045),(a+.022,.84,b-.022,.86),(a+.022,z-.065,b-.022,z-.045)):box(q[0],y1-.02,q[1],q[2],y1,q[3],'frame',.002,1)
        box(a+.022,y1-.012,.86,b-.022,y1-.008,z-.065,'smoke',0,smooth=0)
    for zz in(1.85,2.44):box(x0+.06,y0+.035,zz-.008,x1-.04,y0+.05,zz,'led',0);LIGHTS.append(('strip',(x0+x1)/2,y0+.07,zz-.02,x1-x0-.12,.03,7,(1,.78,.52),(0,0,0)))
    for a,w_,h,zz in((.12,.42,.2,1.885),(.22,.3,.16,2.09),(1.0,.4,.22,1.885)):box(x0+a,y0+.12,zz,x0+a+w_,y0+.45,zz+h,'taupel',.01)
    box(x0+.6,y0+.15,.83,x0+.95,y0+.3,1.08,'orange',.03,3);box(x0+.15,y0+.2,.83,x0+.36,y0+.4,.98,'goldfab',.008)
    tube([(x0+.05,y0+.3,1.78),(x1-.035,y0+.3,1.78)],.012,'steel')
    for i,m in enumerate(('greyfab','taupe','linen','black','taupel')):u=x0+.95+i*.075;box(u,y0+.1,1.0+.05*(i%2),u+.035,y0+.5,1.74,m,.015,3)
    # reading corner
    if DES!='c':
        c=(X(1137),Y(300));cyl(*c,.03,.10,.24,'black',32);prism(rr(c[0]-.3,c[1]-.3,c[0]+.3,c[1]+.3,.299,14),.10,.42,'armchair',.04,4,smooth=70)
        sweep([(c[0]+.265*math.cos(t),c[1]+.265*math.sin(t)) for t in[-.2+3.6*i/22 for i in range(23)]],lambda t:ov(.09*min(1,.6+min(t,1-t)*8),.3,.68,.044*min(1,.6+min(t,1-t)*8),5),'armchair',smooth=80)
        COL.append((c[0]-.3,c[1]-.3,c[0]+.3,c[1]+.3,'loose'))
        t=(X(1206),Y(318));cyl(*t,0,.02,.13,'black',28);cyl(*t,.02,.48,.018,'black',14);lathe([(0,0),(.2,0),(.205,.01),(.2,.02),(0,.02)],(*t,.48),'marble',36);prism(rr(t[0]-.07,t[1]-.05,t[0]+.07,t[1]+.05,.003),.50,.52,'book',.002);COL.append((t[0]-.18,t[1]-.18,t[0]+.18,t[1]+.18,'loose'))
    curtain(w+.02,X(1130),n-.15,.01,2.99,'curtain',.045);curtain(X(1376),e-.02,n-.15,.01,2.99,'curtain',.045);curtain(X(1120),X(1150),n-.07,.01,2.99,'sheer',.02,.07);curtain(X(1352),X(1385),n-.07,.01,2.99,'sheer',.02,.07)
    COL.append((w,n-.2,e,n,'loose'))
def moved(fn,m):
    k=len(OBJS);l=len(LIGHTS);fn()
    for o in OBJS[k:]:o.data.transform(m)
    for i in range(l,len(LIGHTS)):q=list(LIGHTS[i]);q[1:4]=m@Vector(q[1:4]);LIGHTS[i]=tuple(q)
def sofa_bed():
    L=1.98;h=.49;prism(rr(0,-h,L,h,.05),.10,.36,'walnutw',.015,3);prism(rr(.12,-h+.12,L-.12,h-.06,.02),.012,.10,'black',0)
    soft(.03,-h+.03,.36,L-.03,h-.03,.52,'bedwhite',.06,.004,10);soft(.02,-h+.02,.40,L-.02,h-.02,.55,'creamb',.05,.005,18,4,4);soft(L-.48,-h-.02,.38,L+.0,h+.0,.572,'olive',.05,.006,16,4,4)
    cushion((.17,0,.55),.72,.46,.18,'bedwhite',yaw=-pi/2,tilt=.42,pipe=False,chop=0);cushion((.35,0,.558),.44,.34,.13,'olive',yaw=-pi/2,tilt=.50,chop=0)
def work_desk():
    L,D,cx=1.20,.58,.52;box(0,.002,.715,L,D,.745,'walnutw',.005)
    for x in(.02,L-.05):
        for y in(.03,D-.06):box(x,y,0,x+.03,y+.03,.714,'black',.003)
    box(cx-.10,.10,.746,cx+.10,.26,.758,'black',.003);box(cx-.02,.13,.758,cx+.02,.154,.98,'black',.003);box(cx-.31,.155,.87,cx+.31,.178,1.235,'black',.006)
    box(cx-.30,.179,.99,cx+.30,.182,1.225,'bluegrey',0);box(cx-.30,.179,.885,cx+.30,.182,.989,'olive',0)
    box(cx-.21,.36,.746,cx+.13,.47,.763,'canvas',.004);prism(rr(cx+.20,.37,cx+.26,.47,.028),.746,.773,'canvas',.008);lathe([(0,0),(.034,0),(.038,.085),(.033,.085),(.03,.01),(0,.01)],(L-.13,.40,.746),'rust',22)
    x=.13;cyl(x,.17,.746,.762,.07,'black',24);tube([(x,.17,.76),(x-.02,.12,1.02),(x+.14,.26,1.17)],.007,'black',8);lathe([(.0,.07),(.03,.07),(.07,0),(.066,0),(.028,.063)],(x+.15,.27,1.11),'black',24);LIGHTS.append(('point',x+.15,.27,1.10,.03,0,7,(1,.72,.44),0))
def work_chair():
    for i in range(5):a=i*2*pi/5+.3;c,s=.27*math.cos(a),.27*math.sin(a);tube([(0,0,.09),(c,s,.065)],.016,'black',8);cyl(c,s,.0,.055,.026,'black',14)
    cyl(0,0,.07,.42,.026,'black',16);prism(rr(-.24,-.23,.24,.23,.09),.42,.50,'creamb',.03,4,smooth=70);tube([(0,.18,.43),(0,.27,.50),(0,.27,.72)],.018,'black',10)
    sweep([(-.21+.42*t/14,.20+.055*(1-((t-7)/7)**2)) for t in range(15)],lambda t:ov(.055,.60,1.0,.026,5),'creamb',smooth=80)
def work_room(w,e,n):
    keep=dict(REMAP);REMAP.clear();wf=Y(616);T=lambda x,y,a:Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z')
    prism(rr(w+.75,n-2.65,e-.35,n-1.1,.25,12),0,.014,'rugb',.005);slats(w,1,wf+.03,n-.02,1.1);box(w,wf+.03,1.1,w+.064,n-.02,1.125,'walnutw',.002);frame(w+.0005,n-.74,1.42,.60,.60,1)
    moved(sofa_bed,T(w+.07,n-.74,0));COL.append((w,n-1.25,w+2.07,n-.24,'loose'))
    d=T(w+.062,n-1.36,-pi/2);moved(work_desk,d);COL.append((w,n-2.56,w+.65,n-1.36,'loose'))
    moved(work_chair,T(w+.92,n-1.90,-pi/2+.3));COL.append((w+.68,n-2.14,w+1.18,n-1.66,'loose'))
    LIGHTS.append(('strip',w+1.05,n-1.17,.085,1.6,.04,4,(1,.66,.36),(0,0,0)));REMAP.update(keep)
def bed2():
    w=X(743);e=X(1057);n=Y(220)
    if DES=='c':work_room(w,e,n)
    else:
        prism(rr(X(790),Y(600),X(1040),Y(262),.3,14),0,.014,'rugb',.005)
        y0,y1=Y(503),Y(308);bed(w+.08,y0,w+2.0,y1,-1,'duvet',((.46,.48,'goldfab',.42,.42),(-.05,.44,'goldfab',.42,.42),(-.42,.50,'goldfab',.44,.44)),'taupe');COL.append((w,y0-.05,w+2.05,y1+.05,'loose'))
        box(w,Y(612),0,w+.06,n-.02,1.1,'headboard',.006)
        box(w,Y(612),1.1,w+.064,n-.02,1.125,'bronze',.002)
        LIGHTS.append(('strip',w+1.05,y0+.1,.085,1.6,.05,5,(1,.66,.36),(0,0,0)));LIGHTS.append(('strip',w+1.85,(y0+y1)/2,.085,1.2,.05,4,(1,.66,.36),(0,0,pi/2)))
        for y in(Y(268),Y(543)):
            box(w+.06,y-.19,.12,w+.44,y+.19,.5,'cream',.03,4);prism(rr(w+.065,y-.18,w+.435,y+.18,.02),.5,.508,'blackgloss',.002);COL.append((w,y-.2,w+.45,y+.2,'loose'))
        y=Y(268);lathe([(0,0),(.05,0),(.05,.015),(.01,.03),(.01,.08),(0,.08)],(w+.24,y,.508),'gold',22);lathe([(.02,0),(.075,.05),(.085,.1),(.06,.16),(.0,.18)],(w+.24,y,.575),'smoke',24);lathe([(0,0),(.03,.03),(.0,.07)],(w+.24,y,.62),'lampshade',14);LIGHTS.append(('point',w+.24,y,.66,.04,0,3,(1,.68,.38),0))
    curtain(w+.09,X(822),n-.15,.01,2.61,'curtain',.045);curtain(X(985),e-.02,n-.15,.01,2.61,'curtain',.045);curtain(X(815),X(992),n-.07,.01,2.61,'sheer',.022,.08);COL.append((w,n-.2,e,n,'loose'))
    x0,x1=w,X(908);a,b=Y(681),Y(616);box(x0,a,0,x1,b-.02,2.85,'fluted',.003);COL.append((x0,a,x1,b,'loose'));box(x0,a,2.505,x1,b,2.515,'cap',0)
    for i in range(3):u=x0+(x1-x0)*i/3;box(u+.002,b-.02,.06,u+(x1-x0)/3-.002,b,2.84,'cream',.002);box(u+(.36 if i==0 else .03),b,1.0,u+(.372 if i==0 else .042),b+.018,1.35,'gold' if DES=='c' else 'bronze',.003)
def baths():
    s=Y(1181);x=X(1080);prism(rr(x+.54,s+.05,x+.77,s+.2,.01),.86,.868,'gold',.002);tube([(x+.55,s+.1,.905),(x+.76,s+.1,.905)],.036,'towel',14);lowplant(x+.1,s+.13,.86,.9)
    prism(rr(X(1247)-.17,s+.25,X(1247)+.17,s+.5,.03),.447,.49,'towel',.018,3)
    bath2_props()
def kitchen_faces():
    q=set()
    for o in KITCHEN['objs']:
        for p in o.data.polygons:c=p.center;q.add((o.name.split('.')[0],round(p.area*1e5),*(round(v*2000) for v in c)))
    def hit(name,f):
        c=f.calc_center_median();a=round(f.calc_area()*1e5);k=[round(v*2000) for v in c]
        return any((name,a+e,k[0]+i,k[1]+j,k[2]+l) in q for e in(0,-1,1) for i in(0,-1,1) for j in(0,-1,1) for l in(0,-1,1))
    return hit

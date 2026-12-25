from lib import *
import sys
s=bpy.context.scene
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
def mat(n,c,r=.9,e=0,tr=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
    if e:p.inputs['Emission Color'].default_value=(1,.75,.45,1);p.inputs['Emission Strength'].default_value=e
    return m
eve=len(sys.argv)>1 and sys.argv[1]=='eve'
G=[mat('g%d'%i,c) for i,c in enumerate(((.055,.12,.03),(.08,.16,.04),(.11,.19,.05),(.045,.10,.035)))]
trunk=mat('t',(.12,.08,.05));grass=mat('gr',(.10,.17,.05));road=mat('r',(.2,.2,.2));wallm=mat('w',(.62,.60,.56));win=mat('wi',(.05,.07,.09),.2);lit=mat('li',(.5,.4,.3),.5,3)
def obj(bm,m,**k):
    me=bpy.data.meshes.new('m');bm.to_mesh(me);bm.free();me.materials.append(m);return me
# leafy tree prototypes
protos=[]
for q in range(5):
    bm=bmesh.new();blobs=[(Vector((random.gauss(0,1.5),random.gauss(0,1.5),random.uniform(4,8.5))),random.uniform(1.2,2.2)) for _ in range(9)]
    for c,R in blobs:
        for _ in range(900):
            d=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(.25,1))).normalized();p=c+d*R*random.uniform(.6,1)*Vector((1,1,.8)).length/1.6
            u=d.orthogonal().normalized();u=Matrix.Rotation(random.random()*6,3,d)@u;w=(d+Vector((0,0,-.4))).cross(u).normalized();L=random.uniform(.12,.24)
            bm.faces.new([bm.verts.new(x) for x in(p,p+u*L*.5+w*L*.4,p+u*L,p+u*L*.5-w*L*.4)])
    protos.append(obj(bm,G[q%4]))
bm=bmesh.new();bmesh.ops.create_cone(bm,segments=8,radius1=.25,radius2=.12,depth=6);tm=obj(bm,trunk)
Z=-14
def put(me,loc,sc=1,rz=0):o=bpy.data.objects.new('o',me);o.location=loc;o.scale=(sc,)*3 if not isinstance(sc,tuple) else sc;o.rotation_euler=(0,0,rz);s.collection.objects.link(o)
bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=600);put(obj(bm,grass),(0,0,Z))
bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);cube=obj(bm,road);put(cube,(0,30,Z+.02),(400,7,.05));put(cube,(0,-34,Z+.02),(400,7,.05));put(cube,(42,0,Z+.02),(7,400,.05))
for i in range(620):
    a=random.uniform(0,2*pi) if 0 else random.uniform(0,6.283);r=15+150*random.random()**1.2;x,y=r*math.cos(a),r*math.sin(a)
    if abs(y-30)<6 or abs(y+34)<6 or abs(x-42)<6:continue
    k=random.uniform(.9,1.9);put(random.choice(protos),(x,y,Z),k,random.random()*6);put(tm,(x,y,Z+2.5),k)
def tower(x,y,w,d,h,rz):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);put(obj(bm,wallm),(x,y,Z+h/2),(w,d,h),rz)
    R=Matrix.Rotation(rz,3,'Z');b1=bmesh.new();b2=bmesh.new()
    for f in range(int(h/3.2)):
        for side in range(4):
            W=w if side%2==0 else d;D=(d if side%2==0 else w)/2+.05
            for i in range(int(W/3.4)):
                u=-W/2+1.7+i*3.4;L=Matrix.Rotation(side*math.pi/2,3,'Z')
                b=b2 if random.random()<.38 else b1
                b.faces.new([b.verts.new(R@(L@Vector((u+a,-D,0)))+Vector((x,y,Z+f*3.2+c))) for a,c in((-1.2,1),(1.2,1),(1.2,2.7),(-1.2,2.7))])
    put(obj(b1,win),(0,0,0));put(obj(b2,lit if eve else win),(0,0,0))
for i in range(34):
    a=i/34*6.283+random.uniform(-.06,.06);r=random.uniform(150,380);tower(r*math.cos(a),r*math.sin(a),random.uniform(18,36),random.uniform(14,20),random.uniform(30,105),random.random()*3)
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;nt=w.node_tree;bg=nt.nodes['Background']
geo=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');rp=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(geo.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs[2],rp.inputs[0])
ns=nt.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=2.6;ns.inputs['Detail'].default_value=7
mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,3.2);nt.links.new(geo.outputs['Generated'],mp.inputs[0]);nt.links.new(mp.outputs[0],ns.inputs['Vector'])
cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.47;cr.color_ramp.elements[1].position=.68;nt.links.new(ns.outputs[0],cr.inputs[0])
mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';nt.links.new(cr.outputs[0],mx.inputs[0]);nt.links.new(rp.outputs[0],mx.inputs[6]);nt.links.new(mx.outputs[2],bg.inputs[0])
e=rp.color_ramp.elements;e[1].position=.6
if eve:e[0].position=.0;e[0].color=(1.,.40,.26,1);e[1].position=.75;e[1].color=(.075,.10,.27,1);q=e.new(.13);q.color=(.86,.30,.34,1);q=e.new(.32);q.color=(.36,.20,.42,1);mx.inputs[7].default_value=(1.,.42,.40,1);bg.inputs[1].default_value=.8;cr.color_ramp.elements[0].position=.52
else:e[0].color=(.78,.87,.95,1);e[1].color=(.24,.45,.78,1);mx.inputs[7].default_value=(1,1,1,1);bg.inputs[1].default_value=1.1
if not eve:
    l=bpy.data.lights.new('s','SUN');l.energy=3.6;l.angle=.02;l.color=(1,.93,.82);o=bpy.data.objects.new('s',l);o.rotation_euler=Vector((-.5,.45,-.75)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o)
    v=bpy.data.worlds
c=bpy.data.cameras.new('c');c.type='PANO';c.panorama_type='EQUIRECTANGULAR';o=bpy.data.objects.new('c',c);o.rotation_euler=(math.pi/2,0,0);o.location=(4,10,1.6);s.collection.objects.link(o);s.camera=o
s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=True;s.render.resolution_x=3072;s.render.resolution_y=1536;s.view_settings.view_transform='Standard';s.render.filepath='../pano_%s.png'%('eve' if eve else 'day');bpy.ops.render.render(write_still=True)

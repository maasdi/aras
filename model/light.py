from lib import *
import home
def lamp(kind,x,y,z,sx,sy,w,rgb,rot,coll):
    if kind=='strip' or kind=='sky':
        l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=w;l.spread=math.radians(170)
    elif kind=='spot':
        l=bpy.data.lights.new('s','SPOT');l.shadow_soft_size=sx;l.spot_size=sy;l.spot_blend=1;l.energy=w*4;rot=(0,0,0)
    else:
        l=bpy.data.lights.new('p','POINT');l.shadow_soft_size=sx;l.energy=w;rot=(0,0,0)
    l.color=rgb;o=bpy.data.objects.new('L',l);o.location=(x,y,z);o.rotation_euler=rot;bpy.context.scene.collection.objects.link(o);coll.append(o)
def setup():
    A=[];D=[]
    for L in home.LIGHTS:lamp(*L,A)
    sky=(.80,.90,1.0)
    def win(px0,px1,y,z0,z1,w,r):
        x0,x1=X(px0),X(px1);a=(x1-x0)*(z1-z0);lamp('sky',(x0+x1)/2,y,(z0+z1)/2,x1-x0,z1-z0,w*a,sky,r,D)
    N=(-pi/2,0,0);Sx=(pi/2,0,0);pi_=pi
    win(301,541,Y(200)+.02,1.0,2.75,85,N);win(822,977,Y(200)+.02,.5,2.3,62,N);win(1134,1367,Y(200)+.02,.6,2.3,62,N)
    win(961,1003,Y(1202),1.5,2.15,50,Sx);win(1213,1278,Y(1202),1.45,2.1,50,Sx)
    y0,y1=Y(1384),Y(1230);lamp('sky',X(957),(y0+y1)/2,1.6,1.02,y1-y0,60*(y1-y0),sky,(0,pi/2,0),D)
    l=bpy.data.lights.new('sun','SUN');l.energy=5;l.angle=.03;l.color=(1,.9,.76);o=bpy.data.objects.new('sun',l);o.rotation_euler=Vector((-.42,-.80,-.50)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.collection.objects.link(o);D.append(o)
    return A,D
pi=math.pi
def world(v):
    w=bpy.context.scene.world or bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*v,1)
def hide():
    for o in OBJS:
        k=MATS[o.name.split('.')[0]]['kind']
        if k in('glass','frost','cap'):o.hide_render=True
        if k in('sheer',):o.visible_shadow=False;o.visible_diffuse=False
        if MATS[o.name.split('.')[0]]['emit']:o.visible_shadow=False;o.visible_diffuse=False

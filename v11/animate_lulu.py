"""Pose the supplied Lulu mesh for the last 120 frames. Run in Blender 4.3.
The local model is in Blender units. The origin at the feet is projected into
the 1080p composition at 15 px/unit. Pixels with y >= 1080 are offscreen.
"""
import bpy
import math, os, csv
from math import sin,cos,atan2,sqrt,pi,exp
from pathlib import Path
import numpy as np
from mathutils import Vector
directory=Path(__file__).resolve().parent
out=directory/'cache'/'little'
out.mkdir(exist_ok=True,parents=True)
scene=bpy.context.scene
scene.render.resolution_x=scene.render.resolution_y=int(os.getenv('LULU_PIXELS','312'))
scene.render.resolution_percentage=100
scene.cycles.samples=int(os.getenv('LULU_SAMPLES','7'))
scene.cycles.use_denoising=False
scene.cycles.use_adaptive_sampling=False
scene.render.use_persistent_data=True
scene.cycles.seed=126
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.image_settings.compression=22
scene.render.threads_mode='FIXED'
scene.render.threads=6
scene.render.fps=30
scene.camera.data.ortho_scale=5.2
O=bpy.data.objects
main=O['Lulu | Main']; head=O['01 • Face and crown']; purse=O['Pufferfish purse']
def sat(x):return min(1.,max(0.,x))
def ease(a,b,x):
    q=sat((x-a)/(b-a))
    return q*q*(3-2*q)
def hit(t,a,d):return exp(-((t-a)/d)**2)
def rot(p,a):
    c=cos(a);s=-sin(a)
    return p@np.array([[c,0,s],[0,1,0],[-s,0,c]]).T
def place(obj,xyz):
    obj.data.vertices.foreach_set('co',np.ascontiguousarray(xyz,dtype=np.float32).ravel())
    obj.data.update()
def fetch(obj,shape=None):
    collection=obj.data.vertices if shape is None else obj.data.shape_keys.key_blocks[shape].data
    p=np.empty(3*len(collection),dtype='f')
    collection.foreach_get('co',p)
    return p.reshape((-1,3))+np.array(obj.location)
# Deform the actual arm and thumb meshes. Interpolate in a rotating shoulder
# frame so the hand keeps its volume on the long arc from rest to the salute.
class Arm:
    def __init__(self,s):
        self.s=s
        self.o=O['Friendly wave'] if s==1 else O['Resting arm']
        self.paw=O['Thumb '+str(s)]
        def pose(key=None):
            return np.vstack([fetch(self.o,key),fetch(self.paw,key)])
        self.base=pose()
        self.rest=pose('Rest') if s==1 else self.base
        self.out=pose('Wave out') if s==1 else self.base
        self.n=len(self.o.data.vertices)
        self.shoulder=np.array([.873*s,-.027,1.78])
        # Endpoint weights for bending the elbow under a planted hand.
        self.u=np.minimum(1.,np.arange(len(self.base))//30/34.)[:,None]
        self.u=self.u*self.u*(3-2*self.u)
        if s==1:
            self.paw.shape_key_clear()
            self.o.shape_key_clear()
        self.paw.location=(0,0,0)
        # The fingertips fold over the lower lip while the wrist supports the torso.
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,radius=1.)
        self.grasp=bpy.context.object
        self.grasp.name='Cupped paw '+str(s)
        self.grasp.parent=main
        self.grasp.data.materials.append(self.o.data.materials[0])
        for poly in self.grasp.data.polygons:poly.use_smooth=True
        self.grasp.hide_render=True
    def pose(self,t,feet,press,flight,wind,hello,wiggle,squash):
        a=self.s;k=self.shoulder
        pawTime=.37 if a<0 else .51
        # First catch the bottom edge, then pin the pads there during the pull-up.
        grip=ease(pawTime-.187,pawTime-.022,t)*(1-ease(.914+.037*a,1.085+.038*a,t))
        h=(feet-1076.6)/15./squash+.114*hit(t,pawTime-.05,.05)
        xe=1.475-.108*ease(.56,.96,t)
        swing=atan2(h-k[2],xe-.873)
        raise_arm=hello if a==1 else 0.
        p=self.rest-k
        # Throw the arms out on takeoff, then let them follow through.
        angle=.122*wind+.936*flight+.20*hit(t,1.88,.096)+.17*hit(t,2.139,.098)
        angle+=.050*sin(6.21*t+.41*a)*ease(1.095,1.43,t)
        angle=angle*(1-grip)+grip*(swing+1.19)
        if a==1:
            b=self.base+wiggle*(self.out-self.base)
            p=rot(p,angle+raise_arm*1.861)*(1-raise_arm)+rot(b-k,-(1-raise_arm)*1.861)*raise_arm
        else:
            p=rot(p,a*angle)
        p+=k
        if grip:
            palm=p[864:930].mean(0)
            pin=np.array([a*xe,-.955,h])
            p+=grip*self.u*(pin-palm)
            p[:,0]+=a*grip*(self.u[:,0]*(1-self.u[:,0]))*1.074
            p[:,1]-=.17*grip*np.sin(self.u[:,0]*pi)
        r=ease(pawTime-.089,pawTime-.016,t)*(1-ease(.805,.986,t))
        self.grasp.hide_render=r<.001
        if r>.0:
            self.grasp.location=(a*xe,-1.111,h+.005)
            self.grasp.rotation_euler.y=.12*a
            self.grasp.scale=(.235*r,.207*r,.20*r)
        place(self.o,p[:self.n]);place(self.paw,p[self.n:])
arms=[Arm(a) for a in (-1,1)]
# Tiny arched eyelids sit on the muzzle, where the glass eyes normally are.
eyeparts=[]; lids=[]
for a in [-1,1]:
    for nm in ['Sclera','Iris','Pupil','Gleam']:
        eyeparts.append(O[nm+' '+str(a)])
    cv=bpy.data.curves.new('Smiling eyelid','CURVE')
    cv.dimensions='3D';cv.bevel_depth=.028;cv.bevel_resolution=3
    cv.materials.append(bpy.data.materials['Pupil'])
    spl=cv.splines.new('POLY');spl.points.add(16)
    for i,pt in enumerate(spl.points):
        r=(i-8)/8;z=3.31+.075*(1-r*r)
        x=.545*a+.143*r
        y=-.841+.070*r*a+.092*(1-r*r)
        pt.co=(x,y,z-2.25,1);pt.radius=1-.48*r*r
    lid=bpy.data.objects.new('Smile lid '+str(a),cv)
    bpy.context.collection.objects.link(lid);lid.parent=head;lids.append(lid)
p0=purse.location.copy()
orange=[O[n]for n in ['Mandarin','Sprig','Little leaf']]
fruit=[o.location.copy()for o in orange]
def tick(i):
    t=i/30
    # Hands first. A short pause between the two pulls shifts weight off the rim.
    peek=ease(.056,.328,t)
    climb=.640*ease(.585,.945,t)+.36*ease(.90,1.145,t)
    hold=ease(.28,.49,t)*(1-ease(.814,1.108,t))
    wind=hit(t,1.293,.083)
    launch=ease(1.327,1.565,t)*(1-ease(1.756,1.97,t))
    press=hit(t,2.01,.061)+.27*hit(t,2.224,.052)
    # 42 px rise in 0.6 s, starting to the right of the two final characters.
    # Parabolic flight under constant downward acceleration, followed by a
    # damped 3.3 px rebound and slight compression of the landing surface.
    u=sat((t-1.37)/.60);v=sat((t-1.97)/.24)
    dy=42*u+129*u*(1-u)+13.2*v*(1-v)
    sx=1424-65*u+1.82*wind-1.2*press
    dip=1.88*press
    sy=1151.1-36.75*peek-40.35*climb+1.13*hit(t,.552,.073)-dy+dip
    hello=ease(2.254,2.494,t)
    wavephase=(t-2.40)*2*pi/.454
    waving=ease(2.383,2.544,t)*(1-ease(3.688,3.954,t))
    wiggle=waving*(.5-.5*cos(wavephase))+.132*ease(3.655,3.946,t)
    joy=hit(t,2.369,.123)+.36*waving*(1+.70*sin(2*wavephase-.55))
    main.rotation_euler.z=.051-.37*ease(.846,1.205,t)+.337*ease(1.727,2.25,t)+.035*waving*sin(wavephase)
    main.rotation_euler.y=.059*hold-.044*wind-.068*launch+.026*hello+.021*waving*sin(wavephase-.47)
    squat=1-.107*press+.038*launch+.027*joy-.115*wind-.023*hold
    main.scale=(1./sqrt(squat),1./sqrt(squat),squat)
    head.rotation_euler.x=-.105*hit(t,.281,.17)+.110*hold+.141*wind-.098*launch+.13*press-.069*joy
    head.rotation_euler.y=.107*hit(t,.371,.206)-.093*hold-.082*launch+.086*hello+.029*waving*sin(wavephase+.28)
    head.rotation_euler.z=.025-.238*ease(.695,1.063,t)+.255*ease(1.56,2.137,t)+.022*sin(5.37*t)
    head.location.z=2.25+.012*sin(t*4.91)+.028*joy-.021*press
    eyesClosed= (.738<t<.834 or 1.957<t<2.061 or 2.325<t<2.479 or 3.186<t<3.303)
    for obj in eyeparts:obj.hide_render=eyesClosed
    for obj in lids:obj.hide_render=not eyesClosed
    for a in (-1,1):
        leg=O['Leg '+str(a)]
        kick=hit(t,1.044+.068*a,.079)
        leg.rotation_euler.x=.502*launch*(-a)+kick*.235
        leg.rotation_euler.y=-a*(.187*launch+.215*kick+.057*wind)
        leg.location.z=.398+.123*kick+(.11 if a==-1 else .016)*launch
    for arm in arms:arm.pose(t,sy,press,launch,wind,hello,wiggle,squat)
    # Secondary motion lags the landing. The strap remains over the shoulder.
    sway=.048*sin(7.7*t)*hold+.079*launch-.082*hit(t,1.99,.103)+.034*sin(wavephase)*waving
    purse.location=p0+Vector((sway,-.052*launch,.076*launch-.047*press+.038*joy))
    purse.rotation_euler.y=.055+.92*sway
    purse.rotation_euler.z=-.391-.15*launch+.048*waving*sin(wavephase)
    for p,o in zip(fruit,orange):
        o.location=p+Vector((-.025*launch+.015*joy,0,.022*launch+.056*hit(t,2.103,.065)))
    return [i,sx,sy,dip]
selected=os.getenv('POSES','')
choose=set(int(i) for i in selected.split(',')) if selected else set(range(120))
with open(out/'motion.csv','w',newline='')as f:
    writer=csv.writer(f);writer.writerow(['frame','x','y','dip'])
    for i in range(120):
        values=tick(i);writer.writerow(values);f.flush()
        if i not in choose:continue
        scene.render.filepath=str(out/('%03d.png'%i))
        bpy.ops.render.render(write_still=True)

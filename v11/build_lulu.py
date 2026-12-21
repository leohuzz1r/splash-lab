"""Rebuild the V11 Lulu model with its waving pose and studio lighting.

Run in a clean, background Blender 4.3 session, never in an open project.
    blender -b --factory-startup --python-exit-code 1 -P build_lulu.py
Then use model/Lulu.blend as input to animate_lulu.py.
"""
from pathlib import Path
from math import cos, sin, sqrt, copysign, exp, hypot, pi, radians, tan
import bpy
import bmesh
from mathutils import Vector

if not bpy.app.background:
    raise RuntimeError("Run this builder in background mode to avoid resetting an open scene.")

# Pufferfish purse in local coordinates. Front is -Y and top is +Z.
def build_purse():
    group = bpy.data.objects.new("Pufferfish purse",None)
    group.empty_display_type = 'PLAIN_AXES'
    group.empty_display_size = .115
    collection = bpy.context.collection
    collection.objects.link(group)
    def material(name,hexcode,rough=.55):
        color = [v/255 for v in bytes.fromhex(hexcode)]
        col = [v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in color]+[1.]
        m = bpy.data.materials.new("Purse • "+name)
        m.diffuse_color = col
        m.use_nodes = True
        bs = m.node_tree.nodes.get("Principled BSDF")
        bs.inputs['Base Color'].default_value = col
        bs.inputs['Roughness'].default_value = rough
        return m
    butterscotch = material("Custard","F8DD80")
    milk = material("Almond cream","FFF5E2",.64)
    pea = material("Pea green","B7C262",.58)
    apricot = material("Peach","FF977D",.41)
    berry = material("Lip seam","A84B40",.45)
    espresso = material("Onyx","211B19",.19)
    gleam = material("Eye glint","FFFCEF",.18)
    def add(name,vs,fs,mats,indices=None):
        me=bpy.data.meshes.new("Purse • "+name)
        me.from_pydata(vs,[],fs)
        for m in mats: me.materials.append(m)
        for i,p in enumerate(me.polygons):
            p.use_smooth=True
            if indices is not None: p.material_index=indices[i]
        me.update()
        obj=bpy.data.objects.new("Purse • "+name,me)
        collection.objects.link(obj)
        obj.parent=group
        return obj
    def globe(name,point,mats,N=20,M=12,second_at=None):
        # One vertex at each pole; longitude sampled counterclockwise from the face.
        vs=[point(0,-pi/2)]+[point(j*2*pi/N,pi*(i/M-.5)) for i in range(1,M) for j in range(N)]+[point(0,pi/2)]
        fs=[]; matid=[]
        for j in range(N):
            k=(j+1)%N
            fs.append((0,k+1,j+1));matid.append(0)
            for i in range(M-2):
                a = 1+i*N
                fs.append((a+j,a+k,a+k+N,a+j+N))
                matid.append(1 if (second_at is not None and i+1>=second_at) else 0)
            a=1+(M-2)*N
            fs.append((a+j,a+k,len(vs)-1));matid.append(1 if second_at is not None else 0)
        return add(name,vs,fs,mats,matid)
    def ellipsoid(name,pos,rad,mat,N=18,M=12,tilt=0):
        def point(a,h):
            x=rad[0]*cos(h)*sin(a)
            y=-rad[1]*cos(h)*cos(a)
            z=rad[2]*sin(h)
            return (pos[0]+x*cos(tilt)-y*sin(tilt),pos[1]+x*sin(tilt)+y*cos(tilt),pos[2]+z)
        return globe(name,point,[mat],N,M)
    def shell(a,h):
        # Raised cream panel under the cheeks, tapering toward the fins.
        lat=h+(.236+.093*cos(2*a))*cos(h)**2
        c=cos(lat)
        return (.350*c*sin(a),-.234*c*cos(a),.329*sin(lat))
    globe("Two-tone shell",shell,[milk,butterscotch],48,28,14)
    for s,side in [(-1,'L'),(1,'R')]:
        def fin(a,h):
            t=sin(h)
            width=cos(h)*(1-.15*t)
            return (s*(.323+.022*t)+.092*width*sin(a),-.065-.084*width*cos(a)-.017*t,.045+.118*t)
        globe("Flipper "+side,fin,[pea],24,16)
        x=.145*s;z=.144
        y=-.234*sqrt(1-(x/.35)**2-(z/.329)**2)
        ellipsoid("Eye "+side,(x,y-.006,z),(.030,.025,.036),espresso,20,12,s*.334)
        ellipsoid("Glint "+side,(x+.006*s-.008,y-.027,z+.012),(.0075,.005,.0075),gleam,12,8,s*.334)
    # Rounded puckered lips with a recessed, darker central seam.
    N=36;M=12
    vs=[];fs=[]
    for i in range(N):
        a=i*2*pi/N
        for j in range(M):
            b=j*2*pi/M
            vs.append(((.055+.019*cos(b))*cos(a),-.244-.022*sin(b),.019+(.023+.018*cos(b))*sin(a)))
            p=i*M; q=((i+1)%N)*M
            k=(j+1)%M
            fs.append((p+j,q+j,q+k,p+k))
    add("Pout",vs,fs,[apricot])
    ellipsoid("Smile",(0,-.245,.019),(.055,.009,.0135),berry,24,10)
    # Soft little rounded spines, aimed along the ellipsoid's normals.
    def bud(ind,a,h,rad,length,mat):
        p=Vector((.35*cos(h)*sin(a),-.234*cos(h)*cos(a),.329*sin(h)))
        n=Vector((p.x/.35**2,p.y/.234**2,p.z/.329**2)).normalized()
        u=Vector((0.,1.,0.)).cross(n).normalized()
        v=n.cross(u)
        def tip(lon,lat):
            d=.5*(1+sin(lat))
            r=rad*cos(lat)*(1.18-.54*d)
            return tuple(p+n*(length*d-.013)+(u*sin(lon)-v*cos(lon))*r)
        globe("Soft spine %02d"%ind,tip,[mat],12,8)
    for i,(a,h,r,l) in enumerate([
        (-1.33,-.47,.025,.058),(1.33,-.47,.025,.058),
        (-1.33,-1.04,.024,.055),(1.33,-1.04,.024,.055),
        (-.51,-.57,.020,.041),(.51,-.57,.020,.041),
        (-2.35,-.70,.021,.048),(2.35,-.70,.021,.048),
        (-1.24,1.03,.022,.049),(1.24,1.03,.022,.049),
        (0.,1.36,.022,.043)
    ]):
        bud(i,a,h,r,l,milk if h<0 else butterscotch)
    return group


bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
link=bpy.context.collection.objects.link
root=bpy.data.objects.new('Lulu | Main',None);link(root);root.empty_display_size=.2
def group(name,p=(0,0,0),parent=root):
    o=bpy.data.objects.new(name,None);link(o);o.empty_display_size=.12;o.parent=parent;o.location=p;return o
def srgb(h):
    def lin(a):a=a/255.;return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
    return tuple(lin(c) for c in bytes.fromhex(h))+(1.0,)
def mat(name,c,rough=.53,sheen=.0,paint=False,spec=.34,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=srgb(c)
    nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
    for n,v in [('Base Color',srgb(c)),('Roughness',rough),('Specular IOR Level',spec),('Sheen Weight',sheen),('Sheen Roughness',.5),('Emission Color',srgb(c)),('Emission Strength',emit)]:
        p.inputs[n].default_value=v
    if paint:
        vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Tint';vc.location=(-350,275)
        nt.links.new(vc.outputs['Color'],p.inputs['Base Color'])
    return m
skin=mat('Golden honey • body','FFC75B',.65,.078)
tint=mat('Tangerine gradient • muzzle','FFBB54',.68,.062,True)
butter=mat('Butterscotch • ears','E29B41',.63,.07)
peel=mat('Mandarin peel','FE881F',.52,.028)
leaf=mat('Sprig','668641',.64)
pants=mat('Tangerine twill','F17C2B',.73,.099)
edging=mat('Cuff binding','EC762A',.7,.08)
thread=mat('Topstitch','FFAE60',.63)
ribbon=mat('Woven strap','EBE28D',.58,.056)
iris=mat('Espresso • iris','28202A',.27,0,False,.115)
black=mat('Pupil','140F18',.25,0,False,.073)
white=mat('Eggshell','FFF8EC',.47)
spark=mat('Catchlight','FFFFFF',.21,0,False,.28,.27)
cavity=mat('Deep smile','411916',.78,0,False,.13)
tongue=mat('Tongue','DE7250',.56)
lips=mat('Soft rim','BD5422',.73)
def sat(x):return max(0,min(1,x))
def smooth(a,b,x):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def spu(u,n):return copysign(abs(u)**n,u)
def mesh(name,verts,fs,m,parent=root,colors=None,subd=0):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],fs);me.materials.append(m)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.00002);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
    if colors is not None:
        attr=me.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
        for v,d in zip(me.vertices,attr.data):d.color=colors(*v.co)
    for p in me.polygons:p.use_smooth=True
    me.update()
    obj=bpy.data.objects.new(name,me);link(obj);obj.parent=parent
    if subd:
        mod=obj.modifiers.new(name='Silhouette',type='SUBSURF');mod.levels=mod.render_levels=subd
    return obj
def surface(name,n,m,f,material,parent=root,colors=None,subd=0,close=True,cap=False):
    vv=[f(i/n,j/m)for j in range(m+1) for i in range(n if close else n+1)]
    fs=[];dn=n if close else n+1
    for j in range(m):
        for i in range(n):
            a=j*dn+i;b=j*dn+(i+1)%dn
            fs.append((a,b,b+dn,a+dn))
    if cap:fs.extend([tuple(range(n-1,-1,-1)),tuple(range(n*m,n*(m+1)))])
    return mesh(name,vv,fs,material,parent,colors,subd)
def sphere(name,loc,r,material,parent=root,rot=(0,0,0),n=32,N=20,pow=1.,warp=None):
    def point(u,v):
        a=u*2*pi;b=(v-.5)*pi
        t=Vector((spu(sin(a)*cos(b),pow),-spu(cos(a)*cos(b),pow),spu(sin(b),pow)))
        if warp:t=Vector(warp(t))
        return (t.x*r[0],t.y*r[1],t.z*r[2])
    o=surface(name,n,N,point,material,parent);o.location=loc;o.rotation_euler=rot;return o
def spline(P,t):
    t=sat(t)*(len(P)-1);j=min(int(t),len(P)-2);a=t-j
    q0,q1,q2,q3=(P[max(0,min(j+k,len(P)-1))]for k in (-1,0,1,2))
    return tuple(.5*((2*y)+(-x+z)*a+(2*x-5*y+4*z-w)*a*a+(-x+3*y-3*z+w)*a**3)for x,y,z,w in zip(q0,q1,q2,q3))
def rope(name,points,m,parent=root,n=12,N=48,flat=1.,normal=(0,-1,0)):
    def f(u,v):
        q=spline(points,v);P=Vector(q[:3]);r=max(q[3],.0003)
        T=(Vector(spline(points,v+.00001)[:3])-Vector(spline(points,v-.00001)[:3])).normalized()
        side=T.cross(Vector(normal)).normalized();no=side.cross(T)
        return P+r*(cos(2*pi*u)*side+sin(2*pi*u)*no*flat)
    return surface(name,n,N,f,m,parent,cap=True)
# One continuous head shell. Radius, front depth and rear depth share a smooth profile.
head=group('01 • Face and crown')
layers=[
 (1.803,.0,.585,-.585),(1.827,.38,.915,-.234),(1.918,.761,1.166,.246),
 (2.084,1.063,1.365,.64),(2.332,1.287,1.493,.859),(2.625,1.361,1.535,.954),
 (2.941,1.314,1.395,.974),(3.161,1.218,1.134,.923),(3.335,1.108,.930,.832),
 (3.530,.948,.742,.701),(3.681,.719,.546,.526),(3.77,.443,.348,.318),(3.823,.0,.0,.0)]
import functools
@functools.lru_cache(maxsize=15000)
def profile(z):
    lo=0;hi=1
    for _ in range(19):
        mid=(lo+hi)/2
        if spline(layers,mid)[0]<z:lo=mid
        else:hi=mid
    return spline(layers,(lo+hi)*.5)
def py_at(x,z):
    z,r,fr,ba=profile(z);co=sqrt(max(0,1-(abs(x)/max(.00001,r))**2))
    return (ba-fr)*.5-co*(ba+fr)*.5
def normal(x,z):
    u=.001
    return Vector(((py_at(x+u,z)-py_at(x-u,z))/(2*u),-1,(py_at(x,z+u)-py_at(x,z-u))/(2*u))).normalized()
def atop(x,z,h):return Vector((x,py_at(x,z),z))+h*normal(x,z)
def hshape(u,v):
    z,r,fr,ba=spline(layers,v);th=2*pi*u
    return (r*sin(th),(ba-fr)*.5-cos(th)*(ba+fr)*.5,z)
gold=Vector(srgb('FFCB5B'));apricot=Vector(srgb('FA8114'));mango=Vector(srgb('FF9217'))
def paint(x,y,z):
    dist=hypot(x/1.206,(z-2.452)/.814)
    q=(1-smooth(.855,1.154,dist))*(1-smooth(-.915,-.416,y))
    return gold.lerp(apricot.lerp(mango,smooth(2.24,3.20,z)),q)
surface('Lulu • soft muzzle',144,92,hshape,tint,head,paint)
# Cup-shaped ears with a rim folded over a darker honey interior.
for s in (-1,1):
    ring=[(0,.973,.12),(.5,.54,.12),(.9,.09,.03),(1,-.05,.04),(.94,-.46,.05),(.736,-.629,.12),(.594,-.538,.65),(.463,-.312,.95),(0,-.18,1)]
    def rim(u,v):
        r,d,shade=spline(ring,v);a=u*pi*2
        return (.174*r*sin(a)*(1-.19*cos(a)),.217*d,.242*r*cos(a))
    def shade(x,y,z):
        f=smooth(.777,.559,hypot(x/.175,z/.246))*(1-smooth(-.037,.005,y))
        return gold.lerp(Vector(srgb('E99136')),f)
    ear=surface('Ear '+str(s),36,22,rim,tint,head,shade)
    ear.location=(.956*s,-.198,3.523);ear.rotation_euler=(.04,.622*s,.356*s)
    x=.545*s;z=3.366
    # Sit the shallow glossy iris in the face, with an ivory rim and a single highlight.
    def eyes(name,loc,r,m,n=40,detail=24):
        return sphere(name+' '+str(s),loc,r,m,head,rot=(-.315,0,.277*s),n=n,N=detail)
    base=Vector((x,py_at(x,z)+.051,z))
    eyes('Sclera',base,(.214,.143,.222),white)
    p=base+Vector((-.018*s,-.042,.014))
    eyes('Iris',p,(.168,.143,.177),iris)
    eyes('Pupil',p+Vector((-.005*s,-.018,-.003)),(.145,.14,.153),black)
    eyes('Gleam',p+Vector((.020*s-.048,-.143,.052)),(.027,.013,.027),spark,20,12)
# Smile on the muzzle. The edge, tooth and tongue follow the curved surface.
# Smooth nonintersecting plates canted with the front normal.
def patch(name,poly,mat,depth):
    pts=[]
    for j in range(len(poly)):
        p=[poly[(j+k)%len(poly)] for k in (-1,0,1,2)]
        for i in range(5):pts.append(spline(p,(1+i/5)/3))
    n=len(pts);mx=sum(p[0]for p in pts)/n;mz=sum(p[1]for p in pts)/n
    def pt(u,v):
        x,z=pts[round(u*n)%n];x=mx+(x-mx)*v;z=mz+(z-mz)*v
        return (x,py_at(x,z)-depth-.006*(1-v*v),z)
    return surface(name,n,10,pt,mat,head)
contour=[(-.412,2.591),(-.360,2.643),(-.221,2.621),(-.01,2.602),(.223,2.621),(.362,2.640),(.414,2.577),(.396,2.410),(.281,2.269),(.113,2.202),(-.12,2.204),(-.300,2.282),(-.392,2.409)]
patch('Lip • outline',[(x*1.04,2.444+(z-2.444)*1.058)for x,z in contour],lips,.006)
patch('Smile • velvet',contour,cavity,.016)
patch('Smile • little tongue',[(-.244,2.274),(-.129,2.324),(.021,2.329),(.161,2.308),(.218,2.251),(.12,2.224),(-.082,2.219),(-.18,2.235)],tongue,.028)
patch('Little tooth',[(-.192,2.607),(-.19,2.535),(-.134,2.493),(-.006,2.474),(.114,2.489),(.162,2.528),(.172,2.603),(0,2.597)],white,.036)
def fruitWarp(p):
    x,y,z=p
    return (x,y,z*(1-.077*exp(-17*(x*x+y*y))))
sphere('Mandarin',(0,.009,3.989),(.366,.347,.233),peel,head,n=56,N=28,pow=.87,warp=fruitWarp)
rope('Sprig',[(.014,0,4.162,.036),(.026,0,4.263,.029),(.065,.005,4.325,.022)],leaf,head,n=11,N=16)
sphere('Little leaf',(.063,.0,4.294),(.037,.042,.062),leaf,head,rot=(.04,.42,.12),n=18,N=12)
# Body below the large overhanging cheeks.
body=group('02 • Belly')
belly=[(.484,.1,.13,-.03),(.616,.796,.64,-.005),(.925,1.025,.775,-.03),(1.195,1.025,.76,-.024),(1.480,.996,.741,-.018),(1.814,.966,.685,-.011),(2.090,.841,.61,-.02),(2.334,.484,.48,-.055),(2.467,0,0,-.07)]
def cross(lay,u,v):
    z,rx,ry,y=spline(lay,v);return rx*sin(u*2*pi),-ry*cos(u*2*pi)+y,z
surface('Rounded body',72,48,lambda u,v:cross(belly,u,v),skin,body,cap=True)
# Pants. Outer perimeter blends into two separate round hems.
bottom=group('03 • Orange shorts')
def hem(s,ang,v):
    u=ang/(pi*2);f=u/.71
    a=-.732+(pi+1.464)*f if u<=.71 else pi+.732+(pi-1.464)*(u-.71)/.29
    puff=sin(pi*sat(v))*.063
    x=.594+(.454+puff*.33)*sin(a)
    y=-(.556+.024*sin(pi*sat(v)))*cos(a)
    z=.327+.026*sin(a)+.021*cos(a)
    if u<=.71:
        b=f*pi
        X=1.093*sin(b)
        Y=-.831*cos(b)-.011
        Z=.744
    else:
        k=(u-.71)/.29
        X=0.;Y=.82-1.662*k
        Z=.744-.265*sin(k*pi)**.70
    w=v*.52+smooth(0.,1.,v)*.48;wz=v*.72+.28*w
    return (s*(x+(X-x)*w),y+(Y-y)*w,z+(Z-z)*wz)
vv=[];fs=[];n=100;h=15
for s in (-1,1):
    o=len(vv)
    for k in range(h+1):
        for i in range(n):
            vv.append(hem(s,i*2*pi/n,k/h))
    for j in range(h):
        for i in range(n):
            a=o+j*n+i;b=o+j*n+(i+1)%n;fs.append((a,b,b+n,a+n))
    fs.append(tuple(range(o,o+n)))
lay=[(.744,1.093,.831,-.011),(.865,1.104,.839,-.012),(.992,1.097,.828,-.021),(1.055,1.081,.812,-.023),(1.092,1.066,.808,-.022),(1.105,1.037,.788,-.024),(1.095,.989,.754,-.024)]
o=len(vv)
for j in range(15):
    for i in range(142):
        vv.append(cross(lay,i/142,j/14))
for j in range(14):
    for i in range(142):
        a=o+j*142+i;b=o+j*142+(i+1)%142;fs.append((a,b,b+142,a+142))
fs.append(tuple(range(o+14*142,o+15*142)))
mesh('Shorts • tailored cut',vv,fs,pants,bottom,subd=1)
def ring(z,rx,ry,r,c):
    def f(u,v):
        a=u*2*pi;b=v*2*pi
        return ((rx+r*cos(b))*sin(a),-(ry+r*cos(b))*cos(a)-.022,z+r*sin(b))
    return surface('Waist seam',96,9,f,c,bottom,cap=False)
ring(1.061,1.076,.81,.01,thread); ring(1.095,1.063,.805,.013,edging)
for s in (-1,1):
    def seam(u,v):
        x,y,z=hem(s,u*2*pi,.034);q=v*2*pi
        return x+(x-s*.594)*.022*cos(q),y+y*.022*cos(q),z+.014*sin(q)
    surface('Hem • piping',64,9,seam,edging,bottom)
    rope('Pocket seam '+str(s),[(s*.794,-.589,1.083,.006),(s*.789,-.596,.97,.007),(s*.822,-.57,.815,.007),(s*.924,-.466,.704,.007),(s*1.035,-.318,.685,.006)],thread,bottom,n=7,N=45)
    leg=group('Leg '+str(s),parent=body)
    prof=[(.004,.15,.181,-.038),(.007,.246,.262,-.049),(.032,.282,.31,-.052),(.103,.31,.361,-.056),(.245,.329,.398,-.037),(.416,.343,.387,-.011),(.558,.299,.337,-.003),(.647,.137,.183,0.)]
    foot=surface('Foot '+str(s),48,26,lambda u,v:cross(prof,u,v),skin,leg,cap=True)
    foot.location=(s*.635,0,0);foot.rotation_euler.z=s*.115
# Broad soft tubes with smooth blend from shoulder to mitten. Shape keys are
# built on identical topology so the arm can be brought down for a neutral pose.
def armkeys(s):
    rest=[(.776,.038,1.98,.003),(.844,.025,1.947,.137),(.933,-.002,1.813,.188),(1.052,-.086,1.591,.212),(1.149,-.186,1.347,.193),(1.198,-.282,1.141,.171),(1.200,-.306,1.016,.130),(1.199,-.32,.958,.082),(1.198,-.32,.94,.001)]
    up=[(.72,.026,1.775,.001),(.853,.019,1.760,.145),(.975,-.022,1.84,.209),(1.167,-.12,2.066,.217),(1.338,-.171,2.29,.198),(1.447,-.196,2.445,.174),(1.487,-.189,2.585,.159),(1.474,-.181,2.660,.108),(1.451,-.175,2.690,.001)]
    outside=[(.72,.026,1.775,.001),(.853,.019,1.760,.145),(.993,-.040,1.831,.209),(1.218,-.12,1.946,.217),(1.448,-.171,2.095,.198),(1.614,-.196,2.265,.174),(1.695,-.19,2.369,.15),(1.732,-.181,2.446,.096),(1.740,-.175,2.484,.001)]
    def sample(keys,u,v):
        p=spline(keys,v);T=(Vector(spline(keys,v+.0001)[:3])-Vector(spline(keys,v-.0001)[:3])).normalized()
        b=T.cross(Vector((0,-1,0))).normalized();c=b.cross(T)
        Q=Vector(p[:3])+p[3]*(b*cos(u*2*pi)+c*sin(u*2*pi))
        return (Q.x*s,Q.y,Q.z)
    n=30;N=40
    arm=surface('Friendly wave' if s==1 else 'Resting arm',n,N,lambda u,v:sample(up if s==1 else rest,u,v),skin,body,cap=True)
    if s==1:
        arm.shape_key_add(name='Smile and wave')
        for name,keys in [('Wave out',outside),('Rest',rest)]:
            kb=arm.shape_key_add(name=name)
            for j in range(N+1):
                for i in range(n):kb.data[j*n+i].co=sample(keys,i/n,j/N)
    thumbpos=[(1.369,-.312,2.507),(1.576,-.311,2.335),(1.124,-.390,1.135)]
    p=thumbpos[0] if s==1 else thumbpos[2]
    thumb=sphere('Thumb '+str(s),(p[0]*s,p[1],p[2]),(.086,.094,.117),skin,body,rot=(0,0,0),n=20,N=12)
    if s==1:
        thumb.shape_key_add(name='Smile and wave')
        for name,k in [('Wave out',1),('Rest',2)]:
            kb=thumb.shape_key_add(name=name)
            for v in kb.data:v.co+=Vector(thumbpos[k])-Vector(thumbpos[0])
armkeys(1);armkeys(-1)
acc=group('04 • Little fish')
purse=build_purse();purse.parent=acc;purse.location=(-.895,-.644,1.012);purse.rotation_euler=(.02,.055,-.391)
# Front and back of the pale strap, with a softened cross-section.
route=[(-.884,-.65,1.117),(-.714,-.629,1.231),(-.502,-.707,1.328),(-.243,-.774,1.435),(.037,-.763,1.548),(.32,-.698,1.681),(.546,-.601,1.819),(.756,-.462,1.947),(.849,-.267,2.061),(.856,-.026,2.09),(.828,.255,2.036),(.705,.423,1.940),(.501,.578,1.806),(.208,.693,1.650),(-.076,.705,1.523),(-.375,.683,1.382),(-.689,.56,1.234),(-.848,.45,1.212),(-.986,.279,1.173),(-1.046,.076,1.136),(-1.035,-.212,1.113),(-.943,-.444,1.125),(-.896,-.610,1.131)]
def strap(u,v):
    point=lambda t:Vector(spline(route,t))
    p=point(v)
    T=(point(v+.0001)-point(v-.0001)).normalized()
    across=Vector((p[0]*.60,p[1],.102)).normalized()
    B=T.cross(across).normalized();N=B.cross(T)
    return p+.0615*B*spu(cos(2*pi*u),.4)+.022*N*spu(sin(2*pi*u),.4)
surface('Pale crossbody strap',18,152,strap,ribbon,acc,cap=True)
# Pivots for posing, in object coordinates.
def pivot(o,p):
    p=Vector(p);o.location=p
    for child in o.children:child.location-=p
pivot(head,(0,0,2.25))
pivot(acc,(0,0,1.825))
for ob in list(body.children):
    if ob.name.startswith('Leg '):pivot(ob,(.607 if 'Leg 1'==ob.name else -.607,0,.398))
bpy.context.view_layer.update()

# Studio lighting and camera.
def look(o,v):o.rotation_euler=(Vector(v)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,xyz,power,rgb,size):
    lamp=bpy.data.lights.new(name,'AREA');lamp.energy=power;lamp.color=rgb;lamp.shape='DISK';lamp.size=size
    light=bpy.data.objects.new(name,lamp);link(light);light.location=xyz;look(light,(0,0,2.25));return light
scene.world=bpy.data.worlds.new('Soft studio');scene.world.color=(.42,.45,.52)
area('Key',(-4.25,-5.33,7.34),480,(1,.92,.82),5.6)
area('Fill',(4,-3.5,4.8),235,(1,.942,.87),4.6)
area('Rim',(3,2,6),505,(1,.885,.766),3.2)
area('Cool bounce',(-4,2,3),242,(.80,.92,1),3.1)
cam=bpy.data.cameras.new('Portrait');ob=bpy.data.objects.new('Front',cam);link(ob);scene.camera=ob
cam.type='ORTHO'
cam.ortho_scale=5.2
cam.clip_end=300
z=2.2;el=3
def position(az):
    a=radians(az);ob.location=(13*sin(a),-13*cos(a),z+13*tan(radians(el)));look(ob,(0,0,z))
position(5)
scene.render.engine='CYCLES';scene.cycles.device='CPU'
scene.cycles.samples=64;scene.cycles.use_denoising=False
scene.cycles.max_bounces=3;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=1
scene.cycles.use_adaptive_sampling=False
scene.render.film_transparent=True
scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGBA"
scene.view_settings.view_transform='Standard'
scene.view_settings.exposure=-.48
scene.render.resolution_x=1100;scene.render.resolution_y=scene.render.resolution_x;scene.render.resolution_percentage=100
scene.render.threads_mode='FIXED';scene.render.threads=6
scene.render.use_persistent_data=True

# Keep the little thumb synchronized when the hand keys are edited.
arm=bpy.data.objects['Friendly wave'];thumb=bpy.data.objects['Thumb 1']
for name in ['Wave out','Rest']:
    d=thumb.data.shape_keys.key_blocks[name].driver_add("value").driver
    d.type='AVERAGE'
    v=d.variables.new();v.name="weight";v.type="SINGLE_PROP"
    v.targets[0].id_type='KEY';v.targets[0].id=arm.data.shape_keys
    v.targets[0].data_path='key_blocks["'+name+'"].value'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='MATERIAL'
            area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.view_layer.objects.active=arm
arm.select_set(True)

output = Path(__file__).resolve().parent / 'model' / 'Lulu.blend'
output.parent.mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True)

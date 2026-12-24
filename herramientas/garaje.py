# El taller de la Nené: todo modelado acá y con la luz ya calculada (horneada) en dos imágenes
import bpy,bmesh,math,numpy as np,random,sys
from mathutils import Vector as V,Matrix as X
random.seed(4);D='/home/claude/auto/';T='/home/claude/asfalto-mojado/tex/'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES'
W,Hh=8.,4.8;MT={}
def M(n,c=None,img=None,rep=1.,r=.7,ruido=0,mul=1.):
    if n in MT:return MT[n]
    m=bpy.data.materials.new(n);t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=r;b.inputs['Specular IOR Level'].default_value=.3
    if img:
        i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(img,check_existing=True);co=t.nodes.new('ShaderNodeTexCoord')
        if rep:
            i.projection='BOX';i.projection_blend=.1;mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/rep,)*3;t.links.new(co.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],i.inputs[0])
        else:
            u=t.nodes.new('ShaderNodeUVMap');u.uv_map='img';t.links.new(u.outputs[0],i.inputs[0])
        hs=t.nodes.new('ShaderNodeMix');hs.data_type='RGBA';hs.blend_type='MULTIPLY';hs.inputs[0].default_value=1;hs.inputs[7].default_value=(*( [mul*x for x in (c or (1,1,1))]),1);t.links.new(i.outputs[0],hs.inputs[6]);s=hs.outputs[2]
    else:
        q=t.nodes.new('ShaderNodeRGB');q.outputs[0].default_value=(*c,1);s=q.outputs[0]
    if ruido: # mugre
        n1=t.nodes.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=ruido;n1.inputs['Detail'].default_value=6;co2=t.nodes.new('ShaderNodeTexCoord');t.links.new(co2.outputs['Object'],n1.inputs[0]);rp=t.nodes.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].position=.32;rp.color_ramp.elements[0].color=(.38,.34,.30,1);rp.color_ramp.elements[1].position=.62;t.links.new(n1.outputs[0],rp.inputs[0]);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.8;t.links.new(s,mx.inputs[6]);t.links.new(rp.outputs[0],mx.inputs[7]);s=mx.outputs[2]
    t.links.new(s,b.inputs['Base Color']);MT[n]=m;return m
GR={'A':[],'B':[],'L':[]}
def add(bm,m,g='B',mat=None):
    me=bpy.data.meshes.new('m')
    if mat is not None:bmesh.ops.transform(bm,matrix=mat,verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();me.materials.append(m);o=bpy.data.objects.new('o',me);S.collection.objects.link(o);GR[g].append(o);return o
def caja(x,y,z,sx,sy,sz,m,rz=0,g='B',b=.012,ry=0,rx=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if b and min(sx,sy,sz)>.055:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(b,.3*min(sx,sy,sz)),segments=1,affect='EDGES')
    return add(bm,m,g,X.Translation((x,y,z))@X.Rotation(rz,4,'Z')@X.Rotation(ry,4,'Y')@X.Rotation(rx,4,'X'))
def cil(x,y,z,r,h,m,eje='Z',n=20,r2=None,g='B',tap=True,b=0):
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=tap,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if b:bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.9],offset=b,segments=2,affect='EDGES')
    R={'Z':X(),'X':X.Rotation(math.pi/2,4,'Y'),'Y':X.Rotation(math.pi/2,4,'X')}[eje] if eje!='Z' else X.Identity(4);return add(bm,m,g,X.Translation((x,y,z))@R)
def tubo(pts,r,m,n=8,g='B'):
    for a,b in zip(pts,pts[1:]):
        a,b=V(a),V(b);bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r,depth=(b-a).length+r*.6);add(bm,m,g,X.Translation((a+b)/2)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4())
def toro(x,y,z,R,r,m,eje='Z',n=26,k=10,rot=None):
    bm=bmesh.new();a=[[bm.verts.new(((R+r*math.cos(j*math.tau/k))*math.cos(i*math.tau/n),(R+r*math.cos(j*math.tau/k))*math.sin(i*math.tau/n),r*math.sin(j*math.tau/k))) for j in range(k)] for i in range(n)]
    for i in range(n):
        for j in range(k):bm.faces.new((a[i][j],a[(i+1)%n][j],a[(i+1)%n][(j+1)%k],a[i][(j+1)%k]))
    R_=X.Identity(4) if eje=='Z' else X.Rotation(math.pi/2,4,'Y' if eje=='X' else 'X');return add(bm,m,'B',X.Translation((x,y,z))@(rot or X.Identity(4))@R_)
def cuadro(x,y,z,w,h,f,cara,marco=True,g='B'): # lámina en la pared: cara = dirección hacia adentro
    n=V(cara);u=V((0,0,1)).cross(n);bm=bmesh.new();q=[bm.verts.new(V((x,y,z))+n*.028+u*a*w/2+V((0,0,b*h/2))) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];fa=bm.faces.new(q);L=bm.loops.layers.uv.new('img')
    for l,c in zip(fa.loops,((0,0),(1,0),(1,1),(0,1))):l[L].uv=c
    me=bpy.data.meshes.new('m');bm.normal_update()
    if fa.normal.dot(n)<0:fa.normal_flip()
    bm.to_mesh(me);bm.free();me.materials.append(M('i_'+f,img=D+f+'.png',rep=0));o=bpy.data.objects.new('o',me);S.collection.objects.link(o);GR[g].append(o)
    if marco:caja(x+n.x*.01,y+n.y*.01,z,(w+.07 if n.x==0 else .03),(w+.07 if n.y==0 else .03),h+.07,mad2)
acero=M('acero',(.42,.44,.46),r=.3,ruido=6);osc=M('osc',(.05,.055,.06),ruido=5);rojo=M('rojo',(.42,.03,.02),r=.35,ruido=3);mad=M('mad',(.34,.20,.095),ruido=4);mad2=M('mad2',(.12,.07,.035),ruido=6);gom=M('gom',(.022,.022,.024),r=.9);ama=M('ama',(.80,.50,.03),ruido=4);cob=M('cob',(.50,.22,.07),r=.35,ruido=5);azu=M('azu',(.04,.13,.30),ruido=4);ver=M('ver',(.05,.20,.10),ruido=4);bla=M('bla',(.62,.60,.55),ruido=4);cro=M('cro',(.62,.64,.66),r=.2);crt=M('crt',(.36,.25,.14),ruido=7)
# ── paredes, piso, techo
def plano(pts,m,cx=1,cy=1):
    bm=bmesh.new();p=[V(q) for q in pts];g=[[bm.verts.new(p[0].lerp(p[1],i/cx).lerp(p[3].lerp(p[2],i/cx),j/cy)) for i in range(cx+1)] for j in range(cy+1)]
    for j in range(cy):
        for i in range(cx):bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
    me=bpy.data.meshes.new('m');bm.normal_update();c=V((0,0,2.2))
    for f in bm.faces:
        if f.normal.dot(c-f.calc_center_median())<0:f.normal_flip()
    bm.to_mesh(me);bm.free();me.materials.append(m);o=bpy.data.objects.new('o',me);S.collection.objects.link(o);GR['A'].append(o)
piso=M('piso',(.95,.93,.90),img=T+'vereda.jpg',rep=4.2,ruido=.9,mul=.62);lad=M('lad',(1.,.92,.86),img=T+'ladrillo.jpg',rep=2.6,ruido=.8,mul=1.0);zoc=M('zoc',(.16,.018,.035),ruido=1.6,r=.4);tec=M('tec',(.20,.21,.21),ruido=2)
plano([(-W,-W,0),(W,-W,0),(W,W,0),(-W,W,0)],piso)
z1=1.25
for a,b in(((-W,W),(W,W)),((W,W),(W,-W)),((W,-W),(-W,-W)),((-W,-W),(-W,W))):
    plano([(*a,0),(*b,0),(*b,z1),(*a,z1)],zoc);plano([(*a,z1),(*b,z1),(*b,Hh),(*a,Hh)],lad)
plano([(-W,-W,Hh),(W,-W,Hh),(W,W,Hh),(-W,W,Hh)],tec)
for x,y,sx,sy in((0,W-.02,2*W,.05),(0,-W+.02,2*W,.05),(W-.02,0,.05,2*W),(-W+.02,0,.05,2*W)):caja(x,y,z1+.03,sx,sy,.07,cob)
# marcas en el piso y rejilla
for s in(-1,1):
    for k in range(13):caja(s*1.75,-3.+k*.5,.004,.12,.27,.006,ama if k%2 else osc,b=0)
for k in range(9):caja(-1.6+k*.4,-3.3,.004,.27,.12,.006,ama if k%2 else osc,b=0)
for k in range(16):caja(-3.+k*.4,4.35,.008,.3,.28,.012,osc,b=0)
for k in range(5):
    x,y=random.uniform(-3.5,3.5),random.uniform(-4,3.8);cil(x,y,.0025,random.uniform(.15,.5),.003,M('aceite',(.03,.028,.026),r=.3),n=22)
# vigas, caños y tubos de luz
for y in(-5,-1.7,1.7,5):
    caja(0,y,4.55,2*W,.16,.05,osc);caja(0,y,4.42,2*W,.05,.24,osc);caja(0,y,4.30,2*W,.16,.04,osc)
tubo([(-7.7,-7.6,4.1),(-7.7,7.7,4.1),(7.6,7.7,4.1)],.05,cob);tubo([(-7.55,-7.6,3.92),(-7.55,7.6,3.92)],.03,acero);tubo([(7.7,7.6,0),(7.7,7.6,4.1)],.06,acero)
luz=M('luz',(1,1,1));LU=[]
for x in(-3.2,0,3.2):
    for y in(-3.,1.4):
        caja(x,y,4.12,.34,2.6,.06,bla);[LU.append((x+q,y)) for q in(-.09,.09)];tubo([(x,y-1,4.15),(x,y-1,4.6)],.008,osc,5);tubo([(x,y+1,4.15),(x,y+1,4.6)],.008,osc,5)
        for q in(-.09,.09):cil(x+q,y,4.06,.028,2.4,luz,'Y',8,g='L')
# ── herramientas
def llave(x,z,l,s=1,y=W-.12):
    r=.028*s+l*.055;caja(x,y,z,l*.075,.014,l*.8,cro,b=.004);toro(x,y,z-l*.45,r,r*.36,cro,'Y',14,6)
    bm=bmesh.new();
    for i in range(9):
        a=math.radians(130+280*i/8);p=(math.cos(a)*r,0,math.sin(a)*r)
    bm.free();caja(x-r*.7,y,z+l*.46,r*.55,.016,r*1.7,cro,b=.004,ry=-.18);caja(x+r*.7,y,z+l*.46,r*.55,.016,r*1.7,cro,b=.004,ry=.18);caja(x,y,z+l*.40,r*1.7,.016,r*.7,cro,b=.004)
def martillo(x,z,y=W-.12):tubo([(x,y,z-.2),(x,y,z+.12)],.014,mad);caja(x,y,z+.15,.15,.04,.045,osc,b=.006);cil(x+.085,y,z+.15,.026,.05,acero,'X',12)
def destor(x,z,m,l=.26,y=W-.12):cil(x,y,z+l*.35,.019,l*.42,m,'Z',8,b=.004);cil(x,y,z-l*.12,.006,l*.55,cro,'Z',6)
def pinza(x,z,m,y=W-.12):
    for s in(-1,1):tubo([(x+s*.045,y,z-.13),(x+s*.022,y,z-.02),(x,y,z+.02)],.011,m,6)
    caja(x,y,z+.055,.032,.018,.075,acero,b=.004)
def sierra(x,z,y=W-.12):tubo([(x-.2,y,z-.03),(x-.2,y,z+.07),(x+.16,y,z+.07),(x+.16,y,z-.03)],.008,rojo,6);caja(x-.02,y,z-.03,.36,.004,.016,acero,b=0);caja(x+.2,y,z+.0,.05,.026,.12,osc,b=.01)
# tablero de herramientas (madera agujereada) y banco
caja(-4.7,W-.05,2.45,4.7,.05,1.45,M('tab',(.17,.23,.20),ruido=3));
for z in np.arange(1.83,3.1,.11):
    for x in np.arange(-6.95,-2.4,.11):
        if random.random()<.5:caja(x,W-.074,z,.012,.004,.012,osc,b=0)
for k in range(9):llave(-6.85+k*.17,2.78,.52-.035*k)
for k in range(6):destor(-5.2+k*.1,2.86,(rojo,ama,azu,ver,rojo,ama)[k],.30-.012*k)
martillo(-4.42,2.78);martillo(-4.18,2.78);pinza(-3.9,2.80,rojo);pinza(-3.72,2.80,azu);pinza(-3.54,2.80,ama);sierra(-3.0,2.82)
for k in range(7):toro(-6.8+k*.24,W-.1,2.12,.07-.006*k,.012,cro,'Y',14,6)
tubo([(-4.9,W-.1,2.02),(-4.9,W-.1,2.36)],.018,cro);tubo([(-4.9,W-.1,2.36),(-4.72,W-.1,2.4)],.02,cro);caja(-4.35,W-.12,2.12,.07,.06,.36,ama);cil(-4.35,W-.13,2.36,.05,.1,osc,'Z',12)
for k in range(3):toro(-3.75+k*.0,W-.11-k*.02,2.12,.13,.011,(osc,rojo,osc)[k],'Y',20,6)
cil(-3.2,W-.13,2.13,.10,.08,acero,'Y',18);tubo([(-2.72,W-.1,2.0),(-2.72,W-.1,2.32)],.012,cro)
caja(-4.7,W-.48,.93,5.0,.86,.09,mad,b=.015)
for x in(-7.05,-4.7,-2.35):
    for y in(W-.14,W-.82):caja(x,y,.45,.1,.1,.9,mad2)
caja(-4.7,W-.45,.28,4.8,.7,.04,mad2)
for k in range(4):caja(-3.9+k*.0-(0 if k<2 else .0),W-.86,.80-.16*k if k<3 else .32,.95,.05,.14,mad2);cil(-3.9,W-.9,.80-.16*min(k,2),.018,.05,cro,'Y',8)
# morsa, cajas, latas, mate y radio sobre el banco
caja(-6.3,W-.66,1.05,.22,.3,.14,azu);caja(-6.3,W-.86,1.14,.24,.05,.14,azu);cil(-6.3,W-.95,1.1,.016,.26,cro,'Y',8);tubo([(-6.42,W-1.07,1.1),(-6.18,W-1.07,1.1)],.009,cro,6)
caja(-5.45,W-.4,1.08,.5,.26,.2,rojo,b=.02);tubo([(-5.6,W-.4,1.19),(-5.6,W-.4,1.25),(-5.3,W-.4,1.25),(-5.3,W-.4,1.19)],.01,osc,6)
for k,(m,h) in enumerate(((ver,.22),(ama,.17),(bla,.24),(azu,.18))):cil(-4.75+k*.17,W-.25,.975+h/2,.06,h,m,'Z',14);cil(-4.75+k*.17,W-.25,.985+h,.045,.02,cro,'Z',12)
cil(-4.0,W-.6,1.03,.045,.1,mad2,'Z',14,r2=.05);tubo([(-4.0,W-.6,1.06),(-3.96,W-.6,1.2)],.006,cro,6);cil(-3.82,W-.55,1.11,.055,.27,ver,'Z',14);cil(-3.82,W-.55,1.27,.03,.05,osc,'Z',10)
caja(-3.1,W-.35,1.10,.52,.16,.26,mad2,b=.02);[cil(-3.24+k*.28,W-.44,1.10,.085,.015,osc,'Y',18) for k in range(2)];tubo([(-2.9,W-.33,1.22),(-2.7,W-.33,1.6)],.005,cro,5)
tubo([(-5.9,W-.3,.98),(-5.9,W-.3,1.35),(-5.75,W-.6,1.55)],.012,osc,6);cil(-5.75,W-.66,1.50,.10,.14,rojo,'Z',16,r2=.03)
# cajonera roja con ruedas
for k,(x,h) in enumerate(((3.0,1.25),(4.15,1.55))):
    caja(x,W-.42,.12+h/2,1.05,.6,h,rojo,b=.02)
    n=6 if k==0 else 8
    for q in range(n):z=.24+q*(h-.16)/n+.05;caja(x,W-.735,z,.95,.02,(h-.2)/n-.025,rojo,b=.004);caja(x,W-.76,z+.03,.7,.02,.018,cro,b=.004)
    for a in(-.42,.42):cil(x+a,W-.62,.06,.06,.04,gom,'X',14)
caja(3.0,W-.42,1.42,.55,.35,.12,osc);cil(3.35,W-.35,1.45,.07,.18,ama,'Z',14)
# estantería con cajas y bidones
for x in(5.2,7.5):
    for y in(W-.1,W-.62):caja(x,y,1.35,.05,.05,2.7,acero,b=0)
for z in(.25,.95,1.65,2.35):caja(6.35,W-.36,z,2.4,.58,.04,acero)
random.seed(9)
for z in(.27,.97,1.67,2.37):
    x=5.4
    while x<7.25:
        w=random.uniform(.18,.42);t=random.random();h=random.uniform(.2,.46)
        if t<.42:caja(x+w/2,W-.36+random.uniform(-.05,.05),z+h/2,w,.36,h,crt,rz=random.uniform(-.08,.08))
        elif t<.72:
            r=min(w/2,.13);cil(x+r,W-.36,z+h/2,r,h,random.choice((azu,ver,ama,rojo,bla)),'Z',16,b=.01);w=2*r
        else:caja(x+w/2,W-.36,z+.17,w*.9,.2,.34,random.choice((rojo,ama,azu)),b=.03);cil(x+w/2+.05,W-.36,z+.37,.025,.05,osc,'Z',10)
        x+=w+.05
# cubiertas en rack (izquierda) y apiladas
def cubierta(x,y,z,eje,R=.33,a=.24,llanta=True):
    toro(x,y,z,R-.085,.10,gom,eje,26,10);cil(x,y,z,R-.02,a*.62,gom,eje,26,b=.02)
    if llanta:cil(x,y,z,R-.13,a*.9,acero,eje,18,b=.02);cil(x,y,z,.05,a*.98,osc,eje,10)
for z in(.62,1.55,2.48):
    for y in(-3.6,-.2):caja(-W+.5,y,z-.32,.06,.06,.06,osc)
    tubo([(-W+.25,-3.75,z-.27),(-W+.25,-.05,z-.27)],.022,acero);tubo([(-W+.68,-3.75,z-.27),(-W+.68,-.05,z-.27)],.022,acero)
    for k in range(8):
        if random.random()<.88:cubierta(-W+.47,-3.4+k*.43,z,'Y',.33,.25,k%3!=0)
for y in(-3.75,-.05):
    for x in(-W+.2,-W+.72):caja(x,y,1.42,.05,.05,2.84,azu,b=0)
for x,y,n in((-6.6,3.0,4),(-7.2,3.55,3),(6.9,-6.7,4)):
    for k in range(n):cubierta(x+random.uniform(-.03,.03),y+random.uniform(-.03,.03),.13+k*.25,'Z',.36,.26,False)
# compresor
cil(-6.9,5.2,.48,.26,1.15,rojo,'Y',24,b=.06);caja(-6.9,5.05,.84,.3,.42,.22,osc);cil(-6.9,5.45,.86,.12,.12,acero,'Y',16);cil(-6.62,5.0,.9,.07,.03,bla,'X',16)
for y in(4.8,5.6):cil(-6.68,y,.13,.13,.07,gom,'X',16);cil(-7.12,y,.13,.13,.07,gom,'X',16)
toro(-7.55,4.3,1.75,.2,.05,ama,'X',22,8);toro(-7.52,4.3,1.75,.2,.04,ama,'X',22,8)
# motor en su soporte (derecha)
mx,my=6.0,1.6;caja(mx,my,.95,.62,.95,.42,acero,b=.04);caja(mx-.2,my,1.27,.26,.98,.2,rojo,rz=0,b=.03,ry=-.5);caja(mx+.2,my,1.27,.26,.98,.2,rojo,b=.03,ry=.5);caja(mx,my,1.42,.26,.7,.16,osc,b=.03);cil(mx,my,1.55,.2,.09,cro,'Z',22,b=.02)
for s in(-1,1):
    for k in range(4):tubo([(mx+s*.3,my-.36+k*.24,1.08),(mx+s*.46,my-.36+k*.24,1.0),(mx+s*.5,my-.2+k*.14,.7)],.035,cob,8)
    tubo([(mx+s*.5,my-.45,.68),(mx+s*.5,my+.6,.62)],.05,cob,10)
cil(mx,my-.54,.95,.17,.05,osc,'Y',22);cil(mx+.17,my-.54,1.24,.09,.05,osc,'Y',18);cil(mx-.2,my-.54,1.18,.08,.05,cro,'Y',18);toro(mx,my-.56,1.06,.24,.018,gom,'Y',24,6)
caja(mx,my+.62,.8,.5,.06,.5,ama);tubo([(mx,my+.75,.1),(mx,my+.75,.95)],.05,ama);tubo([(mx-.5,my+.75,.08),(mx+.5,my+.75,.08)],.045,ama);tubo([(mx,my+.75,.08),(mx,my-.7,.08)],.045,ama)
# guinche
gx,gy=6.6,3.6;tubo([(gx,gy+.9,.12),(gx,gy+.9,2.05),(gx,gy-.75,2.35)],.06,rojo,8);tubo([(gx,gy+.7,.9),(gx,gy+.2,2.1)],.04,osc,8)
for s in(-1,1):tubo([(gx,gy+.9,.12),(gx+s*.45,gy-.8,.1)],.05,rojo,8);cil(gx+s*.45,gy-.8,.05,.05,.05,gom,'X',12)
tubo([(gx,gy-.72,2.3),(gx,gy-.72,1.75)],.012,cro,6);toro(gx,gy-.72,1.68,.06,.016,cro,'X',14,6)
# heladera, sillón y mesita con facturas
caja(7.45,-1.3,.85,.72,.75,1.7,M('hel',(.42,.60,.56),r=.35,ruido=2),b=.06);caja(7.07,-1.3,1.28,.02,.7,.02,osc,b=0);tubo([(7.05,-1.58,1.38),(7.05,-1.58,1.6)],.014,cro,6);tubo([(7.05,-1.58,.9),(7.05,-1.58,1.16)],.014,cro,6)
cu=M('cuero',(.15,.055,.03),r=.45,ruido=4);caja(7.2,-3.9,.28,.85,2.0,.3,cu,b=.07);caja(7.56,-3.9,.66,.24,2.0,.62,cu,b=.09)
for y in(-4.95,-2.85):caja(7.2,y,.45,.9,.22,.5,cu,b=.08)
for y in(-4.36,-3.44):caja(7.1,y,.48,.72,.86,.16,cu,b=.06)
caja(5.9,-3.9,.38,.55,.9,.05,mad);[caja(5.9+a*.22,-3.9+b*.38,.18,.05,.05,.36,mad2) for a in(-1,1) for b in(-1,1)];caja(5.95,-4.05,.43,.3,.24,.03,crt);cil(5.82,-3.6,.46,.045,.11,mad2,'Z',12);cil(6.0,-3.55,.5,.05,.2,acero,'Z',14)
# portón y lockers en la pared del frente
for k in range(13):caja(0,-W+.09,.17+k*.27,5.6,.05,.255,M('por',(.34,.37,.38),ruido=2) if k%2 else M('por2',(.28,.31,.32),ruido=2),b=.01)
for x in(-2.95,2.95):caja(x,-W+.12,1.8,.2,.2,3.6,ama)
cil(0,-W+.2,3.72,.2,6.0,acero,'X',18)
for k in range(5):caja(-7.3+k*.62,-W+.28,1.0,.58,.5,1.95,(azu,azu,ver,azu,azu)[k],b=.015);[caja(-7.3+k*.62,-W+.54,1.6+q*.06,.3,.01,.015,osc,b=0) for q in range(4)];caja(-7.1+k*.62,-W+.55,1.05,.02,.02,.14,cro)
# conos, bidones y gato
for x,y in((3.6,-6.4),(4.1,-6.9),(-3.9,5.9)):cil(x,y,.27,.13,.5,M('nar',(.75,.16,.02),ruido=5),'Z',18,r2=.025);caja(x,y,.02,.36,.36,.035,M('nar',(.75,.16,.02)));cil(x,y,.32,.088,.09,bla,'Z',18,r2=.066)
for k in range(2):cil(5.1+k*.7,-6.9,.45,.29,.88,(azu,rojo)[k],'Z',26,b=.015);toro(5.1+k*.7,-6.9,.3,.295,.013,(azu,rojo)[k],'Z',26,6);toro(5.1+k*.7,-6.9,.6,.295,.013,(azu,rojo)[k],'Z',26,6)
caja(-2.6,3.4,.12,.36,.95,.12,rojo,rz=.4,b=.03);tubo([(-2.77,3.8,.2),(-3.0,4.5,.95)],.02,osc,8);cil(-2.45,3.05,.2,.08,.1,acero,'Z',14)
# escalera
for s in(-.2,.2):tubo([(2.0+s,W-.5,0),(2.0+s,W-.08,3.2)],.025,mad)
for k in range(9):tubo([(1.8,W-.5+.42*(k+1)/10,3.2*(k+1)/10),(2.2,W-.5+.42*(k+1)/10,3.2*(k+1)/10)],.018,mad,6)
# láminas
cuadro(W-.03,3.4,2.55,1.35,1.9,'l_vuelta',(-1,0,0));cuadro(W-.03,-3.9,2.45,3.0,1.4,'l_patentes',(-1,0,0));cuadro(W-.03,.3,2.6,1.7,2.4,'l_mapa',(-1,0,0));cuadro(-W+.03,2.2,2.5,1.9,1.1,'l_pizarra',(1,0,0));cuadro(-W+.03,5.6,2.6,1.7,1.7*.6,'l_ad0',(1,0,0));cuadro(-W+.03,-5.6,2.4,1.9,1.9*.6,'l_ad2',(1,0,0));cuadro(5.2,-W+.03,2.9,2.0,1.2,'l_ad1',(0,1,0));cuadro(-5.6,-W+.03,3.1,1.8,1.08,'l_ad3',(0,1,0));cuadro(4.6,W-.03,3.75,2.4,1.0,'l_ad1',(0,-1,0))
# reloj
cil(.2,W-.05,3.0,.24,.05,osc,'Y',28);cil(.2,W-.08,3.0,.21,.03,bla,'Y',28);caja(.2,W-.1,3.06,.018,.01,.14,osc,b=0);caja(.25,W-.1,3.0,.11,.01,.014,rojo,b=0)
# ── luces para hornear
def area(p,sx,sy,e,c=(1,.97,.9),rot=(0,0,0)):
    l=bpy.data.lights.new('l','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=c;o=bpy.data.objects.new('l',l);o.location=p;o.rotation_euler=rot;S.collection.objects.link(o)
for x in(-3.2,0,3.2):
    for y in(-3.,1.4):area((x,y,4.02),.3,2.4,95,(1,.95,.86))
area((.9,W-.35,3.7),4.6,.9,85,(1,.42,.12),(math.radians(-90),0,0));area((-4.7,W-.6,3.5),4.2,.2,30,(1,.85,.65),(math.radians(-35),0,0))
W_=bpy.data.worlds.new('w');S.world=W_;W_.use_nodes=True;W_.node_tree.nodes['Background'].inputs[0].default_value=(.05,.06,.08,1)
# ── unir, desplegar y hornear
def unir(L,n):
    with bpy.context.temp_override(active_object=L[0],object=L[0],selected_editable_objects=L,selected_objects=L):bpy.ops.object.join()
    L[0].name=n;return L[0]
O={k:unir(v,k) for k,v in GR.items()};print('caras',{k:len(o.data.polygons) for k,o in O.items()})
R=2048
for k in 'AB':
    o=O[k];
    if not o.data.uv_layers.get('luz'):o.data.uv_layers.new(name='luz')
    o.data.uv_layers['luz'].active=True;o.data.uv_layers['luz'].active_render=True;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0012 if k=='B' else .004,area_weight=0,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
O['L'].hide_render=True
def hornea(k,tipo,res,sp):
    im=bpy.data.images.new(k+tipo,res,res,float_buffer=True);im.colorspace_settings.name='Linear Rec.709'
    for m in O[k].data.materials:
        t=m.node_tree;n=t.nodes.get('horno') or t.nodes.new('ShaderNodeTexImage');n.name='horno';n.image=im;t.nodes.active=n;[setattr(q,'select',q==n) for q in t.nodes]
    bpy.ops.object.select_all(action='DESELECT');O[k].select_set(True);bpy.context.view_layer.objects.active=O[k];S.cycles.samples=sp
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'} if tipo=='c' else {'DIRECT','INDIRECT'},margin=6,use_clear=True)
    a=np.empty(res*res*4,'f');im.pixels.foreach_get(a);np.save(D+f'h_{k}{tipo}.npy',a.reshape(res,res,4)[::-1,:,:3]);print('horneado',k,tipo,flush=True)
if 'nobake' not in sys.argv:
    S.cycles.max_bounces=5;S.cycles.use_fast_gi=False
    for k in 'AB':hornea(k,'c',R,4);hornea(k,'l',1024,110)
# ── malla para el juego
import json,struct
out=bytearray();ind={}
def pon(x):
    while len(out)%4:out.append(0)
    q=len(out);out.extend(x.tobytes());return q
for k,o in O.items():
    me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles)*3;li=np.empty(n,'i');me.loop_triangles.foreach_get('loops',li);vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi);co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);p=co[vi[li]];p=np.c_[p[:,0],p[:,2],-p[:,1]]
    if k!='L':uv=np.empty(len(me.loops)*2,'f');me.uv_layers['luz'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[li]
    else:uv=np.zeros((n,2),'f')
    q=np.c_[np.round(p/9*32767),np.zeros(n),np.round(uv.clip(0,1)*65535)-32768].astype('<i2');u,inv=np.unique(q,axis=0,return_inverse=True);inv=inv.ravel();e={'n':len(u),'p':pon(u[:,:4].astype('<i2')),'u':pon((u[:,4:].astype('i4')+32768).astype('<u2')),'i':pon(inv.astype('<u4')),'m':n};ind[k]=e
h=json.dumps(ind).encode();h+=b' '*(-len(h)%4);open('/home/claude/asfalto-mojado/mod/taller.bin','wb').write(struct.pack('<I',len(h))+h+out);print('taller',len(out),{k:(v['n'],v['m']//3) for k,v in ind.items()})

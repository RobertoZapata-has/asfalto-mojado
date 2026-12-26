# Plátano, olivo y algarrobo con corteza de verdad, renderizados con transparencia (reemplazan al árbol único de antes)
import bpy,numpy as np,math,sys
SAL='/tmp/ar/';rg=np.random.default_rng(11)
u=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.use_denoising=False;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(.72,.84,1,1);b.inputs[1].default_value=.62
    l=bpy.data.lights.new('s','SUN');l.energy=4.2;l.angle=.08;l.color=(1,.94,.82);o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(46),math.radians(-30),0);S.collection.objects.link(o);return S
def corteza(tipo):
    m=bpy.data.materials.new('c');m.use_nodes=True;t=m.node_tree;N,L=t.nodes,t.links;b=N['Principled BSDF'];b.inputs['Roughness'].default_value=.9
    co=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');L.new(co.outputs['Object'],mp.inputs[0]);bu=N.new('ShaderNodeBump');L.new(bu.outputs[0],b.inputs['Normal']);cr=N.new('ShaderNodeValToRGB')
    if tipo=='platano': # manchones que se descascaran
        v=N.new('ShaderNodeTexNoise');v.inputs['Scale'].default_value=2.6;v.inputs['Detail'].default_value=2.5;mp.inputs['Scale'].default_value=(1.7,1.7,.75);L.new(mp.outputs[0],v.inputs['Vector']);cr.color_ramp.interpolation='CONSTANT'
        e=cr.color_ramp.elements;e[0].position=0;e[0].color=(.12,.10,.065,1);e[1].position=.42;e[1].color=(.27,.25,.17,1)
        for p,c in((.5,(.50,.47,.35,1)),(.58,(.20,.20,.12,1)),(.64,(.42,.36,.24,1))):q=e.new(p);q.color=c
        L.new(v.outputs[0],cr.inputs[0]);bu.inputs['Strength'].default_value=.6;bu.inputs['Distance'].default_value=.05;L.new(cr.outputs[0],bu.inputs['Height'])
    else: # grietas a lo largo
        v=N.new('ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=9 if tipo=='olivo' else 8;mp.inputs['Scale'].default_value=(1,1,.2);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=4;n.inputs['Detail'].default_value=6;L.new(mp.outputs[0],n.inputs['Vector']);mi=N.new('ShaderNodeMixRGB');mi.inputs[0].default_value=.22;L.new(mp.outputs[0],mi.inputs[1]);L.new(n.outputs['Color'],mi.inputs[2]);L.new(mi.outputs[0],v.inputs['Vector']);L.new(v.outputs[0],cr.inputs[0]);e=cr.color_ramp.elements;e[0].position=.0;e[1].position=.3
        e[0].color,e[1].color=((.05,.042,.032,1),(.34,.30,.24,1)) if tipo=='olivo' else ((.022,.014,.01,1),(.19,.125,.08,1));bu.inputs['Strength'].default_value=1;bu.inputs['Distance'].default_value=.09;L.new(cr.outputs[0],bu.inputs['Height'])
    L.new(cr.outputs[0],b.inputs['Base Color']);return m
def hoja(tr):
    m=bpy.data.materials.new('h');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='c';t.links.new(a.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.45
    q=t.nodes.new('ShaderNodeBsdfTranslucent');t.links.new(a.outputs[0],q.inputs[0]);x=t.nodes.new('ShaderNodeMixShader');x.inputs[0].default_value=tr;t.links.new(b.outputs[0],x.inputs[1]);t.links.new(q.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],t.nodes['Material Output'].inputs[0]);return m
def malla(V,F,m,C=None,liso=False):
    n,k=F.shape;me=bpy.data.meshes.new('m');me.vertices.add(len(V));me.vertices.foreach_set('co',V.reshape(-1).astype('f'));me.loops.add(n*k);me.loops.foreach_set('vertex_index',F.reshape(-1).astype('i'));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n)*k);me.update(calc_edges=True)
    if liso:me.polygons.foreach_set('use_smooth',np.ones(n,bool))
    if C is not None:me.color_attributes.new('c','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[C,np.ones(len(C))].reshape(-1).astype('f'))
    me.materials.append(m);o=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(o)
def tubo(P,R,m,nervio=0,n=18): # tubo liso que sigue la curva P, con nervaduras
    P=np.array(P);R=np.array(R);T=u(np.gradient(P,axis=0));x=np.array([1.,.1,0]);V=[];a=np.arange(n)/n*math.tau;f=rg.uniform(0,6.28,3)
    for i in range(len(P)):
        x=u(x-T[i]*(x@T[i]));y=np.cross(T[i],x);r=R[i]*(1+nervio*(np.sin(a*3+f[0]+i*.35)*.6+np.sin(a*5+f[1]-i*.22)*.4));V.append(P[i]+np.outer(np.cos(a)*r,x)+np.outer(np.sin(a)*r,y))
    I=np.arange(len(P)-1)[:,None]*n+np.arange(n)[None];J=np.arange(len(P)-1)[:,None]*n+(np.arange(n)[None]+1)%n;malla(np.concatenate(V),np.stack([I,J,J+n,I+n],-1).reshape(-1,4),m,None,True)
def rama(p,d,l,r,n,o,mc,pun): # crece torciéndose y se divide
    k=9;P=[p];R=[r];g=rg.normal(0,1,3)*np.array([1,1,.4]);q=p
    for i in range(k):
        g=g*.75+rg.normal(0,1,3)*np.array([1,1,.45])*.6;d=u(d+g*o['tor']+np.array([0,0,o['sube'][min(n,len(o['sube'])-1)]]));q=q+d*l/k;P.append(q);R.append(r*(1-(1-o['af'])*(i+1)/k))
    if n==0:R=[r*1.6*(1-.47*min(1,i/3))if i<3 else x for i,x in enumerate(R)] if o['pie'] else R
    tubo(P,R,mc,o['nerv']*(1 if n<2 else .3),22 if n<2 else 9)
    if n>=o['niv']:pun.append(np.array(P));return
    if n>=o['niv']-1:pun.append(np.array(P)[4:])
    m=o['hijos'][n];a0=rg.uniform(0,6.28)
    for j in range(m):
        a=a0+j*math.tau/m+rg.normal(0,.3);x=u(np.cross(d,np.array([.2,.9,.1])));y=np.cross(d,x);ab=o['ab'][n]*rg.uniform(.75,1.25);e=u(d*math.cos(ab)+(x*math.cos(a)+y*math.sin(a))*math.sin(ab));rama(q-d*r*.3,e,l*o['ac'][n]*rg.uniform(.8,1.15),R[-1]*rg.uniform(.68,.84),n+1,o,mc,pun)
def follaje(pun,o,n):
    seg=[(p[i],p[i+1]) for p in pun for i in range(len(p)-1)];A=np.array([s[0] for s in seg]);B=np.array([s[1] for s in seg]);i=rg.integers(0,len(A),n);t=rg.uniform(0,1,n)[:,None];d=rg.normal(0,1,(n,3));d=u(d)*rg.uniform(0,1,n)[:,None]**.45*o['mata'];d[:,2]*=.7;p=A[i]*(1-t)+B[i]*t+d;p[:,2]-=o['cae']*rg.uniform(0,1,n)**2
    c0=p.mean(0);no=u(u(p-c0)*.9+rg.normal(0,.62,(n,3))+np.array([0,0,.55]));ta=u(rg.normal(0,1,(n,3))+np.array([0,0,-.5]));ta=u(ta-no*(ta*no).sum(1,keepdims=True));b=np.cross(no,ta);L=rg.uniform(*o['largo'],n)[:,None];W=L*o['fino'];F=o['forma']
    V=np.stack([p+ta*L*y+b*W*x-no*L*(.18*abs(x)+.10*y*y) for x,y in F],1);q=rg.uniform(0,1,n)[:,None]**1.2;C=np.array(o['c0'])*(1-q)+np.array(o['c1'])*q;am=rg.uniform(0,1,n)<o['seco'];C[am]=np.array([.42,.30,.06])*rg.uniform(.7,1.1,(am.sum(),1));k=len(F);malla(V.reshape(-1,3),np.arange(n*k).reshape(n,k),hoja(o['luz']),np.repeat(C,k,0))
ROMBO=[(0,-.5),(.5,-.1),(.3,.28),(0,.5),(-.3,.28),(-.5,-.1)]
MANO=[(0,-.42),(.28,-.36),(.52,-.05),(.27,.04),(.36,.33),(.11,.24),(0,.55),(-.11,.24),(-.36,.33),(-.27,.04),(-.52,-.05),(-.28,-.36)]
E={'platano':dict(tr=(.0,2.1,.25),tor=.06,af=.74,sube=[.10,.09,.04,-.03],pie=1,nerv=.05,niv=4,hijos=[4,3,3,3],ab=[.72,.72,.75,.8],ac=[.92,.82,.74,.66],mata=.62,cae=.5,largo=(.17,.31),fino=1.05,forma=MANO,c0=(.055,.13,.02),c1=(.20,.31,.055),seco=.02,luz=.42,n=36000,alto=9.2),
 'olivo':dict(tr=(.14,1.2,.25),tor=.14,af=.72,sube=[.1,.12,.05,0],pie=1,nerv=.20,niv=4,hijos=[3,3,3,3],ab=[.8,.65,.65,.7],ac=[.85,.72,.66,.6],mata=.36,cae=.18,largo=(.09,.17),fino=.26,forma=ROMBO,c0=(.085,.115,.055),c1=(.30,.35,.22),seco=.0,luz=.22,n=60000,alto=5.0),
 'algarrobo':dict(tr=(.16,1.7,.23),tor=.13,af=.74,sube=[.14,.13,.07,0],pie=1,nerv=.13,niv=4,hijos=[3,3,3,3],ab=[.72,.72,.75,.8],ac=[1.0,.84,.76,.7],mata=.62,cae=.5,largo=(.08,.17),fino=.36,forma=ROMBO,c0=(.06,.10,.02),c1=(.23,.28,.07),seco=.012,luz=.35,n=62000,alto=6.0)}
def hacer(e,k,px=896,sp=44):
    global rg
    rg=np.random.default_rng({'platano':40,'olivo':70,'algarrobo':90}[e]+k);S=limpia();o=E[e];pun=[];ld,l,r=o['tr'];rama(np.zeros(3)-np.array([0,0,.05]),u(np.array([ld*(k-1),.03,1.])),l,r,0,o,corteza(e),pun);follaje(pun,o,o['n']);H=max(p[:,2].max() for p in pun)+o['mata'];
    X=np.concatenate([p[:,0] for p in pun]);x0,x1=min(X.min()-o['mata'],-.3),max(X.max()+o['mata'],.3);an=max(H,x1-x0,2*max(-x0,x1))*1.03;print(e,k,'alto',round(H,2),'ancho',round(x1-x0,2),'cuadro',round(an,2),flush=True)
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=an;c.clip_end=200;q=bpy.data.objects.new('c',c);S.collection.objects.link(q);S.camera=q;q.location=(0,-60,an/2-.02);q.rotation_euler=(math.pi/2,0,0)
    S.render.resolution_x=S.render.resolution_y=px;S.cycles.samples=sp;S.render.filepath=f'{SAL}pl_{e}{k}.png';bpy.ops.render.render(write_still=True)
a=sys.argv[1:];px=int(a[0]) if a else 896
for e in(a[1:] or E):
    for k in range(3):hacer(e,k,px,12 if px<600 else 44)

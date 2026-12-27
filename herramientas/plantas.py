# Álamos, pinos nevados, parras y suelo con pasto, renderizados con transparencia para usar como láminas en el juego
import bpy,numpy as np,math,sys
rg=np.random.default_rng(5)
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.use_denoising=False;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.render.image_settings.color_mode='RGBA'
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
    l=bpy.data.lights.new('s','SUN');l.energy=3.2;l.angle=.15;l.color=(1,.95,.85);o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(48),math.radians(-22),0);S.collection.objects.link(o);return S
def mat(n,trans=0,r=.7):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='c';t.links.new(a.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=r
    if trans:
        tr=t.nodes.new('ShaderNodeBsdfTranslucent');t.links.new(a.outputs[0],tr.inputs[0]);mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=trans;t.links.new(b.outputs[0],mx.inputs[1]);t.links.new(tr.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],t.nodes['Material Output'].inputs[0])
    return m
def caras(P,C,m,k=4): # P (n,k,3) C (n,3)
    n=len(P);me=bpy.data.meshes.new('m');me.vertices.add(n*k);me.vertices.foreach_set('co',P.reshape(-1).astype('f'));me.loops.add(n*k);me.loops.foreach_set('vertex_index',np.arange(n*k));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n)*k);me.update(calc_edges=True)
    a=me.color_attributes.new('c','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.repeat(np.c_[C,np.ones(n)],k,0).reshape(-1).astype('f'));o=bpy.data.objects.new('o',me);me.materials.append(m);bpy.context.scene.collection.objects.link(o);return o
def u(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)
def hojas(p,n,t,l,w): # rombos: centro p, normal n, dirección t
    t=u(t-n*(t*n).sum(-1,keepdims=True));b=np.cross(n,t);l=np.asarray(l).reshape(-1,1);w=np.asarray(w).reshape(-1,1);return np.stack([p-t*l*.5,p+b*w*.5-t*l*.08,p+t*l*.5,p-b*w*.5-t*l*.08],1)
def ramas(a,b,ra,rb,c,m): # prismas de 5 lados
    n=len(a);t=u(b-a);x=u(np.cross(t,np.array([.3,.5,.81])));y=np.cross(t,x);P=[];C=[]
    for i in range(5):
        q,r=i*math.tau/5,(i+1)*math.tau/5;d=lambda q:x*math.cos(q)+y*math.sin(q);P.append(np.stack([a+d(q)*ra[:,None],a+d(r)*ra[:,None],b+d(r)*rb[:,None],b+d(q)*rb[:,None]],1));C.append(c*(.8+.2*math.cos(q)))
    return caras(np.concatenate(P),np.concatenate(C),m)
def toma(S,f,w,h,an,cx,cy,al,sp=40,arriba=False):
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(an,al);c.clip_end=200;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o
    if arriba:o.location=(cx,cy,30)
    else:o.location=(cx,-60,cy);o.rotation_euler=(math.pi/2,0,0)
    S.render.resolution_x=w;S.render.resolution_y=h;S.cycles.samples=sp;S.render.filepath='/home/claude/auto/'+f;bpy.ops.render.render(write_still=True)
def alamo(k):
    S=limpia();H=16.;n=30000;hj=mat('h',.4);tr=mat('t')
    ph=rg.uniform(0,6.28,8)
    R=lambda z,a:(.25+1.75*np.sin(np.clip((z-1.6)/(H-1.6),0,1)**.62*np.pi)**.75*(1-.35*z/H))*(1+.16*np.sin(a*3+z*.9+ph[0])+.13*np.sin(a*5-z*1.7+ph[1]))
    nb=170;zb=rg.uniform(1.8,H*.86,nb);ab=rg.uniform(0,6.28,nb);lb=rg.uniform(1.8,3.6,nb)*(1-.45*zb/H);base=np.c_[np.zeros(nb),np.zeros(nb),zb]+0;rr=R(zb+lb*.75,ab)*rg.uniform(.55,1.02,nb)
    pun=np.c_[np.cos(ab)*rr,np.sin(ab)*rr,zb+lb];ramas(base,pun,.045*np.ones(nb),.012*np.ones(nb),np.tile([.22,.19,.15],(nb,1)),tr)
    ramas(np.array([[0,0,0],[0,0,5.],[0,0,11.]]),np.array([[0.05,0,5.],[0,0,11.],[0,0,H-.5]]),np.array([.24,.17,.09]),np.array([.17,.09,.02]),np.tile([.36,.33,.28],(3,1)),tr)
    i=rg.integers(0,nb,n);t=rg.beta(2.2,1.3,n);p=base[i]+(pun-base)[i]*t[:,None]+rg.normal(0,1,(n,3))*np.array([.20,.20,.24])
    rad=np.hypot(p[:,0],p[:,1]);d=u(np.c_[p[:,0],p[:,1],.35*np.ones(n)]);no=u(d+rg.normal(0,.75,(n,3)));ta=u(np.c_[rg.normal(0,.6,n),rg.normal(0,.6,n),-.5+rg.normal(0,.6,n)])
    q=rg.uniform(0,1,n)[:,None];c=np.array([.10,.20,.035])*(1-q)+np.array([.26,.36,.07])*q;am=rg.uniform(0,1,n)<(.05+.05*k);c[am]=np.array([.55,.40,.06]);c*=(.45+.55*np.clip(rad/1.3,0,1))[:,None]
    caras(hojas(p,no,ta,rg.uniform(.17,.29,n),rg.uniform(.15,.24,n)),c,hj);toma(S,f'pl_alamo{k}.png',512,2048//2,8.2,0,8.1,16.4)
def pino(k):
    S=limpia();H=10.;hj=mat('h',.15);tr=mat('t');nv=mat('n',0,.5);A=[];B=[];ra=[]
    z=1.0
    while z<H-.4:
        L=(2.35*(1-z/H)**.85+.12)*rg.uniform(.85,1.12);m=int(6+5*(1-z/H))
        for a in rg.uniform(0,6.28)+np.arange(m)*6.283/m+rg.normal(0,.16,m):
            l=L*rg.uniform(.78,1.1);A.append([0,0,z]);B.append([math.cos(a)*l,math.sin(a)*l,z-l*rg.uniform(.18,.38)+.08]);ra.append(.018+.02*(1-z/H))
        z+=.36*(1-.45*z/H)*rg.uniform(.85,1.15)
    A,B,ra=map(np.array,(A,B,ra));nb=len(A);ramas(A,B,ra,ra*.3,np.tile([.12,.085,.06],(nb,1)),tr);ramas(np.array([[0,0,0.]]),np.array([[0,0,H]]),np.array([.17]),np.array([.015]),np.array([[.15,.105,.08]]),tr)
    n=52000;i=rg.integers(0,nb,n);ll=np.linalg.norm(B-A,axis=1);w=ll/ll.sum();i=rg.choice(nb,n,p=w);t=rg.uniform(.12,1.03,n);D=u(B-A)[i];s=u(np.cross(D,np.array([0,0,1.])));an=(1-t)*.42*ll[i]+.05;off=rg.uniform(-1,1,n)
    p=A[i]+(B-A)[i]*t[:,None]+s*(off*an)[:,None];p[:,2]-=np.abs(off)*an*.35+rg.uniform(0,.05,n);ta=u(D*.7+s*np.sign(off)[:,None]*.8+rg.normal(0,.35,(n,3))+np.array([0,0,-.12]));no=u(rg.normal(0,.5,(n,3))+np.array([0,0,1.]))
    q=rg.uniform(0,1,n)[:,None];c=np.array([.018,.055,.030])*(1-q)+np.array([.06,.12,.05])*q;c*=(.5+.5*t)[:,None];caras(hojas(p,no,ta,rg.uniform(.13,.26,n),rg.uniform(.022,.045,n)),c,hj)
    # nieve apoyada arriba de las ramas
    m=30000;i=rg.choice(nb,m,p=w);t=rg.uniform(.2,1,m);D=u(B-A)[i];s=u(np.cross(D,np.array([0,0,1.])));off=rg.normal(0,.42,m);an=(1-t)*.36*ll[i]+.05;pr=.5+.5*np.sin(i*7.3+k)>.12;p=A[i]+(B-A)[i]*t[:,None]+s*(off*an)[:,None];p[:,2]+=.05-np.abs(off)*an*.3+rg.uniform(-.02,.05,m);p=p[pr];m=len(p)
    caras(hojas(p,u(rg.normal(0,.28,(m,3))+np.array([0,0,1.])),rg.normal(0,1,(m,3)),rg.uniform(.09,.2,m),rg.uniform(.08,.17,m)),np.tile([.80,.86,.94],(m,1))*rg.uniform(.9,1,(m,1)),nv)
    toma(S,f'pl_pino{k}.png',512,1024,5.2,0,5.15,10.4)
def parra():
    S=limpia();W=4.;hj=mat('h',.4);tr=mat('t');n=15000;x=rg.uniform(0,W,n);z=.72+1.18*rg.beta(1.7,1.5,n)+.10*np.sin(x*math.tau/W*3)+.07*np.sin(x*math.tau/W*7+1);p=np.c_[x,rg.normal(0,.17,n),z]
    q=rg.uniform(0,1,n)[:,None];c=np.array([.10,.20,.03])*(1-q)+np.array([.30,.40,.08])*q;am=rg.uniform(0,1,n)<.05;c[am]=np.array([.50,.26,.05]);no=u(rg.normal(0,.6,(n,3))+np.array([0,-1.,.5]));ta=u(rg.normal(0,1,(n,3)));lh=rg.uniform(.075,.15,n);H=np.concatenate([hojas(p,no,ta,lh,lh*.62),hojas(p+no*.003,no,np.cross(no,ta)*.8+ta*.6,lh*.92,lh*.55),hojas(p+no*.005,no,np.cross(no,ta)*-.8+ta*.6,lh*.92,lh*.55)]);c=np.tile(c,(3,1))
    ng=70;gx=rg.uniform(0,W,ng);gz=rg.uniform(.72,1.05,ng);gp=np.repeat(np.c_[gx,rg.uniform(-.26,-.1,ng),gz],26,0)+rg.normal(0,1,(ng*26,3))*np.array([.035,.03,.07]);G=np.concatenate([hojas(gp,u(rg.normal(0,1,gp.shape)+np.array([0,-1,.3])),rg.normal(0,1,gp.shape),.05*np.ones(len(gp)),.05*np.ones(len(gp)))])
    for dx in(-W,0,W):
        d=np.array([dx,0,0]);caras(H+d,c,hj);caras(G+d,np.tile([.10,.02,.09],(len(G),1)),tr)
        tx=np.arange(4)+.5;ramas(np.c_[tx,0*tx,0*tx]+d,np.c_[tx+rg.normal(0,.06,4),0*tx,0*tx+1.0]+d,.045*np.ones(4),.03*np.ones(4),np.tile([.17,.12,.08],(4,1)),tr)
        ramas(np.array([[0,0,0.]])+d,np.array([[0,0,2.02]])+d,np.array([.05]),np.array([.05]),np.array([[.42,.36,.28]]),tr)
        zz=np.array([.9,1.35,1.8]);ramas(np.c_[0*zz,0*zz,zz]+d,np.c_[0*zz+W,0*zz,zz]+d,.008*np.ones(3),.008*np.ones(3),np.tile([.4,.4,.4],(3,1)),tr)
    toma(S,'pl_parra.png',1024,560,W,W/2,2.1875/2,2.1875)
def suelo(f,pasto,piedras,cs,cp):
    S=limpia();S.render.film_transparent=False;W=4.;m=mat('s',0,.9);g=mat('g',.3);N=320
    fr=np.fft.fftfreq(N)*N;F=np.hypot(*np.meshgrid(fr,fr));F[0,0]=1
    def ru(b):z=np.fft.ifft2(np.fft.fft2(rg.normal(0,1,(N,N)))*F**-b*(F<N/2.5)).real;return (z-z.mean())/z.std()
    h=ru(1.5)*.035+ru(.7)*.012;co=ru(1.3);X,Y=np.meshgrid(np.arange(N)/N*W,np.arange(N)/N*W);e=W/N
    pt=lambda i,j:np.stack([X+i*e,Y+j*e,np.roll(h,(-j,-i),(0,1))],-1).reshape(-1,3)
    C=np.array(cs)*(1+.22*co.reshape(-1,1)+.10*ru(.4).reshape(-1,1)).clip(.4,1.7);caras(np.stack([pt(0,0),pt(1,0),pt(1,1),pt(0,1)],1),C,m)
    def rep(P,C,mm):
        for dx in(-W,0,W):
            for dy in(-W,0,W):
                k=np.array([dx,dy,0]);q=P+k;ok=((q[:,:,:2]>-.2)&(q[:,:,:2]<W+.2)).all((1,2));
                if ok.any():caras(q[ok],C[ok],mm)
    import bmesh
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);bv=np.array([v.co[:] for v in bm.verts]);bf=np.array([[v.index for v in fa.verts] for fa in bm.faces]);P=[];C=[]
    for _ in range(piedras):
        r=.012+.075*rg.beta(1,5);v=bv*(1+.25*np.sin(bv@rg.normal(0,2,3)*1.5)[:,None])*r*rg.uniform(.6,1.2,3)*np.array([1,1,.7]);a=rg.uniform(0,6.28);v=v@np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])+np.array([rg.uniform(0,W),rg.uniform(0,W),r*.2]);t=v[bf];P.append(np.concatenate([t,t[:,2:]],1));C.append(np.tile(np.array(cp)*rg.uniform(.6,1.35)*rg.uniform(.92,1.08,3),(len(bf),1)))
    if P:rep(np.concatenate(P),np.concatenate(C),m)
    if pasto:
        nm=pasto//26;cx=rg.uniform(0,W,(nm,2));i=np.repeat(np.arange(nm),26);n=len(i);b=np.c_[cx[i]+rg.normal(0,.05,(n,2)),np.zeros(n)];d=u(np.c_[rg.normal(0,1,(n,2)),rg.uniform(.4,1.5,n)]);l=rg.uniform(.06,.2,n);no=u(np.cross(d,rg.normal(0,1,(n,3))));q=rg.uniform(0,1,n)[:,None];c=np.array([.10,.16,.03])*(1-q)+np.array([.38,.33,.12])*q
        rep(hojas(b+d*l[:,None]*.5,no,d,l,.012*np.ones(n)),c,g)
    toma(S,f,1024,1024,W,W/2,W/2,W,32,True)
que=sys.argv[1:] or ['alamo','pino','parra','suelo','monte']
if 'alamo' in que:[alamo(k) for k in range(3)]
if 'pino' in que:[pino(k) for k in range(3)]
if 'parra' in que:parra()
if 'suelo' in que:suelo('pl_tierra.png',900,700,[.26,.165,.10],[.32,.25,.19]);suelo('pl_pasto.png',26000,160,[.20,.14,.085],[.34,.28,.22])
# ── monte de Lavalle: jarilla, algarrobo y coirón
def jarilla(k):
    S=limpia();hj=mat('h',.3);tr=mat('t');nb=46;a=rg.uniform(0,6.28,nb);l=rg.uniform(.9,1.75,nb);in_=rg.uniform(.15,.95,nb);p1=np.c_[np.cos(a)*in_*l,np.sin(a)*in_*l,l*np.sqrt(np.clip(1.15-in_**2*.75,.1,1))];b0=np.c_[rg.normal(0,.05,(nb,2)),np.zeros(nb)];ramas(b0,p1,.018*np.ones(nb),.005*np.ones(nb),np.tile([.20,.14,.09],(nb,1)),tr)
    n=9000;i=rg.integers(0,nb,n);t=rg.beta(2.4,1.1,n);p=b0[i]+(p1-b0)[i]*t[:,None]+rg.normal(0,.085,(n,3));q=rg.uniform(0,1,n)[:,None];c=np.array([.12,.15,.04])*(1-q)+np.array([.30,.30,.10])*q;fl=rg.uniform(0,1,n)<.035;c[fl]=[.75,.55,.05]
    caras(hojas(p,u(rg.normal(0,1,(n,3))+np.array([0,0,.4])),rg.normal(0,1,(n,3)),rg.uniform(.04,.085,n),rg.uniform(.02,.04,n)),c,hj);toma(S,f'pl_jarilla{k}.png',512,512,4,0,1.97,4)
def algarrobo(k):
    S=limpia();hj=mat('h',.35);tr=mat('t');seg=[];pu=[]
    def cre(p,d,l,r,n):
        q=p+d*l;seg.append((p,q,r,r*.72))
        if n==0:pu.append((p,q));return
        for _ in range(3 if n>2 else 2+(rg.random()<.6)):
            e=u((d+rg.normal(0,.62,3)*np.array([1,1,.55])+np.array([0,0,.05])));cre(q,e,l*rg.uniform(.62,.88),r*.66,n-1)
    cre(np.zeros(3),u(np.array([.18*(k-1),.05,1.])),1.25,.24,5);A=np.array([s[0] for s in seg]);B=np.array([s[1] for s in seg]);ramas(A,B,np.array([s[2] for s in seg]),np.array([s[3] for s in seg]),np.tile([.16,.115,.08],(len(seg),1)),tr)
    m=len(pu);n=30000;i=rg.integers(0,m,n);a=np.array([x[0] for x in pu]);b=np.array([x[1] for x in pu]);t=rg.uniform(.1,1.25,n);p=a[i]+(b-a)[i]*t[:,None]+rg.normal(0,.15,(n,3));p[:,2]-=np.abs(rg.normal(0,.12,n));q=rg.uniform(0,1,n)[:,None];c=np.array([.07,.12,.03])*(1-q)+np.array([.21,.26,.08])*q
    caras(hojas(p,u(rg.normal(0,.8,(n,3))+np.array([0,0,.6])),rg.normal(0,1,(n,3)),rg.uniform(.07,.17,n),rg.uniform(.025,.05,n)),c,hj);toma(S,f'pl_algarrobo{k}.png',768,768,7.6,0,3.72,7.6)
if 'monte' in sys.argv:[jarilla(k) for k in range(3)];[algarrobo(k) for k in range(3)]

def coiron(k):
    S=limpia();hj=mat('h',.35);n=2600;a=rg.uniform(0,6.28,n);r=rg.beta(1.2,2.5,n)*.24;b=np.c_[np.cos(a)*r,np.sin(a)*r,np.zeros(n)];ab=.10+r*2.6+rg.normal(0,.13,n);L=rg.uniform(.55,1.05,n)*(1-.25*r/.24);q=rg.uniform(0,1,n)[:,None];c=np.array([.46,.34,.13])*(1-q)+np.array([.70,.58,.30])*q;v=rg.uniform(0,1,n)<.22;c[v]=[.24,.26,.09];P=[];C=[];p0=b;w=.0085*np.ones(n);sd=np.c_[-np.sin(a),np.cos(a),0*a]
    for s in range(4):
        d=u(np.c_[np.cos(a)*np.sin(ab),np.sin(a)*np.sin(ab),np.cos(ab)]);p1=p0+d*(L/4)[:,None];w1=w*(.86 if s<3 else .1);P.append(np.stack([p0-sd*w[:,None],p0+sd*w[:,None],p1+sd*w1[:,None],p1-sd*w1[:,None]],1));C.append(c*(.35+.22*s));p0=p1;w=w1;ab=ab+.20+.14*rg.uniform(0,1,n)
    caras(np.concatenate(P),np.concatenate(C),hj);toma(S,f'pl_coiron{k}.png',512,512,1.9,0,.94,1.9,48)
if 'coiron' in sys.argv:[coiron(k) for k in range(3)]

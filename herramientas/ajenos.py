# Modelos de otras personas (ver CREDITOS.md) pasados al formato del juego: se sacan interior y mecánica que no se ven,
# se suaviza la chapa, se agrega lo que falta y se arma una versión liviana.
import torino as T
from torino import *
def bmde(o):
    b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);return b
def textura(ruta):
    b=open(ruta,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bi=b[28+n:];v=j['bufferViews'][j['images'][0]['bufferView']];o=v.get('byteOffset',0);return cv2.imdecode(np.frombuffer(bi[o:o+v['byteLength']],'u1'),1)
def importar(ruta,clase,esc,c,dy,dx=0):
    """clase(objeto, material, color BGR o None, (x,y,z) del juego, u) -> pieza o None"""
    tx=None
    try:tx=textura(ruta)
    except KeyError:pass
    antes=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=ruta);nu=[q for q in bpy.data.objects if q not in antes];bpy.context.view_layer.update();P={};cu={}
    for o in nu:
        if o.type!='MESH':continue
        b=bmde(o);uv=b.loops.layers.uv.active;mt=[m.name.split('.0')[0] if m else '' for m in o.data.materials] or ['']
        for v in b.verts:v.co=V((v.co.x*esc+dx,v.co.y*esc-c,v.co.z*esc+dy)) # la trompa ya mira a -y
        gr={}
        for f in b.faces:
            q=f.calc_center_median();w=(q.x,q.z,-q.y);co=None;u=0
            if tx is not None and uv:
                u=sum(l[uv].uv.x for l in f.loops)/len(f.loops)%1;vv=1-sum(l[uv].uv.y for l in f.loops)/len(f.loops)%1;co=tuple(int(t) for t in tx[min(int(vv*tx.shape[0]),tx.shape[0]-1),min(int(u*tx.shape[1]),tx.shape[1]-1)]);u=(u,vv)
            k=clase(o.name,mt[min(f.material_index,len(mt)-1)],co,w,u);gr.setdefault(k,[]).append(f)
        for k,fs in gr.items():
            cu.setdefault(k,[0,[9]*3,[-9]*3]);cu[k][0]+=len(fs)
            for f in fs:
                q=f.calc_center_median();w=(q.x,q.z,-q.y);cu[k][1]=[min(a,b_) for a,b_ in zip(cu[k][1],w)];cu[k][2]=[max(a,b_) for a,b_ in zip(cu[k][2],w)]
            if k is None:continue
            d=P.setdefault(k,bmesh.new());mp={}
            for f in fs:
                vs=[]
                for v in f.verts:
                    if v.index not in mp:mp[v.index]=d.verts.new(v.co)
                    vs.append(mp[v.index])
                try:d.faces.new(vs)
                except ValueError:pass
        b.free()
    for o in nu:bpy.data.objects.remove(o)
    for k,q in cu.items():print('   ',k,q[0],[round(a,2) for a in q[1]],[round(a,2) for a in q[2]])
    return P
def limpiar(P,extra=()):
    """saca las caras que no se ven desde ningún lado de afuera"""
    t=bmesh.new()
    for b in list(P.values())+list(extra):une(t,b.copy())
    M=BVHTree.FromBMesh(t);t.free();D=[]
    for i in range(90):
        z=-.12+1.12*(i+.5)/90;a=i*2.39996;r=math.sqrt(max(0,1-z*z));D.append(V((r*math.cos(a),r*math.sin(a),z)))
    for k,b in P.items():
        if k=='pintado':continue
        b.normal_update();mal=[]
        for f in b.faces:
            c=f.calc_center_median();ve=False;pt=[c]+[c.lerp(v.co,.7) for v in f.verts[:3]]
            for d in D:
                s=1 if d.dot(f.normal)>0 else -1
                if any(M.ray_cast(p+f.normal*s*.003+d*.001,d)[0] is None for p in pt[:1 if f.calc_area()<.0004 else 4]):ve=True;break
            if not ve:mal.append(f)
        print('    limpia',k,len(b.faces),'->',len(b.faces)-len(mal));bmesh.ops.delete(b,geom=mal,context='FACES')
def alisar(b,niv,dist=.0012,a1=40,a2=26,duro=None):
    bmesh.ops.remove_doubles(b,verts=b.verts,dist=dist);bmesh.ops.dissolve_degenerate(b,edges=b.edges,dist=.0004);bmesh.ops.join_triangles(b,faces=[f for f in b.faces if len(f.verts)==3 and not(duro and any(duro(v.co) for v in f.verts))],angle_face_threshold=.35,angle_shape_threshold=.9)
    cr=b.edges.layers.float.get('crease_edge') or b.edges.layers.float.new('crease_edge')
    for e in b.edges:a=e.calc_face_angle(3.) if len(e.link_faces)==2 else 3.;e[cr]=1. if a>math.radians(a1) or duro and duro((e.verts[0].co+e.verts[1].co)/2) else .7 if a>math.radians(a2) else 0.
    me=bpy.data.meshes.new('s');b.to_mesh(me);b.free();o=bpy.data.objects.new('s',me);bpy.context.scene.collection.objects.link(o)
    if niv:m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=niv;m.boundary_smooth='PRESERVE_CORNERS';aplicar(o)
    b=bmesh.new();b.from_mesh(o.data);bpy.data.objects.remove(o);return b
def cerrar(id,P,col,liv): # objetos finales, versión liviana y decoración
    r=[]
    for sf in('_a','_b'):
        f=[]
        for k in('pintado','negro','vidrio','faros','stops','sec','ala','cromo'):
            if k not in P or not len(P[k].faces):continue
            o=obj(f'{id}_{k}{sf}',P[k].copy(),k if k in A.MAT else 'negro',col)
            if sf=='_b':
                nt=sum(len(p.vertices)-2 for p in o.data.polygons);ob=liv.get(k,600)
                if nt>ob:m=o.modifiers.new('d','DECIMATE');m.ratio=ob/nt;m.use_collapse_triangulate=True;aplicar(o);o.data.shade_smooth()
            filos(o,38);f.append(o)
        me=f[0].data;uv=me.uv_layers.new(name='UV')
        for p in me.polygons:
            nx=p.normal.x;l=abs(nx)>.62
            for li in p.loop_indices:
                c=me.vertices[me.loops[li].vertex_index].co;x,y,z=c.x,c.z,-c.y;cl=lambda q:min(.996,max(.004,q));uv.data[li].uv=(cl((z+2.35)/4.7),((0 if nx>0 else 2)+cl(y/1.5))/3 if l else (1+cl((x+1)/2))/3)
        print(id,sf,{o.name[len(id)+1:-2]:sum(len(p.vertices)-2 for p in o.data.polygons) for o in f},flush=True);r.append(f)
    return r
class Rayos:
    def __init__(s,*bs):
        t=bmesh.new()
        for b in bs:une(t,b.copy())
        s.M=BVHTree.FromBMesh(t);t.free()
    def r(s,p,d):return s.M.ray_cast(B(p),B(d).normalized())
    def y(s,x,z):h=s.r((x,4,z),(0,-1,0));return h[0].z if h[0] else .85
    def x(s,y,z):h=s.r((4,y,z),(-1,0,0));return abs(h[0].x) if h[0] else .85
    def zf(s,x,y):h=s.r((x,y,4),(0,0,-1));return -h[0].y if h[0] else 2.
    def zt(s,x,y):h=s.r((x,y,-4),(0,0,1));return -h[0].y if h[0] else -2.3
def piso(P,y,l,e,an=1.5,z0=0):
    n=P.setdefault('negro',bmesh.new());bloque(n,0,y,z0,an,.05,l,0,0);bloque(n,0,y+.2,0,1.12,.42,2*e+.9,0,0)
def cara(b,pts,hacia):
    t=bmesh.new();t.faces.new([t.verts.new(B(p)) for p in pts]);t.normal_update()
    if t.faces[:][0].normal.dot(B(hacia))<0:bmesh.ops.reverse_faces(t,faces=t.faces)
    une(b,t)
M_=os.path.join(AQ,'modelos/')
def falcon(col):
    e=1.385;D={'body':'pintado','body2':'pintado','Paintable':'sec','Frame':'negro','MyChrome':'cromo','HeadLightBeamTexture':'faros','BlinkerLightPattern':'sec','BrakeLightPattern':'stops','WindowsGlass':'vidrio','Default':'negro','Material_1':'negro'}
    P=importar(M_+'falcon_sprint_supranakamura.glb',lambda o,m,c,p,u:D.get(m),1,-.295,.26);piso(P,.26,3.2,e);R=Rayos(P['pintado'])
    # vidrios laterales que el modelo no trae
    for s in(-1,1):
        a,b=.775,.635;cara(P['vidrio'],[(s*a,.955,.50),(s*b,1.335,.17),(s*b,1.335,-.98),(s*a,.955,-.99)],(s,0,0))
    limpiar(P);n=20
    for s in(-1,1):
        tubo(P['cromo'],s*.42,.345,-2.36,.036,.22,14);tubo(P['negro'],s*.42,.345,-2.473,.029,.004,14)
        bloque(P['negro'],s*.71,.30,e-.45,.24,.2,.012,0,0);bloque(P['negro'],s*.71,.32,-e-.45,.24,.2,.012,0,0)
    torno(P['negro'],.55,R.y(.55,1.0),1.0,[(0,.016),(.012,.012),(.014,.0028),(.5,.0016)],8,'y')
    P['pintado']=alisar(P['pintado'],1,duro=lambda c:c.z>.93 and abs(c.x)>.55);return cerrar('remate',P,col,dict(pintado=1900,negro=500,cromo=1300,sec=500,vidrio=90,stops=120,faros=60)),dict(R=.335,ejes=(e,-e),ra=.40,cowl=.675,tf=.205,tr=-1.19,lun=-1.52)
def p504(col):
    e=1.38
    def cl(o,m,c,p,u):
        if 'wheel' in o:return None
        if m=='Window':return 'vidrio'
        b,g,r=c;x,y,z=p;mx,mn=max(c),min(c)
        if mx-mn>45:
            if r>g+45 and r>=b-10 and b-g<30:return 'stops' if z<-2.2 else None
            return 'pintado' if b>r else 'sec'
        if mn>200:return 'faros' if z>1.7 and y>.52 else 'cromo'
        return 'cromo' if mn>95 else 'negro'
    P=importar(M_+'peugeot_504_islide.glb',cl,1,-.215,0);piso(P,.25,3.6,e);limpiar(P);R=Rayos(P['pintado'],P['vidrio'])
    for s in(-1,1):
        L=Rayos(P['faros']) if s<0 or 'L' not in dir() else L
        for x in(.27,.50,.74): # divide la óptica en dos faros con marco
            h=L.r((x,.635,4),(0,0,-1));z=-h[0].y if h[0] else None
            if z:bloque(P['negro'],s*x,.635,z+.004,.022,.135,.014,0,0)
        x=R.x(.55,0.);bloque(P['cromo'],s*(x+.004),.545,.0,.010,.016,1.82,0,0)
        bloque(P['negro'],s*.74,.28,-e-.45,.2,.2,.012,0,0)
    torno(P['negro'],-.62,R.y(-.62,.95),.95,[(0,.016),(.012,.012),(.014,.0028),(.45,.0016)],8,'y')
    P['pintado']=alisar(P['pintado'],2 if sum(len(f.verts)-2 for f in P['pintado'].faces)<900 else 1);return cerrar('dona',P,col,dict(pintado=1700,negro=600,cromo=900,vidrio=52,stops=60,faros=60)),dict(R=.33,ejes=(e,-e),ra=.40,cowl=.755,tf=.2,tr=-.97,lun=-1.69)
def r12(col):
    e=1.276;K=.0078
    def cl(o,m,c,p,u):
        if not o.startswith('Body'):return None
        if u[1]>.13:return 'pintado'
        i=int(u[0]*8);z=p[2];return ['negro','negro','cromo','vidrio' if p[1]>.86 else 'faros' if z>1.9 else 'cromo','faros' if z>0 else 'stops','faros' if z>0 else 'stops','stops','faros' if z>0 else 'stops'][i]
    P=importar(M_+'renault_12_thcyrax.glb',cl,K,-.137,0,-.028);piso(P,.27,3.4,e);limpiar(P);R=Rayos(P['pintado'],P['negro'],P['cromo'],P['vidrio']);n=24
    # preparado para rally: cuatro faros extra, toma de techo, barreros, trabas y protector
    zf=max(R.zf(0,.46),R.zf(0,.5));bloque(P['negro'],0,.545,zf+.035,1.12,.028,.03,0,0)
    for x in(-.42,-.145,.145,.42):
        torno(P['negro'],x,.66,zf+.03,[(-.055,.055),(-.02,.105),(.03,.112)],n);torno(P['cromo'],x,.66,zf+.03,[(.024,.113),(.040,.110),(.038,.100),(.02,.098)],n);torno(P['faros'],x,.66,zf+.03,[(.020,.100),(.034,.06),(.038,.0001)],n);bloque(P['negro'],x,.565,zf+.03,.03,.09,.02,0,0)
        for w in(-1,1):bloque(P['negro'],x,.66+w*.034,zf+.072,.19,.006,.004,0,0)
    yt=R.y(0,.1);bloque(P['pintado'],0,yt+.035,.10,.36,.07,.34,-.02,.02);bloque(P['negro'],0,yt+.040,.273,.30,.044,.012,0,0)
    for s in(-1,1):
        for z,nn in((e-.42,'negro'),(-e-.42,'sec')):bloque(P.setdefault(nn,bmesh.new()),s*.74,.27,z,.28,.26,.012,0,0)
        y=R.y(s*.45,1.75);torno(P['cromo'],s*.45,y,1.75,[(-.01,.026),(.006,.025),(.009,.012),(.02,.008),(.021,.0001)],14,'y')
    torno(P['negro'],.2,R.y(.2,-.7),-.7,[(0,.02),(.014,.014),(.016,.003),(.5,.0016)],8,'y');tubo(P['cromo'],-.45,.31,-2.19,.034,.24,14);tubo(P['negro'],-.45,.31,-2.313,.028,.004,14)
    P['pintado']=alisar(P['pintado'],1,a1=24,a2=14,duro=lambda c:abs(c.x)>.70 and -.75<c.y<1.1 and c.z<.95);return cerrar('rapido',P,col,dict(pintado=1800,negro=800,cromo=600,vidrio=100,stops=80,faros=260,sec=24)),dict(R=.325,ejes=(e,-e),ra=.39,cowl=.863,tf=.313,tr=-1.157,lun=-1.607)
def chevy(col):
    e=1.365
    def cl(o,m,c,p,u):
        if m in('Neumtico','Rines','Butacas','Material','Material_1','Material_2','chevy_cockpit.5','Default'):return None
        if m=='Carroceria':return 'pintado'
        return {'Vidrios':'vidrio','MyChrome':'cromo','Frame':'negro'}.get(m,'negro')
    P=importar(M_+'chevy_tc90_supranakamura.glb',cl,1,-.205,.04);piso(P,.13,3.0,e);R=Rayos(P['pintado']);pin=P['pintado']
    # guardabarros delanteros: el modelo no los trae
    for s in(-1,1):
        b=bmesh.new();N=26;G=[];xn=R.x(.70,1.24);xd=R.x(.40,.45)+.004
        for i in range(N+1):
            z=.585+(1.225-.585)*i/N;d=z-e;yh=max(R.y(s*q,z) for q in(.76,.80));a=.405;ab=.35+math.sqrt(max(0,a*a-d*d)) if abs(d)<a else .10;ab=min(max(ab,.10),yh-.05);t=min(1,max(0,(z-.62)/.55));xb=xd+(xn-xd)*t*t*(3-2*t);f=[]
            for q in(0,.03,.35,.7,.88):y=ab+(yh-.045-ab)*q;f.append((s*(xb+(.012 if q<.05 and abs(d)<a else 0)),y,z))
            f+=[(s*(xb-.018),yh-.016,z),(s*(xb-.06),yh-.001,z),(s*.80,R.y(s*.80,z)+.002,z)];G.append([b.verts.new(B(p)) for p in f]+[b.verts.new(B((s*(xb-.16),ab,z)))])
        for a_,c_ in zip(G,G[1:]):
            for j in range(7):b.faces.new((a_[j],a_[j+1],c_[j+1],c_[j]))
            b.faces.new((a_[0],c_[0],c_[8],a_[8]))
        bmesh.ops.recalc_face_normals(b,faces=b.faces)
        if sum(f.normal.x*s for f in b.faces)<0:bmesh.ops.reverse_faces(b,faces=b.faces)
        une(pin,b)
    # luneta
    cara(P['vidrio'],[(-.60,1.075,-1.235),(.60,1.075,-1.235),(.74,.835,-1.79),(-.74,.835,-1.79)],(0,1,-.6));limpiar(P);R=Rayos(P['pintado'],P['vidrio']);n=24
    neg,cro=P['negro'],P.setdefault('cromo',bmesh.new())
    for s in(-1,1):
        z=R.zf(s*.62,.30);z=max([R.zf(s*q,w) for q in(.50,.62) for w in(.24,.36)])
        torno(P.setdefault('faros',bmesh.new()),s*.555,.27,z-.045,[(-.0,.060),(.016,.045),(.020,.0001)],n);torno(cro,s*.555,.27,z-.045,[(-.03,.066),(.006,.068),(.004,.058)],n)
        zt=R.zt(s*.66,.60)
        for k in range(3):torno(cro,s*(.44+k*.15),.60,zt-.0,[(.02,.060),(-.012,.060),(-.016,.050)],n);torno(P.setdefault('stops',bmesh.new()),s*(.44+k*.15),.60,zt-.008,[(.02,.051),(-.004,.044),(-.010,.0001)],n)
        yv=lambda z:1.075+(z+1.235)/(-1.79+1.235)*(.835-1.075)+.012;cara(cro,[(s*.33,yv(-1.27),-1.27),(s*.355,yv(-1.27),-1.27),(s*.435,yv(-1.77),-1.77),(s*.41,yv(-1.77),-1.77)],(0,1,-.4))
        for z in(1.75,1.05):y=R.y(s*.55,z);torno(cro,s*.55,y,z,[(-.01,.026),(.006,.025),(.009,.012),(.018,.008),(.019,.0001)],14,'y')
        for q in range(4):z=.80;bloque(neg,s*(R.x(.40,.45)+.012),.34+q*.055,.72,.020,.026,.13,0,0)
        bloque(neg,s*.75,.18,-e-.47,.26,.2,.012,0,0)
    zf=R.zf(0,.14)
    for q in range(3):bloque(neg,0,.215+q*.024,R.zf(0,.32)-.02,.44,.007,.02,0,0)
    A.labio(neg,.055,zf+.02,.42,.86,.16)
    # alerón de reglamento
    al=P.setdefault('ala',bmesh.new());y=R.y(0,-2.30);z=-2.30;prisma(al,[(z+.12,y+.002),(z-.02,y+.035),(z-.20,y+.125),(z-.20,y+.105),(z-.10,y-.02)],0,1.62)
    for s in(-1,1):prisma(al,[(z+.16,y-.02),(z+.12,y+.03),(z-.17,y+.155),(z-.22,y+.150),(z-.22,y-.02),(z-.05,y-.05)],s*.80,.016)
    for s in(-1,1):torno(sec_(P),s*.62,.20,R.zt(s*.62,.24)-.0,[(-.006,.034),(.008,.034),(.008,.021),(-.006,.021),(-.006,.034)],14,'x')
    torno(neg,.0,R.y(0,-.9),-.9,[(0,.02),(.014,.014),(.016,.003),(.42,.0016)],8,'y')
    P['pintado']=alisar(pin,0);return cerrar('tc90',P,col,dict(pintado=2200,negro=700,cromo=700,vidrio=120,stops=200,faros=80,sec=80,ala=60)),dict(R=.35,ejes=(e,-e),ra=.42,cowl=.805,tf=.265,tr=-1.235,lun=-1.825)
def sec_(P):return P.setdefault('sec',bmesh.new())
def ficha(id,a,d): # medidas para que las piezas del taller calcen
    b=[bmde(o) for o in a if o.name.split('_')[1] in('pintado','negro','vidrio','cromo')];R=Rayos(*b[:3]);e=d['ejes'][0];yf=R.y(0,2.0);yt=R.y(0,-2.15);h=lambda q,x=0:max(R.zf(x,.3),R.zf(x,.5))
    f=max(R.zf(0,q) for q in(.35,.45,.55,.62));t=min(R.zt(0,q) for q in(.35,.45,.55,.62));lo=lambda z:(lambda q:q[0].z if q[0] else .2)(R.r((.5,-2,z),(0,1,0)))
    print('   ficha',id,'trompa',round(f,2),'cola',round(t,2),'capó',round(yf,2),'baúl',round(yt,2),'x',round(R.x(.55,0),3),'techo',round(R.y(0,-.3),2))
    return NS({**A.BASE,**d,'id':id,'hombro':((-2.4,yt-.02),(0,.88),(2.2,yf-.04)),'ancho':((-2.4,.84),(0,R.x(.5,0)),(2.1,.84)),'piso':((-2.4,.32),(0,.22 if id!='tc90' else .10),(2.1,.24 if id!='tc90' else .08)),'ZA':((0,d['lun']),(1,d['tr'])),'ZD':((0,d['cowl']),(1,d['tf'])),'techo':((d['tr'],1.3),(d['tf'],1.3)),'trompa':((0,f-.03),(.3,f),(.6,f),(1,f-.06))})
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);A.mats();T.cromo();S=bpy.context.scene;X=[];que=sys.argv[1:]
    for id,f in(('remate',falcon),('dona',p504),('rapido',r12),('tc90',chevy)):
        if que and id not in que:continue
        print('──',id,flush=True);k=bpy.data.collections.new(id);S.collection.children.link(k);(a,b),d=f(k);X+=a+b;X+=A.tuneo(k,ficha(id,a,d),next(o for o in a if '_pintado' in o.name));S['eje_'+id]=d['ejes'][0];S['R_'+id]=d['R']
    exportar(X,os.path.join(AQ,'ajenos.glb'));l=bpy.data.collections.new('ll');S.collection.children.link(l);T.llanta5(l,True);T.llanta5(l,False);bpy.ops.wm.save_as_mainfile(filepath='/tmp/ar/ajenos.blend')

# Segunda tanda: Fiat 147 (4kuma.design), Ford Sierra (TheTallOne) y Renault Fuego (boitaloran). Ver CREDITOS.md
import ajenos as J
from ajenos import *
def aliviar(b,caras):
    n=sum(len(f.verts)-2 for f in b.faces)
    if n<=caras:return b
    me=bpy.data.meshes.new('d');b.to_mesh(me);b.free();o=bpy.data.objects.new('d',me);bpy.context.scene.collection.objects.link(o);m=o.modifiers.new('d','DECIMATE');m.ratio=caras/n;m.use_collapse_triangulate=True;aplicar(o);b=bmesh.new();b.from_mesh(o.data);bpy.data.objects.remove(o);return b
def biselar(b,an,seg,ang=22):
    me=bpy.data.meshes.new('b');b.to_mesh(me);b.free();o=bpy.data.objects.new('b',me);bpy.context.scene.collection.objects.link(o);m=o.modifiers.new('b','BEVEL');m.width=an;m.segments=seg;m.limit_method='ANGLE';m.angle_limit=math.radians(ang);m.profile=.6;m.use_clamp_overlap=True;aplicar(o);b=bmesh.new();b.from_mesh(o.data);bpy.data.objects.remove(o);return b
def cano(p,a,b,r,n=6): # barra entre dos puntos del juego
    a,b=B(a),B(b);v=b-a
    if v.length<1e-5:return
    t=bmesh.new();bmesh.ops.create_cone(t,cap_ends=True,segments=n,radius1=r,radius2=r,depth=v.length);q=v.to_track_quat('Z','Y')
    for w in t.verts:w.co=q@w.co+(a+b)/2
    une(p,t)
def burlete(P,dest,r,cada=1): # goma o cromo alrededor de cada vidrio
    b=P['vidrio'].copy();bmesh.ops.remove_doubles(b,verts=b.verts,dist=.002)
    for e in b.edges:
        if len(e.link_faces)==1 or (len(e.link_faces)==2 and e.calc_face_angle(0)>.5):
            u,v=e.verts[0].co,e.verts[1].co;cano(P.setdefault(dest,bmesh.new()),(u.x,u.z,-u.y),(v.x,v.z,-v.y),r)
    b.free()
def base(P,k):return P.setdefault(k,bmesh.new())
def fiat(col):
    K=1.62;e=1.166;D={'metal_parts':'cromo','frontlights':'faros','Black_parts':'negro','Back_lighs':'stops','Sinaleira':'sec','Painting':'pintado','Dark_parts':'negro','windows':'vidrio'}
    P=importar(M_+'fiat_147_4kuma.glb',lambda o,m,c,p,u:None if 'Brand' in o or 'bumper' in o else D.get(m),K,-.032,.262);pin=P['pintado'];bmesh.ops.remove_doubles(pin,verts=pin.verts,dist=.002);bmesh.ops.join_triangles(pin,faces=[f for f in pin.faces if len(f.verts)==3],angle_face_threshold=.2,angle_shape_threshold=1.);pin=P['pintado']=biselar(pin,.032,3);piso(P,.27,2.9,e,an=1.35);R=Rayos(pin,P['negro'],P['vidrio']);neg,cro,far,sto=[base(P,k) for k in('negro','cromo','faros','stops')];n=20;limpiar(P)
    zf=max(R.zf(0,q) for q in(.62,.70,.76));zt=min(R.zt(0,q) for q in(.55,.65,.75))
    # paragolpes negros con punteras, y spoiler
    for z,y,s1 in((zf+.06,.46,1),(zt-.06,.46,-1)):
        bloque(neg,0,y,z,1.44,.135,.12,0,.03);bloque(cro,0,y+.005,z+s1*.062,1.36,.022,.008,0,0)
        for s in(-1,1):bloque(neg,s*.735,y,z-s1*.17,.075,.135,.36,0,.025)
    A.labio(neg,.285,zf+.0,.10,.74,.16);bloque(neg,0,.345,zf-.02,1.30,.09,.06,0,0)
    # careta: marco, barras y ópticas con cristal rayado
    yg=.735;bloque(neg,0,yg,zf-.012,1.30,.205,.05,0,.01)
    for q in range(7):bloque(neg,0,yg-.078+q*.026,zf+.018,.74,.009,.02,0,0)
    torno(cro,0,yg,zf+.022,[(0,.040),(.014,.038),(.016,.030)],n);torno(base(P,'sec'),0,yg,zf+.032,[(0,.030),(.005,.0001)],n)
    for s in(-1,1):
        bloque(cro,s*.505,yg+.005,zf+.012,.250,.180,.03,0,.012);bloque(far,s*.505,yg+.005,zf+.026,.222,.152,.024,0,.012)
        for q in range(4):bloque(neg,s*.505-.066+q*.044,yg+.005,zf+.0395,.004,.15,.003,0,0)
        bloque(base(P,'sec'),s*.665,yg+.005,zf-.016,.055,.170,.06,0,.01);torno(far,s*.42,.46,zf+.13,[(0,.050),(.012,.034),(.015,.0001)],n);torno(neg,s*.42,.46,zf+.125,[(-.06,.045),(-.01,.062),(.012,.060),(.008,.050)],n)
    # costados: molduras, pasarruedas de plástico, manijas, espejos y bisagras
    for s in(-1,1):
        for k in range(8):
            z0,z1=-.72+k*.18,-.72+(k+1)*.18;zm=(z0+z1)/2;x=R.x(.60,zm);bloque(neg,s*(x+.006),.60,zm,.022,.055,.182,0,0);bloque(cro,s*(x+.018),.60,zm,.004,.012,.182,0,0)
            x=R.x(.32,zm);bloque(neg,s*(x+.002),.315,zm,.03,.10,.182,0,0)
        for ze in(e,-e):
            pr=None
            for k in range(17):
                a=math.radians(-6+k*12);z,y=ze+.372*math.cos(a),.30+.372*math.sin(a);x=max(R.x(y,z),R.x(y+.03,z));q=(s*(x+.004),y,z)
                if pr:cano(neg,pr,q,.030,6)
                pr=q
            bloque(neg,s*.64,.235,ze-.40,.2,.17,.012,0,0)
        x=R.x(.80,-.33);pass
        bloque(neg,s*.765,1.02,.44,.16,.115,.07,0,.022);bloque(base(P,'vidrio'),s*.765,1.02,.402,.13,.088,.006,0,0);cano(neg,(s*.66,.965,.46),(s*.72,1.0,.45),.018)
    burlete(P,'negro',.013)
    # techo: canaletas, portaequipaje no; toma, antena y baguetas
    for s in(-1,1):
        for a_,b_ in((.18,-.35),(-.35,-.86)):cano(neg,(s*(.60),R.y(s*.60,a_)+.010,a_),(s*.60,R.y(s*.60,b_)+.010,b_),.012)
    bloque(P['pintado'],0,R.y(0,-.02)+.032,-.02,.34,.065,.30,0,.018);bloque(neg,0,R.y(0,-.02)+.036,.133,.28,.040,.012,0,0);y=R.y(0,-.75);torno(neg,0,y,-.75,[(0,.02),(.014,.014),(.016,.003),(.42,.0016)],8,'y')
    # capó: trabas, rejilla y limpiaparabrisas; luneta con alerón
    for s in(-1,1):y=R.y(s*.45,1.55);torno(cro,s*.45,y,1.55,[(-.01,.024),(.006,.023),(.009,.011),(.017,.007),(.018,.0001)],14,'y')
    for q in range(5):bloque(neg,0,R.y(0,1.03+q*.035)+.003,1.03+q*.035,.62,.005,.016,0,0)
    for cx in(-.42,.06):
        L=[(cx+.42*t,0,.90-.16*t) for t in np.linspace(0,1,6)];L=[(x,R.y(x,z)+.014,z) for x,_,z in L];[cano(neg,u,v,.009,5) for u,v in zip(L,L[1:])]
    zr=-1.02;y=R.y(0,zr)
    for s in(-1,1):prisma(base(P,'ala'),[(zr+.02,y-.08),(zr+.0,y+.015),(zr-.17,y+.045),(zr-.10,y-.07)],s*.50,.03)
    prisma(base(P,'ala'),[(zr+.05,y-.010),(zr-.04,y+.028),(zr-.22,y+.058),(zr-.22,y+.040),(zr-.04,y+.004)],0,1.12)
    bloque(neg,0,.585,zt+.012,.46,.12,.05,0,.004);bloque(cro,0,.665,zt-.02,.30,.014,.03,0,.003)
    for s in(-1,1):# faros de atrás con divisiones
        for y in(.655,.72):bloque(neg,s*.67,y,zt+.012,.24,.006,.03,0,0)
    tubo(cro,.36,.29,zt+.0,.034,.24,14);tubo(cro,.45,.29,zt+.0,.034,.24,14);tubo(neg,.36,.29,zt-.123,.027,.004,14);tubo(neg,.45,.29,zt-.123,.027,.004,14)
    return cerrar('centella',P,col,dict(pintado=1700,negro=1100,cromo=500,vidrio=70,stops=80,faros=160,sec=120,ala=60)),dict(R=.305,ejes=(e,-e),ra=.36,cowl=.92,tf=.30,tr=-1.02,lun=-1.62,est=NS(porton=1),zn=1.70)
def tx_de(ruta):
    b=open(ruta,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bi=b[28+n:];r=[]
    for im in j['images']:v=j['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);r.append(cv2.imdecode(np.frombuffer(bi[o:o+v['byteLength']],'u1'),1))
    return r
def sierra(col):
    e=1.30;ru=M_+'ford_sierra_thetallone.glb';X=tx_de(ru);lee=lambda t,u:[int(v) for v in t[min(int(u[1]*t.shape[0]),t.shape[0]-1),min(int(u[0]*t.shape[1]),t.shape[1]-1)]]
    def cl(o,m,c,p,u):
        if 'Wheel' in o or m=='Interior1':return None
        x,y,z=p
        if m=='Glass':
            b,g,r=lee(X[6],u)
            if 'RearLights' in o:return 'sec' if r>b+80 and g>=120 else 'stops'
            if 'Bumper' in o:return 'sec'
            if 'LightsFront' in o:return 'faros'
            return 'vidrio'
        if m=='Exterior2':return None if 'TrunkDoor' in o or 'Bumper' in o else 'negro' if 'Handle' not in o else 'pintado'
        b,g,r=lee(X[1],u) # azul metal, verde rugosidad
        if 'LightsFront' in o or 'RearLights' in o:return 'negro'
        if 'Under' in o or 'Wiper' in o or 'Bottom' in o or 'Puller' in o:return 'negro'
        if b>120 and g<120:return 'cromo'
        return 'negro' if g>48 else 'pintado'
    P=importar(ru,cl,1,-.09,-.02);piso(P,.25,3.5,e);R=Rayos(P['pintado'],P['vidrio'],P['negro']);limpiar(P);neg,cro,far=[base(P,k) for k in('negro','cromo','faros')];n=20
    zf=max(R.zf(0,q) for q in(.35,.42));zt=min(R.zt(0,q) for q in(.42,.5))
    for s in(-1,1):# antinieblas, trabas y barreros
        y=R.y(s*.42,1.75);torno(cro,s*.42,y,1.75,[(-.01,.024),(.006,.023),(.009,.011),(.017,.007),(.018,.0001)],14,'y');bloque(neg,s*.73,.25,-e-.42,.22,.20,.012,0,0)
    A.labio(neg,.225,zf-.10,.20,.74,.16);bloque(neg,0,.70,min(R.zt(0,.68),R.zt(0,.72))-.004,.50,.12,.012,0,.003);bloque(neg,0,.40,zf+.004,.50,.11,.012,0,.003)
    y=R.y(0,-.75);torno(neg,0,y,-.75,[(0,.02),(.014,.014),(.016,.003),(.42,.0016)],8,'y')
    P['pintado']=alisar(P['pintado'],0);return cerrar('cerro',P,col,dict(pintado=2700,negro=1200,cromo=260,vidrio=160,stops=70,faros=160,sec=90)),dict(R=.315,ejes=(e,-e),ra=.37,cowl=.80,tf=.25,tr=-1.10,lun=-1.95,zn=1.95)
def fuego(ruta):
    """la original tiene 2,2 millones de triángulos: queda guardada una versión reducida en modelos/"""
    bpy.ops.import_scene.gltf(filepath=ruta);QU={'Object_49':('pintado',9500),'Object_51':('stops',900),'Object_52':('sec',400),'Object_53':('faros',700),'Object_55':('vidrio',1100),'Object_56':('negro',1500),'Object_59':('negro2',5200),'Object_60':('negro3',1600),'Object_69':('negro4',3600),'Object_21':('cromo',300),'Object_29':('cromo2',150),'Object_70':('cromo3',500),'Object_10':('negro5',260),'Object_11':('negro6',900),'Object_12':('negro7',500),'Object_67':('negro8',300)}
    fuera=[]
    for o in list(bpy.context.scene.objects):
        if o.type!='MESH' or o.name not in QU:continue
        k,c=QU[o.name];b=bmde(o);bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0004);b=aliviar(b,c);me=bpy.data.meshes.new('f_'+k);b.to_mesh(me);b.free();q=bpy.data.objects.new('f_'+k,me);bpy.context.scene.collection.objects.link(q);m=bpy.data.materials.new('F_'+k);me.materials.append(m);fuera.append(q)
    bpy.ops.object.select_all(action='DESELECT')
    for q in fuera:q.select_set(True)
    bpy.ops.export_scene.gltf(filepath=M_+'renault_fuego_boitaloran_reducido.glb',export_format='GLB',use_selection=True,export_normals=False)
def fogata(col):
    K=1.195;e=1.255;P0=importar(M_+'renault_fuego_boitaloran_reducido.glb',lambda o,m,c,p,u:None if m in('F_cromo','F_cromo2') else m.replace('F_','').rstrip('0123456789'),K,0,-.052);P={}
    # el modelo mira a -x: se gira para que mire a la trompa del juego
    for k,b in P0.items():
        for v in b.verts:x,y=v.co.x,v.co.y;v.co.x,v.co.y=-y,x
        P[k]=b
    piso(P,.24,3.3,e);R=Rayos(P['pintado'],P['vidrio'],P['negro']);limpiar(P);neg,cro,far=[base(P,k) for k in('negro','cromo','faros')];n=20
    zf=max(R.zf(0,q) for q in(.35,.42,.5))
    for s in(-1,1):
        y=R.y(s*.42,1.62);torno(cro,s*.42,y,1.62,[(-.01,.024),(.006,.023),(.009,.011),(.017,.007),(.018,.0001)],14,'y');bloque(neg,s*.70,.23,-e-.40,.22,.20,.012,0,0)
    for s in(-1,1):tubo(cro,.42+s*.045,.335,-2.06,.034,.24,14);tubo(neg,.42+s*.045,.335,-2.183,.027,.004,14)
    b=P['pintado'];bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0008);return cerrar('fogata',P,col,dict(pintado=2500,negro=1700,cromo=260,vidrio=200,stops=160,faros=160,sec=80)),dict(R=.31,ejes=(e,-e),ra=.36,cowl=.86,tf=.17,tr=-.95,lun=-1.95,zn=1.95)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not os.path.exists(M_+'renault_fuego_boitaloran_reducido.glb'):fuego('/tmp/a3/fuego.glb');bpy.ops.wm.read_factory_settings(use_empty=True)
    A.mats();T.cromo();S=bpy.context.scene;X=[];que=sys.argv[1:]
    for id,f in(('centella',fiat),('cerro',sierra),('fogata',fogata)):
        if que and id not in que:continue
        print('──',id,flush=True);k=bpy.data.collections.new(id);S.collection.children.link(k);(a,b),d=f(k);X+=a+b;fi=ficha(id,a,d);X+=[o for o in A.tuneo(k,fi,next(o for o in a if '_pintado' in o.name)) if not(id=='centella' and '_split_' in o.name)];print('   capó',[(z,round(Rayos(bmde(a[0])).y(0,z),2)) for z in(1.7,1.4,1.1,.9,.6,.3)]);S['eje_'+id]=d['ejes'][0];S['R_'+id]=d['R']
    exportar(X,os.path.join(AQ,'ajenos2.glb'));l=bpy.data.collections.new('ll');S.collection.children.link(l);T.llanta5(l,True);T.llanta5(l,False);bpy.ops.wm.save_as_mainfile(filepath='/tmp/ar/ajenos.blend')

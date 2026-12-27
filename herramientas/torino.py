# El Zaino (y su copia, la Sombra): Torino 380W TC de CristianCoronel (CC BY 4.0, ver CREDITOS.md).
# Se suaviza la carrocería original y se reemplazan los dibujos de la textura por piezas modeladas.
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));AQ=os.path.dirname(os.path.abspath(__file__))
import autos as A
from autos import *
import struct,json,cv2
DZ=.045 # corre el auto para que los ejes queden centrados
MARCAS=['pintado','negro','vidrio','cromo','stops','sec']
def cargar(ruta):
    b=open(ruta,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bi=b[28+n:];v=j['bufferViews'][j['images'][0]['bufferView']];o=v.get('byteOffset',0);t=cv2.imdecode(np.frombuffer(bi[o:o+v['byteLength']],'u1'),1);W=t.shape[0]
    antes=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=ruta);nu=[q for q in bpy.data.objects if q not in antes];c=[q for q in nu if q.type=='MESH' and any('380' in m.name for m in q.data.materials)][0];bpy.context.view_layer.update()
    bm=bmesh.new();bm.from_mesh(c.data);uv=bm.loops.layers.uv.active;Z=bm.faces.layers.int.new('zona');bm.transform(c.matrix_world)
    for v in bm.verts:v.co=V((-v.co.x,-(v.co.y+DZ),v.co.z)) # la trompa mira a -y, como en autos.py
    caj={}
    for f in bm.faces:
        u=sum(l[uv].uv.x for l in f.loops)/len(f.loops)%1;w=1-sum(l[uv].uv.y for l in f.loops)/len(f.loops)%1;p=f.calc_center_median();x,y,z=p.x,p.z,-p.y
        if u<.096 and w>.91:k='cromo'
        elif u<.196 and w>.91 or .50<u<.545 and w>.955:k='vidrio' if y>.868 and z<.95 else 'negro'
        elif u>.72 and w>.89:k='negro'
        elif u>.93 and .77<w<.85:k='faro'
        elif .86<u<.93 and .77<w<.84:k='stops'
        elif .41<u<.72 and .785<w<.832:k='cola'
        elif .05<u<.32 and .79<w<.845:k='parrilla'
        elif .09<u<.285 and .755<w<.785:k='toma'
        else:k='pintado'
        caj.setdefault(k,[]).append((x,y,z));f[Z]=MARCAS.index(k if k in MARCAS else 'negro')
        if k in('faro','parrilla','toma','cola'):f[Z]=0 if k!='cola' else 1
        if k=='parrilla' and .487<=y<=.63 and abs(x)<.56 and z<2.09:f[Z]=1
    for k,l in caj.items():
        l=np.array(l);print(k,len(l),l.min(0).round(3),l.max(0).round(3))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0008);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for q in nu:bpy.data.objects.remove(q)
    return bm
def suave(bm,niv,col):
    bm=bm.copy();cr=bm.edges.layers.float.new('crease_edge') if 'crease_edge' not in bm.edges.layers.float else bm.edges.layers.float['crease_edge']
    for e in bm.edges:
        a=e.calc_face_angle(3.) if len(e.link_faces)==2 else 3.;e[cr]=1. if a>math.radians(48) else .75 if a>math.radians(33) else 0.
    me=bpy.data.meshes.new('s');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('s',me);col.objects.link(o)
    if niv:m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=niv;m.boundary_smooth='PRESERVE_CORNERS';aplicar(o)
    b=bmesh.new();b.from_mesh(o.data);bpy.data.objects.remove(o);return b
def torno(bm,cx,cy,cz,pf,n=24,eje='z',s=1): # perfil (avance, radio) girado alrededor de un eje
    P=lambda d,r,a:(cx+r*math.cos(a),cy+r*math.sin(a),cz+d) if eje=='z' else (cx+s*d,cy+r*math.sin(a),cz+r*math.cos(a)) if eje=='x' else (cx+r*math.cos(a),cy+d,cz+r*math.sin(a))
    b=bmesh.new();a=[[b.verts.new(B(P(d,r,i*math.tau/n))) for i in range(n)] for d,r in pf]
    for j in range(len(pf)-1):
        for i in range(n):b.faces.new((a[j][i],a[j][(i+1)%n],a[j+1][(i+1)%n],a[j+1][i]))
    bmesh.ops.remove_doubles(b,verts=b.verts,dist=.0004);bmesh.ops.recalc_face_normals(b,faces=b.faces);c=V(B((cx,cy,cz)));d=B((0,0,1)) if eje=='z' else B((s,0,0)) if eje=='x' else B((0,1,0))
    if sum((f.normal.dot(d))*f.calc_area() for f in b.faces)<0:bmesh.ops.reverse_faces(b,faces=b.faces)
    une(bm,b)
def huevo(bm,c,r,n=12):
    b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=n,v_segments=max(6,n//2),radius=1)
    for v in b.verts:v.co=B((c[0]+v.co.x*r[0],c[1]+v.co.z*r[1],c[2]-v.co.y*r[2]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces);une(bm,b)
def carro(id,bm0,alta,col,ala):
    sf='_a' if alta else '_b';bm=suave(bm0,1 if alta else 0,col);Z=bm.faces.layers.int['zona'];n=28 if alta else 12
    bmesh.ops.bisect_plane(bm,geom=(lambda F:F+list({e for f in F for e in f.edges})+list({v for f in F for v in f.verts}))([f for f in bm.faces if f[Z]==2 and -f.calc_center_median().y>.36 and f.normal.z>.2]),plane_co=(0,0,1.205),plane_no=(0,0,1));bm.normal_update()
    for f in bm.faces:
        if f[Z]==2 and f.calc_center_median().z>1.205 and -f.calc_center_median().y>.36 and f.normal.y<-.3:f[Z]=5
    M=BVHTree.FromBMesh(bm);ray=lambda p,d:M.ray_cast(B(p),B(d).normalized());Hy=lambda x,z:(lambda h:h[0].z if h[0] else .85)(ray((x,4,z),(0,-1,0)));Fz=lambda x,y:(lambda h:-h[0].y if h[0] else 2.08)(ray((x,y,4),(0,0,-1)));Tz=lambda x,y:(lambda h:-h[0].y if h[0] else -2.4)(ray((x,y,-4),(0,0,1)));Lx=lambda y,z:(lambda h:abs(h[0].x) if h[0] else .87)(ray((4,y,z),(-1,0,0)))
    P={k:bmesh.new() for k in('pintado','negro','vidrio','faros','stops','sec','ala','cromo')}
    neg,cro,far,sto,sec,al,pin,vid=[P[k] for k in('negro','cromo','faros','stops','sec','ala','pintado','vidrio')]
    # ── ópticas: dos grandes en los guardabarros y dos chicas en la parrilla, con cinta de carrera ──
    fy=.622
    for s in(-1,1):
        for x,r,fy in((.704,.100,.622),(.478,.064,.557)):
            z=2.072 if r>.08 else 2.070;torno(cro,s*x,fy,z,[(-.05,r+.010),(.022,r+.012),(.036,r+.004),(.034,r-.006),(.008,r-.012)],n)
            torno(cro,s*x,fy,z,[(.010,r-.010),(-.020,r*.62),(-.030,.0001)],n);torno(far,s*x,fy,z,[(-.012,r*.74),(.010,r*.66),(.024,r*.40),(.028,.0001)],n)
            if alta:
                for g in(-1,1):
                    b=bmesh.new();w=.0085;L=r-.004;q=math.radians(45*g);c,k=math.cos(q),math.sin(q);v=[b.verts.new(B((s*x+a*c-e*k,fy+a*k+e*c,z+.034))) for a,e in((-L,-w),(L,-w),(L,w),(-L,w))];b.faces.new(v);b.normal_update()
                    if b.faces[:][0].normal.dot(B((0,0,1)))<0:bmesh.ops.reverse_faces(b,faces=b.faces)
                    une(neg,b)
    # ── parrilla: barras de verdad con hueco atrás ──
    gy=.557;zg=2.052;cu=lambda x,y,z:(x,y,z+.030-.10*x*x)
    for k in range(10):bloque(neg,-.477+k*.106,gy,zg-.004,.108,.134,.02,0,0,cu)
    for q in range(6 if alta else 3):y=gy-.052+q*(.0208 if alta else .052);[bloque(cro,-.3645+k*.081,y,zg+.012,.082,.0062,.020,0,0,cu) for k in range(10)]
    for x in((-.21,.21) if alta else ()):bloque(neg,x,gy,zg+.012,.012,.128,.016,0,0,cu)
    torno(cro,0,gy,zg+.046,[(0,.038),(.014,.036),(.018,.028)],n);torno(sec,0,gy,zg+.060,[(0,.029),(.004,.0001)],n)
    # toma de abajo con malla, y ganchos de remolque
    yt=.324;zt=2.098;bloque(neg,0,yt,zt,.74,.074,.02,0,0)
    for q in range(3):bloque(cro if q==1 else neg,0,yt-.024+q*.024,zt+.010,.72,.0055,.012,0,0)
    if alta:
        for k in range(15):bloque(neg,-.35+k*.05,yt,zt+.009,.005,.07,.008,0,0)
    for s in(-1,1):torno(sec,s*.52,.285,Fz(.52,.30)+.02,[(-.006,.036),(.008,.036),(.008,.022),(-.006,.022),(-.006,.036)],n//2,'x')
    A.labio(neg,.205,Fz(0,.30)+.02,.14,.80,.15)
    for s in(-1,1):bloque(neg,s*.60,.225,Fz(.6,.30)-.02,.02,.09,.16,0,0)
    # ── capó: trabas, correas y tomas ──
    for s in(-1,1):
        for x,z in((.56,1.86),(.58,1.08)):
            y=Hy(s*x,z);torno(cro,s*x,y,z,[(-.01,.026),(.006,.025),(.009,.012)],n//2,'y');torno(cro,s*x,y,z,[(.0,.007),(.017,.007),(.019,.0001)],8,'y')
            if alta:bloque(cro,s*x+.012,y+.0145,z,.055,.005,.005,0,0)
        if alta:
            zz=[1.62+q*.058 for q in range(8)]
            for a,b in zip(zz,zz[1:]):ya,yb=Hy(s*.36,a),Hy(s*.36,b);bloque(neg,s*.36,(ya+yb)/2+.005,(a+b)/2,.042,.008,b-a+.006,math.atan2(ya-yb,b-a)*1.,0)
            bloque(cro,s*.36,Hy(s*.36,1.80)+.013,1.80,.056,.008,.040,.06,.002)
        # boca de las tomas del capó
        if alta:
            for q in range(4):z=1.02+q*.055;bloque(neg,s*.60*0+s*.245,Hy(s*.245,z+.0)+.004,z,.16,.006,.022,.25,0)
    # ── costados ──
    for s in(-1,1):
        x=Lx(.79,-.35);bloque(cro,s*(x+.018),.795,-.345,.018,.022,.135,0,.006);bloque(neg,s*(x+.004),.795,-.345,.012,.040,.150,0,.004)
        for z in(-.29,-.40):bloque(cro,s*(x+.008),.795,z,.024,.016,.016,0,0)
        torno(cro,s*(Lx(.74,-.36)),.742,-.352,[(-.01,.013),(.007,.012),(.009,.0001)],10,'x',s)
        # espejito redondo de carrera
        huevo(pin,(s*.865,.965,.72),(.058,.050,.076),16 if alta else 8);torno(cro,s*.865,.965,.72-.052,[(.0,.052),(-.010,.050)],n);torno(vid,s*.865,.965,.72-.063,[(.0,.047),(-.001,.0001)],n);bloque(cro,s*.835,.900,.735,.014,.12,.030,.0,.004);torno(cro,s*.835,Hy(.835,.735)-.004,.735,[(0,.026),(.010,.022)],12,'y')
        # escape lateral con chapón perforado
        torno(cro,s*.872,.165,-.70,[(0,.040),(1.36,.040)],n//2+4);torno(cro,s*.872,.165,-.70,[(1.36,.040),(.02,.040)],n//2+4) if 0 else None;torno(neg,s*.872,.165,-.702,[(.03,.031),(.028,.0001)],n//2+4);torno(cro,s*.872,.165,-.72,[(.0,.044),(.10,.044),(.10,.040),(.0,.034)],n//2+4)
        for z in(-.45,.05,.55):bloque(neg,s*.850,.200,z,.030,.050,.030,0,0)
        if alta:
            bloque(cro,s*.911,.171,-.02,.006,.062,.86,0,.002)
            for k in range(13):torno(neg,s*.9142,.171,-.40+k*.063,[(0,.013),(.0012,.0001)],8,'x',s)
        # branquias detrás de la rueda, tapa de nafta, barreros
        for q in range(3):z=.905-q*.060;x=Lx(.50,z);bloque(neg,s*(x+.001),.505,z,.012,.150,.026,0,0);bloque(cro if alta else neg,s*(x+.006),.505,z+.015,.010,.155,.005,0,0)
        x=Lx(.735,-1.98);torno(cro,s*x,.735,-1.98,[(-.02,.062),(.010,.060),(.016,.048),(.013,.0001)],n,'x',s) if s>0 else None
        if s>0 and alta:bloque(cro,x+.020,.735,-1.98,.014,.014,.085,0,.003)
        for ze in(1.405,-1.405):bloque(neg,s*.80,.245,ze-.43,.24,.20,.010,0,0)
        # remaches de los pasarruedas
        if alta:
            for ze in(1.405,-1.405):
                for k in range(13):
                    a=math.radians(12+k*13);z,y=ze+.455*math.cos(a),.335+.455*math.sin(a);h=ray((s*4,y,z),(-s,0,0))
                    if h[0] and abs(h[0].x)>.8 and .23<y<.84:torno(cro,h[0].x,y,z,[(-.004,.0095),(.004,.008),(.0055,.0001)],7,'x',s)
        # moldura cromada baja y luz de posición
        for a,b in((-.93,.86),):
            for k in range(6 if alta else 2):
                m=6 if alta else 2;z0,z1=a+(b-a)*k/m,a+(b-a)*(k+1)/m;xm=Lx(.262,(z0+z1)/2);bloque(cro,s*(xm+.003),.262,(z0+z1)/2,.008,.014,(b-a)/m+.002,0,0)
        x=Lx(.62,1.93);bloque(sto,s*(x+.004),.60,1.93,.010,.028,.075,0,.003);bloque(cro,s*(x+.001),.60,1.93,.010,.040,.088,0,.003)
    # ── vidrios: visera de color, limpiaparabrisas y gomas ──
    def pega(dest,pts,origen,d,off): # polígono apoyado sobre la superficie
        b=bmesh.new();v=[]
        for q in pts:
            h=ray(origen(*q),d)
            if h[0] is None:b.free();return
            v.append(b.verts.new(h[0]+h[1]*off))
        b.faces.new(v);b.normal_update()
        if b.faces[:][0].normal.dot(B(d))>0:bmesh.ops.reverse_faces(b,faces=b.faces)
        une(dest,b)
    par=lambda x,z:(x,4,z)
    if alta:
        for cx,g in((-.36,.50),(.16,.50)):
            for k in range(6):
                a,b=k/6,(k+1)/6;X=lambda t:cx+.44*t*math.cos(.32);Zz=lambda t:.875-.05-.44*t*math.sin(.32)*.62;pega(neg,[(X(a),Zz(a)-.008),(X(b),Zz(b)-.008),(X(b),Zz(b)+.008),(X(a),Zz(a)+.008)],par,(0,-1,0),.016)
            torno(cro,cx,Hy(cx,.90),.875,[(0,.013),(.018,.011),(.019,.0001)],10,'y')
        for s in(-1,1): # flejes de la luneta
            for k in range(8):z0,z1=-1.06-k*.0625,-1.06-(k+1)*.0625;x0,x1=s*(.30+.012*k),s*(.30+.012*(k+1));pega(cro,[(x0-.012,z0),(x0+.012,z0),(x1+.012,z1),(x1-.012,z1)],par,(0,-1,0),.010)
        y=Hy(.0,-.55);torno(neg,.0,y,-.55,[(0,.020),(.012,.014),(.014,.003),(.40,.0018)],8,'y');bloque(pin,0,Hy(0,-.12)+.030,-.12,.30,.050,.26,.0,.018);bloque(neg,0,Hy(0,-.12)+.034,.012,.25,.034,.012,0,0)
    # ── cola ──
    yk=.585;zk=Tz(0,yk);bloque(neg,0,yk,zk+.004,1.10,.135,.02,0,0)
    for q in range(5 if alta else 2):bloque(cro if q in(0,4) else neg,0,yk-.056+q*(.028 if alta else .112),zk-.010,1.08,.0065,.016,0,0)
    torno(cro,0,yk,zk-.012,[(0,.036),(-.012,.034),(-.015,.0001)],n);torno(sec,0,yk,zk-.026,[(0,.024),(-.004,.0001)],n)
    for s in(-1,1):
        zl=Tz(s*.70,yk)
        for k in range(3):bloque(sto,s*(.592+k*.074),yk+.012,zl-.010,.066,.088,.020,0,.006)
        bloque(far if 0 else cro,s*.666,yk-.052,zl-.010,.214,.024,.020,0,.004)
        for y in(yk-.070,yk+.064):bloque(cro,s*.666,y,zl-.016,.236,.007,.018,0,0)
        for x in(.549,.783):bloque(cro,s*x,yk-.003,zl-.016,.007,.140,.018,0,0)
        for x in(.18,):bloque(cro,s*x,Hy(s*x,-1.64)+.006,-1.665,.09,.012,.035,0,.003)
        y=Hy(s*.46,-2.30);torno(cro,s*.46,y,-2.26,[(-.01,.024),(.006,.023),(.009,.0001)],n//2,'y')
    ype=.400;zp=Tz(0,ype);bloque(neg,0,ype,zp-.004,.46,.125,.02,0,.004);bloque(cro,0,ype+.075,zp-.016,.30,.014,.030,0,.003)
    torno(sec,.52,.300,Tz(.52,.33)-.02,[(-.006,.036),(.008,.036),(.008,.022),(-.006,.022),(-.006,.036)],n//2,'x')
    # colita de pato
    y=Hy(0,-2.36);prisma(al,[(-2.16,Hy(0,-2.16)-.004),(-2.33,y+.020),(-2.455,y+.088),(-2.452,y+.070),(-2.43,y-.02),(-2.36,y-.03)],0,1.50)
    if ala:
        for s in(-1,1):prisma(al,[(-1.98,.86),(-2.12,.86),(-2.24,1.13),(-2.12,1.13)],s*.56,.022);prisma(al,[(-2.02,1.05),(-2.36,1.06),(-2.40,1.25),(-2.10,1.20)],s*.80,.016)
        prisma(al,[(-2.06,1.118),(-2.12,1.150),(-2.24,1.160),(-2.39,1.215),(-2.40,1.200),(-2.24,1.130)],0,1.60)
    # ── junta todo por material ──
    bm.normal_update();F={k:[f for f in bm.faces if f[Z]==i] for i,k in enumerate(MARCAS)};fuera=[]
    for k,fs in F.items():
        b=bmesh.new();mp={}
        for f in fs:
            vs=[]
            for v in f.verts:
                if v.index not in mp:mp[v.index]=b.verts.new(v.co)
                vs.append(mp[v.index])
            try:b.faces.new(vs)
            except ValueError:pass
        une(P[k],b)
    for k,b in P.items():
        o=obj(f'{id}_{k}{sf}',b,k if k in A.MAT else 'negro',col);filos(o,40 if k=='pintado' else 30);fuera.append(o)
        # la chapa abajo del auto no se ve nunca
    me=fuera[0].data;uv=me.uv_layers.new(name='UV')
    for p in me.polygons:
        nx=p.normal.x;l=abs(nx)>.62
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co;x,y,z=c.x,c.z,-c.y;cl=lambda q:min(.996,max(.004,q));uv.data[li].uv=(cl((z+2.35)/4.7),((0 if nx>0 else 2)+cl(y/1.5))/3 if l else (1+cl((x+1)/2))/3)
    print(id,sf,{o.name.split('_')[1]:sum(len(p.vertices)-2 for p in o.data.polygons) for o in fuera},flush=True);return fuera
def llanta5(col,alta): # la de cinco agujeros con labio hondo; el bronce es el color que cambia el juego
    sf='_a' if alta else '_b';bm=bmesh.new();L=bm.loops.layers.float_color.new('Col');go=(.012,.012,.013);br=(.42,.25,.12);os=(.02,.02,.022);bl=(.55,.54,.50);n=40 if alta else 18
    def tor(pf,n,c):
        a=[[bm.verts.new((x,r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n))) for i in range(n)] for x,r in pf]
        for j in range(len(pf)-1):
            for i in range(n):
                f=bm.faces.new((a[j][i],a[j][(i+1)%n],a[j+1][(i+1)%n],a[j+1][i]))
                for l in f.loops:l[L]=(*c,1)
    tor([(-.135,.262),(-.140,.305),(-.118,.334),(-.10,.340),(-.045,.340)],n,go);tor([(.045,.340),(.10,.340),(.120,.334),(.138,.312)],n,go);tor([(.138,.312),(.1395,.303)],n,go);tor([(.1395,.303),(.1398,.297)],n,bl);tor([(.1398,.297),(.137,.270),(.126,.252)],n,go)
    if alta:
        for a,b in((-.045,-.041),(-.002,.002),(.041,.045)):tor([(a,.340),(a,.332),(b,.332),(b,.340)],n,os)
        tor([(-.041,.340),(-.002,.340)],n,go);tor([(.002,.340),(.041,.340)],n,go)
    else:tor([(-.045,.340),(.045,.340)],n,go)
    tor([(.126,.252),(.132,.246),(.130,.238),(.118,.230),(.070,.222),(.040,.214)],n,br);tor([(-.05,.225),(-.05,.0001)],n//2,os);tor([(.0,.186),(.002,.05)],n//2,(.28,.28,.29))
    # disco con cinco ventanas
    N=60 if alta else 30;RR=(.214,.196,.178,.150,.122,.100,.082);xs=(.040,.050,.058,.066,.072,.076,.080);W=[[bm.verts.new((x,r*math.cos(i*math.tau/N),r*math.sin(i*math.tau/N))) for i in range(N)] for r,x in zip(RR,xs)];In={}
    def hueco_(i,j):
        a=((i+.5)*5/N)%1-.5;r=(RR[j]+RR[j+1])/2;return (a/.33)**2+((r-.150)/.046)**2<1
    for j in range(1,len(RR)-1):
        for i in range(N):
            q=[hueco_(i%N,j),hueco_((i-1)%N,j),hueco_(i%N,j-1),hueco_((i-1)%N,j-1)]
            if any(q) and not all(q):
                v=W[j][i];th=math.atan2(v.co.z,v.co.y);r_=math.hypot(v.co.y,v.co.z);k5=round(th/(math.tau/5)-.5)+.5;a=th/(math.tau/5)-k5;d=math.hypot(a/.33,(r_-.150)/.046)
                if d>.2:a/=d;r_=.150+(r_-.150)/d;th=(a+k5)*math.tau/5;v.co.y,v.co.z=r_*math.cos(th),r_*math.sin(th)
    for j in range(len(RR)-1):
        for i in range(N):
            if hueco_(i,j):
                for (p,q),(jj,ii) in(((W[j][i],W[j][(i+1)%N]),(j-1,i)),((W[j+1][(i+1)%N],W[j+1][i]),(j+1,i)),((W[j+1][i],W[j][i]),(j,i-1)),((W[j][(i+1)%N],W[j+1][(i+1)%N]),(j,i+1))):
                    if 0<=jj<len(RR)-1 and not hueco_(ii%N,jj):
                        d=[In.setdefault(v,bm.verts.new((v.co.x-.045,v.co.y,v.co.z))) if v not in In else In[v] for v in(p,q)];f=bm.faces.new((p,q,d[1],d[0]))
                        for l in f.loops:l[L]=(*os,1)
                continue
            f=bm.faces.new((W[j][i],W[j][(i+1)%N],W[j+1][(i+1)%N],W[j+1][i]))
            for l in f.loops:l[L]=(*br,1)
    tor([(.080,.082),(.080,.052),(.108,.046),(.116,.036),(.118,.0001)],20 if alta else 10,br)
    if alta:
        for k in range(5):
            a=(k+.5)*math.tau/5;c=(.067*math.cos(a),.067*math.sin(a));v0=[bm.verts.new((.080,c[0]+.0105*math.cos(b),c[1]+.0105*math.sin(b))) for b in[j*math.tau/6 for j in range(6)]];v1=[bm.verts.new((.099,v.co.y,v.co.z)) for v in v0];fs=[bm.faces.new(v1)]+[bm.faces.new((v0[i],v0[(i+1)%6],v1[(i+1)%6],v1[i])) for i in range(6)]
            for f in fs:
                for l in f.loops:l[L]=(.62,.62,.60,1)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    # que todo mire hacia afuera del auto
    for f in bm.faces:
        c=f.calc_center_median();r=V((0,c.y,c.z))
        if abs(f.normal.x)>.5 and f.normal.x<0 and c.x>-.06 or abs(f.normal.x)<=.5 and r.length>.32 and f.normal.dot(r)<0:f.normal_flip()
    o=obj('llanta_zurdo'+sf,bm,'rueda',col);filos(o,32);return o
def cromo():
    m=bpy.data.materials.new('AM_cromo');m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.72,.74,.76,1);q.inputs['Metallic'].default_value=1;q.inputs['Roughness'].default_value=.12;A.MAT['cromo']=m
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);A.mats();cromo()
    bm0=cargar(os.path.join(AQ,'modelos/torino_tc_cristiancoronel.glb'));T=[]
    datos=dict(R=.335,ejes=(1.405,-1.405),ra=.41,hombro=((-2.4,.80),(-1.6,.86),(0,.866),(1.0,.85),(2.05,.75)),ancho=((-2.4,.84),(0,.865),(2.1,.84)),piso=((-2.4,.34),(-1.2,.20),(0,.182),(1.6,.22),(2.1,.25)),ZA=((0,-1.60),(.4,-1.40),(.8,-1.10),(1,-.95)),ZD=((0,.90),(.5,.66),(1,.40)),techo=((-.95,1.30),(-.2,1.33),(.38,1.31)),trompa=((0,2.05),(.3,2.10),(.6,2.08),(1,1.99)))
    for id in('zaino','sombra'):
        k=bpy.data.collections.new(id);bpy.context.scene.collection.children.link(k);a=carro(id,bm0,True,k,id=='sombra');b=carro(id,bm0,False,k,id=='sombra');T+=a+b
        c=NS({**A.BASE,**datos,'id':id});T+=A.tuneo(k,c,a[0])
        if id=='zaino':T.append(A.lona(k,b))
    k=bpy.data.collections.new('ll');bpy.context.scene.collection.children.link(k);T+=[llanta5(k,True),llanta5(k,False)]
    exportar(T,os.path.join(AQ,'torino.glb'));bpy.ops.wm.save_as_mainfile(filepath='/tmp/to/torino.blend')

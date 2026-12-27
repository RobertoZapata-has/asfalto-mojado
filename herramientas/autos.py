# Los cinco autos originales de "Asfalto Mojado". Medidas en metros; x ancho, y alto, z adelante (después pasa a ejes de Blender)
import bpy,bmesh,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
C=None # auto que se está armando
def ip(x,*k): # interpolación suave entre puntos clave
    k=sorted(k); xs=[a for a,_ in k]; ys=[b for _,b in k]
    if x<=xs[0]:return ys[0]
    if x>=xs[-1]:return ys[-1]
    i=max(j for j in range(len(xs)) if xs[j]<=x); m=[]
    for j in range(len(xs)):
        a=(ys[j]-ys[j-1])/(xs[j]-xs[j-1]) if j else None; b=(ys[j+1]-ys[j])/(xs[j+1]-xs[j]) if j<len(xs)-1 else None
        m.append(b if a is None else a if b is None else 0 if a*b<=0 else 2*a*b/(a+b))
    h=xs[i+1]-xs[i];t=(x-xs[i])/h
    return (2*t**3-3*t*t+1)*ys[i]+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*ys[i+1]+(t**3-t*t)*h*m[i+1]
B=lambda p:V((p[0],-p[2],p[1]))
MAT={}
def mats():
    for n,c,r,m,e in [('pintado',(.17,.008,.03),.25,.45,0),('negro',(.006,.007,.008),.45,.3,0),('vidrio',(.004,.006,.007),.05,.5,0),('faros',(1,.96,.85),.3,0,7),('stops',(1,.02,.01),.3,0,4),('rueda',(1,1,1),.4,.4,0),('sec',(.75,.36,.15),.3,.6,0)]:
        t=bpy.data.materials.new('AM_'+n);b=next(n for n in t.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
        if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
        if n=='rueda':
            a=t.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='Col';t.node_tree.links.new(a.outputs['Color'],b.inputs['Base Color'])
        MAT[n]=t
def obj(n,bm,mat,col,liso=True):
    me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(n,me);col.objects.link(o);me.materials.append(MAT[mat])
    if liso:me.shade_smooth()
    return o
def aplicar(o):
    dg=bpy.context.evaluated_depsgraph_get();m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=m
def cajon(us,vs,ts,f,abajo=True,fil=None): # caja en grilla, cada punto pasa por f(u,v,t)
    bm=bmesh.new();c={};nu,nv,nt=len(us)-1,len(vs)-1,len(ts)-1
    def p(i,j,k):
        if (i,j,k) not in c:c[i,j,k]=bm.verts.new(B(f(us[i],vs[j],ts[k])))
        return c[i,j,k]
    q=lambda *a:bm.faces.new([p(*x) for x in a])
    for k in range(nt):
        for j in range(nv):
            q((nu,j,k),(nu,j,k+1),(nu,j+1,k+1),(nu,j+1,k));q((0,j,k+1),(0,j,k),(0,j+1,k),(0,j+1,k+1))
        for i in range(nu):
            q((i,nv,k),(i+1,nv,k),(i+1,nv,k+1),(i,nv,k+1))
            if abajo:q((i,0,k+1),(i+1,0,k+1),(i+1,0,k),(i,0,k))
    for i in range(nu):
        for j in range(nv):
            q((i,j,nt),(i+1,j,nt),(i+1,j+1,nt),(i,j+1,nt));q((i+1,j,0),(i,j,0),(i,j+1,0),(i+1,j+1,0))
    if fil:
        L=bm.edges.layers.float.new('crease_edge');inv={v:(us[k[0]],vs[k[1]],ts[k[2]]) for k,v in c.items()}
        for e in bm.edges:e[L]=fil(inv[e.verts[0]],inv[e.verts[1]])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);return bm
def filo(a,b): # aristas marcadas: hombro, línea del costado, borde del capó y de la cola
    for q in(1,.66):
        if abs(a[0])==1 and a[0]==b[0] and a[1]==b[1]==q:return .8 if q==1 else .6
    if a[1]==b[1]==1 and a[2]==b[2] and a[2] in(0,1):return .92 if a[2]==0 else .8
    if a[1]==b[1]==.05 and a[2]==b[2]==1:return .6
    if a[1]==b[1]==1 and abs(a[0])==.42 and a[0]==b[0] and min(a[2],b[2])>=.68:return .55
    return 0
g=lambda d,s:math.exp(-(d/s)**2)
# ── carrocería: todo sale de las medidas de cada auto ──
def fcuerpo(u,v,t):
    zd=ip(v,*C.trompa);za=ip(v,*C.cola);au=abs(u);z=za+(zd-za)*t
    if t>.5:z-=C.pd[0]*au**C.pd[1]*((t-.5)*2)**C.pd[2]
    else:z+=C.pt[0]*au**C.pt[1]*((.5-t)*2)**C.pt[2]
    piso=ip(z,*C.piso);hom=ip(z,*C.hombro);cen=ip(z,*C.centro);w=ip(z,*C.ancho);perfil=ip(v,*C.perfil)
    b=0
    for e,s,k in C.bultos:b+=(math.exp(-((z-e)/s)**4) if C.recto else math.exp(-((z-e)/s)**2))*k*ip(v,*C.bv)
    cin=-C.cintura*g(z+.05,.75)*ip(v,(0,0),(.2,.7),(.42,1),(.62,.3),(1,0))
    x=u*(w*perfil+(b*(1 if au>.7 else au))+(cin if au>.7 else 0))
    if v>=.999:
        y=hom+(cen-hom)*(1-au**C.corona)
        for e,h in C.lomos:y+=h*g(z-e,.42)*g(au-.8,.2)
        y+=C.nervio*g(au-.42,.1)*ip(z,(.9,0),(1.2,1),(1.9,1),(2.2,0))
    else:y=piso+(hom-piso)*v
    return x,y,z
def fcabina(u,v,t):
    au=abs(u);k=max(0,v);zd=ip(k,*C.ZD);za=ip(k,*C.ZA);z=za+(zd-za)*t
    z-=(C.envuelve[0]*au**2.6 if t>.5 else -C.envuelve[1]*au**2.6)*abs(t-.5)*2
    y=C.y0+(C.y1-C.y0)*v;an=ip(k,*C.ac)*ip(z,*C.acz)
    if v>=.999:y=ip(z,*C.techo)+.028*(1-au**2.3)
    return u*an,y,z
def filoc(a,b):
    if not C.recto:return 0
    if abs(a[0])==1 and a[0]==b[0]:
        if a[1]==b[1]==1:return .55
        if a[2]==b[2] and a[2] in(0,1):return .45
    if a[1]==b[1]==1 and a[2]==b[2] and a[2] in(0,1):return .5
    return 0
def corte(o,bm):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);c=obj('corte',bm,'negro',bpy.context.scene.collection,False)
    m=o.modifiers.new('b','BOOLEAN');m.object=c;m.solver='EXACT';m.material_mode='TRANSFER';m.operation='DIFFERENCE';aplicar(o);bpy.data.objects.remove(c)
def arco(o,n): # pasarruedas
    from mathutils import Matrix
    for e in C.ejes:
        for s in(-1,1):
            bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=C.ra,radius2=C.ra,depth=.62,matrix=Matrix.Translation((s*.86,-e,C.R))@Matrix.Rotation(math.pi/2,4,'Y'));corte(o,bm)
def hueco(o,pts,z0,z1,esp=False):
    for s in((1,-1) if esp else(1,)):
        bm=bmesh.new();a=[bm.verts.new(B((s*q[0],q[1],z0))) for q in pts];b=[bm.verts.new(B((s*(q[0]*.93 if not esp else q[0]),q[1],z1))) for q in pts];n=len(pts);bm.faces.new(a);bm.faces.new(b[::-1])
        for i in range(n):bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces);c=obj('corte',bm,'negro',bpy.context.scene.collection,False)
        m=o.modifiers.new('b','BOOLEAN');m.object=c;m.solver='EXACT';m.material_mode='TRANSFER';m.operation='DIFFERENCE';aplicar(o);bpy.data.objects.remove(c)
class Molde:
    def __init__(s,*os):
        bm=bmesh.new()
        for o in os:bm.from_mesh(o.data)
        s.t=BVHTree.FromBMesh(bm);bm.free()
    def rayo(s,p,d):
        h=s.t.ray_cast(B(p),B(d).normalized());return h
def calco(M,pts,paso,mapa,d,off,redondo=0,espejo=False):
    """recorte plano (pts en 2D) que se apoya sobre la superficie: vidrios, tomas, ópticas"""
    if redondo:
        for _ in range(redondo):pts=[q for a,b in zip(pts,pts[1:]+pts[:1]) for q in((a[0]*.87+b[0]*.13,a[1]*.87+b[1]*.13),(a[0]*.13+b[0]*.87,a[1]*.13+b[1]*.87))]
    bm=bmesh.new();bm.faces.new([bm.verts.new((*p,0)) for p in pts])
    for e in(0,1):
        a,b=min(p[e] for p in pts),max(p[e] for p in pts);n=max(1,round((b-a)/paso))
        for i in range(1,n):
            c=[0,0,0];c[e]=a+(b-a)*i/n;no=[0,0,0];no[e]=1;bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=c,plane_no=no)
    mal=[]
    for v in bm.verts:
        p=mapa(v.co.x,v.co.y);h=M.rayo(p,d(v.co.x,v.co.y) if callable(d) else d)
        if h[0] is None:mal.append(v)
        else:v.co=h[0]+h[1]*off;v.normal=h[1]
    if mal:print('  sin apoyo',len(mal),'de',len(bm.verts),pts[0]);bmesh.ops.delete(bm,geom=mal,context='VERTS')
    D=B(d(0,0) if callable(d) else d)
    for f in bm.faces:
        f.normal_update()
        if f.normal.dot(D)>0:f.normal_flip()
    if espejo:
        b2=bm.copy()
        for v in b2.verts:v.co.x*=-1
        for f in b2.faces:f.normal_flip()
        m=bpy.data.meshes.new('t');b2.to_mesh(m);bm.from_mesh(m);bpy.data.meshes.remove(m);b2.free()
    return bm
def tira(l,w): # línea de panel: polilínea → polígono fino
    a,b=[],[]
    for i,p in enumerate(l):
        q=l[max(0,i-1)];r=l[min(len(l)-1,i+1)];n=math.hypot(r[0]-q[0],r[1]-q[1]);nx,ny=-(r[1]-q[1])/n*w/2,(r[0]-q[0])/n*w/2;a.append((p[0]+nx,p[1]+ny));b.append((p[0]-nx,p[1]-ny))
    return a+b[::-1]
def bloque(p,cx,cy,cz,sx,sy,sz,rx=0,bis=.006,f=None):
    from mathutils import Matrix
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=V((v.co.x*sx,v.co.y*sz,v.co.z*sy))
    if bis:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bis,segments=1,affect='EDGES')
    if rx:bmesh.ops.rotate(bm,verts=bm.verts,matrix=Matrix.Rotation(rx,3,'X'))
    bmesh.ops.translate(bm,verts=bm.verts,vec=B((cx,cy,cz)))
    if f:
        for v in bm.verts:v.co=B(f(v.co.x,v.co.z,-v.co.y))
    m=bpy.data.meshes.new('t');bm.to_mesh(m);p.from_mesh(m);bpy.data.meshes.remove(m);bm.free()
def prisma(p,pts,x,g_): # perfil lateral (z,y) con espesor en x
    bm=bmesh.new();a=[bm.verts.new(B((x-g_/2,q[1],q[0]))) for q in pts];b=[bm.verts.new(B((x+g_/2,q[1],q[0]))) for q in pts];n=len(pts)
    bm.faces.new(a);bm.faces.new(b[::-1])
    for i in range(n):bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);m=bpy.data.meshes.new('t');bm.to_mesh(m);p.from_mesh(m);bpy.data.meshes.remove(m);bm.free()
def tubo(p,x,y,z,r,l,seg=14,r2=None):
    from mathutils import Matrix
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r2 or r,depth=l,matrix=Matrix.Translation(B((x,y,z)))@Matrix.Rotation(math.pi/2,4,'X'));m=bpy.data.meshes.new('t');bm.to_mesh(m);p.from_mesh(m);bpy.data.meshes.remove(m);bm.free()
def une(p,bm):m=bpy.data.meshes.new('t');bm.to_mesh(m);p.from_mesh(m);bpy.data.meshes.remove(m);bm.free()
def filos(o,ang=38):
    bm=bmesh.new();bm.from_mesh(o.data)
    for e in bm.edges:e.smooth=not(len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(ang))
    bm.to_mesh(o.data);bm.free()
class NS(dict):
    __getattr__=dict.get
def hacer(col,alta,c):
    global C
    C=c;P=.09 if alta else .2;VO=.006 if alta else .016;lv=1 if alta else 0
    us=[-1,-.93,-.72,-.42,0,.42,.72,.93,1];vs=[0,.05,.18,.36,.5,.66,.82,.94,1] if alta else [0,.1,.36,.66,.92,1]
    ts=[0,.02,.07,.13,.18,.215,.25,.3,.37,.45,.53,.61,.68,.74,.785,.82,.87,.925,.97,1] if alta else [0,.04,.13,.215,.3,.45,.61,.74,.785,.87,.96,1]
    cu=obj('cu',cajon(us,vs,ts,fcuerpo,True,filo),'pintado',col)
    uc=[-1,-.94,-.6,0,.6,.94,1];ca=obj('ca',cajon(uc,[-.1,.12,.34,.56,.78,.93,1],[0,.05,.18,.34,.5,.66,.82,.95,1] if alta else [0,.1,.34,.66,.92,1],fcabina,False,filoc),'pintado',col)
    for o in(cu,ca):
        if lv:m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=lv
        aplicar(o);o.data.shade_smooth()
    M0=Molde(cu);MC=Molde(ca)
    arco(cu,40 if alta else 20)
    pin,neg,vid,far,sto,sec,al=[bmesh.new() for _ in range(7)]
    D=dict(pin=pin,neg=neg,vid=vid,far=far,sto=sto,sec=sec,al=al)
    H=C.y1-C.y0
    PL=dict(lado=(lambda a,b:(1.8,b,a),(-1,0,0)),arr=(lambda a,b:(a,2.6,b),(0,-1,0)),fre=(lambda a,b:(a,b,3.2),(0,0,-1)),tra=(lambda a,b:(a,b,-3.2),(0,0,1)),
      par=(lambda a,b:(a,C.y0+b*H+.8,ip(b,*C.ZD)+.8),(0,-1,-1)),lun=(lambda a,b:(a,C.y0+b*H+.8*C.lunp[0],ip(b,*C.ZA)-.8*C.lunp[1]),(0,-C.lunp[0],C.lunp[1])))
    def K(dest,plano,pts,off=.005,red=0,esp=True,den=1,cab=False):
        f,d=PL[plano];une(D[dest],calco(MC if cab else M0,list(pts),P/den,f,d,off,red if alta else min(red,1),esp))
    def lin(dest,plano,pts,w,off=.003,esp=True,cab=False):K(dest,plano,tira(pts,w),off,0,esp,2,cab)
    def foco(plano,cx,cy,r=.026,dest='far',off=.012,esp=True):K(dest,plano,[(cx+r*math.cos(i*math.tau/10),cy+r*.85*math.sin(i*math.tau/10)) for i in range(10)],off,0,esp,.45)
    # aletas sobre las ruedas
    n=22 if alta else 12
    for e in C.ejes:
        for s in(1,-1):
            bm=bmesh.new();f=[]
            for i in range(n+1):
                a=math.radians(-9+198*i/n);fi=[];r0=C.ra-.005
                for r,o in((r0,-.12),(r0,C.al),(r0+.02,C.al+.004),(r0+.06,C.al-.004),(r0+.075,-.02)):
                    z,y=e+r*math.cos(a),C.R+r*math.sin(a);y=max(y,C.R-.17);h=M0.rayo((1.8,min(y,ip(z,*C.hombro)-.03),z),(-1,0,0));x=(h[0].x if h[0] else .9)
                    fi.append(bm.verts.new(B((s*(x+o),y,z))))
                f.append(fi)
            for i in range(n):
                for j in range(4):bm.faces.new((f[i][j],f[i+1][j],f[i+1][j+1],f[i][j+1]) if s<0 else (f[i][j+1],f[i+1][j+1],f[i+1][j],f[i][j]))
            une(pin,bm)
    for v in C.ventanas:une(vid,calco(MC,list(v),P,*PL['lado'],VO,2 if alta else 1,True))
    d2=P/(1 if alta else 1.6)
    une(vid,calco(MC,list(C.parab),d2,*PL['par'],VO,2 if alta else 1))
    if C.luneta:une(vid,calco(MC,list(C.luneta),d2,*PL['lun'],VO,2 if alta else 1))
    C.detalle(NS(K=K,lin=lin,foco=foco,cu=cu,ca=ca,M0=M0,MC=MC,alta=alta,P=P,**D))
    # espejos y piso
    ex,ey,ez=C.espejo
    for s in(-1,1):
        bloque(neg,s*(ex-.1),ey-.045,ez-.01,.14,.02,.05);bloque(pin,s*ex,ey,ez,.17,.1,.11,0,.02);bloque(vid,s*ex,ey,ez-.058,.13,.07,.01,0,0)
    lc=C.largo;bloque(neg,0,C.fondo,0,1.62,.06,lc,0,0);bloque(neg,0,C.fondo+C.caja/2,0,1.1,C.caja,lc-.3,0,0)
    # ── armado ──
    o=obj('t',pin,'pintado',col);filos(o)
    os=[]
    for ob in(cu,ca):filos(ob,34)
    sf='_a' if alta else '_b'
    with bpy.context.temp_override(active_object=cu,object=cu,selected_editable_objects=[cu,ca,o],selected_objects=[cu,ca,o]):bpy.ops.object.join()
    cu.name=C.id+'_pintado'+sf
    # los pasarruedas y el piso quedan en negro
    bm=bmesh.new();bm.from_mesh(cu.data);neg2=[f for f in bm.faces if f.material_index>0 and 0]
    dentro=[f for f in bm.faces if cu.material_slots[f.material_index].material==MAT['negro']]
    for f in bm.faces:
        f.material_index=0
    b2=bmesh.new();mp={}
    for f in dentro:b2.faces.new([mp.setdefault(v.index,None) or mp.__setitem__(v.index,b2.verts.new(v.co)) or mp[v.index] for v in f.verts])
    une(neg,b2);bmesh.ops.delete(bm,geom=dentro,context='FACES');bm.to_mesh(cu.data);bm.free();cu.data.materials.clear();cu.data.materials.append(MAT['pintado'])
    fuera=[cu]
    for n_,bm,m in(('negro',neg,'negro'),('vidrio',vid,'vidrio'),('faros',far,'faros'),('stops',sto,'stops'),('sec',sec,'sec'),('ala',al,'negro')):
        o=obj(C.id+'_'+n_+sf,bm,m,col);filos(o,30);fuera.append(o)
    # UV de la decoración: tres franjas (costado, techo y capó, costado)
    me=cu.data;uv=me.uv_layers.new(name='UV') if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        nx=p.normal.x;l=abs(nx)>.62
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co;x,y,z=c.x,c.z,-c.y;cl=lambda q:min(.996,max(.004,q))
            uv.data[li].uv=((z+2.35)/4.7,((0 if nx>0 else 2)+cl(y/1.5))/3 if l else (1+cl((x+1)/2))/3)
    return fuera
def rueda(col,alta,sf):
    bm=bmesh.new();L=bm.loops.layers.float_color.new('Col')
    def torno(pf,n,c):
        a=[[bm.verts.new((x,r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n))) for i in range(n)] for x,r in pf]
        for j in range(len(pf)-1):
            for i in range(n):
                f=bm.faces.new((a[j][i],a[j][(i+1)%n],a[j+1][(i+1)%n],a[j+1][i]))
                for l in f.loops:l[L]=(*c,1)
    n=36 if alta else 18;go=(.012,.012,.013);br=(.42,.25,.12);os=(.02,.02,.022)
    torno([(-.13,.27),(-.135,.31),(-.11,.338),(.1,.34),(.128,.322),(.133,.29),(.122,.262)],n,go)
    torno([(.122,.262),(.128,.255),(.112,.242),(.02,.232),(-.06,.225)],n,br)
    torno([(.03,.19),(.032,.06)],n//2,(.3,.3,.31));torno([(-.06,.235),(-.06,.0001)],n//2,os)
    torno([(.09,.0001),(.09,.03),(.075,.045),(.05,.05)],12 if alta else 6,br)
    for k in range(6):
        for s in(-1,1):
            a0=k*math.tau/6
            def pt(r,w,x):
                a=a0+s*(.05+.17*(r/.25));return V((x,r*math.cos(a)-w*math.sin(a),r*math.sin(a)+w*math.cos(a)))
            q=[]
            for r,x,w in((.035,.075,.012),(.14,.085,.011),(.243,.118,.014)):q.append([bm.verts.new(pt(r,-w,x-.022)),bm.verts.new(pt(r,-w*.7,x)),bm.verts.new(pt(r,w*.7,x)),bm.verts.new(pt(r,w,x-.022))])
            for i in range(2):
                for j in range(3):
                    f=bm.faces.new((q[i][j],q[i][j+1],q[i+1][j+1],q[i+1][j]))
                    for l in f.loops:l[L]=(*br,1)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for f in bm.faces: # caras visibles miran afuera
        c=f.calc_center_median()
    o=obj('rueda'+sf,bm,'rueda',col);filos(o,32);return o

# ── los autos ──
pl=lambda k,z0=0:(lambda x,y,z:(x,y,z-k*abs(x)**2.6))
def tomas(o,neg,frente,lados=None): # huecos de la trompa
    hueco(o,frente,2.6,C.boca)
    if lados:hueco(o,lados,2.6,C.boca-.16,True)
def labio(neg,y,z,k,an=.95,fo=.44):
    c=[-an,-an*.63,-an*.21,an*.21,an*.63,an]
    for a,b in zip(c,c[1:]):bloque(neg,(a+b)/2,y,z,b-a,.028,fo,0,0,pl(k))
def zocalo(neg,pin,y,l,x=.89):
    for s in(-1,1):bloque(neg,s*x,y,0,.1,.07,l);bloque(pin,s*(x+.015),y+.04,0,.05,.03,l-.04)
def difusor(neg,zs,y,xs=(-.5,-.3,-.1,.1,.3,.5)):
    for x in xs:prisma(neg,[(zs+.4,y),(zs-.02,y+.08),(zs+.02,y+.2),(zs+.4,y+.14)],x,.012)
def escapes(d,xs,y,z,r=.062):
    for x in xs:tubo(d.neg,x,y,z,r,.16);tubo(d.sec,x,y,z-.01,r+.006,.1)
def aleron(al,z,y0,y1,an,xs=.44):
    perf=[(z+.18,y1),(z+.15,y1+.025),(z+.06,y1+.04),(z-.08,y1+.055),(z-.21,y1+.09),(z-.08,y1+.035),(z+.06,y1+.01)]
    prisma(al,perf,0,an*2)
    for s in(-1,1):
        prisma(al,[(z+.38,y0),(z+.14,y0+.02),(z+.02,y1+.005),(z+.14,y1+.03)],s*xs,.018);prisma(al,[(z+.22,y1-.065),(z-.2,y1-.095),(z-.24,y1+.105),(z+.12,y1+.085)],s*an,.014)
def rejas(neg,ys,z,an,k,alta):
    for y in(ys if alta else ys[1:2]):bloque(neg,0,y,z,an-(y-ys[0])*1.6,.012,.03,0,0,lambda x,yy,zz:(x,yy,zz-k*x*x))

def d_cupe(d):
    K,lin=d.K,d.lin
    tomas(d.cu,d.neg,[(-.6,.2),(.6,.2),(.64,.27),(.5,.41),(-.5,.41),(-.64,.27)],[(.7,.22),(.83,.25),(.81,.43),(.75,.45)]);hueco(d.cu,[(-.64,.33),(.64,.33),(.56,.52),(-.56,.52)],-2.6,-2.12)
    rejas(d.neg,(.25,.3,.35),2.2,1.14,.13,d.alta);lin('sec','fre',[(-.66,.3),(-.52,.435),(.52,.435),(.66,.3)],.016,.007,False)
    K('neg','fre',[(.36,.575),(.84,.575),(.86,.7),(.4,.7)],.005,1,True,2);K('neg','fre',[(-.33,.575),(.33,.575),(.36,.62),(-.36,.62)],.005,0,False);lin('far','fre',[(.41,.685),(.83,.685)],.014,.011)
    d.foco('fre',.56,.625);d.foco('fre',.72,.625)
    K('neg','arr',[(.2,1.32),(.46,1.24),(.5,1.42),(.22,1.55)],.004,1,True,1.5)
    if d.alta:
        for q in(1.36,1.43):K('pin','arr',[(.2,q),(.5,q-.09),(.5,q-.065),(.2,q+.025)],.014)
        for q in range(3):K('neg','arr',[(.72,1.24+q*.075),(.84,1.22+q*.075),(.84,1.255+q*.075),(.72,1.275+q*.075)],.004)
        lin('neg','lado',[(.74,.89),(.76,.6),(.72,.27),(-.52,.27),(-.6,.5),(-.52,.7),(-.45,.91)],.007,.002)
        for l in([(.88,.5),(-.86,.5)],[(1.79,.52),(2.24,.52)],[(-1.8,.68),(-2.24,.68)]):lin('neg','lado',l,.012)
        lin('neg','fre',[(-.84,.52),(.84,.52)],.01,.003,False);lin('neg','tra',[(-.84,.68),(.84,.68)],.01,.003,False)
        lin('neg','arr',[(.66,1.05),(.66,1.6),(.64,2.17),(0,2.2)],.007,.002);lin('neg','arr',[(.62,-1.93),(.62,-2.2)],.007,.002);K('neg','lado',[(-.37,.8),(-.21,.805),(-.21,.83),(-.37,.825)],.009)
        bloque(d.neg,.25,1.44,-.5,.008,.16,.008,-.3,0)
    K('neg','lado',[(.83,.33),(.9,.6),(.82,.58),(.76,.36)],.014,1,True,2);K('neg','lado',[(-.5,.4),(-.78,.34),(-.8,.6),(-.72,.61)],.014,1,True,2)
    K('neg','tra',[(-.8,.72),(.8,.72),(.78,.86),(-.78,.86)],.005,1,False);lin('sto','tra',[(-.76,.8),(-.4,.775),(0,.77),(.4,.775),(.76,.8)],.03,.012,False);K('sto','tra',[(.5,.735),(.72,.74),(.74,.76),(.5,.755)],.012)
    labio(d.neg,.135,2.2,.24);zocalo(d.neg,d.pin,.16,1.78);difusor(d.neg,-2.34,.16);escapes(d,(-.1,.1),.42,-2.36);aleron(d.al,-2.12,.94,1.335,.9)
    for s in(-1,1):prisma(d.neg,[(1.78,.13),(2.16,.13),(2.1,.25),(1.8,.29)],s*.93,.012);bloque(d.neg,s*.89,.47,1.93,.13,.01,.2,.3)
    prisma(d.pin,[(.12,1.35),(.11,1.44),(.04,1.445),(-.38,1.4),(-.4,1.36)],0,.3);bloque(d.neg,0,1.41,.115,.25,.04,.02,0,0)

def d_gt(d):
    K,lin=d.K,d.lin
    tomas(d.cu,d.neg,[(-.6,.2),(.6,.2),(.64,.27),(.5,.41),(-.5,.41),(-.64,.27)],[(.7,.22),(.83,.25),(.81,.43),(.75,.45)]);hueco(d.cu,[(-.64,.33),(.64,.33),(.56,.52),(-.56,.52)],-2.6,-2.12)
    rejas(d.neg,(.25,.3,.35),2.2,1.14,.13,d.alta);lin('sec','fre',[(-.66,.3),(-.52,.435),(.52,.435),(.66,.3)],.016,.007,False)
    K('neg','fre',[(.3,.515),(.52,.5),(.86,.565),(.845,.66),(.5,.6),(.32,.565)],.005,1,True,2);lin('far','fre',[(.34,.55),(.5,.582),(.82,.638)],.014,.011);d.foco('fre',.6,.55);d.foco('fre',.72,.573)
    K('neg','arr',[(.2,1.32),(.46,1.24),(.5,1.42),(.22,1.55)],.004,1,True,1.5)
    if d.alta:
        for q in(1.36,1.43):K('pin','arr',[(.2,q),(.5,q-.09),(.5,q-.065),(.2,q+.025)],.014)
        lin('neg','lado',[(.74,.86),(.77,.6),(.7,.27),(-.48,.27),(-.62,.5),(-.5,.7),(-.42,.89)],.007,.002);lin('neg','arr',[(.6,1.0),(.6,1.6),(.56,2.05),(.4,2.13),(0,2.16)],.007,.002);K('neg','lado',[(-.32,.775),(-.17,.785),(-.17,.808),(-.32,.8)],.009)
    K('neg','lado',[(.83,.33),(.9,.6),(.82,.58),(.76,.36)],.014,1,True,2);K('neg','lado',[(-.5,.4),(-.78,.34),(-.8,.6),(-.72,.61)],.014,1,True,2)
    K('neg','tra',[(-.8,.72),(.8,.72),(.78,.86),(-.78,.86)],.005,1,False);lin('sto','tra',[(-.76,.8),(-.4,.775),(0,.77),(.4,.775),(.76,.8)],.03,.012,False)
    labio(d.neg,.135,2.2,.42);zocalo(d.neg,d.pin,.16,1.78);difusor(d.neg,-2.34,.16);escapes(d,(-.52,-.38,.38,.52),.4,-2.33,.05)
    # cola de pato en lugar de alerón alto
    prisma(d.al,[(-1.92,1.0),(-2.2,1.03),(-2.4,1.13),(-2.38,1.09),(-2.27,.98)],0,1.5)
    for s in(-1,1):prisma(d.neg,[(1.78,.13),(2.16,.13),(2.1,.25),(1.8,.29)],s*.93,.012)

def d_chango(d):
    K,lin=d.K,d.lin
    tomas(d.cu,d.neg,[(-.62,.22),(.62,.22),(.62,.38),(-.62,.38)]);hueco(d.cu,[(-.5,.26),(.5,.26),(.46,.4),(-.46,.4)],-2.4,-1.8)
    rejas(d.neg,(.25,.3,.35),1.86,1.2,.1,d.alta)
    K('neg','fre',[(-.8,.55),(.8,.55),(.8,.74),(-.8,.74)],.005,1,False,1.5) # careta negra con cuatro faros
    for x,r in((.66,.075),(.46,.055)):
        d.foco('fre',x,.645,r+.018,'sec',.009);d.foco('fre',x,.645,r)
    for y in(.6,.645,.69):lin('sec','fre',[(-.34,y),(.34,y)],.008,.01,False)
    if d.alta:
        lin('neg','lado',[(.66,.92),(.68,.6),(.62,.28),(-.5,.28),(-.62,.56),(-.52,.94)],.007,.002);lin('neg','arr',[(.64,.98),(.66,1.4),(.66,1.78),(0,1.83)],.007,.002);K('neg','lado',[(-.42,.84),(-.28,.845),(-.28,.87),(-.42,.865)],.009)
        for l in([(.72,.52),(-.72,.52)],[(1.6,.5),(1.85,.5)],[(-1.62,.5),(-1.85,.5)]):lin('neg','lado',l,.05,.012)
        lin('neg','tra',[(-.8,.5),(.8,.5)],.05,.012,False)
    K('neg','arr',[(-.2,1.25),(.2,1.25),(.17,1.45),(-.17,1.45)],.004,1,False);prisma(d.pin,[(1.5,.9),(1.46,.97),(1.2,.975),(1.16,.94)],0,.36);bloque(d.neg,0,.945,1.475,.3,.035,.03,-.3,0)
    for s in(-1,1):
        K('sto','tra',[(.66,.66),(.8,.66),(.8,.92),(.66,.92)],.012,0,True) if s>0 else None
    lin('neg','tra',[(0,.58),(0,.78)],.42,.006,False)
    labio(d.neg,.15,1.8,.18,.88,.3);zocalo(d.neg,d.pin,.17,1.55,.87);difusor(d.neg,-1.86,.17,(-.3,-.1,.1,.3));escapes(d,(-.36,),.32,-1.9,.055)
    prisma(d.al,[(-1.28,1.44),(-1.5,1.47),(-1.78,1.49),(-1.77,1.46),(-1.5,1.42)],0,1.2)
    for s in(-1,1):prisma(d.al,[(-1.4,1.36),(-1.76,1.4),(-1.78,1.52),(-1.5,1.49)],s*.6,.014)

def d_puestero(d):
    K,lin=d.K,d.lin
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=B((v.co.x*1.4,1.02+v.co.z*.56,-1.44+v.co.y*1.42))
    corte(d.cu,bm) # caja de carga
    tomas(d.cu,d.neg,[(-.52,.66),(.52,.66),(.52,.94),(-.52,.94)]);rejas(d.neg,(.72,.8,.88),2.12,1.0,.1,True)
    for x in(-.26,0,.26):bloque(d.neg,x,.8,2.13,.03,.27,.03,0,0)
    K('neg','fre',[(.57,.68),(.86,.68),(.86,.93),(.57,.93)],.005,1,True,2);lin('far','fre',[(.6,.9),(.84,.9)],.02,.011);d.foco('fre',.66,.79,.05);d.foco('fre',.79,.79,.04)
    bloque(d.neg,0,.52,2.3,1.86,.2,.16,0,.03);bloque(d.sec,0,.44,2.385,.9,.05,.02,0,0)
    for s in(-1,1):
        d.foco('fre',s*.62,.55,.04) if 0 else tubo(d.far,s*.68,.53,2.385,.055,.02)
        prisma(d.neg,[(2.32,.6),(2.4,.6),(2.42,.98),(2.36,1.0)],s*.4,.05);bloque(d.neg,s*.93,.42,0,.14,.05,1.62)
        prisma(d.neg,[(-.72,1.12),(-.78,1.12),(-.8,1.72),(-.72,1.72)],s*.62,.06);prisma(d.neg,[(-.76,1.66),(-.76,1.6),(-1.6,1.12),(-1.7,1.12)],s*.62,.05)
        K('sto','tra',[(.72,.74),(.86,.74),(.86,1.08),(.72,1.08)],.012,0,True) if s>0 else None
        bloque(d.neg,s*.86,.26,-1.86,.3,.3,.012)
    bloque(d.neg,0,.95,2.4,.86,.05,.05);bloque(d.neg,0,1.7,-.76,1.3,.06,.06)
    bloque(d.neg,0,1.76,.12,1.12,.05,.08)
    for x in(-.42,-.14,.14,.42):tubo(d.neg,x,1.81,.12,.085,.07);tubo(d.far,x,1.81,.165,.07,.01)
    bloque(d.neg,0,.5,-2.3,1.8,.16,.14,0,.03)
    # auxilio en la caja
    tubo(d.neg,0,1.2,-1.2,.38,.2,24);tubo(d.sec,0,1.2,-1.31,.2,.02,16)
    K('neg','arr',[(-.3,1.2),(.3,1.2),(.26,1.5),(-.26,1.5)],.004,1,False)
    if d.alta:
        lin('neg','lado',[(.86,1.08),(.86,.7),(.8,.5),(-.42,.5),(-.46,1.1)],.008,.002);lin('neg','lado',[(-.6,.5),(-.6,1.1)],.012,.002);lin('neg','tra',[(-.68,.66),(-.68,1.1)],.01,.003,True);lin('neg','arr',[(.72,1.05),(.74,2.05),(0,2.16)],.008,.002);K('neg','lado',[(-.36,.95),(-.2,.95),(-.2,.98),(-.36,.98)],.009)
        lin('sec','tra',[(-.3,.88),(.3,.88)],.05,.006,False)
    tubo(d.sec,.6,.34,-2.3,.05,.2)

def d_filo(d):
    K,lin=d.K,d.lin
    tomas(d.cu,d.neg,[(-.8,.17),(-.24,.17),(-.3,.3),(-.8,.36)]);hueco(d.cu,[(.24,.17),(.8,.17),(.8,.36),(.3,.3)],2.7,C.boca);hueco(d.cu,[(-.8,.36),(.8,.36),(.72,.56),(-.72,.56)],-2.6,-2.1)
    lin('far','fre',[(.44,.455),(.86,.53)],.022,.012);lin('far','fre',[(.86,.53),(.84,.43)],.018,.012);K('neg','fre',[(.4,.4),(.86,.4),(.88,.55),(.42,.47)],.005,0,True,2)
    # tomas laterales profundas y tapa del motor con persianas
    hueco2=[(-.42,.36),(-.86,.34),(-.9,.72),(-.7,.76)]
    for s in(1,-1):
        bm=bmesh.new();a=[bm.verts.new(B((s*1.2,y,z))) for z,y in hueco2];b=[bm.verts.new(B((s*.72,y,z-.12))) for z,y in hueco2]
        bm.faces.new(a);bm.faces.new(b[::-1])
        for i in range(4):bm.faces.new((a[i],b[i],b[(i+1)%4],a[(i+1)%4]))
        corte(d.cu,bm)
    for q in range(5 if d.alta else 2):
        z=-1.18-q*(.17 if d.alta else .4);K('neg','arr',[(-.42,z),(.42,z),(.4,z-.1),(-.4,z-.1)],.006,0,False,1,z>-1.0)
    K('neg','arr',[(.3,1.62),(.62,1.5),(.62,1.72),(.36,1.86)],.005,1,True,1.5)
    if d.alta:
        lin('neg','lado',[(.86,.68),(.84,.4),(.74,.22),(-.36,.22),(-.4,.5),(-.5,.8)],.007,.002);lin('neg','arr',[(.7,1.3),(.5,2.1),(0,2.2)],.007,.002);lin('sec','lado',[(.8,.27),(-.38,.27)],.02,.004)
    K('neg','tra',[(-.84,.62),(.84,.62),(.84,.72),(-.84,.72)],.005,0,False);lin('sto','tra',[(-.82,.67),(.82,.67)],.026,.012,False)
    for x in(.62,.74):lin('sto','tra',[(x,.64),(x+.05,.7)],.03,.013)
    labio(d.neg,.12,2.26,.3,.97,.4);zocalo(d.neg,d.pin,.14,1.8,.93);difusor(d.neg,-2.3,.15);escapes(d,(-.16,0,.16),.52,-2.28,.055);aleron(d.al,-2.1,.8,1.08,.94,.6)

def d_zaino(d): # cupé larga de los 70, preparada: careta hundida, tomas en el capó, caños al costado
    K,lin=d.K,d.lin
    hueco(d.cu,[(-.8,.56),(.8,.56),(.83,.75),(-.83,.75)],2.8,2.16);tomas(d.cu,d.neg,[(-.56,.24),(.56,.24),(.5,.4),(-.5,.4)])
    for s in(-1,1): # cuatro faros redondos: el de afuera más grande
        for x,r_ in((.665,.088),(.465,.064)):
            q=28 if d.alta else 14;tubo(d.neg,s*x,.655,2.2,r_+.022,.13,q);tubo(d.sec,s*x,.655,2.262,r_+.012,.016,q);tubo(d.far,s*x,.655,2.268,r_,.02,q)
    for y in((.6,.655,.71) if d.alta else (.655,)):bloque(d.neg,0,y,2.2,.76,.016,.05,0,0)
    bloque(d.sec,0,.655,2.235,.74,.012,.012,0,0);rejas(d.neg,(.28,.32,.36),2.2,1.0,.05,d.alta)
    bloque(d.neg,0,.475,2.3,1.6,.075,.12,0,.02)
    # capó: joroba con dos bocas y trabas
    prisma(d.pin,[(1.62,.9),(1.58,1.0),(1.5,1.02),(.98,.985),(.86,.93)],0,.62);bloque(d.neg,0,.965,1.612,.52,.06,.03,-.3,0)
    if d.alta:bloque(d.pin,0,.965,1.62,.03,.075,.04,-.3,0)
    for s in(-1,1):
        K('neg','arr',[(s*.5,1.25),(s*.7,1.25),(s*.68,1.5),(s*.52,1.5)],.004,0,False,1.5)
        if d.alta:
            for q in range(3):bloque(d.pin,s*.6,.915-q*.004,1.3+q*.075,.17,.012,.05,.35,0)
            tubo(d.sec,s*.66,.885,1.98,.018,.012)
        tubo(d.sec,s*.95,.2,-.06,.05,1.5);tubo(d.neg,s*.95,.2,-.83,.038,.06);bloque(d.neg,s*.93,.27,-.05,.06,.04,1.3,0,0)
        prisma(d.neg,[(1.84,.13),(2.26,.12),(2.26,.19),(1.88,.26)],s*.91,.014)
    # salidas de aire detrás de la rueda delantera
    for q in range(3):K('neg','lado',[(.83-q*.085,.5),(.79-q*.085,.5),(.75-q*.085,.72),(.79-q*.085,.72)],.006)
    if d.alta:
        lin('neg','lado',[(.5,.87),(.52,.6),(.47,.3),(-.72,.3),(-.78,.55),(-.72,.87)],.007,.002);K('sec','lado',[(-.62,.79),(-.44,.79),(-.44,.81),(-.62,.81)],.009)
        lin('neg','arr',[(.72,.86),(.74,1.6),(.74,2.12),(0,2.2)],.007,.002);lin('neg','arr',[(.66,-1.98),(.66,-2.24)],.007,.002)
        lin('sec','lado',[(2.2,.5),(1.8,.5)],.012,.004);lin('sec','lado',[(.86,.4),(-.8,.4)],.012,.004);lin('sec','lado',[(-1.82,.5),(-2.2,.5)],.012,.004)
    # persiana en la luneta
    for q in range(6 if d.alta else 3):
        v=.2+q*(.125 if d.alta else .26);z=ip(v,*C.ZA);y=C.y0+v*(C.y1-C.y0);w=ip(v,*C.ac)*ip(z,*C.acz)*1.5
        bloque(d.neg,0,y+.075,z-.03,w,.016,.15,.12,0)
    for s in(-1,1):prisma(d.neg,[(ip(v,*C.ZA)-dz,C.y0+v*(C.y1-C.y0)+dy) for v,dz,dy in((.12,.02,.03),(.9,.02,.03),(.9,.02,.07),(.12,.05,.09))],s*.5,.02)
    # cola: tres tramos de luz por lado y ala corta
    K('neg','tra',[(-.8,.62),(.8,.62),(.8,.8),(-.8,.8)],.005,0,False)
    K('sto','tra',[(.2,.735),(.76,.735),(.76,.77),(.2,.77)],.014);K('sto','tra',[(.3,.66),(.76,.66),(.76,.695),(.34,.695)],.014)
    bloque(d.neg,0,.45,-2.32,1.62,.08,.1,0,.02);tubo(d.sec,0,.71,-2.35,.045,.02)
    prisma(d.al,[(-1.95,.985),(-2.22,1.0),(-2.42,1.1),(-2.4,1.055),(-2.3,.95)],0,1.56)
    labio(d.neg,.13,2.24,.1,.93,.3);difusor(d.neg,-2.34,.18,(-.36,-.12,.12,.36))

BASE=NS(R=.34,ejes=(1.33,-1.33),ra=.407,al=.03,recto=1,corona=3,nervio=.02,cintura=.018,boca=2.02,largo=4.0,fondo=.17,y0=.84,y1=1.35,lunp=(1,.75),caja=.5,
 trompa=((0,2.27),(.18,2.33),(.45,2.33),(.7,2.32),(.85,2.3),(1,2.25)),cola=((0,-2.16),(.25,-2.28),(.55,-2.32),(.8,-2.31),(1,-2.3)),pd=(.2,3.6,4),pt=(.08,3.6,4),
 piso=((-2.3,.36),(-1.8,.2),(-1.2,.15),(1.6,.15),(2.3,.17)),hombro=((-2.3,.975),(-1.6,.97),(-1.0,.945),(0,.925),(.9,.905),(1.5,.875),(2.0,.825),(2.3,.77)),
 centro=((-2.3,1.0),(-1.9,.99),(-1.2,.98),(0,.95),(.9,.94),(1.5,.905),(2.0,.85),(2.3,.79)),ancho=((-2.3,.885),(-1.5,.9),(-.7,.885),(.2,.88),(1,.885),(1.5,.895),(2.3,.875)),
 perfil=((0,.965),(.12,.99),(.35,.985),(.5,.972),(.66,1.008),(.82,.995),(1,.945)),bultos=((1.33,.56,.08),(-1.33,.63,.085)),bv=((0,.85),(.4,1),(.72,.95),(.86,.45),(1,.1)),lomos=((1.33,.022),(-1.33,.015)),
 ZD=((0,1.06),(.5,.74),(.85,.47),(1,.33)),ZA=((0,-1.64),(.4,-1.39),(.8,-1.11),(1,-.95)),envuelve=(.15,.09),ac=((0,.815),(.3,.79),(.7,.715),(1,.635)),acz=((-1.64,.9),(-1.0,.965),(-.4,1),(.5,1),(1,.95)),techo=((-.95,1.34),(-.3,1.365),(.33,1.34)),
 ventanas=([(.68,.965),(.5,1.09),(.23,1.27),(-.25,1.285),(-.29,.975)],[(-.35,.98),(-.31,1.285),(-.88,1.27),(-1.1,1.12),(-1.27,.995)]),
 parab=[(-.745,.2),(.745,.2),(.615,.92),(-.615,.92)],luneta=[(-.64,.32),(.64,.32),(.56,.92),(-.56,.92)],espejo=(.95,1.02,.61))
def auto(id,det,**k):return NS({**BASE,**k,'id':id,'detalle':det})
AUTOS=[auto('cupe',d_cupe),
 auto('gt',d_gt,recto=0,corona=2.2,cintura=.045,y1=1.335,
  trompa=((0,2.24),(.18,2.33),(.45,2.33),(.68,2.29),(.85,2.2),(1,2.06)),cola=((0,-2.1),(.25,-2.26),(.55,-2.32),(.8,-2.27),(1,-2.3)),pd=(.36,2.6,3),pt=(.12,2.6,3),
  hombro=((-2.3,.97),(-1.7,.965),(-1.1,.93),(0,.875),(.9,.86),(1.5,.815),(2.0,.735),(2.3,.655)),centro=((-2.3,1.035),(-1.9,.985),(-1.2,.98),(0,.93),(.9,.925),(1.5,.865),(2.0,.77),(2.3,.675)),
  ancho=((-2.3,.86),(-1.5,.92),(-.7,.875),(.2,.86),(1,.885),(1.5,.9),(2.3,.86)),perfil=((0,.955),(.12,.985),(.35,.985),(.5,.957),(.66,1.012),(.82,.985),(1,.895)),
  bultos=((1.33,.5,.075),(-1.33,.56,.085)),bv=((0,.7),(.4,1),(.75,.85),(1,.15)),lomos=((1.33,.06),(-1.33,.05)),
  ZD=((0,1.0),(.5,.6),(.85,.26),(1,.1)),ZA=((0,-1.86),(.4,-1.42),(.8,-.94),(1,-.66)),envuelve=(.22,.16),ac=((0,.79),(.3,.765),(.7,.67),(1,.565)),acz=((-1.86,.74),(-1.1,.9),(-.4,1),(.5,1),(1,.93)),techo=((-.66,1.31),(-.25,1.345),(.1,1.32)),
  ventanas=([(.6,.93),(.32,1.09),(.0,1.235),(-.24,1.268),(-.29,.95)],[(-.35,.955),(-.3,1.27),(-.62,1.24),(-.98,1.11),(-1.2,.995)]),parab=[(-.73,.16),(.73,.16),(.545,.93),(-.545,.93)],luneta=[(-.56,.3),(.56,.3),(.47,.93),(-.47,.93)],lunp=(.8,.6),espejo=(.93,1.0,.57)),
 auto('chango',d_chango,R=.32,ejes=(1.2,-1.2),ra=.385,boca=1.62,largo=3.3,y0=.86,y1=1.42,al=.045,
  trompa=((0,1.86),(.18,1.92),(.5,1.92),(.8,1.9),(1,1.84)),cola=((0,-1.76),(.25,-1.85),(.55,-1.88),(.8,-1.86),(1,-1.83)),pd=(.14,3.6,4),pt=(.07,3.6,4),
  piso=((-1.88,.3),(-1.5,.2),(-1.0,.16),(1.3,.16),(1.9,.18)),hombro=((-1.9,.98),(-1.0,.97),(0,.945),(.9,.92),(1.4,.89),(1.9,.82)),centro=((-1.9,1.0),(-1.0,.99),(0,.96),(.9,.95),(1.4,.92),(1.9,.845)),
  ancho=((-1.9,.84),(-1.2,.855),(0,.845),(1.2,.85),(1.9,.83)),bultos=((1.2,.5,.1),(-1.2,.52,.1)),lomos=((1.2,.02),(-1.2,.0)),
  ZD=((0,1.02),(.5,.78),(.85,.56),(1,.42)),ZA=((0,-1.86),(.4,-1.76),(.8,-1.6),(1,-1.46)),envuelve=(.13,.07),ac=((0,.8),(.3,.785),(.7,.725),(1,.65)),acz=((-1.86,.95),(-1.0,.98),(-.4,1),(.5,1),(1,.96)),techo=((-1.46,1.41),(-.5,1.445),(.42,1.41)),
  ventanas=([(.68,.99),(.52,1.12),(.3,1.33),(-.35,1.355),(-.38,1.0)],[(-.46,1.0),(-.43,1.355),(-1.2,1.33),(-1.42,1.02)]),parab=[(-.73,.2),(.73,.2),(.63,.92),(-.63,.92)],luneta=[(-.66,.3),(.66,.3),(.58,.9),(-.58,.9)],lunp=(.35,1),espejo=(.92,1.05,.62)),
 auto('puestero',d_puestero,R=.41,ejes=(1.42,-1.42),ra=.5,al=.05,boca=2.0,fondo=.4,largo=4.1,nervio=.03,y0=1.05,y1=1.68,cintura=.0,
  piso=((-2.3,.5),(-1.8,.44),(1.8,.44),(2.3,.5)),hombro=((-2.3,1.14),(-.6,1.13),(0,1.12),(1.0,1.1),(1.6,1.08),(2.3,1.02)),centro=((-2.3,1.14),(-.6,1.13),(0,1.13),(1.0,1.14),(1.6,1.12),(2.3,1.05)),
  ancho=((-2.3,.9),(0,.9),(2.3,.9)),bultos=((1.42,.62,.09),(-1.42,.62,.08)),bv=((0,1),(.5,1),(.75,.8),(.9,.3),(1,.05)),lomos=((1.42,.02),(-1.42,0)),pd=(.12,4,4),pt=(.03,4,4),
  ZD=((0,1.08),(.5,.8),(.85,.56),(1,.42)),ZA=((0,-.62),(.4,-.6),(.8,-.57),(1,-.52)),envuelve=(.13,.03),ac=((0,.84),(.3,.825),(.7,.765),(1,.7)),acz=((-.7,.985),(0,1),(1,.97)),techo=((-.52,1.68),(0,1.705),(.42,1.68)),
  ventanas=([(.74,1.18),(.58,1.33),(.36,1.57),(-.4,1.6),(-.44,1.18)],),parab=[(-.77,.18),(.77,.18),(.67,.92),(-.67,.92)],luneta=[(-.6,.25),(.6,.25),(.55,.85),(-.55,.85)],lunp=(.15,1),espejo=(1.0,1.26,.68)),
 auto('filo',d_filo,caja=.2,ra=.385,corona=2.6,nervio=0,cintura=.03,boca=2.0,y0=.62,y1=1.12,al=.025,
  trompa=((0,2.3),(.2,2.36),(.5,2.36),(.8,2.33),(1,2.28)),cola=((0,-2.1),(.3,-2.2),(.6,-2.24),(.85,-2.26),(1,-2.27)),pd=(.3,2.8,3),pt=(.06,3.6,4),
  piso=((-2.3,.32),(-1.8,.17),(-1.2,.13),(1.6,.13),(2.3,.14)),hombro=((-2.3,.84),(-1.6,.85),(-1.0,.81),(0,.76),(.7,.78),(1.33,.8),(1.8,.7),(2.36,.51)),centro=((-2.3,.86),(-1.6,.88),(-1.0,.86),(0,.8),(.9,.74),(1.4,.66),(2.0,.55),(2.36,.47)),
  ancho=((-2.3,.93),(-1.4,.95),(-.6,.92),(.2,.89),(1,.9),(1.5,.92),(2.3,.9)),perfil=((0,.965),(.12,.99),(.35,.975),(.5,.96),(.66,1.01),(.82,.985),(1,.9)),bultos=((1.33,.52,.05),(-1.33,.62,.07)),lomos=((1.33,.05),(-1.33,.03)),
  ZD=((0,1.5),(.5,.95),(.85,.5),(1,.28)),ZA=((0,-2.1),(.4,-1.55),(.8,-.92),(1,-.5)),envuelve=(.32,.1),ac=((0,.8),(.3,.76),(.7,.65),(1,.53)),acz=((-2.1,.6),(-1.2,.78),(-.4,1),(.5,1),(1.4,.9)),techo=((-.5,1.1),(-.1,1.13),(.28,1.11)),
  ventanas=([(.72,.8),(.4,.93),(.08,1.055),(-.26,1.06),(-.42,.84)],),parab=[(-.72,.26),(.72,.26),(.5,.93),(-.5,.93)],luneta=[(-.36,.62),(.36,.62),(.34,.92),(-.34,.92)],lunp=(1,.6),espejo=(.96,.86,.62)),
 auto('zaino',d_zaino,R=.35,ejes=(1.4,-1.36),ra=.42,al=.05,cintura=.02,nervio=.012,largo=4.1,boca=2.02,y0=.84,y1=1.33,corona=3.4,
  trompa=((0,2.2),(.2,2.26),(.5,2.32),(.72,2.36),(.88,2.39),(1,2.36)),cola=((0,-2.12),(.25,-2.24),(.55,-2.34),(.8,-2.36),(1,-2.3)),pd=(.07,3,3),pt=(.05,3.6,4),
  piso=((-2.35,.38),(-1.85,.24),(-1.2,.17),(1.7,.17),(2.3,.19)),hombro=((-2.35,.93),(-1.8,.97),(-1.3,.975),(-.6,.92),(.2,.895),(1.0,.89),(1.7,.87),(2.35,.83)),
  centro=((-2.35,.96),(-1.8,1.0),(-1.2,.98),(-.3,.94),(.9,.92),(1.7,.895),(2.35,.85)),ancho=((-2.35,.87),(-1.5,.9),(-.6,.87),(.4,.875),(1.4,.885),(2.35,.875)),
  perfil=((0,.965),(.12,.985),(.35,.985),(.5,.98),(.66,1.01),(.82,.99),(1,.93)),bultos=((1.4,.52,.095),(-1.36,.6,.12)),bv=((0,.9),(.4,1),(.72,.95),(.86,.5),(1,.12)),lomos=((1.4,.01),(-1.36,.03)),
  ZD=((0,.74),(.5,.46),(.85,.24),(1,.12)),ZA=((0,-2.0),(.4,-1.62),(.8,-1.2),(1,-.94)),envuelve=(.1,.05),ac=((0,.8),(.3,.775),(.7,.705),(1,.63)),acz=((-2.0,.88),(-1.2,.95),(-.5,1),(.4,1),(.8,.96)),techo=((-.94,1.31),(-.45,1.345),(.12,1.32)),
  ventanas=([(.38,.955),(.24,1.08),(.02,1.255),(-.5,1.27),(-.56,.96)],[(-.62,.96),(-.57,1.27),(-.92,1.255),(-1.12,1.15),(-1.0,.965)]),
  parab=[(-.73,.2),(.73,.2),(.61,.92),(-.61,.92)],luneta=[(-.6,.16),(.6,.16),(.54,.92),(-.54,.92)],lunp=(1,.6),espejo=(.95,1.0,.36))]

# ── los autos de los once rivales: se derivan de otro cambiando medidas, y un detalle común los viste ──
def deriva(id,src,kz=1,dh=0,kh=1,kw=1,cdz=0,kc=None,est=None,ka=None,**k):
    a=next(q for q in AUTOS if q['id']==src);A=NS({**BASE,**a});kc=kc or kz;n=NS(A);Y0=A.y0
    kr=(ka-cdz)/A.ZA[0][1] if ka else kc;q=lambda z:z*(kc if z>0 else kr)+cdz
    Z=lambda l,dy=0,kk=1:tuple((z*kz,y*kk+dy) for z,y in l)
    n.update(trompa=tuple((v,z*kz) for v,z in A.trompa),cola=tuple((v,z*kz) for v,z in A.cola),piso=Z(A.piso,dh),hombro=Z(A.hombro,dh),centro=Z(A.centro,dh),ancho=Z(A.ancho,0,kw),
      bultos=tuple((e*kz,s_*kz,b) for e,s_,b in A.bultos),lomos=tuple((e*kz,h) for e,h in A.lomos),ejes=(A.ejes[0]*kz,A.ejes[1]*kz),largo=A.largo*kz,fondo=A.fondo+dh,boca=A.boca*kz,
      ZD=tuple((v,q(z)) for v,z in A.ZD),ZA=tuple((v,q(z)) for v,z in A.ZA),acz=tuple((q(z),y) for z,y in A.acz),ac=tuple((v,x*kw) for v,x in A.ac),
      techo=tuple((q(z),Y0+dh+(y-Y0)*kh) for z,y in A.techo),y0=Y0+dh,y1=Y0+dh+(A.y1-Y0)*kh,ventanas=tuple([(q(z),Y0+dh+(y-Y0)*kh) for z,y in v] for v in A.ventanas),
      espejo=(A.espejo[0]*kw,Y0+dh+(A.espejo[1]-Y0)*kh,A.espejo[2]*kc+cdz),id=id,detalle=d_gen,est=NS(est or {}))
    n.update(k);n['id']=id;AUTOS.append(n);return n
def tubov(p,x,y0,y1,z,r,seg=12):
    from mathutils import Matrix
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=y1-y0,matrix=Matrix.Translation(B((x,(y0+y1)/2,z))));une(p,bm);bm.free()
def d_gen(d):
    K,lin,e=d.K,d.lin,C.est;H=d.alta
    zf=lambda y,x=0:(lambda h:-h[0].y if h[0] else C.trompa[2][1])(d.M0.rayo((x,y,4),(0,0,-1)));zt=lambda y,x=0:(lambda h:-h[0].y if h[0] else C.cola[2][1])(d.M0.rayo((x,y,-4),(0,0,1)))
    top=lambda z,x=0:max([h[0].z for h in(d.M0.rayo((x,4,z),(0,-1,0)),d.MC.rayo((x,4,z),(0,-1,0))) if h[0]] or [1]);cap=lambda z,x=0:(lambda h:h[0].z if h[0] else 1)(d.M0.rayo((x,4,z),(0,-1,0)))
    C.sup=NS(zf=zf,zt=zt,top=top,cap=cap)
    NZ,CZ=zf(.6+C.fondo-.17),zt(.6+C.fondo-.17);hl=ip(0,*C.hombro);pf=ip(C.ejes[0]+C.ra+.15,*C.piso)
    # boca inferior
    y=pf+.05;hueco(d.cu,[(-.56,y),(.56,y),(.5,y+.15),(-.5,y+.15)],3.4,NZ-.28);rejas(d.neg,(y+.04,y+.09,y+.13),NZ-.09,1.0,.08,H)
    fy=e.fy;x0,x1=e.gx or (0,.36);g0,g1=e.g or (fy-.08,fy+.08)
    if e.careta:K('neg','fre',[(-.84,fy-.11),(.84,fy-.11),(.84,fy+.11),(-.84,fy+.11)],.005,1,False,1.5)
    if e.g is not False:
        K('neg','fre',[(-x1,g0),(x1,g0),(x1,g1),(-x1,g1)],.006,1,False,1.5)
        for i in range(1,(e.barras or 4)):
            q=g0+(g1-g0)*i/(e.barras or 4)
            if H or i%2:lin(e.bmat or 'sec','fre',[(-x1+.02,q),(x1-.02,q)],.012,.014,False)
        if e.marco:lin('sec','fre',[(-x1,g0),(x1,g0),(x1,g1),(-x1,g1),(-x1,g0)],.02,.012,False)
    f=e.faros
    if f in('red2','red4'):
        for x,r in(((e.fx or .66),e.fr or .085),((e.fx or .66)-.2,(e.fr or .085)*.72))[:2 if f=='red4' else 1]:
            d.foco('fre',x,fy,r+.022,'sec' if e.cromo else 'neg',.010);d.foco('fre',x,fy,r)
    elif f=='rect':
        a,b=e.rx or (.46,.84);K('neg','fre',[(a,fy-.075),(b,fy-.075),(b,fy+.075),(a,fy+.075)],.008,0,True,2);n=e.rn or 1
        for i in range(n):
            u,v=a+(b-a)*i/n+.015,a+(b-a)*(i+1)/n-.015;K('far','fre',[(u,fy-.052),(v,fy-.052),(v,fy+.052),(u,fy+.052)],.013,0,True,2)
    else:K('neg','fre',[(.38,fy-.07),(.86,fy-.045),(.86,fy+.06),(.38,fy+.01)],.006,0,True,2);lin('far','fre',[(.41,fy-.035),(.62,fy-.012),(.84,fy+.025)],.03,.012)
    # cola
    sy=e.sy or fy+.1;t=e.stops
    if t=='vert':K('sto','tra',[(.7-(.1 if not C.recto else 0),sy-.13),(.83-(.12 if not C.recto else 0),sy-.13),(.83-(.12 if not C.recto else 0),sy+.12),(.7-(.1 if not C.recto else 0),sy+.12)],.012)
    elif t=='red':
        for x in(.68,.46):d.foco('tra',x,sy,.082,'neg',.010);d.foco('tra',x,sy,.064,'sto')
    elif t=='rect':K('neg','tra',[(.36,sy-.075),(.84,sy-.075),(.84,sy+.075),(.36,sy+.075)],.007);[K('sto','tra',[(u,sy-.05),(u+.13,sy-.05),(u+.13,sy+.05),(u,sy+.05)],.012) for u in(.385,.535,.685)]
    else:K('neg','tra',[(-.82,sy-.06),(.82,sy-.06),(.82,sy+.06),(-.82,sy+.06)],.006,0,False);lin('sto','tra',[(-.79,sy),(.79,sy)],.034,.012,False)
    K('sec' if e.cromo else 'neg','tra',[(-.24,sy-.24),(.24,sy-.24),(.24,sy-.13),(-.24,sy-.13)],.006,0,False)
    # paragolpes
    if e.paragolpes:
        y=e.py or fy-.17;m=d.sec if e.cromo else d.neg;h=e.paragolpes
        bloque(m,0,y,zf(y)+.02,1.62,h,.14,0,.02,pl(.12,0) if C.recto else pl(.17,0));bloque(m,0,y+.03,zt(y+.03)-.02,1.62,h,.14,0,.02)
    else:labio(d.neg,pf-.01,NZ-.1,.22,.92,.3)
    if not e.alto:zocalo(d.neg,d.pin,ip(0,*C.piso)+.0,(C.ejes[0]-C.ra)*2-.14,ip(0,*C.ancho));difusor(d.neg,CZ+.02,ip(CZ,*C.piso)-.12,(-.36,-.12,.12,.36))
    else:
        for s in(-1,1):bloque(d.neg,s*(ip(0,*C.ancho)+.05),ip(0,*C.piso)-.02,0,.16,.05,(C.ejes[0]-C.ra)*2-.16)
    # costado
    if H:
        yb,ya=ip(0,*C.piso)+.12,hl-.03
        for za,zb in(e.puertas or ((C.ventanas[0][0][0]+.06,C.ventanas[0][-1][0]-.03),)):
            lin('neg','lado',[(za,ya),(za+.02,(ya+yb)/2),(za-.04,yb),(zb+.06,yb),(zb-.02,(ya+yb)/2),(zb,ya)],.008,.002);K('sec' if e.cromo else 'neg','lado',[(zb+.06,ya-.1),(zb+.22,ya-.1),(zb+.22,ya-.073),(zb+.06,ya-.073)],.009)
        z=C.ejes[0]+.28;lin('neg','arr',[(.68,C.ZD[0][1]+.05),(.68,z),(.62,NZ-.16),(0,NZ-.13)],.007,.002)
        if not e.caja and not e.porton:lin('neg','arr',[(.62,C.ZA[0][1]-.05),(.62,CZ+.1)],.007,.002)
        else:lin('neg','tra',[(.7,sy-.3),(.7,hl)],.009,.003)
    if e.moldura:
        for a,b in((C.ejes[0]-C.ra-.09,C.ejes[1]+C.ra+.09),(NZ-.12,C.ejes[0]+C.ra+.09),(C.ejes[1]-C.ra-.09,CZ+.1)):lin(e.moldura,'lado',[(a,e.my or fy-.05),(b,e.my or fy-.05)],e.mh or .035,.01)
    escapes(d,e.cx or (.5,),ip(CZ,*C.piso)+.02,CZ-.02,.055)
    if e.toma:
        z=C.ejes[0]-.02;y=cap(z);prisma(d.pin,[(z+.24,cap(z+.24)-.02),(z+.2,y+.07),(z-.05,y+.085),(z-.34,cap(z-.34)-.01)],0,.46);bloque(d.neg,0,y+.035,z+.215,.38,.05,.03,-.2,0)
    # ── agregados ──
    a=e.aleron
    if a=='gt':z=CZ+.2;aleron(d.al,z,cap(z)-.03,cap(z)+.34,.88)
    elif a=='pato':z=CZ;prisma(d.al,[(z+.38,cap(z+.38)-.01),(z+.14,cap(z+.14)+.03),(z-.06,cap(z+.14)+.12),(z-.04,cap(z+.14)+.07),(z+.05,cap(z+.14)-.06)],0,1.5)
    elif a in('techo','techoalto'):
        z=C.ZA[-1][1];y=top(z+.05);u=.14 if a=='techoalto' else 0;prisma(d.al,[(z+.14,y+.0+u),(z-.06,y+.03+u),(z-.34,y+.05+u),(z-.33,y+.02+u),(z-.06,y-.015+u)],0,1.24)
        for s in(-1,1):prisma(d.al,[(z+.06,y-.06),(z-.3,y-.03),(z-.34,y+.1+u),(z+.02,y+.04+u)],s*.62,.014)
    y=top((C.techo[0][0]+C.techo[-1][0])/2);za,zb=C.techo[-1][0],C.techo[0][0]
    if e.porta:
        for s in(-1,1):bloque(d.neg,s*.52,y+.05,(za+zb)/2,.035,.035,za-zb-.05,0,0)
        for s in(-1,1):
            for z in(za-.12,zb+.12):bloque(d.neg,s*.5,y+.0,z,.03,.12,.05,0,0)
        for i in range(4 if H else 2):bloque(d.neg,0,y+.06,za-.08-(za-zb-.16)*i/(3 if H else 1),1.08,.028,.05,0,0)
        if e.porta=='canoa':
            for s in(0,):
                L_=(za-zb)/2+.55;zc=(za+zb)/2;n=9 if H else 5;bm=bmesh.new();fil=[]
                for i in range(n+1):
                    u=-1+2*i/n;w=.27*(1-abs(u)**2.4)+.01;hh=.17*(1-abs(u)**4*.4);fil.append([bm.verts.new(B((w*math.cos(t_*math.pi/6),y+.09+(abs(u)**3)*.09+hh*math.sin(t_*math.pi/6),zc+u*L_))) for t_ in range(7)])
                for i in range(n):
                    for j in range(6):bm.faces.new((fil[i][j],fil[i][j+1],fil[i+1][j+1],fil[i+1][j]))
                    bm.faces.new((fil[i][6],fil[i][0],fil[i+1][0],fil[i+1][6]))
                bmesh.ops.recalc_face_normals(bm,faces=bm.faces);une(d.sec,bm);bm.free()
        if e.porta=='bultos':
            bloque(d.sec,-.2,y+.17,(za+zb)/2+.18,.5,.2,.5,0,.03);bloque(d.neg,.26,y+.15,(za+zb)/2-.05,.36,.16,.62,0,.05);tubo(d.sec,-.15,y+.16,(za+zb)/2-.4,.1,.3)
    if e.luces:
        bloque(d.neg,0,y+.03,za+.0,1.1,.045,.07)
        for x in((-.4,-.135,.135,.4)):tubo(d.neg,x,y+.1,za,.085,.07);tubo(d.far,x,y+.1,za+.045,.07,.01)
    if e.pods:
        for x in(-.36,-.13,.13,.36):q=zf(e.pods,x)+.06;tubo(d.neg,x,e.pods,q-.02,.095,.1);tubo(d.far,x,e.pods,q+.035,.078,.01)
    if e.defensa:
        z=NZ+.13;y=e.defensa
        for s in(-1,1):bloque(d.neg,s*.34,y,z,.055,.5,.055,0,.01);bloque(d.neg,s*.72,y+.0,z-.05,.05,.32,.05,0,.01)
        for q in(-.2,.0,.2):bloque(d.neg,0,y+q,z,1.46 if abs(q)<.1 else .74,.045,.045,0,.008)
    if e.snorkel:
        z=C.ZD[0][1];xx=C.ac[0][1]+.05;bloque(d.neg,xx,hl+.02,z+.1,.07,.09,.36,0,.015);prisma(d.neg,[(z+.02,hl),(z+.1,hl),(C.ZD[-1][1]+.06,C.y1+.12),(C.ZD[-1][1]-.03,C.y1+.12)],xx,.07);bloque(d.neg,xx,C.y1+.15,C.ZD[-1][1]+.05,.1,.12,.12,0,.015)
    if e.auxilio:q=zt(e.auxilio);tubo(d.neg,0,e.auxilio,q-.12,.33,.2,24 if H else 12);tubo(d.sec,0,e.auxilio,q-.23,.19,.02,16)
    if e.chimenea:
        for s in(-1,1):tubov(d.sec,s*.8,hl-.05,C.y1+.34,C.ZA[0][1]-.14,.06);tubov(d.neg,s*.8,hl-.05,hl+.4,C.ZA[0][1]-.14,.078)
    if e.caja:
        z0,z1=e.caja
        if e.caja_=='cajones':
            for i,z in enumerate((z0-.28,z0-.8,z0-1.32)):
                if z-.24<z1:continue
                for s in(-1,1):
                    yb=hl-.28
                    for k_ in range(2 if i<2 else 1):bloque(d.sec,s*.33,yb+.17+k_*.3,z,.6,.27,.46,0,.008);bloque(d.neg,s*.33,yb+.17+k_*.3,z+.232,.5,.03,.01,0,0);bloque(d.pin,s*.33,yb+.315+k_*.3,z,.5,.05,.38,0,.02)
        elif e.caja_=='tanque':tubo(d.sec,0,hl+.02,(z0+z1)/2,.36,z0-z1-.35,20 if H else 10);[bloque(d.neg,0,hl+.02,z,.8,.8,.04,0,.02) if 0 else tubo(d.neg,0,hl+.02,z,.375,.05,20 if H else 10) for z in(z0-.45,z1+.45)]
def abrecaja(c,z0,z1,h):
    v=c.detalle
    def f(d):
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);hl=ip(0,*C.hombro)
        for q in bm.verts:q.co=B((q.co.x*1.42,hl-h/2+.15+q.co.z*(h+.3),(z0+z1)/2+q.co.y*(z0-z1)))
        corte(d.cu,bm);v(d)
    c['detalle']=f

E=lambda **k:NS(k)
deriva('centella','chango',kz=1.07,dh=-.06,kh=.86,cdz=-.08,kc=1.1,ka=-1.95,al=.06,R=.33,ra=.395,est=E(fy=.58,faros='fina',g=False,stops='barra',sy=.76,aleron='techoalto',toma=1,cx=(-.3,.3),porton=1))
deriva('remate','cupe',kz=1.11,dh=.0,kh=.93,cdz=-.12,kc=1.12,al=.012,ra=.4,cintura=.0,nervio=.035,pd=(.08,4,4),R=.34,est=E(fy=.63,faros='rect',rn=2,rx=(.42,.85),g=(.53,.73),gx=(0,.34),barras=7,bmat='sec',marco=1,cromo=1,stops='rect',sy=.74,paragolpes=.1,py=.45,moldura='sec',my=.5,mh=.03,cx=(-.55,.55)))
deriva('dona','gt',kz=.93,dh=.05,kh=1.16,cdz=.02,kc=.93,corona=1.9,al=.02,cintura=.0,bultos=((1.24,.42,.11),(-1.24,.5,.11)),bv=((0,.8),(.4,1),(.8,.95),(1,.2)),lomos=((1.24,.1),(-1.24,.05)),est=E(fy=.66,faros='red2',fr=.1,fx=.64,g=(.44,.6),gx=(0,.3),barras=5,marco=1,cromo=1,stops='red',sy=.72,paragolpes=.075,py=.36,moldura='sec',my=.62,mh=.018,cx=(.4,)))
deriva('lancha','chango',kz=1.27,dh=.0,kh=.96,cdz=-.16,kc=1.42,ka=-2.33,al=.02,R=.33,ra=.4,boca=2.05,est=E(fy=.66,faros='red4',careta=1,g=(.57,.75),gx=(0,.22),barras=5,cromo=1,stops='vert',sy=.8,paragolpes=.09,py=.42,moldura='sec',my=.66,mh=.13,porta='canoa',porton=1,cx=(-.5,)))
abrecaja(deriva('cajon','puestero',kz=1.08,dh=.0,cdz=.12,kc=1.04,est=E(fy=.82,faros='red2',fr=.1,g=(.7,.94),gx=(0,.44),barras=6,cromo=1,stops='vert',sy=.86,alto=1,paragolpes=.17,py=.54,cx=(.6,),caja=(-.66,-2.3),caja_='cajones',luces=1)),-.64,-2.3,.34)
deriva('cumbre','chango',kz=1.1,dh=.24,kh=1.1,cdz=-.04,kc=1.16,ka=-2.0,al=.06,R=.42,ra=.505,ejes=(1.3,-1.3),bultos=((1.3,.6,.1),(-1.3,.6,.1)),fondo=.42,est=E(fy=.9,faros='red2',fr=.1,g=(.8,1.0),gx=(0,.44),barras=3,bmat='pin',stops='vert',sy=1.02,alto=1,paragolpes=.15,py=.64,porta='bultos',auxilio=1.05,defensa=.82,porton=1,cx=(.6,)))
deriva('guanaco','chango',kz=1.2,dh=.2,kh=.98,cdz=-.1,kc=1.28,ka=-2.12,recto=0,al=.05,R=.4,ra=.485,ejes=(1.42,-1.42),bultos=((1.42,.55,.1),(-1.42,.58,.1)),boca=1.98,est=E(fy=.88,faros='rect',rx=(.5,.85),g=(.8,.95),gx=(0,.42),barras=3,bmat='neg',stops='vert',sy=1.0,alto=1,paragolpes=.13,py=.66,snorkel=1,luces=1,porton=1,cx=(.6,)))
deriva('rapido','chango',kz=1.03,dh=-.02,kh=.95,al=.085,R=.34,ra=.41,ejes=(1.24,-1.24),bultos=((1.24,.52,.14),(-1.24,.54,.14)),est=E(fy=.64,faros='red4',fr=.075,careta=1,g=(.57,.71),gx=(0,.2),barras=3,stops='red',sy=.76,pods=.8,aleron='techoalto',toma=1,porton=1,cx=(-.2,.2)))
abrecaja(deriva('surco','puestero',kz=1.1,dh=.16,kh=1.06,kw=1.05,cdz=.1,R=.5,ra=.6,al=.08,fondo=.5,bultos=((1.5,.68,.1),(-1.5,.68,.1)),ejes=(1.54,-1.54),est=E(fy=1.0,faros='rect',rx=(.6,.88),g=(.78,1.14),gx=(0,.5),barras=5,bmat='pin',stops='vert',sy=1.02,alto=1,paragolpes=.24,py=.68,defensa=.92,chimenea=1,cx=(.6,),caja=(-.66,-2.34),caja_='tanque')),-.66,-2.34,.36)
deriva('chivo','cupe',kz=.9,dh=.21,kh=1.02,al=.07,R=.42,ra=.5,ejes=(1.26,-1.26),bultos=((1.26,.55,.12),(-1.26,.58,.12)),fondo=.4,est=E(fy=.82,faros='red4',fr=.08,g=(.76,.9),gx=(0,.2),barras=3,bmat='neg',careta=1,stops='red',sy=.98,alto=1,luces=1,auxilio=1.14,defensa=.74,cx=(-.4,)))
def d_sombra(d):
    d_zaino(d);z=-2.24;prisma(d.al,[(-1.8,1.0),(-2.1,1.06),(-2.44,1.24),(-2.46,1.19),(-2.3,.98)],0,1.7)
deriva('sombra','zaino',kh=.93,kw=1.035,espejo=(.97,.98,.36),detalle=d_sombra,est=E(fy=.655,sy=.71))
def patona(col,alta,sf): # rueda todoterreno para la arena
    bm=bmesh.new();L=bm.loops.layers.float_color.new('Col')
    def torno(pf,n,c):
        a=[[bm.verts.new((x,r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n))) for i in range(n)] for x,r in pf]
        for j in range(len(pf)-1):
            for i in range(n):
                f=bm.faces.new((a[j][i],a[j][(i+1)%n],a[j+1][(i+1)%n],a[j+1][i]))
                for l in f.loops:l[L]=(*c,1)
    n=32 if alta else 16;go=(.014,.013,.012);ac=(.40,.41,.42);os=(.02,.02,.022)
    torno([(-.17,.20),(-.185,.27),(-.165,.312),(-.10,.322),(.10,.322),(.165,.312),(.185,.27),(.165,.195)],n,go);torno([(.165,.195),(.172,.185),(.13,.168),(-.02,.155)],n,ac);torno([(.06,.158),(.075,.10),(.10,.075),(.10,.0001)],n//2,ac);torno([(.10,.045),(.135,.04),(.135,.0001)],10,os);torno([(-.12,.2),(-.12,.0001)],n//2,os)
    if alta:
        for k in range(8):
            a=k*math.tau/8;c=V((.07,.115*math.cos(a),.115*math.sin(a)))
            q=[bm.verts.new(c+V((.016,.024*math.cos(b),.024*math.sin(b)))) for b in [j*math.tau/8 for j in range(8)]];f=bm.faces.new(q)
            for l in f.loops:l[L]=(*os,1)
    m=22 if alta else 12
    for k in range(m):
        for fx,da,x0,x1 in((-1,0,.02,.125),(1,.5,.02,.125),(-1,.5,.135,.19),(1,0,.135,.19)):
            a0=(k+da)*math.tau/m;an=.30*math.tau/m;ri,re=(.315,.345) if x1<.15 else (.285,.332);sk=.10*fx
            v=[bm.verts.new((fx*x,r*math.cos(a0+s*an+sk*(x-x0)*8*.12),r*math.sin(a0+s*an+sk*(x-x0)*8*.12))) for r in(ri,re) for s,x in((-1,x0),(1,x0),(1,x1),(-1,x1))]
            for c in((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                f=bm.faces.new([v[i] for i in c])
                for l in f.loops:l[L]=(*go,1)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);o=obj('patona'+sf,bm,'rueda',col);filos(o,32);return o
def lona(col,partes): # tela que cae sobre el auto tapado
    from mathutils import Matrix
    S=bpy.context.scene;bm=bmesh.new()
    for o in partes:bm.from_mesh(o.data)
    bpy.context.view_layer.update();base=obj('choque',bm,'negro',col);m=base.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.07;aplicar(base)
    b=bmesh.new();bmesh.ops.create_grid(b,size=12);piso=obj('choque2',b,'negro',col)
    for q in(base,piso):q.modifiers.new('c','COLLISION');q.collision.thickness_outer=.03;q.collision.cloth_friction=25 if q is base else 8
    b=bmesh.new();bmesh.ops.create_grid(b,x_segments=52,y_segments=84,size=1,matrix=Matrix.Translation((0,.02,1.62))@Matrix.Diagonal((1.95,3.15,1,1)))
    for v in b.verts:v.co.z+=.02*math.sin(v.co.x*9+v.co.y*3)+.02*math.sin(v.co.y*7)
    t=obj('zaino_lona_a',b,'negro',col);m=t.modifiers.new('t','CLOTH');k=m.settings;k.quality=6;k.mass=.35;k.tension_stiffness=k.compression_stiffness=18;k.shear_stiffness=6;k.bending_stiffness=.25;k.air_damping=2;m.collision_settings.distance_min=.02;m.collision_settings.collision_quality=3;m.point_cache.frame_end=80
    S.frame_end=80
    for f in range(1,81):S.frame_set(f)
    aplicar(t);z=[v.co.z for v in t.data.vertices];print('LONA',min(z),max(z),len(z));b=bmesh.new();b.from_mesh(t.data);bmesh.ops.smooth_vert(b,verts=b.verts,factor=.35,use_axis_x=True,use_axis_y=True,use_axis_z=True);b.to_mesh(t.data);b.free()
    for q in(base,piso):bpy.data.objects.remove(q)
    return t
def exportar(obs,ruta):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=ruta,export_format='GLB',use_selection=True,export_materials='NONE',export_vertex_color='ACTIVE',export_animations=False)
def todo(solo=None):
    mats();r={}
    for c in AUTOS:
        if solo and c['id'] not in solo:continue
        for al,n in((True,'a'),(False,'b')):
            k=bpy.data.collections.new(c['id']+'_'+n);bpy.context.scene.collection.children.link(k);r[c['id'],n]=hacer(k,al,c)
            print('AUTO',c['id'],n,sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in r[c['id'],n]))
    if ('zaino','a') in r:r['lona']=[lona(r['zaino','b'][0].users_collection[0],[o for o in r['zaino','b'] if not o.name.startswith('zaino_vidrio')])]
    k=bpy.data.collections.new('rueda');bpy.context.scene.collection.children.link(k);r['rueda']=[rueda(k,True,'_a'),rueda(k,False,'_b'),patona(k,True,'_a'),patona(k,False,'_b')]
    return r

# ── tuneo: piezas sueltas que se apoyan sobre cada auto ──
def tuneo(col,c,pintado):
    global C
    C=c;M=Molde(pintado);R_=[];id=c['id']
    H=lambda z,x=0:(lambda h:h[0].z if h[0] else .9)(M.rayo((x,4,z),(0,-1,0)))
    F=lambda y,x=0:(lambda h:-h[0].y if h[0] else 2.2)(M.rayo((x,y,4),(0,0,-1)));T=lambda y,x=0:(lambda h:-h[0].y if h[0] else -2.2)(M.rayo((x,y,-4),(0,0,1)))
    def pieza(n,f):
        d=NS(neg=bmesh.new(),pin=bmesh.new(),sec=bmesh.new(),far=bmesh.new());f(d)
        for k,m,x in(('neg','negro','n'),('pin','pintado','p'),('sec','sec','s'),('far','faros','f')):
            if len(d[k].verts):o=obj(f'{id}_t_{n}_{x}',d[k],m,col);filos(o,30);R_.append(o)
            else:d[k].free()
    e_=C.est or NS();ch=bool(id=='chango' or e_.porton);pu=bool(id=='puestero' or e_.caja);lu=bool(pu and id!='surco' or e_.luces);
    yc=ip(-2,*C.hombro)-.1;CZ=T(yc,.3)
    # ── alerones ──
    ax=.8 if pu else .44;zb=(C.ZA[-1][1]+.12) if ch else CZ+.3
    def pato(d):
        if ch:z=C.ZA[-1][1]+.04;y=H(z+.04);prisma(d.neg,[(z+.1,y-.03),(z-.2,y+.02),(z-.46,y+.1),(z-.45,y+.055),(z-.2,y-.05)],0,1.26)
        else:
            y=H(zb,ax);y2=H(CZ+.08,ax);prisma(d.neg,[(CZ+.36,y-.0),(CZ+.12,y2+.035),(CZ-.09,y2+.15),(CZ-.07,y2+.09),(CZ+.03,y2-.05)],0,1.56)
    def ala(d,alto,an,fo,dos=0,nom=0):
        y0=H(zb,ax);z=zb-.12;y=y0+alto
        def hoja(y,k,a2):
            prisma(d.neg,[(z+.17*k,y-.012),(z+.12*k,y+.022),(z-.02,y+.038),(z-.2*k,y+.095),(z-.21*k,y+.08),(z-.02,y+.012)],0,a2*2)
        hoja(y,fo,an)
        if dos:hoja(y-.2,fo*.8,an-.02)
        for s in(-1,1):
            prisma(d.neg,[(z+.26,y0-.05),(z+.04,y0-.05),(z-.06,y+.01),(z+.08,y+.01)],s*ax,.024)
            prisma(d.pin,[(z+.2*fo,y-.1-.17*dos),(z-.24*fo,y-.1-.17*dos),(z-.27*fo,y+.15),(z+.1*fo,y+.1)],s*an,.018)
    pieza('pato',pato);pieza('gt',lambda d:ala(d,.3,.88,1));pieza('doble',lambda d:ala(d,.46,.9,1.05,1));pieza('gigante',lambda d:ala(d,.62,1.0,1.7))
    # ── trompa ──
    yb=ip(C.ejes[0]+C.ra+.2,*C.piso);y1=yb+.06;zz_=lambda x:max([F(yb+q,x) for q in(.08,.14,.2,.28,.36)]);z0=zz_(0);z0=z0 if z0>1 else C.trompa[2][1];z7=zz_(.7);k=min(.6,max(.02,(z0-z7)/.7**2.6)) if z7>1 else .2
    def labio2(d):
        labio(d.neg,yb-.005,z0-.09,k,.93,.38)
        for s in(-1,1):
            for q in(0,1):x=.84;zz=max(z0-.45,F(yb+.2+q*.12,x))-.12;bloque(d.neg,s*.93,yb+.2+q*.12,zz,.12,.012,.2,.25,0)
    def split(d):
        labio(d.neg,yb-.03,z0+.0,k,1.0,.62)
        for s in(-1,1):
            prisma(d.pin,[(z0+.2-k*.9,yb-.02),(z0-.4,yb-.02),(z0-.4,yb+.1),(z0+.16-k*.9,yb+.16)],s*.99,.018)
            y2=yb+.24;za=max(z0-.2,F(y2,.42))-.02;zz=z0+.22-k*.1
            n=(zz-za,yb-.02-y2);prisma(d.sec,[(za,y2-.012),(zz,yb-.032),(zz,yb-.008),(za,y2+.012)],s*.42,.022)
    def defen(d):
        yc=yb+.32;z=max(z0,F(yc),F(yc+.15))+(.17 if pu else .11)
        for s in(-1,1):
            bloque(d.sec,s*.36,yc,z,.05,.44,.05,0,.012);bloque(d.neg,s*.36,yb+.12,z-.1,.06,.05,.24,0,0);prisma(d.sec,[(z+.02,yc-.03),(z+.02,yc+.03),(z-.22-k*.3,yc+.03),(z-.22-k*.3,yc-.03)],s*.74,.045)
        for q in(-.19,.0,.19):bloque(d.sec,0,yc+q,z,1.5 if q==0 else .76,.045,.045,0,.01)
        for x in(-.2,.2):tubo(d.neg,x,yc+.31,z,.09,.08);tubo(d.far,x,yc+.31,z+.045,.075,.01);bloque(d.neg,x,yc+.2,z,.03,.06,.03,0,0)
    pieza('labio',labio2);pieza('split',split);
    if not e_.defensa and not e_.pods:pieza('defensa',defen)
    # ── capó ──
    zp=C.ZD[0][1];zn=C.zn or F(ip(2.2,*C.hombro)-.08);zc=zp+(zn-zp)*(.42 if id!='filo' else .36)
    def toma(d):
        a,b=zc+.3,zc-.34;prisma(d.pin,[(a,H(a)-.03),(a-.04,H(a)+.09),(zc,H(zc)+.115),(b,H(b)-.0),(b,H(b)-.04)],0,.5);bloque(d.neg,0,H(a)+.035,a-.012,.42,.07,.03,-.1,0);bloque(d.pin,0,H(a)+.035,a+.002,.03,.08,.03,-.1,0)
    def pers(d):
        for s in(-1,1):
            for q in range(5):z=zc+.28-q*.13;y=H(z,s*.36);bloque(d.neg,s*.36,y+.018,z,.34,.014,.1,.32,0);bloque(d.neg,s*.36,y+.004,z-.0,.36,.006,.1,0,0)
        for s in(-1,1):z=zn-.2;tubo(d.sec,s*.55,H(z,.55)+.012,z,.022,.02)
    def sopla(d):
        y=H(zc)+.0;bloque(d.neg,0,y+.03,zc,.52,.12,.66,0,.02);bloque(d.sec,0,y+.16,zc,.36,.16,.54,0,.03)
        for q in range(6):bloque(d.neg,0,y+.17,zc-.22+q*.088,.375,.13,.022,0,0)
        bloque(d.neg,0,y+.27,zc+.02,.3,.07,.4,0,.02);prisma(d.sec,[(zc+.28,y+.29),(zc+.24,y+.42),(zc-.16,y+.4),(zc-.2,y+.3)],0,.36)
        for x in(-.115,0,.115):bloque(d.neg,x,y+.355,zc+.262,.095,.085,.03,-.25,0)
        for a_,r in((.1,.07),(.25,.05)):tubo(d.sec,0,y+a_,zc+.35,r,.05)
        prisma(d.neg,[(zc+.335,y+.04),(zc+.365,y+.04),(zc+.365,y+.3),(zc+.335,y+.3)],0,.07)
    pieza('toma',toma);pieza('persianas',pers);pieza('soplador',sopla)
    # ── techo ──
    ta,tb=C.techo[-1][0],C.techo[0][0];tm=(ta+tb)/2;yt=H(tm)
    def ttoma(d):
        a=ta-(.38 if lu else .12);prisma(d.pin,[(a,H(a)-.03),(a-.03,H(a)+.095),(a-.2,H(a-.2)+.09),(a-.52,H(a-.52)-.0),(a-.52,H(a-.52)-.04)],0,.32);bloque(d.neg,0,H(a)+.04,a-.008,.26,.065,.02,-.1,0)
    def luces(d):
        z=ta-(.4 if lu else .06);y=H(z)+(.1 if lu else 0);bloque(d.neg,0,y+.045,z,1.06,.04,.06)
        for s in(-1,1):bloque(d.neg,s*.46,y+.0,z,.03,.09,.05,0,0)
        for x in(-.4,-.135,.135,.4):tubo(d.neg,x,y+.115,z,.085,.07);tubo(d.far,x,y+.115,z+.04,.07,.01)
    def porta(d):
        L_=max(.75,ta-tb-.05);y=max(H(ta-.05),yt)
        for s in(-1,1):
            bloque(d.neg,s*.5,y+.06,tm,.035,.035,L_,0,0);bloque(d.neg,s*.5,y+.13,tm,.025,.025,L_,0,0)
            for z in(tm-L_/2+.03,tm,tm+L_/2-.03):bloque(d.neg,s*.5,y+.05,z,.025,.17,.025,0,0)
        for i in range(5):bloque(d.neg,0,y+.06,tm-L_/2+.02+(L_-.04)*i/4,1.0,.025,.045,0,0)
        tubov(d.neg,-.14,y+.08,y+.26,tm-.02,.31,22);tubov(d.sec,-.14,y+.2,y+.265,tm-.02,.17,16);bloque(d.sec,.34,y+.17,tm+.08,.17,.2,.34,0,.03)
    if not e_.porta:pieza('ttoma',ttoma);pieza('luces',luces);pieza('porta',porta)
    # ── costados ──
    xl=ip(0,*C.ancho)+.01;yp=ip(0,*C.piso);l=(C.ejes[0]-C.ra)*2-.1
    def faldon(d):
        for s in(-1,1):bloque(d.neg,s*(xl+.05),yp-.015,0,.17,.03,l);prisma(d.pin,[(l/2-.02,yp),(-l/2+.02,yp),(-l/2+.02,yp+.17),(-l/2+.22,yp+.09),(l/2-.02,yp+.05)],s*(xl+.125),.018)
    def canos(d):
        for s in(-1,1):
            tubo(d.sec,s*(xl+.06),yp+.04,.02,.05,l-.12,12);tubo(d.neg,s*(xl+.06),yp+.04,-l/2+.06,.038,.06,12)
            for z in(-l*.3,0,l*.3):bloque(d.neg,s*(xl+.02),yp+.05,z,.08,.04,.03,0,0)
            for q in range(4):bloque(d.sec,s*(xl+.02),yp+.1,l/2-.12-q*.1,.05,.09,.05,.3,.01)
    pieza('faldon',faldon);pieza('canos',canos);return R_
def llanta(col,tipo): # otras llantas: el bronce es el color que después se cambia en el juego
    bm=bmesh.new();L=bm.loops.layers.float_color.new('Col');go=(.012,.012,.013);br=(.42,.25,.12);os=(.02,.02,.022);n=36
    def cara(vs,c):
        f=bm.faces.new(vs)
        for l in f.loops:l[L]=(*c,1)
    def torno(pf,n,c):
        a=[[bm.verts.new((x,r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n))) for i in range(n)] for x,r in pf]
        for j in range(len(pf)-1):
            for i in range(n):cara((a[j][i],a[j][(i+1)%n],a[j+1][(i+1)%n],a[j+1][i]),c)
    torno([(-.13,.27),(-.135,.31),(-.11,.338),(.1,.34),(.128,.322),(.133,.29),(.122,.262)],n,go);torno([(.122,.262),(.128,.255),(.112,.242),(.02,.232),(-.06,.225)],n,br);torno([(-.06,.235),(-.06,.0001)],n//2,os)
    if tipo not in('turbina','chapa'):torno([(.03,.19),(.032,.06)],n//2,(.3,.3,.31))
    def rayo(a0,tw,pf):
        q=[]
        for r,x,w in pf:
            a=a0+tw*(r/.25);p=lambda w_,x_:bm.verts.new((x_,r*math.cos(a)-w_*math.sin(a),r*math.sin(a)+w_*math.cos(a)));q.append([p(-w,x-.03),p(-w*.75,x),p(w*.75,x),p(w,x-.03)])
        for i in range(len(q)-1):
            for j in range(3):cara((q[i][j],q[i][j+1],q[i+1][j+1],q[i+1][j]),br)
    if tipo=='cinco':
        for k in range(5):rayo(k*math.tau/5,0,((.03,.07,.03),(.13,.09,.034),(.245,.116,.05)))
        torno([(.095,.0001),(.095,.035),(.078,.055),(.05,.06)],16,br)
    if tipo=='malla':
        for k in range(10):
            for s in(-1,1):rayo(k*math.tau/10,s*.36,((.04,.066,.008),(.14,.088,.008),(.245,.118,.009)))
        torno([(.098,.0001),(.098,.02),(.08,.05),(.05,.055)],16,br)
    if tipo=='turbina':
        torno([(.108,.245),(.118,.2),(.118,.075),(.1,.06)],n,br);torno([(.104,.062),(.1,.0001)],16,os)
        for k in range(20):
            a=k*math.tau/20;q=[]
            for r,da in((.09,0),(.225,.16)):
                for d_ in(-.05,.05):
                    b=a+da+d_*(.6 if r<.1 else 1);q.append(bm.verts.new((.1195,r*math.cos(b),r*math.sin(b))))
            cara((q[0],q[2],q[3],q[1]),os)
    if tipo=='chapa':
        torno([(.1,.242),(.06,.22),(.05,.19),(.085,.12),(.085,.07),(.1,.06),(.108,.05),(.108,.0001)],n,br)
        for k in range(12):
            a=k*math.tau/12;cara([bm.verts.new((.0705+.0*r,(.168+.017*math.cos(b))*math.cos(a)-.024*math.sin(b)*math.sin(a),(.168+.017*math.cos(b))*math.sin(a)+.024*math.sin(b)*math.cos(a))) for r in(0,) for b in[j*math.tau/10 for j in range(10)]],os)
        for k in range(5):
            a=k*math.tau/5;cara([bm.verts.new((.0875,.092*math.cos(a)+.011*math.cos(b),.092*math.sin(a)+.011*math.sin(b))) for b in[j*math.tau/6 for j in range(6)]],(.3,.3,.31))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    o=obj('llanta_'+tipo+'_a',bm,'rueda',col);filos(o,32);return o
BASICOS=['cupe','gt','chango','puestero','filo','zaino'];JUGABLES=[c['id'] for c in AUTOS];LLANTAS=['cinco','malla','turbina','chapa']
def piezas(r):
    k=bpy.data.collections.new('tuneo');bpy.context.scene.collection.children.link(k);t={}
    for c in AUTOS:
        if c['id'] in JUGABLES and (c['id'],'a') in r:t[c['id']]=tuneo(k,c,r[c['id'],'a'][0]);print('TUNEO',c['id'],sum(len(o.data.polygons) for o in t[c['id']]))
    t['llantas']=[llanta(k,q) for q in LLANTAS];return t
def fichas(r):
    import json as J;f={}
    for c in AUTOS:
        if c['id'] in BASICOS or (c['id'],'a') not in r:continue
        s=c.sup or NS(zf=lambda y,x=0:2.32,zt=lambda y,x=0:-2.36);e=c.get('est') or NS();zc=1.15*c['ejes'][0]/1.33;yc=(s.cap or (lambda z,x=0:.93))(zc);f[c['id']]=dict(R=c['R'],eje=round((c['ejes'][0]-c['ejes'][1])/2,3),luz=[e.fx or .64,e.fy,round(s.zf(e.fy,.5)+.04,2)],stop=[.62,e.sy or round(e.fy+.1,2),round(s.zt(e.sy or e.fy+.1,.5)-.05,2)],z0=round(s.zt(c['fondo']+.4)-.12,2),capo=[round(max(yc,c['R']+.5)+(.17 if e.toma or c['id']=='sombra' else .08),2),round(zc,2)])
    open('fichas.json','w').write(J.dumps(f));print(J.dumps(f))

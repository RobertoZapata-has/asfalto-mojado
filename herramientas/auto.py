# Auto original de "Asfalto Mojado". Medidas en metros; x ancho, y alto, z adelante (después pasa a ejes de Blender)
import bpy,bmesh,math,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
EJE,R=1.33,.34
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
# ── carrocería ──
def fcuerpo(u,v,t):
    zd=ip(v,(0,2.27),(.18,2.33),(.45,2.33),(.7,2.32),(.85,2.3),(1,2.25)) # trompa casi vertical
    za=ip(v,(0,-2.16),(.25,-2.28),(.55,-2.32),(.8,-2.31),(1,-2.3))       # cola
    au=abs(u);z=za+(zd-za)*t
    if t>.5:z-=.2*au**3.6*((t-.5)*2)**4
    else:z+=.08*au**3.6*((.5-t)*2)**4
    piso=ip(z,(-2.3,.36),(-1.8,.2),(-1.2,.15),(1.6,.15),(2.3,.17))
    hom=ip(z,(-2.3,.975),(-1.6,.97),(-1.0,.945),(0,.925),(.9,.905),(1.5,.875),(2.0,.825),(2.3,.77))
    centro=ip(z,(-2.3,1.0),(-1.9,.99),(-1.2,.98),(0,.95),(.9,.94),(1.5,.905),(2.0,.85),(2.3,.79))
    w=ip(z,(-2.3,.885),(-1.5,.9),(-.7,.885),(.2,.88),(1,.885),(1.5,.895),(2.3,.875))
    perfil=ip(v,(0,.965),(.12,.99),(.35,.985),(.5,.972),(.66,1.008),(.82,.995),(1,.945))
    b=.0
    for e,s in((EJE,.5),(-EJE,.56)):b+=math.exp(-((z-e)/(s*1.12))**4)*(.085 if e<0 else .08)*ip(v,(0,.85),(.4,1),(.72,.95),(.86,.45),(1,.1))
    cintura=-.018*g(z+.05,.75)*ip(v,(0,0),(.2,.7),(.42,1),(.62,.3),(1,0)) # costado hundido entre las ruedas
    x=u*(w*perfil+b*(1 if au>.7 else au)+cintura*(1 if au>.7 else 0))
    if v>=.999:
        y=hom+(centro-hom)*(1-au**3)
        for e,h in((EJE,.022),(-EJE,.015)):y+=h*g(z-e,.42)*g(au-.8,.2) # lomos sobre las ruedas
        y+=.02*g(au-.42,.1)*ip(z,(.9,0),(1.2,1),(1.9,1),(2.2,0))     # nervios del capó
    else:y=piso+(hom-piso)*v
    return x,y,z
ZD=((0,1.06),(.5,.74),(.85,.47),(1,.33));ZA=((0,-1.64),(.4,-1.39),(.8,-1.11),(1,-.95)) # parabrisas y luneta
def fcabina(u,v,t):
    au=abs(u);k=max(0,v);zd=ip(k,*ZD);za=ip(k,*ZA)
    z=za+(zd-za)*t
    z-=(.15*au**2.6 if t>.5 else -.09*au**2.6)*abs(t-.5)*2
    y=.84+(1.35-.84)*v
    an=ip(k,(0,.815),(.3,.79),(.7,.715),(1,.635))*ip(z,(-1.64,.9),(-1.0,.965),(-.4,1),(.5,1),(1,.95))
    if v>=.999:y=ip(z,(-.95,1.34),(-.3,1.365),(.33,1.34))+.025*(1-au**2.4)
    return u*an,y,z
def filoc(a,b):
    if abs(a[0])==1 and a[0]==b[0]:
        if a[1]==b[1]==1:return .55
        if a[2]==b[2] and a[2] in(0,1):return .45
    if a[1]==b[1]==1 and a[2]==b[2] and a[2] in(0,1):return .5
    return 0
def arco(o,n): # pasarruedas
    for i,(e,r) in enumerate(((EJE,.405),(-EJE,.41))):
        bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r,depth=.62)
        bmesh.ops.rotate(bm,verts=bm.verts,matrix=__import__('mathutils').Matrix.Rotation(math.pi/2,3,'Y'))
        for s in(-1,1):
            b2=bm.copy();bmesh.ops.translate(b2,verts=b2.verts,vec=(s*.86,-e,R));c=obj('corte',b2,'negro',bpy.context.scene.collection,False)
            m=o.modifiers.new('b','BOOLEAN');m.object=c;m.solver='EXACT';m.material_mode='TRANSFER';m.operation='DIFFERENCE';aplicar(o);bpy.data.objects.remove(c)
        bm.free()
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
def hacer(col,alta):
    P=.09 if alta else .2;VO=.006 if alta else .016; lv=1 if alta else 0
    us=[-1,-.93,-.72,-.42,0,.42,.72,.93,1];vs=[0,.05,.18,.36,.5,.66,.82,.94,1] if alta else [0,.1,.36,.66,.92,1]
    ts=[0,.02,.07,.13,.18,.215,.25,.3,.37,.45,.53,.61,.68,.74,.785,.82,.87,.925,.97,1] if alta else [0,.04,.13,.215,.3,.45,.61,.74,.785,.87,.96,1]
    cu=obj('cu',cajon(us,vs,ts,fcuerpo,True,filo),'pintado',col)
    uc=[-1,-.94,-.6,0,.6,.94,1];ca=obj('ca',cajon(uc,[-.1,.12,.34,.56,.78,.93,1],[0,.05,.18,.34,.5,.66,.82,.95,1] if alta else [0,.1,.34,.66,.92,1],fcabina,False,filoc),'pintado',col)
    for o in(cu,ca):
        if lv:m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=lv
        aplicar(o);o.data.shade_smooth()
    M0=Molde(cu);MC=Molde(ca)
    arco(cu,40 if alta else 20)
    hueco(cu,[(-.6,.2),(.6,.2),(.64,.27),(.5,.41),(-.5,.41),(-.64,.27)],2.6,2.02)
    hueco(cu,[(.7,.22),(.83,.25),(.81,.43),(.75,.45)],2.6,1.86,True)
    hueco(cu,[(-.64,.33),(.64,.33),(.56,.52),(-.56,.52)],-2.6,-2.12)
    pin,neg,vid,far,sto,sec,al=[bmesh.new() for _ in range(7)]
    lado=lambda a,b:(1.6,b,a);DL=(-1,0,0);arr=lambda a,b:(a,2.5,b);AB=(0,-1,0);fre=lambda a,b:(a,b,3.2);AT=(0,0,-1);tra=lambda a,b:(a,b,-3.2);AD=(0,0,1)
    # aletas sobre las ruedas
    n=22 if alta else 12
    for e,r0 in((EJE,.4),(-EJE,.405)):
        for s in(1,-1):
            bm=bmesh.new();f=[]
            for i in range(n+1):
                a=math.radians(-9+198*i/n);fi=[]
                for r,o in((r0,-.12),(r0,.03),(r0+.02,.034),(r0+.06,.026),(r0+.075,-.02)):
                    z,y=e+r*math.cos(a),R+r*math.sin(a);y=max(y,.17);h=M0.rayo((1.6,min(y,.9),z),DL);x=(h[0].x if h[0] else .9)
                    fi.append(bm.verts.new(B((s*(x+o),y,z))))
                f.append(fi)
            for i in range(n):
                for j in range(4):bm.faces.new((f[i][j],f[i+1][j],f[i+1][j+1],f[i][j+1]) if s<0 else (f[i][j+1],f[i+1][j+1],f[i+1][j],f[i][j]))
            une(pin,bm)
    # vidrios
    par=lambda a,b:(a,.84+b*.51+.8,ip(b,*ZD)+.8);PD=(0,-1,-1)
    lun=lambda a,b:(a,.84+b*.51+.8,ip(b,*ZA)-.6);LD=(0,-.8,.6)
    def lat(pts,w=None):return calco(MC,pts,P,lado,DL,VO,2 if alta else 1,True)
    ven=[(.68,.965),(.5,1.09),(.23,1.27),(-.25,1.285),(-.29,.975)];lu2=[(-.35,.98),(-.31,1.285),(-.88,1.27),(-1.1,1.12),(-1.27,.995)]
    une(vid,lat(ven));une(vid,lat(lu2))
    une(vid,calco(MC,[(-.745,.2),(.745,.2),(.615,.92),(-.615,.92)],P/(1 if alta else 1.6),par,PD,VO,2 if alta else 1))
    une(vid,calco(MC,[(-.64,.32),(.64,.32),(.56,.92),(-.56,.92)],P/(1 if alta else 1.6),lun,LD,VO,2 if alta else 1))
    # frente
    for y in((.25,.3,.35) if alta else(.3,)):bloque(neg,0,y,2.2,1.14-(y-.25)*1.6,.012,.03,0,0,lambda x,yy,z:(x,yy,z-.13*abs(x)**2))
    une(sec,calco(M0,tira([(-.66,.3),(-.52,.435),(.52,.435),(.66,.3)],.016),P/2,fre,AT,.007))
    une(neg,calco(M0,[(.36,.575),(.84,.575),(.86,.7),(.4,.7)],P/2,fre,AT,.005,1 if alta else 0,True))
    une(neg,calco(M0,[(-.33,.575),(.33,.575),(.36,.62),(-.36,.62)],P,fre,AT,.005))
    une(far,calco(M0,tira([(.41,.685),(.83,.685)],.014),P/2,fre,AT,.011,0,True))
    for cx,cy in((.56,.625),(.72,.625)):une(far,calco(M0,[(cx+.026*math.cos(i*math.tau/10),cy+.021*math.sin(i*math.tau/10)) for i in range(10)],.2,fre,AT,.012,0,True))
    # capó, guardabarros, costado
    une(neg,calco(M0,[(.2,1.32),(.46,1.24),(.5,1.42),(.22,1.55)],P/1.5,arr,AB,.004,1,True))
    if alta:
        for q in(1.36,1.43):une(pin,calco(M0,[(.2,q),(.5,q-.09),(.5,q-.065),(.2,q+.025)],P,arr,AB,.014,0,True))
        for q in range(3):une(neg,calco(M0,[(.72,1.24+q*.075),(.84,1.22+q*.075),(.84,1.255+q*.075),(.72,1.275+q*.075)],P,arr,AB,.004,0,True))
        for l in([(.74,.89),(.76,.6),(.72,.27),(-.52,.27),(-.6,.5),(-.52,.7),(-.45,.91)],):une(neg,calco(M0,tira(l,.007),P/2,lado,DL,.002,0,True))
        for l in([(.88,.5),(-.86,.5)],[(1.79,.52),(2.24,.52)],[(-1.8,.68),(-2.24,.68)]):une(neg,calco(M0,tira(l,.012),P/2,lado,DL,.003,0,True)) # moldura y paragolpes
        une(neg,calco(M0,tira([(-.84,.52),(.84,.52)],.01),P/2,fre,AT,.003));une(neg,calco(M0,tira([(-.84,.68),(.84,.68)],.01),P/2,tra,AD,.003))
        une(neg,calco(M0,tira([(.66,1.05),(.66,1.6),(.64,2.17),(0,2.2)],.007),P/2,arr,AB,.002,0,True))
        une(neg,calco(M0,tira([(.62,-1.93),(.62,-2.2)],.007),P/2,arr,AB,.002,0,True))
        une(neg,calco(M0,[(-.37,.8),(-.21,.805),(-.21,.83),(-.37,.825)],P,lado,DL,.009,0,True))
    une(neg,calco(M0,[(.83,.33),(.9,.6),(.82,.58),(.76,.36)],P/2,lado,DL,.014,1,True))
    une(neg,calco(M0,[(-.5,.4),(-.78,.34),(-.8,.6),(-.72,.61)],P/2,lado,DL,.014,1,True))
    # cola
    une(neg,calco(M0,[(-.8,.72),(.8,.72),(.78,.86),(-.78,.86)],P,tra,AD,.005,1))
    une(sto,calco(M0,tira([(-.76,.8),(-.4,.775),(0,.77),(.4,.775),(.76,.8)],.03),P,tra,AD,.012))
    une(sto,calco(M0,[(.5,.735),(.72,.74),(.74,.76),(.5,.755)],P,tra,AD,.012,0,True))
    # piezas sueltas
    pl=lambda k:(lambda x,y,z:(x,y,z-k*abs(x)**2.6))
    for a,b in((-.95,-.6),(-.6,-.2),(-.2,.2),(.2,.6),(.6,.95)):bloque(neg,(a+b)/2,.135,2.2,b-a,.028,.44,0,0,pl(.24))
    for s in(-1,1):
        bloque(neg,s*.89,.16,0,.1,.07,1.78);bloque(pin,s*.905,.2,0,.05,.03,1.74)
        prisma(neg,[(1.78,.13),(2.16,.13),(2.1,.25),(1.8,.29)],s*.93,.012)
        bloque(neg,s*.89,.47,1.93,.13,.01,.2,.3)
        # soportes del alerón por arriba y placas
        prisma(al,[(-1.74,.94),(-1.98,.96),(-2.1,1.34),(-1.98,1.365)],s*.44,.018)
        prisma(al,[(-1.9,1.27),(-2.32,1.24),(-2.36,1.44),(-2.0,1.42)],s*.9,.014)
        # espejos
        bloque(neg,s*.85,.975,.6,.14,.02,.05);bloque(pin,s*.95,1.02,.61,.17,.1,.11,0,.02);bloque(vid,s*.95,1.02,.552,.13,.07,.01,0,0)
        tubo(neg,s*.1,.42,-2.36,.062,.16);tubo(sec,s*.1,.42,-2.37,.068,.1)
    for x in(-.5,-.3,-.1,.1,.3,.5):prisma(neg,[(-1.95,.16),(-2.36,.24),(-2.33,.36),(-1.95,.3)],x,.012)
    ala=[(-1.94,1.335),(-1.97,1.36),(-2.06,1.375),(-2.2,1.39),(-2.33,1.425),(-2.2,1.37),(-2.06,1.345)];prisma(al,ala,0,1.8)
    bloque(neg,0,.17,0,1.62,.06,4.0,0,0);bloque(neg,0,.42,0,1.1,.5,3.7,0,0)
    # toma en el techo y antena
    bm=calco(MC,[(-.15,-.02),(.15,-.02),(.13,.02),(-.13,.02)],P,arr,AB,.01);bm.free()
    prisma(pin,[(.12,1.35),(.11,1.44),(.04,1.445),(-.38,1.4),(-.4,1.36)],0,.3);bloque(neg,0,1.41,.115,.25,.04,.02,0,0)
    if alta:bloque(neg,.25,1.44,-.5,.008,.16,.008,-.3,0)
    # ── armado ──
    o=obj('t',pin,'pintado',col);filos(o)
    os=[]
    for ob in(cu,ca):filos(ob,34)
    sf='_a' if alta else '_b'
    with bpy.context.temp_override(active_object=cu,object=cu,selected_editable_objects=[cu,ca,o],selected_objects=[cu,ca,o]):bpy.ops.object.join()
    cu.name='pintado'+sf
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
        o=obj(n_+sf,bm,m,col);filos(o,30);fuera.append(o)
    # UV de la decoración: tres franjas (costado, techo y capó, costado)
    me=cu.data;uv=me.uv_layers.new(name='UV') if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        nx=p.normal.x;l=abs(nx)>.62
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co;x,y,z=c.x,c.z,-c.y;cl=lambda q:min(.996,max(.004,q))
            uv.data[li].uv=((z+2.35)/4.7,((0 if nx>0 else 2)+cl(y/1.5))/3 if l else (1+cl((x+1)/2))/3)
    fuera.append(rueda(col,alta,sf));return fuera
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
def exportar(r,ruta):
    bpy.ops.object.select_all(action='DESELECT')
    for k in r.values():
        for o in k:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=ruta,export_format='GLB',use_selection=True,export_materials='NONE',export_vertex_color='ACTIVE',export_animations=False)
def todo():
    for o in list(bpy.data.objects):
        if o.name.startswith('AM_'):bpy.data.objects.remove(o)
    mats();r={}
    for al,n in((True,'Auto detallado'),(False,'Auto liviano')):
        c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c);r[al]=hacer(c,al)
        print(n,{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in r[al]})
    return r

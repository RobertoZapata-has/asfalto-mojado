# Monumentos esculpidos: cada figura se arma con volúmenes que se funden (campo de distancias), se convierte en malla,
# se alisa y se aliviana en Blender, y se le hornea la sombra de los rincones. x derecha, y arriba, z hacia atrás (el frente mira a -z).
import numpy as np,sys,json,struct,math
from skimage import measure
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=lambda *v:np.array(v,'f')
class G:
    def __init__(s,lo,hi,h):s.lo=A(*lo);s.h=h;n=[int((b-a)/h)+1 for a,b in zip(lo,hi)];s.x,s.y,s.z=np.meshgrid(*[np.arange(m,dtype='f')*h+a for m,a in zip(n,lo)],indexing='ij');s.d=np.full(n,9.,'f')
    def une(s,d,k=.03):
        if k<=0:s.d=np.minimum(s.d,d);return s
        h=np.clip(.5+.5*(s.d-d)/k,0,1);s.d=s.d*(1-h)+d*h-k*h*(1-h);return s
    def saca(s,d,k=.01):
        h=np.clip(.5-.5*(s.d+d)/k,0,1);s.d=s.d*(1-h)-d*h+k*h*(1-h);return s
    def cap(s,a,b,ra,rb=None):
        rb=ra if rb is None else rb;a=A(*a);v=A(*b)-a;px,py,pz=s.x-a[0],s.y-a[1],s.z-a[2];t=np.clip((px*v[0]+py*v[1]+pz*v[2])/(v@v),0,1);return np.sqrt((px-t*v[0])**2+(py-t*v[1])**2+(pz-t*v[2])**2)-(ra+(rb-ra)*t)
    def eli(s,c,r):
        q=np.sqrt(((s.x-c[0])/r[0])**2+((s.y-c[1])/r[1])**2+((s.z-c[2])/r[2])**2);return (q-1)*min(r)
    def caja(s,c,r,red=.01,giro=0):
        x,z=s.x-c[0],s.z-c[2]
        if giro:co,si=math.cos(giro),math.sin(giro);x,z=x*co-z*si,x*si+z*co
        q=[np.abs(x)-r[0]+red,np.abs(s.y-c[1])-r[1]+red,np.abs(z)-r[2]+red];return np.sqrt(sum(np.maximum(e,0)**2 for e in q))+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-red
    def manto(s,ys,ax,az,cx=0,cz=0,fol=0,n=9,giro=2.,ruido=0,caras=0): # túnica: óvalo que cambia con la altura, con pliegues
        a=np.interp(s.y,ys,ax);b=np.interp(s.y,ys,az);X,Z=s.x-(np.interp(s.y,ys,cx) if np.ndim(cx) else cx),s.z-(np.interp(s.y,ys,cz) if np.ndim(cz) else cz);t=np.arctan2(Z/b,X/a);r=np.sqrt((X/a)**2+(Z/b)**2)
        if caras:r=r*np.cos((t+math.pi/caras)%(2*math.pi/caras)-math.pi/caras)/math.cos(math.pi/caras)*.99
        d=(r-1)*np.minimum(a,b)
        if fol:
            f=np.interp(s.y,ys,fol);p=n*t+giro*np.sin(s.y*3.1)+s.y*1.7+ruido*np.sin(3*t+s.y*5);w=np.abs(np.sin(p*.5))**.7*2-1;d=d-f*w-f*.35*np.sin(p*1.7+1.3)
        return np.maximum(np.maximum(d,s.y-ys[-1]),ys[0]-s.y)*.8
    def malla(s,caras,suave=2,nombre='m'):
        d=np.pad(s.d,1,constant_values=1.);v,f,_,_=measure.marching_cubes(d,0.,spacing=(s.h,)*3);v=v+s.lo-s.h
        me=bpy.data.meshes.new(nombre);me.from_pydata(v.tolist(),[],f[:,::-1].tolist());o=bpy.data.objects.new(nombre,me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o
        if suave:m=o.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=suave
        if len(f)>caras:m=o.modifiers.new('d','DECIMATE');m.ratio=caras/len(f)
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();V=np.array([q.co for q in e.vertices],'f');e.calc_loop_triangles();F=np.array([t.vertices for t in e.loop_triangles]);bpy.data.objects.remove(o);print(nombre,len(f),'->',len(F),flush=True);return V,F
def cara(g,c,e=1.,barba=1,pelo=1,mira=0): # cabeza chica pero con rasgos: c centro, e escala
    P=lambda x,y,z:(c[0]+(x*math.cos(mira)+z*math.sin(mira))*e,c[1]+y*e,c[2]+(-x*math.sin(mira)+z*math.cos(mira))*e)
    if pelo:
        g.une(g.eli(P(0,.022,.030),(.092*e,.116*e,.094*e)),.012*e)
        for l in(-1,1):
            g.une(g.cap(P(l*.080,.03,.022),P(l*.092,-.10,.030),.026*e,.032*e),.014*e);g.une(g.cap(P(l*.092,-.09,.030),P(l*.092,-.20,.0),.032*e,.018*e),.016*e);g.une(g.cap(P(l*.012,.112,-.035),P(l*.074,.045,-.028),.017*e,.015*e),.010*e)
        g.une(g.cap(P(0,0,.07),P(0,-.18,.07),.07*e,.075*e),.03*e)
    g.une(g.eli(P(0,0,-.022),(.074*e,.108*e,.090*e)),.008*e);g.une(g.eli(P(0,.052,-.072),(.052*e,.022*e,.022*e)),.015*e)
    for l in(-1,1):g.saca(g.eli(P(l*.030,.020,-.104),(.020*e,.012*e,.016*e)),.010*e);g.une(g.eli(P(l*.030,.019,-.088),(.013*e,.008*e,.010*e)),.004*e);g.une(g.eli(P(l*.040,-.018,-.076),(.020*e,.018*e,.018*e)),.015*e)
    g.une(g.cap(P(0,.034,-.098),P(0,-.014,-.110),.006*e,.010*e),.010*e);g.une(g.cap(P(-.02,-.044,-.098),P(.02,-.044,-.098),.007*e),.008*e)
    if barba:g.une(g.eli(P(0,-.094,-.066),(.046*e,.046*e,.034*e)),.018*e);g.une(g.cap(P(-.028,-.040,-.088),P(.028,-.040,-.088),.008*e),.012*e);g.saca(g.cap(P(-.018,-.052,-.112),P(.018,-.052,-.112),.004*e),.006*e)
    else:g.une(g.eli(P(0,-.080,-.070),(.030*e,.024*e,.026*e)),.02*e)
def mano(g,m,d,l,e=1.,puno=0,dos=0): # m muñeca, d dirección de los dedos, l lado del pulgar
    m=A(*m);d=A(*d);d/=np.linalg.norm(d);l=A(*l);l=l-d*(l@d);l/=np.linalg.norm(l);p=m+d*.055*e;g.une(g.cap(m,p+d*.02*e,.026*e,.034*e),.012*e)
    for i in range(4):
        o=(i-1.5)*.019*e;b=p+d*.040*e+l*(-o)
        if puno:n=np.cross(d,l);g.une(g.cap(b,b+n*.045*e,.012*e),.008*e)
        elif dos and i>1:g.une(g.cap(b,b+d*.012*e+np.cross(d,l)*.03*e,.012*e),.008*e)
        else:g.une(g.cap(b,b+d*(.075-.012*abs(i-1.3))*e,.0115*e,.009*e),.006*e)
    g.une(g.cap(m+d*.035*e+l*.030*e,m+d*.085*e+l*.062*e,.013*e,.010*e),.010*e)
def redentor():
    g=G((-.72,-.02,-.42),(.72,2.08,.42),.0095)
    g.une(g.manto([0,.12,.45,.80,1.0,1.22,1.38,1.46],[.30,.275,.235,.205,.195,.225,.225,.10],[.27,.245,.205,.170,.155,.165,.140,.09],cz=[.02,.01,0,0,0,0,.01,.01],fol=[.030,.030,.022,.014,.008,.007,.004,0],n=10,giro=1.5,ruido=.8),0)
    # pierna adelantada marcada bajo la tela
    g.une(g.cap((.07,.85,-.10),(.10,.42,-.20),.075,.062),.07);g.une(g.cap((.10,.42,-.20),(.09,.06,-.17),.060,.075),.06)
    for x,z in((.10,-.29),(-.10,-.24)):g.une(g.cap((x,.030,z+.05),(x*1.15,.022,z-.035),.040,.030),.02)
    # manto que cruza del hombro izquierdo a la cadera derecha, y cae
    for i,t in enumerate(np.linspace(0,1,6)):g.une(g.cap((-.20+.02*i,1.40-.055*i,-.11-.008*i),(.205-.012*i,1.05-.09*i,-.110-.014*i),.026,.022),.026)
    for i in range(7):x=-.27-.022*i;g.une(g.cap((x*.92,1.30-.03*i,.02),(x*1.04,.50+.055*i,.03+.05*math.sin(i*2.)),.040,.024),.028)
    g.une(g.manto([.10,.40,.80,1.15,1.38],[.33,.29,.235,.225,.20],[.17,.15,.125,.11,.08],cx=[-.05,-.03,-.01,0,0],cz=[.17,.14,.11,.08,.06],fol=[.030,.026,.018,.010,.003],n=9,giro=.9,ruido=.7),.02)
    g.une(g.cap((-.24,.32,.10),(-.40,.16,.16),.05,.02),.04)
    # brazo derecho en alto, bendiciendo; la manga ancha cae
    g.une(g.cap((.17,1.36,.0),(.42,1.38,-.03),.088,.080),.05);g.une(g.cap((.42,1.38,-.03),(.45,1.56,-.09),.082,.075),.04);g.une(g.eli((.37,1.28,.0),(.115,.12,.070)),.05);g.une(g.cap((.44,1.20,.01),(.30,1.05,.02),.050,.020),.05);g.saca(g.cap((.452,1.62,-.105),(.456,1.70,-.12),.055,.060),.012)
    g.une(g.cap((.445,1.54,-.085),(.47,1.72,-.125),.040,.030),.012);mano(g,(.47,1.72,-.125),(.05,1,-.10),(-1,0,-.2),1.12,dos=1)
    # brazo izquierdo tomando la cruz
    g.une(g.cap((-.17,1.36,.0),(-.33,1.13,-.03),.088,.080),.05);g.une(g.cap((-.33,1.13,-.03),(-.385,1.24,-.13),.078,.066),.04);g.une(g.eli((-.36,1.05,-.04),(.075,.13,.075)),.05);g.une(g.cap((-.385,1.23,-.125),(-.415,1.32,-.185),.034,.028),.012);mano(g,(-.415,1.31,-.180),(-.25,.8,-.5),(1,.2,0),1.10,puno=1)
    g.une(g.cap((0,1.42,.0),(0,1.56,-.01),.062,.050),.03)
    for i in range(3):a=.8+i*.30;g.saca(g.cap((-.10,1.42-.02*i,-.15),(.10,1.42-.02*i,-.15),.006),.012)
    cara(g,(0,1.66,-.03),1.10);g.d[g.y<0]=1;cr=G((-1.0,-.12,-.36),(.2,2.75,-.10),.013);cr.une(cr.caja((-.455,1.28,-.235),(.036,1.40,.036),.006),0);cr.une(cr.caja((-.455,2.25,-.235),(.43,.036,.036),.006),0)
    gl=G((-.62,-.34,-.62),(.62,.30,.62),.022);b=gl.eli((0,-.32,0),(.58,.42,.58));t=np.arctan2(gl.z,gl.x);b=b-.007*(np.sin(gl.x*9+np.sin(gl.z*7)*1.5)*np.sin(gl.y*11+gl.z*6)>.2);gl.une(np.maximum(b,-.32-gl.y),0)
    # la figura se apoya sobre el globo
    F=[(*g.malla(8200,2,'redentor'),'bronce'),(*cr.malla(260,0,'cruz'),'bronce'),(*gl.malla(1300,1,'globo'),'bronce')];F[0][0][:,1]+=.05;F[1][0][:,1]+=.05;return F
def rey():
    g=G((-1.02,-.02,-.34),(1.02,1.98,.34),.0105)
    g.une(g.manto([0,.30,.75,1.02,1.25,1.40,1.47],[.225,.205,.185,.185,.200,.195,.09],[.205,.185,.165,.155,.160,.140,.085],caras=14),0)
    p=np.arctan2(g.z,g.x);g.d=g.d+.0075*np.interp(g.y,[0,1.0,1.3],[1,.8,0])*(np.cos(14*p)>.72)-.008*(np.cos(14*p)<-.8)*(g.y<1.32)
    # manto: caída recta de un lado y cruzada adelante
    g.une(np.maximum(g.caja((-.165,.93,.03),(.060,.47,.150),.018),-(g.y-.46)),.012)
    for i in range(3):g.une(g.caja((-.165+.012*i,.52-.05*i,-.03+.05*i),(.052,.05,.05),.012),.01)
    for i in range(3):g.une(g.cap((-.135+.02*i,1.38,-.135),(.130-.028*i,.60+.10*i,-.158),.022,.016),.012)
    for l in(-1,1):
        g.une(g.cap((l*.15,1.35,0),(l*.62,1.41,-.075),.092,.105),.04);x=g.x*l;ej=1.35+(x-.15)*.13
        man=np.maximum(np.abs(g.y-ej)-(.085+.055*np.clip((x-.2)/.45,0,1)),np.maximum(np.abs(g.z+.05)-(.075+.03*np.clip((x-.2)/.45,0,1)),np.maximum(x-.665,.12-x)));g.une(man*.8,.03)
        g.saca(np.maximum(np.abs(g.y-ej)-.100,np.maximum(np.abs(g.z+.055)-.070,.60-x))*.8,.008);g.une(g.cap((l*.56,1.405,-.07),(l*.72,1.43,-.085),.046,.034),.01);mano(g,(l*.72,1.43,-.085),(l,.18,-.10),(0,1,-.35),1.25)
    g.une(g.cap((0,1.42,0),(0,1.54,-.01),.060,.052),.02);cara(g,(0,1.655,-.02),1.22);g.une(g.eli((.0,1.265,-.170),(.036,.042,.028)),.006)
    for x in(-.075,.075):g.une(g.cap((x,.020,-.19),(x,.014,-.245),.034,.026),.01)
    return [(*g.malla(7600,1,'rey'),'hormigon')]
def persona(g,p,giro=0,e=1.,tipo='soldado',pose=0,cabeza=1): # figura de pie
    co,si=math.cos(giro),math.sin(giro);P=lambda x,y,z:(p[0]+(x*co+z*si)*e,p[1]+y*e,p[2]+(-x*si+z*co)*e);U=lambda a,b,ra,rb,k=.03:g.une(g.cap(P(*a),P(*b),ra*e,rb*e),k*e)
    if tipo=='tunica':
        sg=G.__new__(G);sg.x=((g.x-p[0])*co-(g.z-p[2])*si)/e;sg.z=((g.x-p[0])*si+(g.z-p[2])*co)/e;sg.y=(g.y-p[1])/e;g.une(sg.manto([0,.10,.50,.90,1.08,1.28,1.40,1.46],[.24,.22,.19,.170,.150,.185,.175,.07],[.20,.18,.155,.140,.120,.130,.110,.07],fol=[.020,.020,.016,.008,.004,.004,.002,0],n=11,giro=.7,ruido=.5)*e,0)
        for l in(-1,1):U((l*.16,1.36,0),(l*.25,1.08,.01),.060,.052);U((l*.25,1.08,.01),(l*.27,.86,-.05),.055,.050);U((l*.27,.88,-.05),(l*.275,.74,-.07),.028,.030,.01);U((l*.275,.74,-.07),(l*.27,.66,-.08),.026,.014,.01)
        U((-.14,1.05,-.11),(.14,1.05,-.11),.014,.014,.01);U((0,1.05,-.12),(.02,.55,-.17),.016,.012,.01)
    else:
        for l in(-1,1):U((l*.085,.86,0),(l*.095,.48,-.02),.088,.064);U((l*.095,.48,-.02),(l*.10,.10,.0),.066,.052);U((l*.10,.06,.02),(l*.11,.035,-.12),.048,.036)
        U((0,.88,0),(0,1.12,0),.140,.130,.05);U((-.08,1.27,0),(.08,1.27,0),.125,.125,.05);U((-.10,.80,.03),(-.12,.55,.05),.075,.06,.05);U((.10,.80,.03),(.12,.55,.05),.075,.06,.05)
        for l in(-1,1):
            if pose and l*pose>0:U((l*.17,1.34,0),(l*.34,1.40,-.13),.066,.054);U((l*.34,1.40,-.13),(l*.42,1.58,-.26),.054,.042)
            else:U((l*.17,1.34,0),(l*.235,1.06,.02),.066,.054);U((l*.235,1.06,.02),(l*.18,.90,-.14),.054,.040);g.une(g.eli(P(l*.17,.90,-.17),(.04*e,.045*e,.04*e)),.01*e)
        U((-.16,1.36,-.06),(.12,.98,-.13),.018,.018,.008);U((-.145,1.0,0),(.145,1.0,0),.150,.150,.01)
    U((0,1.40,0),(0,1.54,-.01),.055,.048,.02)
    if cabeza:
        c=P(0,1.635,-.015);cara(g,c,.98*e,barba=0,pelo=1 if tipo=='tunica' else 0,mira=-giro)
        if tipo=='morrion':U((0,1.72,0),(0,1.90,.0),.092,.105,.012);g.une(g.eli(P(0,1.715,-.09),(.085*e,.012*e,.06*e)),.008*e);U((0,1.90,-.06),(0,2.02,-.06),.018,.022,.008)
        elif tipo=='soldado':g.une(g.eli(P(0,1.69,.01),(.098*e,.085*e,.105*e)),.01*e)
def mula(g,p=(0,0,0),e=1.):
    P=lambda x,y,z:(p[0]+x*e,p[1]+y*e,p[2]+z*e);U=lambda a,b,ra,rb,k=.05:g.une(g.cap(P(*a),P(*b),ra*e,rb*e),k*e)
    U((0,1.17,.50),(0,1.13,-.02),.265,.270);U((0,1.13,-.02),(0,1.17,-.42),.265,.235);U((0,1.22,.58),(0,1.10,.66),.20,.16);U((0,1.24,-.48),(0,1.66,-.86),.185,.125,.08);U((0,1.10,-.55),(0,1.45,-.80),.13,.10,.06)
    U((0,1.72,-.88),(0,1.52,-1.13),.110,.078,.05);U((0,1.52,-1.13),(0,1.41,-1.25),.072,.066,.03);g.une(g.eli(P(0,1.385,-1.265),(.058*e,.050*e,.050*e)),.02*e);U((0,1.62,-.86),(0,1.52,-1.0),.09,.065,.04)
    for l in(-1,1):
        U((l*.055,1.80,-.84),(l*.115,2.06,-.80),.036,.030,.02);U((l*.115,2.06,-.80),(l*.130,2.16,-.80),.030,.010,.01);g.saca(g.cap(P(l*.075,1.86,-.875),P(l*.122,2.08,-.835),.014*e,.012*e),.01*e);g.une(g.eli(P(l*.078,1.70,-.985),(.022*e,.024*e,.026*e)),.01*e);g.saca(g.eli(P(l*.032,1.405,-1.312),(.014*e,.018*e,.016*e)),.008*e)
        U((l*.13,1.02,-.40),(l*.15,.62,-.42),.115,.062);U((l*.15,.62,-.42),(l*.15,.18,-.41),.060,.040,.03);U((l*.15,.18,-.41),(l*.15,.09,-.46),.046,.050,.02);U((l*.15,.08,-.46),(l*.15,.03,-.47),.058,.066,.01)
        U((l*.14,1.08,.52),(l*.17,.70,.44),.165,.085);U((l*.17,.70,.44),(l*.17,.52,.60),.080,.056,.03);U((l*.17,.52,.60),(l*.17,.17,.54),.052,.040,.02);U((l*.17,.17,.54),(l*.17,.09,.49),.046,.050,.02);U((l*.17,.08,.49),(l*.17,.03,.48),.058,.066,.01)
    for i in range(6):U((0,1.86-.075*i,-.79+.070*i),(0,1.90-.075*i,-.76+.070*i),.030,.028,.02)
    U((0,1.24,.70),(0,.95,.84),.045,.050,.03);U((0,.95,.84),(0,.52,.82),.055,.030,.03)
    U((-.085,1.50,-1.10),(.085,1.50,-1.10),.012,.012,.005);U((.08,1.50,-1.10),(.17,1.42,-.55),.010,.010,.005);U((-.08,1.50,-1.10),(-.17,1.42,-.55),.010,.010,.005)
def retorno():
    g=G((-1.15,-.02,-1.42),(.62,2.62,1.0),.0145);mula(g)
    # San Martín: poncho largo, sombrero de ala ancha
    P=lambda a,b,ra,rb,k=.04:g.une(g.cap(a,b,ra,rb),k)
    sg=G.__new__(G);sg.x,sg.y,sg.z=g.x,g.y,g.z;g.une(sg.manto([1.22,1.40,1.62,1.85,1.99,2.05],[.44,.40,.30,.245,.19,.08],[.36,.33,.25,.180,.13,.08],cz=[.06,.05,.03,0,0,0],fol=[.026,.024,.016,.007,.003,0],n=9,giro=.8,ruido=.6),.02)
    for l in(-1,1):P((l*.20,1.42,.0),(l*.35,1.17,-.17),.105,.080);P((l*.35,1.17,-.17),(l*.37,.80,-.05),.075,.058);P((l*.37,.80,-.05),(l*.375,.74,-.20),.052,.040,.02);P((l*.30,.72,-.12),(l*.44,.72,-.12),.016,.016,.006)
    P((.20,1.80,-.05),(.27,1.60,-.27),.080,.062);P((.27,1.60,-.27),(.12,1.53,-.40),.055,.040);P((-.20,1.82,-.02),(-.42,1.66,-.08),.080,.062);P((-.42,1.66,-.08),(-.58,1.62,-.10),.055,.042)
    P((0,2.00,0),(0,2.12,-.01),.058,.050,.02);cara(g,(0,2.21,-.025),1.0,barba=0,pelo=0,mira=.25);r=np.sqrt((g.x)**2+(g.z-.0)**2);g.une(np.maximum(r-.245,np.abs(g.y-2.292-.35*np.clip(r-.12,0,1)**1.5)-.012),.01);P((0,2.30,.0),(0,2.37,.0),.100,.082,.015)
    # el soldado que sale a abrazarlo
    persona(g,(-.86,0,-.02),giro=-1.15,e=1.0,pose=1);P((-.80,1.42,-.02),(-.50,1.62,-.08),.075,.055);P((-.90,1.30,.10),(-1.0,.72,.16),.13,.12,.08);P((-.80,1.30,-.12),(-.92,.75,-.14),.12,.10,.08)
    F=[(*g.malla(15000,1,'mula'),'bronce')]
    m=G((-.42,-.02,-.30),(.42,2.0,.30),.0105);persona(m,(0,0,0),tipo='tunica');F.append((*m.malla(4200,1,'mujer'),'bronce'))
    q=G((-.62,-.06,-.32),(.62,2.10,.14),.0125);q.une(q.caja((0,1.0,.05),(.58,1.04,.07),.012),0);persona(q,(-.24,.06,-.05),giro=.18,e=.97,tipo='morrion');persona(q,(.25,.06,-.04),giro=-.15,e=.97,tipo='soldado');F.append((*q.malla(5200,1,'soldados'),'marmol'))
    w=G((-2.05,-.06,-.30),(2.05,2.1,.10),.021);w.une(w.caja((0,1.0,.04),(2.0,1.02,.05),.012),0)
    for i,x in enumerate((-1.45,-.48,.50,1.46)): # tropa a caballo en relieve
        U=lambda a,b,ra,rb,k=.05:w.une(w.cap((x+a[0],a[1],a[2]),(x+b[0],b[1],b[2]),ra,rb),k)
        U((.30,.92,-.03),(-.22,.94,-.03),.16,.155);U((-.28,1.0,-.04),(-.46,1.26,-.06),.10,.075);U((-.46,1.28,-.07),(-.60,1.12,-.08),.065,.045)
        for a,b in((.32,.36),(.22,.16),(-.18,-.24),(-.28,-.36)):U((a,.82,-.03),(b,.45,-.05),.07,.04);U((b,.45,-.05),(b+.03,.12,-.04),.036,.030,.02)
        U((.02,1.05,-.06),(0,1.42,-.06),.12,.115);U((0,1.42,-.06),(0,1.56,-.06),.05,.05,.02);w.une(w.eli((x,1.66,-.07),(.07,.085,.07)),.01);w.une(w.eli((x,1.73,-.07),(.15 if i%2 else .09,.035,.09)),.01);U((-.02,1.36,-.10),(-.22,1.14,-.10),.05,.035);U((.02,1.02,-.10),(-.10,.66,-.11),.07,.045);U((.38,1.0,-.03),(.46,.55,-.03),.04,.03)
    F.append((*w.malla(8000,1,'tropa'),'bronce'));return F
def fuerte():
    # lo que queda del fuerte: muros de adobe redondeados por la lluvia, sobre cimiento de piedra
    g=G((-9.6,-.6,-4.2),(9.6,6.2,9.8),.115);n=lambda x,z,y:.5*np.sin(x*1.3+z*.7)+.3*np.sin(x*2.9-z*1.9+1)+.25*np.sin(y*2.1+x*.9);al=lambda b,s:b+.55*np.sin(g.x*.8+s)+.35*np.sin(g.x*2.3+s*2)+.3*np.sin(g.z*1.4+s)
    for (x0,z0,x1,z1,e,h,s) in((-8.4,0,-2.0,0,1.05,4.4,0),(2.2,0,8.4,0,1.05,3.6,2),(-8.4,0,-8.4,8.6,.95,3.9,4),(8.4,0,8.4,8.6,.95,2.9,1),(-8.4,8.6,8.4,8.6,.85,2.3,5)):
        q=A(x1-x0,0,z1-z0);t=np.clip(((g.x-x0)*q[0]+(g.z-z0)*q[2])/(q@q),0,1);r=np.sqrt((g.x-x0-t*q[0])**2+(g.z-z0-t*q[2])**2);an=e*(1.15-.055*g.y);g.une(np.maximum(r-an,g.y-al(h,s))*.7,.5)
    for x,h in((-2.3,5.0),(2.4,4.7)):g.une(np.maximum(np.sqrt((g.x-x)**2+(g.z+.1)**2)-1.45*(1.12-.05*g.y),g.y-h-.3*np.sin(g.x*3))*.7,.5)
    for x,z in((-8.4,0),(8.4,0)):g.une(np.maximum(np.sqrt((g.x-x)**2+(g.z-z)**2)-2.0*(1.12-.04*g.y),g.y-5.0-.4*np.sin(g.z*2+x))*.7,.6)
    g.d=g.d+.035*n(g.x*2.2,g.z*2.2,g.y*2.2);F=[(*g.malla(7000,2,'adobe'),'adobe')]
    c=G((-10.4,-.5,-3.2),(10.4,1.1,10.6),.115);rg=np.random.default_rng(4)
    for x0,z0,x1,z1 in((-9.8,-2.0,-3.4,-1.45),(3.4,-1.45,9.8,-2.0),(-10.3,-1.5,-9.75,9.4),(10.3,-1.5,9.75,9.4)):
        L=math.hypot(x1-x0,z1-z0)
        for k in range(int(L/.62)):
            t=(k+.5)/int(L/.62);r=rg.uniform(.32,.55);c.une(c.eli((x0+(x1-x0)*t+rg.normal(0,.08),rg.uniform(.05,.42),z0+(z1-z0)*t+rg.normal(0,.12)),(r,r*rg.uniform(.7,1),r*rg.uniform(.7,1))),0)
    F.append((*c.malla(4200,1,'cimiento'),'piedraluz'));return F
def sombra(V,F,N,extra=None,n=40,al=.35): # cuánto cielo ve cada punto
    b=BVHTree.FromPolygons(V.tolist(),F.tolist());rg=np.random.default_rng(1);D=rg.normal(size=(n,3));D/=np.linalg.norm(D,axis=1,keepdims=True);R=float(np.ptp(V,0).max())*al;o=np.zeros(len(V))
    for i,(p,m) in enumerate(zip(V,N)):
        s=0;q=Vector(p+m*R*.012)
        for d in D:
            d=d if d@m>0 else -d;w=.35+.65*max(0,d[1]*.5+.5);h=b.ray_cast(q,Vector(d),R);s+=w*(1 if h[0] is None else min(1,(h[3]/R))**1.5)
        o[i]=s
    return o/np.percentile(o,96)
def normales(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for k in range(3):np.add.at(N,F[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);M={'redentor':redentor,'rey':rey,'retorno':retorno,'fuerte':fuerte};que=sys.argv[1:] or list(M)
    for k in que:
        P=[]
        for V,F,mt in M[k]():
            N=normales(V,F)
            if (np.einsum('ij,ij->i',np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),V[F[:,0]])).sum()<0:F=F[:,::-1].copy();N=-N
            P.append((V.astype('f'),F.astype('i'),N.astype('f'),sombra(V,F,N).clip(0,1).astype('f'),mt))
        np.savez(f'/tmp/lu/{k}.npz',n=len(P),**{f'{a}{i}':v for i,p in enumerate(P) for a,v in zip('VFNO',p[:4])},m=[p[4] for p in P])

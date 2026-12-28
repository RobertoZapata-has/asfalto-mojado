# El Km 0 de Mendoza: Edificio Gómez, Pasaje San Martín y peatonal Sarmiento, medidos sobre fotos.
# En los dos edificios la torre va en la esquina, del lado +x; el frente (z=0, mirando a -z) da a la avenida San Martín
import numpy as np,math
import edificios as E
from edificios import Obra,osc
def gira(o,fn,X,Z,cara='d'):# arma algo mirando a -z y lo planta mirando a +x ('d') o a -x ('i')
    t=Obra();fn(t);s=1 if cara=='d' else -1
    for (m,c),g in t.g.items():
        for V,N,F,O in zip(*g[:4]):
            f=F-F.min() if len(F) else F
            o.pone(np.c_[X-s*V[:,2],V[:,1],Z+s*V[:,0]],np.c_[-s*N[:,2],N[:,1],s*N[:,0]],f,c,m,O)
def vidriera(o,x,w,h=3.4,z=0.,marco='#2a2d30'):# local con vidrio de piso a techo, puerta al medio y banderola
    n=max(2,round(w/1.15));y=.12
    for i in range(n):a=x-w/2+w*i/n;o.quad((a,y,z-.02),(a+w/n,y,z-.02),(a+w/n,h,z-.02),(a,h,z-.02),(0,0,-1),'#101418','vidrio',.12+.25*E.rs.rand())
    for i in range(n+1):o.cj(x-w/2+w*i/n,y,z-.06,.07,h-y,.08,marco,sin='tab')
    for q in(.12,2.35,h-.07):o.cj(x,q,z-.06,w,.08,.09,marco,sin='tid')
    o.cj(x,-.2,z-.05,w,.36,.12,'#6f6b66',sin='tid').cj(x+w/n*.25,.95,z-.12,.05,.7,.05,'#d5d2c8',sin='t')
# ───────── Edificio Gómez ─────────
CL='#b3aea6';GR='#8d8578';P0=4.8;PI_=3.15;NP=10
def g_torre(o,w=14.):# pilares anchos a los lados, cinco paños de ventanas y cuatro costillas que siguen de largo hasta la corona
    H=P0+NP*PI_;a=w/2;pi=3.1;v=(w-2*pi)/5
    for l in(-1,1):o.cj(l*(a-pi/2),P0-.6,-.22,pi,H-P0+1.4,.62,CL)
    for k in range(NP):
        y=P0+k*PI_;o.cj(0,y-.55,.42,w-2*pi,1.45,.3,'#4a4642',sin='td')
        for i in range(5):
            x=-a+pi+v*(i+.5);r=E.rs.rand();o.quad((x-v/2,y+.9,.40),(x+v/2,y+.9,.40),(x+v/2,y+2.62,.40),(x-v/2,y+2.62,.40),(0,0,-1),'#101418','vidrio',r)
            for q in(-v/2+.24,0,v/2-.24):o.cj(x+q,y+.9,.36,.06,1.72,.07,'#2a2d30',sin='tab')
            o.cj(x,y+2.02,.36,v-.4,.06,.07,'#2a2d30',sin='tid')
            if E.rs.rand()<.24:o.split(x,y+.32,.24)
    for i in range(6):
        x=-a+pi+v*i
        if i in(0,5):continue
        o.cj(x,P0-.6,-.12,.40,H-P0+5.0,.95,CL)
        o.cj(x,H+4.4,.35,.36,2.2,1.5,CL,t=(1,.35))
        for q in range(4):o.cj(x,H+3.0+q*.42,-.66,.20,.22,.16,'#1d2023')
        o.barra((x,H+2.4,-.72),(x,H+8.6,-.72),.055,'#1d2023',5)
def g_ala(o,w,n=9):# bandas corridas de revoque grueso y ventanas hundidas, negras, con parasoles
    b='#6b6661'
    for k in range(n):
        y=P0+k*PI_;o.cj(0,y-.62,-.05,w,1.68,.7,osc(b,.92+.1*E.rs.rand()));nx=int(w/1.5)
        for i in range(nx):x0=-w/2+w*i/nx;x1=x0+w/nx;o.quad((x0,y+1.05,.62),(x1,y+1.05,.62),(x1,y+2.55,.62),(x0,y+2.55,.62),(0,0,-1),'#101418','vidrio',E.rs.rand());o.cj(x0,y+1.05,.57,.07,1.5,.08,'#1d2023',sin='tab')
        for q in(1.55,2.0):o.cj(0,y+q,.02,w-.3,.09,.12,'#2a2d30',sin='')
        for i in range(max(1,int(w/6))):
            if E.rs.rand()<.75:o.split(-w/2+1.2+E.rs.rand()*(w-2.4),y+1.06,.30)
    y=P0+n*PI_;o.cj(0,y-.62,-.05,w,2.0,.7,b)
def g_local(o,w,toldo=1):# planta baja: vidrieras, columnas y alero blanco corrido
    nx=max(1,round(w/3.4))
    for i in range(nx):x=-w/2+w*(i+.5)/nx;vidriera(o,x,w/nx-.35,3.3,.5)
    for i in range(nx+1):o.tb(-w/2+w*i/nx,-.3,.45,.24,3.7,'#6f6b66',n=10,mat='hormigon')
    o.cj(0,3.25,-.75,w+.2,1.0,2.4,'#e4e2da',sin='')
def gomez(o):
    H=P0+NP*PI_;g='#6b6661'
    # cuerpos: torre 14×14 en la esquina, ala corta a San Martín y ala larga a Garibaldi
    o.cj(6,-.5,7.2,13.0,H+.8,13.0,'#4a4642').cj(-7,-.5,10.0,12,P0+9*PI_+.9,18.4,g).cj(5.6,-.5,25,12.2,P0+9*PI_+.9,22,g)
    o.cj(-13.1,-.5,1.9,.4,P0+9*PI_+1.9,3.4,g).cj(5.6,-.5,36.1,14.0,P0+9*PI_+1.9,.5,g)
    t=Obra();g_torre(t);T=t
    def pega(fn,dx):
        q=Obra();fn(q)
        for (m,c),gg in q.g.items():
            for V,N,F,O in zip(*gg[:4]):o.pone(V+np.array((dx,0,0),'f'),N,F-F.min(),c,m,O)
    pega(g_torre,6);gira(o,g_torre,13,7);pega(lambda q:g_ala(q,12.2),-7.1);gira(o,lambda q:g_ala(q,22),12.6,25)
    pega(lambda q:g_local(q,26),0);gira(o,lambda q:g_local(q,36),13,18)
    # ochava de la torre arriba y remate de acero y vidrio
    o.cj(6,H+.3,7,13.4,.7,13.4,CL)
    o.cj(6,H+1,7,9.2,4.4,9.2,'#101418',mat='vidrio');
    for i in range(7):
        q=-4.6+9.2*i/6
        for z in(2.36,11.64):o.cj(6+q,H+1,z,.10,4.4,.10,'#2a2d30')
        for x in(1.36,10.64):o.cj(x,H+1,7+q,.10,4.4,.10,'#2a2d30')
    for y in(1.0,2.4,3.8):o.cj(6,H+y,7,9.36,.10,9.36,'#2a2d30',sin='')
    for a in(-1,1):# hombros curvos en las esquinas del remate
        for b in(-1,1):
            for k in range(6):
                e=k/6;o.cj(6+a*(5.9-1.5*e**2),H+1+k*.85,7+b*(5.9-1.5*e**2),1.3,.9,1.3,CL)
    o.cj(6,H+5.4,7,10.4,.55,10.4,CL).cj(6,H+5.95,7,6.4,2.1,6.4,CL)
    for l in(-1,1):
        o.cj(6+l*3.22,H+6.3,7,.05,1.2,5.0,'#101418',mat='vidrio').cj(6,H+6.3,7+l*3.22,5.0,1.2,.05,'#101418',mat='vidrio')
    o.cj(6,H+8.05,7,6.9,.3,6.9,CL).cj(6,H+8.35,7,4.4,1.9,4.4,'#a5a199',t=.45)
    y0=H+10.2;hA=19.;R=lambda y:.95-.55*(y-y0)/hA;C=lambda y,a,b:(6+a*R(y),y,7+b*R(y));n=15
    for i in range(n):# antena reticulada, roja y blanca
        a=y0+hA*i/n;b=a+hA/n;c='#a2402c' if (i//3)%2==0 else '#e4e2da'
        for u,v in((-1,-1),(1,-1),(1,1),(-1,1)):o.barra(C(a,u,v),C(b,u,v),.07,c,4)
        for (u,v),(p,q) in zip(((-1,-1),(1,-1),(1,1),(-1,1)),((1,-1),(1,1),(-1,1),(-1,-1))):o.barra(C(a,u,v),C(b,p,q),.04,c,3).barra(C(b,u,v),C(b,p,q),.04,c,3)
    for u,v in((-1,-1),(1,-1),(1,1),(-1,1)):# brazos inclinados con tensores
        e=(6+u*4.6,y0+1.9,7+v*4.6);o.barra((6+u*.8,y0+.3,7+v*.8),e,.12,'#1d2023',5).barra(e,C(y0+9,u,v),.022,'#3a3d40',3).barra(e,(6+u*4.4,H+5.9,7+v*4.4),.022,'#3a3d40',3)
        o.barra(e,(6-v*4.6,y0+1.9,7+u*4.6),.022,'#3a3d40',3)
    o.baranda((-13,P0+9*PI_+1.4,1),(-1.2,P0+9*PI_+1.4,1),1.0,1.6).tb(-8,P0+9*PI_+.4,10,1.2,2.2,'#e4e2da',n=14).cj(5,P0+9*PI_+.4,29,5,3,6,g)
    gira(o,lambda q:[q.vano(x,P0+.9+k*PI_,-.02,1.2,1.4,simple=1) for x in(-4.5,4.5) for k in range(9)],-13.3,10,'i')
    # Garibaldi: la calle de al lado
    o.cj(19.5,-.4,17,12.4,.45,40,'#3a3d40',mat='hormigon',sin='');[o.cj(19.5,.055,-1+k*4.2,.16,.012,2.0,'#e4e2da',sin='',mat='lisa') for k in range(9)]
    for k in range(7):o.cj(14.5+k*1.65,.055,-1.6,.8,.014,2.6,'#e4e2da',sin='',mat='lisa')
# ───────── Pasaje San Martín ─────────
B='#938778';B2='#83776a';PZ='#56655f'
def columna(o,x,y,z,h,r=.26):o.cj(x,y,z,r*2.7,.35,r*2.7,B).tb(x,y+.35,z,r,h-.9,B,n=12,t=.86,tapa=False).cj(x,y+h-.55,z,r*2.4,.25,r*2.4,B,t=1.25).cj(x,y+h-.3,z,r*3.1,.3,r*3.1,B)
def p_balcon(o,x,y,w):
    o.cj(x,y-.3,-.42,w,.3,1.0,B,sin='')
    for l in(-1,1):o.cj(x+l*(w/2-.3),y-.85,-.28,.22,.55,.6,B2,t=(1,1))
    o.balaustrada(x-w/2+.12,x+w/2-.12,y,-.78,B,.9,.30)
def p_cuerpo(o,w,nb,front=0):# planta baja con locales, entrepiso, dos pisos altos con pilastras, cornisa y mansarda de pizarra
    v=w/nb
    for i in range(nb):
        x=-w/2+v*(i+.5);vidriera(o,x,v-.9,3.7,-.02);o.cj(x,3.7,-.35,v-.7,.95,.55,['#24333a','#7d2a22','#2f4a3c','#3a3d40'][(i*7+front)%4],mat='lisa',sin='')
        o.vano(x,5.15,-.02,v*.52,1.7,marco=B)
        if i%2==0:p_balcon(o,x,7.75,v*.78)
        o.vano(x,7.85,-.02,v*.46,2.7,arco=0,marco=B).vano(x,11.75,-.02,v*.42,2.2,marco=B)
        o.cj(x,11.0,-.12,v*.5,.35,.25,B2)
        # buhardilla
        o.cj(x,15.4,.75,1.7,2.1,1.6,B).vano(x,15.6,-.08,1.0,1.5,arco=1,marco=B,simple=1).tb(x,17.4,.75,.0,.0,B) if 0 else o.cj(x,15.5,.9,1.7,1.9,1.7,B).cj(x,17.4,.8,2.1,.5,2.0,B,t=(.15,1)).vano(x,15.75,.04,.95,1.4,arco=1,marco=B,simple=1)
    for i in range(nb+1):
        x=-w/2+v*i;x+=.35 if i==0 else -.35 if i==nb else 0;o.cj(x,-.3,-.12,.8,5.0,.5,B2).cj(x,7.4,-.14,.62,6.6,.42,B,sin='t').cj(x,14.0,-.2,.95,.45,.6,B);o.cj(x,13.4,-.24,.8,.6,.5,B2,t=1)
    o.cj(0,4.75,-.18,w,.32,.6,B).cj(0,7.0,-.22,w,.4,.7,B)
    for i in range(3):o.cj(0,14.45+i*.24,-.15-i*.16,w+.0,.25,.6+i*.32,B if i%2 else B2,sin='')
    o.dentiles(-w/2,w/2,14.2,-.30,B2,.62,.26,.24,.3)
    m=18
    for i in range(m):# pizarra: hiladas
        y0=15.15+i*.21;z0=.35+i*.085;o.quad((-w/2,y0,z0),(w/2,y0,z0),(w/2,y0+.21,z0+.05),(-w/2,y0+.21,z0+.05),(0,.25,-1),osc(PZ,.88+.24*(i%2)),'chapa')
    o.cj(0,18.9,2.1,w,.3,.7,B2)
def p_fronton(o,w=10.):# el cuerpo con frontón al lado de la torre: columnas altas y balcones redondos
    o.cj(0,-.3,.5,w,18.5,1.6,B);v=w/3
    for i in range(3):
        x=(i-1)*v;vidriera(o,x,v-.7,3.7,-.33);o.vano(x,5.15,-.33,1.5,1.7,marco=B).vano(x,8.0,-.33,1.5,2.5,marco=B).vano(x,11.9,-.33,1.5,2.0,marco=B).vano(x,15.1,-.33,1.4,2.3,arco=1,marco=B)
        for y in(7.9,14.9):# balcón curvo
            for k in range(6):a=math.pi*(k+.5)/6;o.tb(x-math.cos(a)*1.05,y,-.33-math.sin(a)*.8,.075,.8,B,n=6,t=1.0)
            o.tb(x,y-.28,-.33,1.2,.28,B,n=16).tb(x,y+.8,-.33,1.14,.12,B,n=16)
    for i in range(4):x=-w/2+.45+(w-.9)*i/3;o.cj(x,7.3,-.45,.62,10.2,.5,B,sin='t').cj(x,17.3,-.5,.9,.5,.65,B)
    o.cj(0,4.75,-.5,w,.32,.7,B).cj(0,7.0,-.5,w,.4,.8,B).cj(0,17.8,-.35,w+.7,.7,1.5,B2)
    P=[(-w/2-.4,18.5),(w/2+.4,18.5),(0,21.4)]
    for z,n in((-.7,-1),):o.quad((P[0][0],18.5,-.35),(P[1][0],18.5,-.35),(0,21.4,-.35),(0,21.4,-.35),(0,0,-1),B)
    for l in(-1,1):
        a=np.array((l*(w/2+.6),18.35,0.));b=np.array((0,21.6,0.))
        for z0,z1,h in((-1.15,3.,.42),(-.9,3.,.2)):o.quad((a[0],a[1]+h,z0),(b[0],b[1]+h,z0),(b[0],b[1]+h,z1),(a[0],a[1]+h,z1),(l*.4,1,0),B2);o.quad((a[0],a[1],z0),(b[0],b[1],z0),(b[0],b[1]+h,z0),(a[0],a[1]+h,z0),(0,0,-1),B);o.quad((a[0],a[1],z0),(b[0],b[1],z0),(b[0],b[1],-.35),(a[0],a[1],-.35),(0,-1,0),B2)
def p_torre(o,w=14.):
    v=w/4
    for i in range(4):
        x=-w/2+v*(i+.5);vidriera(o,x,v-.8,3.7,-.02);o.vano(x,5.15,-.02,1.5,1.7,marco=B)
        for y,h in((7.9,2.5),(11.5,2.3),(15.0,2.3),(18.5,2.2)):o.vano(x,y,-.02,1.35,h,marco=B)
        o.vano(x,22.3,.32,1.7,2.4,marco=B,simple=1)# galería de columnas bajo el alero
        if i in(1,2):p_balcon(o,x,7.8,2.6)
        for y in(10.75,14.25,17.75):o.cj(x,y,-.10,1.9,.45,.2,B2)
    for i in range(5):
        x=-w/2+v*i;x+=.5 if i==0 else -.5 if i==4 else 0
        if i in(0,4):
            for k in range(26):o.cj(x,-.3+k*.84,-.16,1.15-.25*(k%2),.80,.46,B if k%2 else B2,sin='')
        else:o.cj(x,7.4,-.14,.62,13.6,.42,B,sin='t')
        columna(o,x,21.7,-.05,3.3)
        columna(o,x+(v/2 if i<4 else 0),21.7,-.05,3.3,.0001) if 0 else None
    o.cj(0,4.75,-.18,w,.32,.6,B).cj(0,7.0,-.22,w,.4,.7,B).cj(0,21.2,-.25,w+.3,.5,.8,B2)
    for i in range(int(w/.9)):o.cj(-w/2+.9*(i+.5),25.35,-.75,.24,.5,1.5,B2,t=(1,.6))# ménsulas del alero
    # segundo cuerpo, más angosto
    u=11.;v=u/5
    for i in range(5):
        x=-u/2+v*(i+.5);o.vano(x,27.6,1.48,1.0,1.7,marco=B,simple=1).vano(x,30.3,1.48,1.0,2.0,marco=B,simple=1)
    for i in range(6):x=-u/2+v*i;x+=.3 if i==0 else -.3 if i==5 else 0;o.cj(x,26.6,1.38,.5,6.4,.4,B,sin='t')
    for x in(-2.9,0,2.9):# ojos de buey de la cúpula
        y=35.0;z=2.05
        for k in range(12):a=k/12*6.283;b=(k+1)/12*6.283;o.barra((x+math.cos(a)*.62,y+math.sin(a)*.85,z),(x+math.cos(b)*.62,y+math.sin(b)*.85,z),.17,B,6)
        for k in range(12):a=k/12*6.283;b=(k+1)/12*6.283;o.quad((x,y,z),(x+math.cos(a)*.6,y+math.sin(a)*.83,z),(x+math.cos(b)*.6,y+math.sin(b)*.83,z),(x,y,z),(0,0,-1),'#101418','vidrio',.5)
        o.cj(x,y-1.0,z+1.0,1.5,1.9,1.9,B2,t=(.8,1))
def pega(o,fn,dx,dz=0):
    q=Obra();fn(q)
    for (m,c),gg in q.g.items():
        for V,N,F,O in zip(*gg[:4]):o.pone(V+np.array((dx,0,dz),'f'),N,F-F.min(),c,m,O)
XT=1.5 # centro de la torre; peatonal de 8.5 a 23.5
def pasaje(o):
    zt=7.
    o.cj(XT,-.5,7,14,26.0,14,B).cj(-19.2,-.5,7.6,27.6,15.6,15,B).cj(1.2,-.5,29,14,15.6,30,B)
    o.cj(-19.0,15,9,27.0,3.9,12,B,techo='#5d5f60').cj(.6,15,30,11,3.9,28,B,techo='#5d5f60')
    gira(o,lambda q:[q.vano(x,y,-.02,1.1,1.3,simple=1) for x in(-5,5) for y in(4.6,16.4)],-33.02,8,'i');gira(o,lambda q:[q.vano(x,5.4+k*3,-.02,1.0,1.2,simple=1) for x in(-17,-6,6,17) for k in range(6)],34.42,23)
    pega(o,p_torre,XT);gira(o,p_torre,XT+7,7);gira(o,p_torre,XT-7,7,'i')
    pega(o,lambda q:p_cuerpo(q,27.4,7),-19.2);gira(o,lambda q:p_fronton(q,10),XT+6.9,19.2);gira(o,lambda q:p_cuerpo(q,20.,5,3),XT+6.9,34.2)
    # alero grande, segundo cuerpo, cornisa, cúpula acampanada de pizarra y linterna
    for i in range(3):o.cj(XT,25.5+i*.28,7,15.6+i*.6,.29,15.6+i*.6,B2 if i%2 else B,sin='b')
    o.cj(XT,26.3,7,11,6.6,11,B)
    for i in range(3):o.cj(XT,32.8+i*.26,7,11.6+i*.55,.27,11.6+i*.55,B2 if i%2 else B,sin='b')
    A=[(33.6,5.75),(34.3,5.62),(35.0,5.42),(35.7,5.15),(36.4,4.75),(37.0,4.25),(37.6,3.6),(38.1,2.9)]
    for (y0,r0),(y1,r1) in zip(A,A[1:]):
        for k in range(3):e=k/3;f=(k+1)/3;a=r0+(r1-r0)*e;b=r0+(r1-r0)*f;o.cj(XT,y0+(y1-y0)*e,7,2*a,(y1-y0)/3,2*a,osc(PZ,.9+.2*(k%2)),t=b/a,mat='chapa')
    for l in(-1,1):
        for q in(-1,1):
            for (y0,r0),(y1,r1) in zip(A,A[1:]):o.barra((XT+l*r0,y0,7+q*r0),(XT+l*r1,y1,7+q*r1),.17,osc(PZ,.8),6)
    o.cj(XT,38.1,7,6.6,.4,6.6,B2).cj(XT,38.5,7,4.4,1.7,4.4,B)
    for l in(-1,1):
        for q in(-1.2,0,1.2):o.cj(XT+q,38.7,7+l*2.22,.6,1.2,.06,'#101418',mat='vidrio').cj(XT+l*2.22,38.7,7+q,.06,1.2,.6,'#101418',mat='vidrio')
        o.tb(XT+l*2.7,38.5,7-2.7,.3,.9,B2,n=8,t=.4).tb(XT+l*2.7,38.5,7+2.7,.3,.9,B2,n=8,t=.4)
    o.cj(XT,40.2,7,5.0,.3,5.0,B2).cj(XT,40.5,7,4.2,1.1,4.2,PZ,t=.35,mat='chapa').barra((XT,41.5,7),(XT,45.5,7),.05,'#d5d2c8',5)
    # entrada de la galería por San Martín: arco alto con vitral
    pega(o,lambda q:q.cj(0,0,-.35,6.2,7.0,.9,B2).vano(0,.72,-.82,4.2,5.6,arco=1,marco=B2).cj(0,-.2,-.95,4.6,.9,.5,B2),-19.2)
    # vecino del otro lado de la peatonal
    v='#9b9284';o.cj(29,-.5,23,10.8,24,46,v);
    def vec(q,w,n):
        for i in range(n):
            x=-w/2+w*(i+.5)/n;vidriera(q,x,w/n-.7,3.5,-.02);q.cj(x,3.5,-.3,w/n-.4,.9,.6,['#7d2a22','#24333a','#a9713f'][i%3],mat='lisa',sin='')
            for k in range(6):q.vano(x,5.4+k*3.0,-.02,w/n*.56,1.7,simple=1);q.cj(x,5.1+k*3,-.4,w/n*.7,.14,.9,v,sin='').baranda((x-w/n*.33,5.24+k*3,-.8),(x+w/n*.33,5.24+k*3,-.8),.85,.5,'#3a3d40',.02)
        q.cj(0,23.3,-.2,w+.2,.5,.9,osc(v,.85),sin='')
    pega(o,lambda q:vec(q,10.8,3),29);gira(o,lambda q:vec(q,46,11),23.6,23,'i')
# ───────── Peatonal Sarmiento ─────────
def persona(o,x,z,a,c,p='#24333a'):
    s,k=math.sin(a),math.cos(a);h=.92+E.rs.rand()*.14
    for l in(-1,1):o.barra((x+k*.09*l+s*.13*l,.05,z-s*.09*l+k*.13*l),(x+k*.09*l,.86*h,z-s*.09*l),.085,p,5)
    o.cj(x,.80*h,z,.29,.64*h,.19,c,r=a,t=(1.28,1.05),mat='lisa')
    for l in(-1,1):o.barra((x+k*.21*l,1.40*h,z-s*.21*l),(x+k*.25*l+s*.12*l,.84*h,z-s*.25*l+k*.12*l),.043,c,4,mat='lisa')
    o.tb(x,1.43*h,z,.06,.1,'#b98f63',n=6,mat='lisa').cup(x,1.62*h,z,.12,'#3e2c20',n=8,m=3,mat='lisa').tb(x,1.50*h,z,.115,.13,'#b98f63',n=8,mat='lisa')
def sombrilla(o,x,z,c,r=1.45):
    o.tb(x,.05,z,.04,2.6,'#e4e2da',n=6);n=8
    for i in range(n):
        A,Bq=i/n*6.283,(i+1)/n*6.283;p=(x,2.75,z);a=(x+math.cos(A)*r,2.18,z+math.sin(A)*r);b=(x+math.cos(Bq)*r,2.18,z+math.sin(Bq)*r);q=(math.cos((A+Bq)/2),1.4,math.sin((A+Bq)/2))
        o.quad(p,a,b,p,q,c,'lisa');o.quad(a,b,(b[0],1.98,b[2]),(a[0],1.98,a[2]),(q[0],0,q[2]),osc(c,.85),'lisa');o.quad(*[(k[0],k[1]-.05,k[2]) for k in(p,a,b,p)],(0,-1,0),osc(c,.5),'lisa')
    o.tb(x,.70,z,.45,.05,'#7a4a26',n=10)
    for A in(.4,1.97,3.54,5.11):
        u,v=x+math.cos(A)*.82,z+math.sin(A)*.82;o.cj(u,.42,v,.40,.05,.40,c,r=-A,mat='lisa',sin='').cj(u+math.cos(A)*.2,.47,v+math.sin(A)*.2,.05,.45,.40,c,r=-A,mat='lisa')
        for d in(-1,1):o.barra((u-math.sin(A)*.17*d,.05,v+math.cos(A)*.17*d),(u-math.sin(A)*.17*d,.42,v+math.cos(A)*.17*d),.02,'#2a2d30',3)
def globo(o,x,z):
    o.barra((x,0,z),(x,3.5,z),.06,'#8d9496',6).barra((x-.5,3.3,z),(x+.5,3.3,z),.04,'#8d9496',4)
    for dx,y in((-.5,3.35),(.5,3.35),(0,3.6)):o.tb(x+dx,y,z,.05,.1,'#8d9496',n=6);[o.cup(x+dx,y+.33,z,.24,'#f0d9a0',n=10,k=s,m=4,mat='luz') for s in(1,-1)]
def peatonal(o):
    C=16.;g='#88838b';w='#ffffff'
    [o.quad((C-7.6+a*1.9,.14,-3+b*2.05),(C-5.7+a*1.9,.14,-3+b*2.05),(C-5.7+a*1.9,.14,-.95+b*2.05),(C-7.6+a*1.9,.14,-.95+b*2.05),(0,1,0),g,'piedra') for a in range(8) for b in range(24)]
    fr=lambda a,b,e=.32:o.quad(*[(p[0]+s*n[0],.165,p[1]+s*n[1]) for d in[np.array(b)-np.array(a)] for n in[np.array((-d[1],d[0]))/np.linalg.norm(d)*e/2] for p,s in((a,1),(b,1),(b,-1),(a,-1))],(0,1,0),w,'revoque')
    for z in np.arange(-1,46,3.1):fr((C-7.5,z),(C+7.5,z),.26)
    for k,z in enumerate(np.arange(-1,45,3.1)):
        for x in((-5,-1.2,3.2) if k%2 else (-3.2,1.2,5)):fr((C+x,z),(C+x+(.9 if k%4<2 else -.9),z+3.1),.26)
    # fuente redonda de granito
    z=6.;o.tb(C,0,z,2.75,.62,'#6f6b66',n=30,tapa=False,mat='hormigon').tb(C,0,z,2.35,.62,'#e0d3ae',n=30,tapa=False,mat='lisa')
    for i in range(30):
        a,b=i/30*6.283,(i+1)/30*6.283;q=lambda t,r,y:(C+math.cos(t)*r,y,z+math.sin(t)*r)
        o.quad(q(a,2.3,.62),q(b,2.3,.62),q(b,2.85,.62),q(a,2.85,.62),(0,1,0),'#8d8f91','hormigon').quad(q(a,2.32,.62),q(b,2.32,.62),q(b,2.32,.2),q(a,2.32,.2),(-math.cos(a),0,-math.sin(a)),'#e0d3ae','lisa').quad((C,.42,z),q(a,2.32,.42),q(b,2.32,.42),(C,.42,z),(0,1,0),'#9fc4cc','lisa')
    for i in range(16):# chorros
        a=i/16*6.283;L=[(C+math.cos(a)*(.1+.95*t),.42+3.4*t-3.1*t*t*1.08,z+math.sin(a)*(.1+.95*t)) for t in np.linspace(0,1,6)]
        for u,v in zip(L,L[1:]):o.barra(u,v,.05,'#eef6f7',4,mat='lisa')
    o.tb(C,.42,z,.22,1.5,'#eef6f7',n=8,t=.3,mat='lisa')
    # pérgola: cuatro columnas rojas, tarima de piedra y techo de enredadera
    z=25.;R='#9c1f2a'
    o.cj(C,0,z,8.4,.28,8.4,'#d9cfb2',mat='piedra').cj(C,.28,z,7.6,.26,7.6,'#d9cfb2',techo='#9a959b',mat='piedra')
    for a in(-1,1):
        for b in(-1,1):o.tb(C+a*3.7,.05,z+b*3.7,.24,3.5,R,n=14,mat='lisa')
        o.cj(C+a*3.7,3.4,z,.22,.36,8.4,'#6f6b66').cj(C,3.4,z+a*3.7,8.4,.36,.22,'#6f6b66')
    for i in range(9):
        q=-3.6+.9*i;o.barra((C+q,3.75,z-4.2),(C+q*.25,5.2,z),.06,'#6f6b66',4).barra((C+q,3.75,z+4.2),(C+q*.25,5.2,z),.06,'#6f6b66',4)
    for a,b,c,d in((-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)):
        for k in range(5):
            f=lambda e,u,v:(C+u*4.5*(1-e*.96),3.85+1.45*e**.8,z+v*4.5*(1-e*.96));o.quad(f(k/5,a,b),f(k/5,c,d),f((k+1)/5,c,d),f((k+1)/5,a,b),((a+c)/2,1.5,(b+d)/2),osc('#5f7f2c',.8+.3*(k%2)),'lisa')
    for i in range(900):
        a,b=E.rs.rand()*2-1,E.rs.rand()*2-1;m=max(abs(a),abs(b));y=5.45-1.65*m**1.2+E.rs.rand()*.35-(.7*E.rs.rand() if m>.9 else 0);x,zz=C+a*4.7,z+b*4.7;t=E.rs.rand()*6.28;e=.22+E.rs.rand()*.16
        u=np.array((math.cos(t),E.rs.rand()*.6-.3,math.sin(t)))*e;v=np.array((-math.sin(t),E.rs.rand()*.6-.3,math.cos(t)))*e*.8;p=np.array((x,y,zz));o.quad(p-u,p+v*.8,p+u,p-v*.8,(a*.6,1,b*.6),osc('#86a83a',.62+E.rs.rand()*.6),'lisa')
    # canteros, bares, faroles y gente
    for z in(14.5,36.5):
        o.cj(C,0,z,3.4,.55,3.4,'#8a2f1e',techo='#5a4632',mat='ladrillo').cj(C,.55,z,3.0,.55,3.0,'#4f7a34',mat='lisa',t=.92)
    for k,z in enumerate((2.2,5.4,8.6,17.5,20.7,30.6,33.8,37.0,40.2)):sombrilla(o,10.6,z,'#c4202c' if k<5 else '#e4e2da')
    for k,z in enumerate((9.5,12.7,18.0,21.2,31.0,34.2,38.6)):sombrilla(o,21.5,z,'#24282c' if k<3 else '#d98a1c' if k<5 else '#c4202c')
    for z in(1.0,12.5,19.5,31.5,41.5):globo(o,13.0,z);globo(o,19.2,z+1.5)
    G=['#c8402c','#e9c23a','#f4f1ea','#1f5a86','#3e5a45','#8a5a9c','#d5d2c8','#24333a']
    for k in range(30):
        x=C+(E.rs.rand()-.5)*9;z=-1+E.rs.rand()*44
        if math.hypot(x-C,z-6)<3.4 or abs(x-C)<4.7 and abs(z-25)<4.9 or min(abs(z-14.5),abs(z-36.5))<2.4 and abs(x-C)<2.4:continue
        persona(o,x,z,(0 if E.rs.rand()<.5 else math.pi)+E.rs.rand()*.8-.4,G[k%8],['#24333a','#3e2c20','#1f3a5a'][k%3])
    # bolardos en la boca y fondo de la cuadra
    for i in range(6):o.tb(C-6.3+i*2.52,0,-2.4,.14,.62,'#2a2d30',n=8).cup(C-6.3+i*2.52,.62,-2.4,.14,'#2a2d30',n=8,m=3)

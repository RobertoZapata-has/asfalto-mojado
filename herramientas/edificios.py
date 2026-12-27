# Edificios de cada departamento, rearmados con detalle: toma las medidas de planos_edificios (plano_edificios.mjs) y le pone
# marcos, vidrios, puertas de tablas, cornisas, zócalos, tejas, barandas y la sombra de los rincones horneada. x a lo largo de la calle, y arriba, -z al frente
import numpy as np,json,math,sys,struct,os
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
MAT={}
for k,l in dict(ladrillo='a4603f 9c5538 a85b3a',teja='7d3b26 8a4229 a4553a c0603a',piedra='d9ae8a cfa07c b39378 e0bd9c a99d88 8c816e 8d8578 a59c8c c9c5bb',chapa='b9bec0 9fa5a8 c3c8c9 b4babb 8d9496 4d5358 5e6469 5f7a3e 557036 a2402c 2d6f9a 5d5f60 b5301f',hormigon='b3b1a8 a8a69c 8f8d85 8f8b82 9a958a',adobe='b98f63 a37a50',madera='7a4a26 a9713f 7d4a34 6a4a30 3e2c20',panel='d9d4c4 c4c0b0 b2b0a3 e6e1d2 eceae2 f2f0e8 e4e2da cfcabd d8d3c6',lisa='2a2d30 3a3d40 c9a24a 1d2023').items():
    for c in l.split():MAT['#'+c]=k
rs=np.random.RandomState(5)
def osc(c,f):r=[int(c[i:i+2],16) for i in(1,3,5)];return '#'+''.join('%02x'%int(min(255,max(0,v*f))) for v in r)
class Obra:
    def __init__(s):s.g={};s.nv=0;s.simple=0
    def pone(s,V,N,F,col,mat=None,o=None):
        k=(mat or MAT.get(col) or 'revoque',col);g=s.g.setdefault(k,[[],[],[],[],0]);g[0].append(np.asarray(V,'f').reshape(-1,3));g[1].append(np.asarray(N,'f').reshape(-1,3));g[2].append(np.asarray(F,'i').reshape(-1,3)+g[4]);g[3].append(np.full(len(g[0][-1]),-1. if o is None else o,'f'));g[4]+=len(g[0][-1])
    def quad(s,a,b,c,d,n,col,mat=None,o=None):
        P=np.array([a,b,c,d],'f');q=np.cross(P[1]-P[0],P[2]-P[0]);l=np.linalg.norm(q)
        if l<1e-6:q=np.cross(P[2]-P[0],P[3]-P[0]);l=np.linalg.norm(q)
        if l<1e-6:return s
        q/=l
        if q@np.asarray(n,'f')<0:q=-q;P=P[::-1]
        tri=[[0,1,2]] if np.allclose(P[3],P[0]) or np.allclose(P[3],P[2]) else [[0,1,2],[0,2,3]];s.pone(P,[q]*4,tri,col,mat,o);return s
    def cj(s,x,y,z,w,h,d,col,t=1,r=0,techo=None,mat=None,sin=''):# caja con base en y, centro en x,z
        tx,tz=(t if isinstance(t,(list,tuple)) else (t,t));cr,sr=math.cos(r),math.sin(r)
        P=lambda u,v,k:(x+u*w/2*(tx if k else 1)*cr+v*d/2*(tz if k else 1)*sr,y+k*h,z-u*w/2*(tx if k else 1)*sr+v*d/2*(tz if k else 1)*cr)
        for nm,a,b,n in(('f',(-1,-1),(1,-1),(0,-1)),('d',(1,-1),(1,1),(1,0)),('t',(1,1),(-1,1),(0,1)),('i',(-1,1),(-1,-1),(-1,0))):
            if nm in sin:continue
            s.quad(P(*a,0),P(*b,0),P(*b,1),P(*a,1),(n[0]*cr+n[1]*sr,.01,-n[0]*sr+n[1]*cr),col,mat)
        if 'a' not in sin and (tx>.02 or tz>.02):s.quad(P(-1,-1,1),P(1,-1,1),P(1,1,1),P(-1,1,1),(0,1,0),techo or col,mat)
        if 'b' in sin:s.quad(P(-1,-1,0),P(1,-1,0),P(1,1,0),P(-1,1,0),(0,-1,0),col,mat)
        return s
    def barra(s,a,b,r,col,n=5,mat=None,cap=False):# caño entre dos puntos
        a,b=np.array(a,'f'),np.array(b,'f');v=b-a;L=np.linalg.norm(v)
        if L<1e-5:return s
        v/=L;u=np.cross(v,(0,1,0) if abs(v[1])<.9 else (1,0,0));u/=np.linalg.norm(u);w=np.cross(v,u);q=np.arange(n+1)/n*2*math.pi;D=np.cos(q)[:,None]*u+np.sin(q)[:,None]*w
        s.pone(np.r_[a+D*r,b+D*r],np.r_[D,D],[[i,i+1,i+n+2] for i in range(n)]+[[i,i+n+2,i+n+1] for i in range(n)],col,mat)
        if cap:
            for p,e in((a,-1),(b,1)):s.pone(np.r_[p+D[:-1]*r],np.tile(v*e,(n,1)),[[0,i,i+1] if e>0 else [0,i+1,i] for i in range(1,n-1)],col,mat)
        return s
    def tb(s,x,y,z,r,h,col,n=16,t=1,techo=None,g=0,mat=None,liso=True,tapa=True):# cilindro o cono parado
        q=(np.arange(n+1)+g)/n*2*math.pi;D=np.c_[np.cos(q),np.zeros(n+1),np.sin(q)];c=np.array((x,y,z),'f');e=np.array((0,h,0),'f');sl=r*(1-t)/max(h,1e-4);N=D+np.array((0,sl,0));N/=np.linalg.norm(N,axis=1,keepdims=True)
        if n<=8:liso=False
        if liso:s.pone(np.r_[c+D*r,c+e+D*r*t],np.r_[N,N],[[i,i+n+1,i+n+2] for i in range(n)]+[[i,i+n+2,i+1] for i in range(n)],col,mat)
        else:
            for i in range(n):s.quad(c+D[i]*r,c+D[i+1]*r,c+e+D[i+1]*r*t,c+e+D[i]*r*t,D[i]+D[i+1]+(0,.01,0),col,mat)
        if t>.02 and tapa:s.pone(c+e+D[:-1]*r*t,np.tile((0,1,0),(n,1)),[[0,i+1,i] for i in range(1,n-1)],techo or col,mat)
        return s
    def cup(s,x,y,z,r,col,n=18,k=1,m=7,mat=None):
        A=np.linspace(0,math.pi/2,m+1);q=np.arange(n+1)/n*2*math.pi;V=np.array([(x+math.cos(a)*r*math.cos(b),y+math.sin(a)*r*k,z+math.cos(a)*r*math.sin(b)) for a in A for b in q]);N=V-(x,y,z);N[:,1]/=k*k;N/=np.linalg.norm(N,axis=1,keepdims=True)
        s.pone(V,N,[f for j in range(m) for i in range(n) for a in[j*(n+1)+i] for f in([a,a+n+1,a+n+2],[a,a+n+2,a+1])],col,mat);return s
    # ── piezas con detalle ──
    def techumbre(s,a,b,c,d,n,col,paso=.62):# faldón con tejas o chapa acanalada: ondas que bajan por la pendiente
        P=np.array([a,b,c,d],'f');n=np.asarray(n,'f');q=np.cross(P[1]-P[0],P[2]-P[0]);q/=np.linalg.norm(q);q*=1 if q@n>0 else -1;h=np.cross(q,(0,1,0));h/=np.linalg.norm(h);v=np.cross(h,q);U=(P-P[0])@h;W=(P-P[0])@v
        if v[1]<0:v=-v;W=-W
        u0,u1,w0,w1=U.min(),U.max(),W.min(),W.max();N=max(4,int((u1-u0)/paso));teja=MAT.get(col)=='teja' or col in('#a98f68',);R=.13 if teja else .055;fil=max(1,int((w1-w0)/2.6)) if teja else 1;Q=lambda u,w,al:P[0]+h*u+v*w+q*al
        for f in range(fil):
            wa,wb=w0+(w1-w0)*f/fil-(.10 if teja and f else 0),w0+(w1-w0)*(f+1)/fil;y0,y1=(.05,0.) if teja else (.02,.02)
            for i in range(N):
                ua,ub=u0+(u1-u0)*i/N,u0+(u1-u0)*(i+1)/N;m=(ub-ua);pr=[(0,0,-.5),(.25,R*.85,-.75),(.5,R,0),(.75,R*.85,.75),(1,0,.5)] if teja else [(0,0,0),(.3,0,0),(.42,R*2,0),(.58,R*2,0),(.7,0,0),(1,0,0)]
                V=[];NN=[]
                for e,al,k in pr:
                    nn=q+h*k*.9;nn=nn/np.linalg.norm(nn)
                    for w,yy in((wa,y0),(wb,y1)):V.append(Q(ua+m*e,w,al+yy));NN.append(nn)
                F=[]
                for j in range(len(pr)-1):F+=[[2*j,2*j+2,2*j+3],[2*j,2*j+3,2*j+1]]
                A,B_,C=[np.array(V[k]) for k in F[0]]
                if np.cross(B_-A,C-A)@q<0:F=[x[::-1] for x in F]
                s.pone(V,NN,F,col)
        return s
    def vano(s,x,y,z,w,h,arco=0,osc_=0,est=0,marco='#dcd2bd',carp=None,simple=0):
        r=w/2;b=h-r if arco else h;puerta=y<.7 and h>=w*.8 and 1.2<w<7;s.nv+=1;o=rs.rand();o=.95 if osc_ and rs.rand()<.7 else o;mc=carp or ('#6a4a30' if est==1 or puerta else '#3a3d40' if est==2 else '#e6e1d2')
        f=lambda a,c,d,e,p,col,mat=None,oo=None:s.quad((a,c,z-p),(d,c,z-p),(d,e,z-p),(a,e,z-p),(0,0,-1),col,mat,oo)
        def perfil(k,p,col,cx=1.):# contorno (jambas + arco) de ancho k que sobresale p
            for l in(-1,1):s.cj(x+l*(r+k/2),y,z-p/2,k,b,p,col,sin='t')
            if arco:
                m=max(8,int(w*3))
                for i in range(m):
                    A,C=i/m*math.pi,(i+1)/m*math.pi;I=lambda q,R,pp:(x+math.cos(q)*R,y+b+math.sin(q)*R,z-pp);s.quad(I(A,r,p),I(C,r,p),I(C,r+k,p),I(A,r+k,p),(0,0,-1),col);s.quad(I(A,r,0),I(C,r,0),I(C,r,p),I(A,r,p),(-math.cos((A+C)/2),-math.sin((A+C)/2),0),col);s.quad(I(A,r+k,0),I(C,r+k,0),I(C,r+k,p),I(A,r+k,p),(math.cos((A+C)/2),math.sin((A+C)/2),0),col)
            else:s.cj(x,y+h,z-p/2,w+2*k,k*1.1,p,col,sin='tb')
        if not simple:perfil(.17 if w<4 else .13,.24,marco)
        if arco and not simple:s.cj(x,y+h-.04,z-.17,.30,.42,.34,marco,t=(1.25,1),sin='tb')
        if puerta:# hojas de tablas con travesaños, y banderola si es arco
            nh=2 if w>1.7 else 1;hh=b if arco else h
            for j in range(nh):
                a=x-r+w*j/nh;c=a+w/nh;nt=max(2,int((c-a)/.34))
                for q in range(nt):e=(c-a-.06)/nt;s.cj(a+.03+e*(q+.5),y+.03,z-.03,e*.90,hh-.06,.06,osc(mc,.85+.25*rs.rand()),sin='ta',mat='madera')
                for v in(.16,.5,.84):s.cj((a+c)/2,y+hh*v-.09,z-.065,c-a-.08,.18,.05,osc(mc,.72),sin='tb',mat='madera')
                s.cj(c-.18 if j==0 and nh==2 else a+.18,y+hh*.46,z-.12,.06,.22,.08,'#c9a24a',sin='t')
            f(x-r,y,x+r,y+hh,.005,'#1d2023')
            if arco:
                m=12
                for i in range(m):A,C=i/m*math.pi,(i+1)/m*math.pi;I=lambda q,R:(x+math.cos(q)*R,y+b+math.sin(q)*R,z-.02);s.quad((x,y+b,z-.02),I(A,r),I(C,r),(x,y+b,z-.02),(0,0,-1),'#101418','vidrio',o)
                for i in range(1,6):A=i/6*math.pi;s.barra((x,y+b,z-.05),(x+math.cos(A)*r,y+b+math.sin(A)*r,z-.05),.035,mc,4)
                s.cj(x,y+b-.05,z-.08,w,.14,.12,mc,sin='tb')
        else:
            nx=max(1,round(w/1.55)) if w>2 else (2 if w>.95 else 1);ny=2 if h>1.7 and h/w>.5 else 1;fr=.07
            if arco:
                m=12
                for i in range(m):A,C=i/m*math.pi,(i+1)/m*math.pi;I=lambda q,R:(x+math.cos(q)*R,y+b+math.sin(q)*R,z-.03);s.quad((x,y+b,z-.03),I(A,r),I(C,r),(x,y+b,z-.03),(0,0,-1),'#101418','vidrio',o)
                for A in(math.pi/3,math.pi*2/3):s.barra((x,y+b,z-.06),(x+math.cos(A)*r,y+b+math.sin(A)*r,z-.06),.03,mc,4)
            for i in range(nx):
                a=x-r+w*i/nx;oo=o if nx<4 else (rs.rand() if i%3==0 else oo);f(a,y,a+w/nx,y+b,.03,'#101418','vidrio',oo)
            for i in range(nx+1):s.cj(x-r+w*i/nx+(fr/2 if i==0 else -fr/2 if i==nx else 0),y,z-.06,fr,b,.07,mc,sin='tab')
            for v in([0,1] if ny==1 else [0,.5 if not arco else .62,1]):s.cj(x,y+b*v-(0 if v==0 else fr if v==1 else fr/2),z-.06,w,fr,.075,mc,sin='tdib')
            if y>.9 and not simple:s.cj(x,y-.16,z-.20,w+.5,.16,.42,marco,sin='tb')
        return s
    def moldura(s,x,y,z,w,d,col,h=.6,vu=.35,r=0,pasos=3):# cornisa de tres pasos que rodea una caja
        for i in range(pasos):e=vu*((i+1)/pasos)**1.4;s.cj(x,y+h*i/pasos,z,w+2*e,h/pasos*.98,d+2*e,col if i%2==0 else osc(col,1.05),r=r,sin='b')
        return s
    def dentiles(s,x0,x1,y,z,col,paso=.55,a=.24,h=.22,p=.2):
        n=int(abs(x1-x0)/paso)
        for i in range(n):s.cj(x0+(x1-x0)*(i+.5)/n,y,z-p/2,a,h,p,col,sin='tab'[0:1])
        return s
    def baranda(s,a,b,h=1.,paso=.9,col='#3a3d40',r=.028,cruz=0):
        a,b=np.array(a,'f'),np.array(b,'f');L=np.linalg.norm(b-a);n=max(1,int(L/paso))
        for i in range(n+1):p=a+(b-a)*i/n;s.barra(p,p+(0,h,0),r,col,4)
        for v in((1,.5) if not cruz else (1,.12)):s.barra(a+(0,h*v,0),b+(0,h*v,0),r*1.15,col,4)
        return s
    def balaustrada(s,x0,x1,y,z,col,h=.95,paso=.42):
        n=int(abs(x1-x0)/paso);s.cj((x0+x1)/2,y,z,abs(x1-x0),.14,.30,col).cj((x0+x1)/2,y+h-.14,z,abs(x1-x0),.14,.34,col,sin='').cj(x0,y,z,.36,h+.1,.40,col).cj(x1,y,z,.36,h+.1,.40,col)
        for i in range(n):x=x0+(x1-x0)*(i+.5)/n;s.tb(x,y+.14,z,.06,(h-.28)*.35,col,n=6,t=1.7,tapa=False).tb(x,y+.14+(h-.28)*.35,z,.102,(h-.28)*.65,col,n=6,t=.55,tapa=False)
        return s
    def escalera(s,x,y,z,h,an=.5,col='#3a3d40',jaula=0):
        for l in(-1,1):s.barra((x+l*an/2,y,z),(x+l*an/2,y+h,z),.032,col,4)
        for i in range(int(h/.38)):s.barra((x-an/2,y+.25+i*.38,z),(x+an/2,y+.25+i*.38,z),.02,col,4)
        if jaula:
            for i in range(int((h-2.4)/1.5)):
                q=[(x+math.cos(a)*.42,y+2.4+i*1.5,z-.35+math.sin(a)*-.42) for a in np.linspace(0,math.pi,6)]
                for a,b in zip(q,q[1:]):s.barra(a,b,.02,col,4)
        return s
    def farol(s,x,y,z,col='#1d2023'):s.barra((x,y,z),(x,y,z-.45),.03,col,4).cj(x,y-.42,z-.45,.22,.34,.22,'#f0d9a0',t=1.25,mat='luz').cj(x,y-.08,z-.45,.34,.12,.34,col,t=.3);return s
    def toldo(s,x,y,z,w,sal=1.3,c1='#8a2f1e',c2='#f3ecd4'):
        n=max(4,int(w/.45))
        for i in range(n):a=x-w/2+w*i/n;b=a+w/n;c=c1 if i%2 else c2;s.quad((a,y,z-.05),(b,y,z-.05),(b,y-.65,z-sal),(a,y-.65,z-sal),(0,1,-.5),c,'lisa').quad((a,y-.65,z-sal),(b,y-.65,z-sal),(b,y-.92,z-sal),(a,y-.92,z-sal),(0,0,-1),c,'lisa')
        return s
    def maceta(s,x,y,z,e=1.):
        s.tb(x,y,z,.26*e,.42*e,'#a4553a',n=10,t=1.3)
        for i in range(9):a=rs.rand()*6.28;q=.22+rs.rand()*.25;p=np.array((x,y+.42*e,z));d=np.array((math.cos(a)*q,.45+rs.rand()*.4,math.sin(a)*q))*e;m=np.array((-math.sin(a),0,math.cos(a)))*.10*e;s.quad(p-m*.3,p+m*.3,p+d+m,p+d-m,(math.cos(a),.6,math.sin(a)),osc('#4f7a34',.8+rs.rand()*.5),'lisa')
        return s
    def banco(s,x,y,z,w=1.8,col='#7a4a26'):
        for k in range(3):s.cj(x,y+.45,z-.18+k*.17,w,.05,.14,col)
        for k in range(2):s.cj(x,y+.62+k*.18,z+.26+k*.03,w,.13,.05,col)
        for l in(-1,1):s.cj(x+l*(w/2-.15),y,z+.05,.07,.98,.45,'#3a3d40',t=(1,.6))
        return s
    def split(s,x,y,z):return s.cj(x,y,z-.2,.85,.6,.36,'#e4e2da',sin='t').tb(x,y+.05,z-.40,.0,.0,'#3a3d40') if 0 else s.cj(x,y,z-.2,.85,.6,.36,'#e4e2da',sin='t').cj(x-.1,y+.08,z-.39,.46,.44,.02,'#5d5f60',sin='tab')
def arma(o,log,op):# repite el plano con piezas ricas
    for c in log:
        f,est=c[0],c[1];a=c[2:]
        if f=='caja':
            x,y,z,w,h,d,col=a[:7];q=a[7] if len(a)>7 and a[7] else {};col=col if isinstance(col,str) else '#101214';t=q.get('t',1);r=q.get('r',0) or 0
            if q.get('em'):continue
            if isinstance(t,list) and t[1]<.05:# techo a dos aguas
                for l in(-1,1):o.techumbre((x-w/2,y,z+l*d/2),(x+w/2,y,z+l*d/2),(x+w/2*t[0],y+h,z),(x-w/2*t[0],y+h,z),(0,1,l*.5),col);o.cj(x,y-.16,z+l*(d/2-.05),w+.1,.2,.14,osc(col,.7))
                for l in(-1,1):o.quad((x+l*(w/2-.05),y,z-d/2),(x+l*(w/2-.05),y,z+d/2),(x+l*(w/2-.05),y+h,z),(x+l*(w/2-.05),y+h,z),(l,0,0),osc(col,.8))
                o.barra((x-w/2,y+h+.03,z),(x+w/2,y+h+.03,z),.16,osc(col,.8),7);continue
            o.cj(x,y,z,w,h,d,col,t=t,r=r,techo=q.get('techo'))
            if w>8 and h>4.5 and d>3 and y<0 and not r and op.get('zoc',1) and t==1:o.cj(x,y,z,w+.24,1.65,d+.24,op.get('czoc') or osc(col,.80),sin='b').cj(x,.65,z,w+.34,.12,d+.34,osc(col,.95),sin='b')
        elif f=='tubo':
            x,y,z,r,h,col=a[:6];q=a[6] if len(a)>6 and a[6] else {};col=col if isinstance(col,str) else '#101214'
            if q.get('em'):
                o.tb(x,y,z,r,h,'#101418',n=q.get('n',16),t=q.get('t',1),mat='vidrio',tapa=False);n=q.get('n',8)
                for i in range(n):A=i/n*2*math.pi;o.barra((x+math.cos(A)*r,y,z+math.sin(A)*r),(x+math.cos(A)*r,y+h,z+math.sin(A)*r),.09,'#cfcabd',4)
                continue
            n=q.get('n',16);n=n if n<=8 and r>.6 else max(8,int(n*1.35)) if r>.25 else 8;o.tb(x,y,z,r,h,col,n=n,t=q.get('t',1),techo=q.get('techo'),g=q.get('g',0))
        elif f=='cupula':
            x,y,z,r,col=a[:5];q=a[5] if len(a)>5 and a[5] else {};n=26 if r>1.5 else 12;o.cup(x,y,z,r,col,n=n,k=q.get('k',1),m=9 if r>1.5 else 4)
            if r>2:
                for i in range(8):
                    A=i/8*2*math.pi;L=[(x+math.cos(A)*math.cos(b)*r*1.012,y+math.sin(b)*r*q.get('k',1)*1.012,z+math.sin(A)*math.cos(b)*r*1.012) for b in np.linspace(0,1.45,8)]
                    for u,v in zip(L,L[1:]):o.barra(u,v,.07,osc(col,.93),5)
        elif f=='vano':
            x,y,z,w,h=a[:5];q=a[5] if len(a)>5 and a[5] else {};em=q.get('em');o.vano(x,y,z,w,h,arco=q.get('arco',0),osc_=bool(em and em!=['ven']),est=est,**op.get('vano',{}))
        elif f=='cara':
            p=a[:4];n=a[4];col=a[5];em=a[6] if len(a)>6 else None
            if em and em!=['ven']:continue
            if em==['ven'] or not isinstance(col,str):o.quad(*p,n,'#101418','vidrio',rs.rand());continue
            P=np.array(p,'f');ar=np.linalg.norm(np.cross(P[2]-P[0],P[3]-P[1]))/2
            if n[1]>.5 and ar>30 and MAT.get(col) in('teja','chapa') or col=='#a98f68':o.techumbre(*p,n,col,paso=op.get('paso',.62))
            else:o.quad(*p,n,col)
# ── lo propio de cada lugar ──
def gomez(o):
    g='#b9b4a8';c='#cfcabd'
    for y in(28.0,):o.moldura(9,y,11,34,20,g,.9,.45)
    o.moldura(-9,38.6,7.5,15,15,c,.9,.5);o.cj(9.6,3.2,-.1,34,.28,2.6,'#8f8b82',sin='').cj(9.6,3.48,-1.36,34,.34,.10,'#3a3d40')
    for i in range(11):x=-5.5+i*3.05;o.cj(x,-.2,.55,.34,3.5,.34,c);o.barra((x,5.4,.9),(x,3.5,-1.2),.03,'#3a3d40',4)
    for i in range(10):x=-4+i*3.05;o.vano(x,.25,.80,2.5,2.7,est=2,simple=1)
    for k in range(8):
        for i in range(6):
            if rs.rand()<.33:o.split(-4.2+i*5.3+rs.rand()*2,3.75+k*3.1+3.0-2.95,.62)
    for i in range(12):
        x=-6+i*2.9;o.cj(x,29.4,1.4,.12,1.1,.12,'#3a3d40')
    o.baranda((-7,29,1.4),(25.5,29,1.4),1.1,3.0)
    for x,z in((4,9),(14,13),(20,8)):o.tb(x,29,z,1.3,2.2,'#e4e2da',n=16).cup(x,31.2,z,1.3,'#e4e2da',n=14,k=.35,m=3)
    o.cj(9,29,15,6,3,5,g).escalera(6.4,29,12.4,3.2)
    for y in(1.0,):o.vano(-9,-.1,-.05,4.2,4.4,est=2,marco='#8f8b82')
    o.cj(-9,4.6,-.9,6.5,.35,2.2,'#8f8b82')
def pasaje(o):
    b='#d8c4a0';o.moldura(0,16.2,10,42,19,b,1.3,.75).dentiles(-21,21,15.75,.5,b,.62,.26,.42,.34);o.balaustrada(-4,21,17.7,.45,b,1.05)
    for k in range(14):x=-20.8+k*3.2;o.cj(x,-1,.32,.62,17,.5,b,sin='t').cj(x,15.2,.22,.86,.5,.7,b,sin='t').cj(x,-1,.22,.86,1.9,.7,'#b39378',sin='t')
    for j in range(13):
        x=-19.2+j*3.2
        if j%2==0:o.toldo(x,3.9,.36,2.7,1.35,'#4f7565','#efe6cf')
        for y in(4.75,8.95):o.cj(x,y,-.10,2.2,.16,1.1,b,sin='').baranda((x-1.02,y+.16,-.58),(x+1.02,y+.16,-.58),.95,.24,'#2a2d30',.018).baranda((x-1.02,y+.16,-.58),(x-1.02,y+.16,.40),.95,.5,'#2a2d30',.018).baranda((x+1.02,y+.16,-.58),(x+1.02,y+.16,.40),.95,.5,'#2a2d30',.018)
    for x in(-20.8,-11.2,-1.6,8,17.6):o.farol(x,3.6,.05)
    o.moldura(-12,26.9,8,15,16,b,.75,.7).dentiles(-19.4,-4.6,26.6,-.02,b,.55,.24,.32,.3).moldura(-12,34.5,8,13.8,14.8,b,.6,.5);o.balaustrada(-19.5,-4.5,28.55,-.85,b,.95)
def parc(o):
    g='#a9adae'
    for i in range(17):
        x=-30+i*3.75;z=5+(x/32)**2*9;y=13.4+3.4*(1-(x+6)**2/1500);o.barra((x,y-.3,z+.6),(x,y+.35,z-2.7),.07,'#5d5f60',5);
        if abs(x+4)>7:o.cj(x,-1,z-.12,.30,7.6,.55,'#cfcabd',sin='t')
    for i in range(4):o.cj(-4,-.9+i*.20,1.55-i*.38+.6,16-i*.8,.2,2.6-i*.5,'#9a958a')
    for l in(-1,1):o.baranda((-4+l*7.4,-.7,.2),(-4+l*7.4,.1,2.6),.95,.8,'#8d9496')
    for i in range(3):o.barra((14+i*2.6,-1,3.4),(14+i*2.6,10.5,3.4),.07,'#d5d2c8',6)
    for i,c in enumerate(('#74acdf','#f4f4f0','#8a2f1e')):o.quad((14+i*2.6,8.6,3.4),(16.1+i*2.6,8.4,3.1),(16.1+i*2.6,9.9,3.1),(14+i*2.6,10.1,3.4),(0,0,-1),c,'lisa')
    for x in(-26,-19,20,27):o.banco(x,-.4,2.6+(x/32)**2*9);
    for x in(-23,-15,8,24):o.maceta(x,-.4,2.2+(x/32)**2*9,1.8)
def bodega(o):
    b='#e2d8c2';l='#a4603f'
    for k in range(3):
        x=-19+k*19;o.dentiles(x-9,x+9,7.05,2.42,osc(l,1.1),.6,.3,.3,.2)
        for s in(-1,1):
            for i in range(11):t=i/11;o.cj(x+s*(9.0-9.0*t-.4),8.35+t*5.15-.55,2.4,.34,.34,.24,osc(l,1.12),sin='t')
            o.barra((x+s*9.85,7.8,1.62),(x,13.95,1.62),.11,b,6)
        o.barra((x-9.9,7.7,1.7),(x-9.9,7.7,25.6),.13,'#5d5f60',6);o.barra((x-9.75,7.6,2.0),(x-9.75,-1,2.0),.09,'#5d5f60',6)
        o.farol(x-3.4,4.2,2.3).farol(x+3.4,4.2,2.3);o.barra((x-2.5,2.0,2.24),(x-.3,2.0,2.24),.05,'#2a2d30',4).barra((x+.3,2.0,2.24),(x+2.5,2.0,2.24),.05,'#2a2d30',4)
        for q in(-7.9,7.9):o.maceta(x+q,-.2,1.4,1.5)
    for i in range(9):# rejas de los toneles y tapas
        k=i;y=0. if k<5 else 1.5;x=20.5+(k*1.75-3.5 if k<5 else (k-5)*1.75-2.6)
        for v in(.12,1.30):o.tb(x,y+v,-.4,.745,.09,'#3a3d40',n=16,tapa=False)
        o.cj(x,y+1.45,-.4,1.1,.05,.10,'#7a4a26').tb(x,y+.7,-1.13,.07,.07,'#3a3d40',n=6)
    for x in(-26,-20,-14):# parral con sombra adelante
        o.barra((x,-1,-1.6),(x,2.7,-1.6),.08,'#6a4a30',5)
    for z in(-1.6,1.9):o.barra((-26.4,2.7,z),(-13.6,2.7,z),.07,'#6a4a30',5)
    for i in range(14):x=-26.2+i*.96;o.barra((x,2.78,-1.9),(x,2.78,2.1),.04,'#6a4a30',4)
    for i in range(110):x,z=-26.3+rs.rand()*12.6,-1.9+rs.rand()*4;y=2.85+rs.rand()*.25;a=rs.rand()*6.28;q=np.array((math.cos(a),rs.rand()*.5-.25,math.sin(a)))*.34;w=np.array((-math.sin(a),.1,math.cos(a)))*.30;p=np.array((x,y,z));o.quad(p-q-w,p+q-w,p+q+w,p-q+w,(0,1,0),osc('#5c8a2e',.7+rs.rand()*.6),'lisa')
    for i in range(26):x,z=-26+rs.rand()*12,-1.6+rs.rand()*3.4;o.tb(x,2.05,z,.03,.5,'#4a1f38',n=6,t=5.,mat='lisa')
def capilla(o):
    t='#6a4a30';b='#f4f0e6'
    for k in range(9):z=5.2+k*2.4;[o.barra((l*4.7,7.05,z),(l*5.9,6.75,z),.09,t,5) for l in(-1,1)]
    for k in range(22):# cañas del alero del frente
        for l in(-1,1):u=k/22;o.barra((l*(5.3-5.3*u),7.12+3.9*u,2.95),(l*(5.3-5.3*u),7.12+3.9*u,3.35),.055,'#a98f68',5)
    o.tb(0,4.4,-.0,.0,.0,t) if 0 else None
    o.cj(8.4,4.95,17,5.6,.22,5.6,'#e6dfce');[o.vano(8.4+dx,5.05,14.5,.7,.85,arco=1,simple=1) for dx in(0,)]
    for z in(6,13,20):[o.cj(l*4.78,3.4,z,.12,1.5,.8,'#3e2c20') for l in(-1,1)]
    for i in range(12):x=-11+i*2.0+(3 if i>5 else 0);o.barra((x,-1,-1.2),(x+rs.rand()*.1,.75+rs.rand()*.2,-1.2),.07,t,5);
    for v in(.15,.5):o.barra((-11,v,-1.2),(.2,v,-1.2),.035,t,4).barra((4,v,-1.2),(14,v,-1.2),.035,t,4)
    o.banco(3.2,-.3,2.6,1.9).maceta(-2.6,-.3,3.0,1.2).maceta(2.4,-.3,3.1,1.0);o.tb(-6.2,-.4,1.5,.9,.9,'#b98f63',n=14).tb(-6.2,.5,1.5,1.0,.12,'#d9ae8a',n=14);[o.barra((-6.2+l*.95,.4,1.5),(-6.2+l*.95,2.1,1.5),.06,t,5) for l in(-1,1)];o.barra((-7.2,2.1,1.5),(-5.2,2.1,1.5),.07,t,5)
def chimenea(o):
    b='#dccfb4';l='#9c5538';o.moldura(3,11.3,11,42,20,b,1.1,.55).dentiles(-18,24,10.85,1.0,b,.7,.3,.4,.3)
    for k in range(10):x=-16.7+k*4.4;o.cj(x,5.6,.62,.95,.35,.95,b,sin='t').cj(x,-1,.55,.95,1.8,1.05,b,sin='t').cj(x,10.6,.5,1.05,.5,1.1,b,sin='t')
    o.cj(3,5.75,.86,42.2,.28,.34,b,sin='t')
    for k in range(9):# parapeto con pináculos
        x=-17.5+k*5.1
        if abs(x-3)>8.5:o.cj(x,12.4,1.4,.8,1.5,.8,b).cj(x,13.9,1.4,1.0,.18,1.0,b).cup(x,14.08,1.4,.34,b,n=10,m=3)
    for x0,x1 in((-17.5,-5),(11,23.5)):o.balaustrada(x0+.5,x1-.5,12.5,1.35,b,1.1,.55)
    x=-20.5
    for i in range(9):y=8+i*3.1;r=1.9*(1-.38*(y-6)/29);o.tb(x,y,9,r+.10,.22,osc(l,.75),n=20,tapa=False)
    for i in range(3):r=1.9*(1-.38*(27.2+i*.4)/29);o.tb(x,33.0+i*.42,9,r+.16*i,.42,b if i==2 else l,n=20)
    o.escalera(x,6.2,9-2.02,27.4,.5,'#3a3d40',1);o.moldura(x,5.6,9,5,5,b,.6,.35);o.vano(x,-.1,6.46,1.6,2.8,arco=1)
    for x in(-9,-.3,8.6,17.4):o.farol(x+2.2,4.9,.85)
    for x in(-12,20):o.tb(x,.0,-.6,.72,1.4,'#7a4a26',n=14,techo='#a9713f').tb(x,.3,-.6,.75,.1,'#3a3d40',n=14,tapa=False).tb(x,1.0,-.6,.75,.1,'#3a3d40',n=14,tapa=False)
def bovedas(o):
    b='#f1f3f2';c='#7fc3cf'
    for l in(-1,1):
        x=l*18.4;o.moldura(x,5.2,8.3,7.6,8.4,b,.75,.4).cj(x,.05,3.9,2.6,.14,1.0,'#cfd2cf').tb(x,6.75,8.3,3.42,.42,b,n=26)
        for i in range(8):A=(i+.5)/8*2*math.pi;o.cj(x+math.cos(A)*3.40,7.5,8.3+math.sin(A)*3.40,.55,.8,.16,'#24333a',r=-A+math.pi/2,mat='lisa')
        for d in(-1,1):o.cj(x+d*3.6,5.6,4.0,.9,.25,.85,b).cup(x+d*3.6,5.85,4.0,.36,b,n=10,m=4)
        o.barra((x,11.3,8.3),(x,12.6,8.3),.05,'#3a3d40',4).barra((x-.35,12.1,8.3),(x+.35,12.1,8.3),.05,'#3a3d40',4);o.farol(x-1.6,3.6,3.9).farol(x+1.6,3.6,3.9)
    for k in range(9):x=-14.85+k*3.3;o.cj(x,4.0,4.55,.72,.28,.75,b).cj(x,.1,4.6,.62,.3,.62,c)
    for k in range(4):o.maceta(-9.9+k*6.6,.15,3.9,1.1)
    o.baranda((-14.6,.15,3.6),(-3.6,.15,3.6),.85,.45,'#3a3d40',.02).baranda((3.6,.15,3.6),(14.6,.15,3.6),.85,.45,'#3a3d40',.02)
    for i in range(3):o.cj(0,-.9+i*.3,3.0-.4*i+.6,6.4,.3,1.4-.2*i,'#cfd2cf')
def aceitera(o):
    w='#e8e1cd'
    for k in range(4):
        x=12.5+(k%2)*6.4;z=6+(k//2)*7
        for y in range(1,8):o.tb(x,y*1.45,z,2.86+.0,.10,'#8d9496',n=26,tapa=False)
        o.escalera(x-1.0,-.6,z-2.95,11.6,.5,'#5d5f60',1) if z<8 else None
        o.tb(x,0,z-2.95,.32,.5,'#5d5f60',n=8,tapa=False) if 0 else None
    o.barra((12.5,1.0,2.6),(18.9,1.0,2.6),.16,'#5d5f60',8).barra((12.5,1.0,2.6),(12.5,1.0,3.4),.16,'#5d5f60',8).barra((18.9,1.0,2.6),(18.9,1.0,3.4),.16,'#5d5f60',8).barra((12.5,1.0,2.6),(7.2,1.0,2.6),.16,'#5d5f60',8).barra((7.2,1.0,2.6),(7.2,3.4,3.6),.16,'#5d5f60',8)
    for x in(10.5,15.5):o.barra((x,1.0,2.6),(x,1.3,2.6),.05,'#a2402c',4).tb(x,1.3,2.6,.24,.05,'#a2402c',n=12)
    for x in(-20.8,-7,6.8):o.cj(x,-1,2.85,.5,8.3,.4,osc(w,.92),sin='t')
    o.cj(-7,5.6,2.0,8.4,.22,2.2,'#5f7a3e');[o.barra((-7+l*3.9,5.7,1.1),(-7+l*3.9,7.6,2.95),.05,'#3a3d40',4) for l in(-1,1)]
    o.barra((-21.6,7.2,2.4),(-21.6,-1,2.4),.09,'#8d9496',6).farol(-10.8,4.6,2.9).farol(-3.2,4.6,2.9)
    for i in range(6):# cajones con aceitunas
        x=-19.4+(i%3)*1.25;y=-.4+(i//3)*.72;o.cj(x,y,1.2,1.15,.66,.8,'#a9713f',techo='#4a5a26')
        for v in(.08,.32,.54):o.cj(x,y+v,.79,1.17,.09,.03,'#7a4a26',sin='tab')
    o.tb(4.6,-.5,1.0,1.15,.55,'#a59c8c',n=20).tb(4.6,.05,1.0,.95,.10,'#8d8578',n=20);o.tb(4.95,.15,1.0,.0,.0,w) if 0 else None;o.barra((4.6,.1,1.0),(4.6,1.4,1.0),.07,'#6a4a30',6).barra((4.2,.62,1.0),(5.3,.62,1.0),.50,'#a99d88',18,cap=True)
def nautico(o):
    b='#f0ede4';t='#a9713f'
    o.cj(-8,-.6,3.2,20,.35,5.2,t)
    for i in range(30):o.cj(-17.7+i*.67,-.24,3.2,.60,.05,5.2,osc(t,.85+rs.rand()*.3),mat='madera')
    o.baranda((-17.9,-.2,.7),(-9.6,-.2,.7),1.0,1.0,'#e4e2da',.035).baranda((-6.4,-.2,.7),(1.9,-.2,.7),1.0,1.0,'#e4e2da',.035)
    o.baranda((-16.6,5.0,4.2),(.6,5.0,4.2),1.0,1.1,'#e4e2da',.035).baranda((-16.6,5.0,4.2),(-16.6,5.0,15.6),1.0,1.4,'#e4e2da',.035).baranda((.6,5.0,4.2),(.6,5.0,15.6),1.0,1.4,'#e4e2da',.035)
    for i in range(6):x=-15.6+i*3.05;o.cj(x,-.2,4.6,.26,4.75,.26,b)
    for x in(-14.5,-11,-4.6,-1.4):# mesas con sombrilla
        o.tb(x,-.2,2.4,.05,2.5,'#d5d2c8',n=6).tb(x,.52,2.4,.55,.05,b,n=14);c=['#c8402c','#1f5a86','#e9c23a'][int(abs(x))%3]
        for i in range(8):A,B=i/8*6.283,(i+1)/8*6.283;o.quad((x,2.75,2.4),(x+math.cos(A)*1.35,2.25,2.4+math.sin(A)*1.35),(x+math.cos(B)*1.35,2.25,2.4+math.sin(B)*1.35),(x,2.75,2.4),(math.cos((A+B)/2),1,math.sin((A+B)/2)),c if i%2 else '#f4f1ea','lisa')
        for A in(.6,2.7,4.6):o.cj(x+math.cos(A)*.95,-.2,2.4+math.sin(A)*.95,.4,.45,.4,'#e4e2da',r=A)
    for x in(-15.4,-.6):o.tb(x,1.6,.62,.0,.0,b) if 0 else [o.barra((x+math.cos(a)*.38,1.0+math.sin(a)*.38,.62),(x+math.cos(a+.52)*.38,1.0+math.sin(a+.52)*.38,.62),.09,'#c8402c' if int(a/.785)%2 else '#f4f1ea',6) for a in np.arange(12)*.5236]
    for i,(x,c) in enumerate(zip((4,9.5,15),('#c8402c','#1f5a86','#c8402c'))):
        for z in(6.6,11):o.cj(x,-1,z,2.0,.9,.14,'#6a4a30',t=(.6,1));o.barra((x-1.0,-.6,z+.12),(x+1.0,-.6,z+.12),.06,'#6a4a30',4)
        o.barra((x-.95,1.62,6),(x-.95,1.62,12),.05,c,5).barra((x+.95,1.62,6),(x+.95,1.62,12),.05,c,5);[o.barra((x,11.9,9.5),(x+l*.92,1.65,9.6),.012,'#8d9496',3) for l in(-1,1)];o.barra((x,2.9,9.3),(x,2.7,12.8),.06,'#d5d2c8',5)
    o.cj(-8,8.6,10,.9,1.3,.9,b).barra((-8,9.9,10),(-8,13.5,10),.05,'#d5d2c8',5)
def estacion(o):
    l='#a85b3a';b='#e2d8c2';v='#3e5a45'
    o.dentiles(-17.8,7.8,4.9,6.95,b,.6,.28,.26,.2)
    for k in range(7):
        x=-16.5+k*3.9
        for s in(-1,1):o.barra((x,4.3,4),(x+s*1.2,5.5,4),.07,v,5);[o.barra((x+s*.28*math.cos(a)+s*.55,4.95+.28*math.sin(a),4),(x+s*.28*math.cos(a+.8)+s*.55,4.95+.28*math.sin(a+.8),4),.03,v,4) for a in np.arange(8)*.785]
        o.cj(x,.5,4,.42,.6,.42,v,t=.8)
    for i in range(46):# cenefa de madera calada del andén
        x=-19.3+i*.63;o.quad((x,5.45,3.52),(x+.60,5.45,3.52),(x+.30,4.92,3.52),(x+.30,4.92,3.52),(0,0,-1),b,'lisa')
    for x in(-12.6,-4.9,2.6):o.banco(x,.5,5.9,2.0,'#7a4a26')
    o.barra((8.4,3.9,5.2),(8.4,3.9,6.4),.06,v,5);[o.tb(8.4,3.4,5.2,.0,.0,b)]if 0 else None
    for s in(-1,1):o.pone([(8.4+s*.10,3.45+.5*math.sin(a),5.2+.5*math.cos(a)) for a in np.arange(16)/16*6.283],[(s,0,0)]*16,[[0,i,i+1] if s<0 else [0,i+1,i] for i in range(1,15)],'#f4f1ea','lisa')
    o.barra((8.28,3.45,5.2),(8.52,3.45,5.2),.55,v,16)
    for x in(-15.5,-13.9,5.6):o.cj(x,.5,3.0,.9,.62,.55,'#7a4a26').cj(x,.78,3.0,.94,.07,.59,'#3a3d40')
    o.cj(-1,.5,5.2,2.2,.10,1.0,'#7a4a26').cj(-1,.9,5.2,.0,.0,.0,v) if 0 else None
    for z in(-1.0,.44):o.cj(-3,-.55,z,38,.16,.09,'#8d9496')# rieles
    for i in range(48):o.cj(-21.6+i*.79,-.72,-.28,.24,.16,2.6,'#3e2c20')
    for a in(-1,1):
        for y in(1.6,5.0):
            o.barra((16-2,y-1,10+a*2),(16+2,y+2.2,10+a*2),.05,'#4a4440',4).barra((16+2,y-1,10+a*2),(16-2,y+2.2,10+a*2),.05,'#4a4440',4).barra((16+a*2,y-1,8),(16+a*2,y+2.2,12),.05,'#4a4440',4)
    for y in(9.5,10.8,12.1,13.2):o.tb(16,y,10,3.36,.10,'#3a3d40',n=22,tapa=False)
    o.escalera(16,-.8,6.62,14.4,.5);o.barra((13.4,9.4,8),(12.6,9.0,7),.16,'#3a3d40',8).barra((12.6,9.0,7),(12.6,4.6,7),.14,'#3a3d40',8);o.barra((20.2,-1,1.2),(20.2,6.6,1.2),.09,'#e4e2da',6).cj(19.4,5.9,1.2,1.7,.36,.06,'#b5301f',sin='').cj(18.8,5.9,1.16,.2,.36,.06,'#f4f1ea')
def silos(o):
    for k in range(4):
        x=-16+k*8.4
        for i in range(28):A=i/28*6.283;o.barra((x+math.cos(A)*4.02,-1,9+math.sin(A)*4.02),(x+math.cos(A)*4.02,16,9+math.sin(A)*4.02),.055,'#8d9496',3)
        for y in np.arange(.4,16,1.25):o.tb(x,y,9,4.05,.09,'#9fa5a8',n=26,tapa=False)
        for i in range(12):A=i/12*6.283;o.barra((x+math.cos(A)*4.15,16.05,9+math.sin(A)*4.15),(x+math.cos(A)*.5,18.7,9+math.sin(A)*.5),.05,'#5d5f60',4)
        o.tb(x,18.6,9,.55,.7,'#8d9496',n=10).escalera(x-.8,-.5,9-4.12,16.6,.5,'#5d5f60',1);o.baranda((x-2.6,16.2,5.6),(x+2.6,16.2,5.6),1.0,.9,'#d9c23a',.03)
        o.cj(x+1.3,-1,4.9,1.3,2.4,.5,'#5d5f60').barra((x,19.3,9),(x,19.9,9),.22,'#a2402c',8)
    for i in range(21):# reticulado del transportador
        x=-18+i*1.45;o.barra((x,19.6,8.2),(x+.72,20.95,8.2),.05,'#7a2f20',4).barra((x+.72,20.95,8.2),(x+1.45,19.6,8.2),.05,'#7a2f20',4)
    o.baranda((-18,20.95,8.2),(11.6,20.95,8.2),1.0,1.6,'#d9c23a',.03);o.barra((-20.6,20,9),(-20.6,-1,9),.0,'#a2402c')
    for y in range(0,22,3):o.cj(-20.6,y,9,2.0,.2,2.0,'#7a2f20')
    for k in range(6):
        a,b=k/6*6.283,(k+1)/6*6.283
        for y in(4,10,15.5):o.barra((18+math.cos(a)*2.6,y,9+math.sin(a)*2.6),(18+math.cos(b)*2.6,y,9+math.sin(b)*2.6),.12,'#d9d3c4',5)
        o.barra((18+math.cos(a)*2.6,4,9+math.sin(a)*2.6),(18+math.cos(b)*2.6,10,9+math.sin(b)*2.6),.06,'#8d9496',4)
    n=20
    for i in range(n):a,b=i/n*6.283,(i+1)/n*6.283;o.baranda((18+math.cos(a)*4.5,20.05,9+math.sin(a)*4.5),(18+math.cos(b)*4.5,20.05,9+math.sin(b)*4.5),1.0,2,'#d9c23a',.028)
    o.tb(18,19.9,9,4.6,.16,'#cfcabd',n=22).escalera(18,-.6,9-2.75,20.4,.5,'#5d5f60',1).tb(18,25.6,9,.12,3.2,'#b5301f',n=6)
def antena(o):
    b='#eceae2';C=np.array((0,21.,14.));a=.72;U=np.array((0,math.cos(a),math.sin(a)));W=np.array((0,math.sin(a),-math.cos(a)));V=lambda q,r,e=0:C+np.array((math.cos(q)*r,0,0))+U*math.sin(q)*r+W*(r*r*.022-e)
    n=36# plato con espesor, borde y costillas atrás
    for j in range(5):
        for i in range(n):A,B=i/n*6.283,(i+1)/n*6.283;o.quad(V(A,j*3),V(B,j*3),V(B,j*3+3),V(A,j*3+3),W,'#f2f0e8' if (i//3+j)%2 else '#e4e2da');o.quad(V(A,j*3,.18),V(B,j*3,.18),V(B,j*3+3,.18),V(A,j*3+3,.18),-W,'#b9bec0')
    for i in range(n):A,B=i/n*6.283,(i+1)/n*6.283;o.barra(V(A,15,.09),V(B,15,.09),.16,'#8d9496',5)
    for i in range(18):
        A=i/18*6.283;L=[V(A,r,.25) for r in(2,6,10,14.8)];M=[V(A,r,e) for r,e in((2,2.6),(6,2.4),(10,1.7),(14.8,.4))]
        for u,v in zip(M,M[1:]):o.barra(u,v,.08,'#8d9496',4)
        for u,v in zip(L[1:],M[:-1]):o.barra(u,v,.05,'#8d9496',4)
        for u,v in zip(L,M):o.barra(u,v,.05,'#8d9496',4)
        for r,e in((6,2.4),(10,1.7)):o.barra(V(A,r,e),V(A+6.283/18,r,e),.05,'#8d9496',4)
    f=C+W*11
    for q in(.5,2.6,4.7):o.barra(V(q,12),f,.13,'#8f8d85',6)
    o.barra(f-W*1.2,f+W*.6,.75,'#8f8d85',14,cap=True).barra(f-W*2.0,f-W*1.2,.35,'#d5d2c8',12,cap=True).barra(C-W*2.2,C-W*4.2,1.7,b,16,cap=True)
    o.tb(0,6.9,17,7.35,.3,'#cfcdc4',n=30)
    for i in range(24):A,B=i/24*6.283,(i+1)/24*6.283;o.baranda((math.cos(A)*7.1,7.2,17+math.sin(A)*7.1),(math.cos(B)*7.1,7.2,17+math.sin(B)*7.1),1.0,3,'#d9c23a',.03)
    for i in range(12):A=-math.pi/2+(i-5.5)*.42;x,z=math.cos(A)*7.02,17+math.sin(A)*7.02;o.cj(x,3.4,z,1.3,1.5,.12,'#24333a',r=-A-math.pi/2,mat='lisa') if abs(i-5.5)>1 else None
    o.cj(0,-1,9.75,3.2,4.4,1.2,b).vano(0,-.1,9.14,1.9,3.0,est=2).cj(0,3.4,9.3,3.8,.2,2.0,'#cfcdc4');o.escalera(4.2,-.5,17-6.0,8,.5,'#5d5f60',1)
    for x in(-14.5,14.5):o.cj(x,-1,8,3.4,3.2,3.0,'#cfcabd').cj(x,2.2,8,3.8,.2,3.4,'#8d9496').vano(x,.0,6.48,1.2,2.2,est=2)
    for i in range(17):x=-16+i*2;o.barra((x,-1,1),(x,1.5,1),.05,'#8d9496',4)
    for v in(.0,.7,1.4):o.barra((-16,v,1),(16,v,1),.02,'#8d9496',3)
def iglesia(o):pass
def cristo(o):
    z=9;K=1.25
    for i in range(4):o.cj(0,-1-.0,z,13.5-i*1.0,.35+i*.3,13.5-i*1.0,'#a99d88')
    for a in range(12):
        A=a/12*6.283+.26;x,y=math.cos(A)*8.2,z+math.sin(A)*8.2;o.cj(x,-1,y,.35,1.7,.35,'#8d8578',t=.8)
        B=A+6.283/12
        for v in(.15,.5):o.barra((x,v,y),(math.cos(B)*8.2,v-.0,z+math.sin(B)*8.2),.045,'#3a3d40',4)
def cristoRey(o):
    z=10;h='#b9b1a0'
    for i in range(5):o.cj(0,-1,z,13-i*1.3,.3+i*.28,13-i*1.3,'#a59c8c')
    for i in range(9):o.cj(0,-.9+i*.14,z-8.5+i*.42,4.2,.14,.5,'#a8a69c')
    for i in range(20):A,B=i/20*6.283,(i+1)/20*6.283;o.baranda((math.cos(A)*2.8,6.3,z+math.sin(A)*2.8),(math.cos(B)*2.8,6.3,z+math.sin(B)*2.8),.9,3,'#8d9496',.025)
    for x in(-3.2,3.2):o.maceta(x,-.4,z-6.6,1.7)
def retorno(o):
    for l in(-1,1):o.barra((l*16,-1,1),(l*16,9.5,1),.07,'#d5d2c8',6);[o.quad((l*16,7.0+k*.75,1),(l*16+2.8,6.85+k*.75,.7),(l*16+2.8,7.6+k*.75,.7),(l*16,7.75+k*.75,1),(0,0,-1),c,'lisa') for k,c in enumerate(('#74acdf','#f4f4f0','#74acdf'))]
    for i in range(5):o.cj(0,-1+i*.25,-3.6+i*.4,30-i*1.6,.25,.5,'#b39378')
    for x in(-12,12):o.banco(x,.25,2.2).maceta(x+2.4,.25,2.2,1.5).maceta(x-2.4,.25,2.2,1.5)
def fuerte(o):
    for i in range(12):x=-13+i*2.3;o.barra((x,-1,.2),(x,.9,.2),.06,'#6a4a30',5)
    for v in(.2,.65):o.barra((-13,v,.2),(12.3,v,.2),.03,'#6a4a30',4)
    o.cj(11,-1,1.4,2.2,1.7,.2,'#6a4a30',t=(1,1)).cj(11,.35,1.2,2.0,1.1,.08,'#e2d8c2')
MAS=dict(gomez=gomez,pasaje=pasaje,parc=parc,bodega=bodega,capilla=capilla,chimenea=chimenea,bovedas=bovedas,aceitera=aceitera,nautico=nautico,estacion=estacion,silos=silos,antena=antena,iglesia=iglesia,cristo=cristo,cristoRey=cristoRey,retorno=retorno,fuerte=fuerte)
OP=dict(gomez=dict(vano=dict(marco='#cfcabd'),zoc=0),pasaje=dict(vano=dict(marco='#d8c4a0')),capilla=dict(zoc=0,vano=dict(marco='#e6dfce'),paso=.5),bovedas=dict(vano=dict(marco='#ffffff',carp='#7fc3cf')),nautico=dict(vano=dict(marco='#f0ede4',carp='#2d6f9a')),chimenea=dict(vano=dict(marco='#dccfb4')),bodega=dict(vano=dict(marco='#e2d8c2')),aceitera=dict(vano=dict(marco='#c9c2aa',carp='#5f7a3e'),czoc='#a59c8c'),antena=dict(zoc=0))
# ── presas ──
def contrafuerte():# Valle Grande: un contrafuerte de 11 m de ancho y 30 de alto, con cabeza, alma y nervaduras. Coronamiento en y=0, aguas abajo hacia -z
    o=Obra();h='#b3b1a8';g='#8f8d85';H=30;tal=lambda y:-1.0-(-y)*.62
    o.quad((-5.5,-H,2),(5.5,-H,2),(5.5,-1.4,2),(-5.5,-1.4,2),(0,0,-1),osc(h,.62))
    for l in(-1,1):# cabeza que se cierra contra la vecina
        o.quad((l*5.5,-H,2),(l*2.6,-H,-1.4),(l*2.6,-1.4,-1.4),(l*5.5,-1.4,2),(-l*.4,0,-1),osc(h,.8))
        m=12
        for i in range(m):
            y0,y1=-H+(H-1.4)*i/m,-H+(H-1.4)*(i+1)/m;x0,x1=l*(1.45+.9*(1-i/m)),l*(1.45+.9*(1-(i+1)/m));j=.05
            o.quad((x0,y0+j,-1.4),(x0,y0+j,tal(y0)),(x1,y1,tal(y1)),(x1,y1,-1.4),(l,.05,0),h if i%2 else osc(h,.95))
    m=12
    for i in range(m):
        y0,y1=-H+(H-1.4)*i/m,-H+(H-1.4)*(i+1)/m;x0,x1=1.45+.9*(1-i/m),1.45+.9*(1-(i+1)/m);o.quad((-x0,y0+.06,tal(y0)),(x0,y0+.06,tal(y0)),(x1,y1,tal(y1)),(-x1,y1,tal(y1)),(0,.5,-1),h if i%2 else osc(h,.93));o.cj(0,y1-.08,tal(y1)+.02,2*x1+.12,.10,.16,g)
    o.quad((-5.5,-1.4,-2.6),(5.5,-1.4,-2.6),(5.5,-1.4,2),(-5.5,-1.4,2),(0,-1,0),g);o.cj(0,-1.4,-2.5,11,1.3,.35,'#a8a69c')
    for l in(-1,1):# ménsulas del camino
        o.quad((l*1.3-.25,-1.4,-2.4),(l*1.3+.25,-1.4,-2.4),(l*1.3+.25,-3.6,-2.0),(l*1.3-.25,-3.6,-2.0),(0,0,-1),h)
    for i in range(6):o.cj(-5+i*2,-.1,-2.5,.22,1.0,.26,'#a8a69c')
    o.cj(0,.75,-2.5,11,.16,.36,'#a8a69c').cj(0,.32,-2.5,11,.12,.2,'#a8a69c');o.cj(0,-13,tal(-13)-.02,1.1,.7,.12,'#3a3d40')
    return o
def vertedero():# tramo con vertedero libre: labio curvo, pilas, puente y rápida
    o=Obra();h='#b3b1a8';g='#8f8d85';H=30;P=[(2,-4.4),(.6,-3.3),(-1.0,-3.1),(-2.4,-3.8),(-4.2,-6.0),(-8,-11.5),(-14,-20),(-17.5,-25),(-20.5,-27.6),(-25,-28.4)]
    for (z0,y0),(z1,y1) in zip(P,P[1:]):
        for i in range(8):a,b=-10.4+i*2.6,-10.4+(i+1)*2.6;o.quad((a,y0,z0),(b,y0,z0),(b,y1,z1),(a,y1,z1),(0,1,-.4),h if i%2 else osc(h,.94))
        for i in range(4):
            a=-8.6+i*4.6;q=.05
            o.quad((a,y0+q,z0-.05),(a+3.4,y0+q,z0-.05),(a+3.4,y1+q,z1-.05),(a,y1+q,z1-.05),(0,1,-.4),'#dff0f2','lisa')
    for l in(-1,1):
        for (z0,y0),(z1,y1) in zip(P,P[1:]):
            for w in(0,.6):o.quad((l*(10.4+w),y0-6,z0),(l*(10.4+w),y1-6,z1),(l*(10.4+w),y1+2.2,z1),(l*(10.4+w),y0+2.2,z0),(l if w else -l,0,0),osc(h,.9))
            o.quad((l*10.4,y0+2.2,z0),(l*11,y0+2.2,z0),(l*11,y1+2.2,z1),(l*10.4,y1+2.2,z1),(0,1,-.3),g)
    for i in range(5):x=-10.4+i*5.2;o.cj(x,-5,-.6,.8,3.8,5.2,g).tb(x,-5,-3.2,.4,3.8,g,n=12)
    o.cj(0,-1.4,-2.5,22,1.3,.35,'#a8a69c').quad((-11,-1.4,-2.6),(11,-1.4,-2.6),(11,-1.4,2),(-11,-1.4,2),(0,-1,0),g)
    for i in range(11):o.cj(-10+i*2,-.1,-2.5,.22,1.0,.26,'#a8a69c')
    o.cj(0,.75,-2.5,22,.16,.36,'#a8a69c').cj(0,.32,-2.5,22,.12,.2,'#a8a69c');return o
def central():# sala de máquinas al pie
    o=Obra();h='#cfcabd';o.cj(0,-1,6,26,9,11,h).moldura(0,7.6,6,26,11,h,.8,.45).cj(0,-1,.4,26.4,1.8,.4,'#8f8d85')
    for i in range(7):x=-11.1+i*3.7;o.vano(x,1.2,.48,2.4,4.6,est=2,marco='#b2b0a3').cj(x+1.85,-1,.3,.45,8.8,.5,osc(h,.92))
    o.cj(17,-1,6,7,5.5,9,h).moldura(17,4.2,6,7,9,h,.5,.3).vano(17,0,1.48,2.6,3.4,est=2)
    for x in(-9,-3,3,9):o.cj(x,8.6,6,1.2,1.4,1.2,'#8d9496').tb(x,10,6,.5,.4,'#8d9496',n=10)
    for i in range(3):# transformadores y torre
        x=-20+i*2.8;o.cj(x,-1,3,1.8,2.6,2.2,'#8d9496');[o.barra((x+d,1.6,3),(x+d,3.0,3),.12,'#7a2f20',6) for d in(-.5,0,.5)]
        for k in range(5):o.cj(x-.75+k*.37,-.7,1.8,.08,2.0,.35,'#5d5f60')
    for l in(-1,1):
        for m in(-1,1):o.barra((-17+l*1.6,-1,9+m*1.6),(-17+l*.3,20,9+m*.3),.09,'#8d9496',4)
    for y,w in((15,4.2),(17.5,3.4),(20,2.4)):o.barra((-17-w,y,9),(-17+w,y,9),.10,'#8d9496',4);[o.barra((-17+l*w,y,9),(-17+l*w,y-1.0,9),.10,'#7a2f20',5) for l in(-1,1)]
    for y in range(0,18,3):
        e=1.6-(1.3*y/21);f=1.6-(1.3*(y+3)/21)
        for l in(-1,1):o.barra((-17-e*l,y-1,9-e),(-17+f*l,y+2,9-f),.045,'#8d9496',4).barra((-17-e,y-1,9-e*l),(-17-f,y+2,9+f*l),.045,'#8d9496',4)
    return o
def compuertas():# El Carrizal: vertedero de hormigón con compuertas, puente de servicio y casetas. Coronamiento y=0; agua del lado -z
    o=Obra();h='#b3b1a8';g='#8f8d85';W=6;n=6
    for i in range(n+1):
        x=(i-n/2)*W;o.cj(x,-16,2,1.3,17.5,16,h if i%2 else osc(h,.95)).tb(x,-16,-6,.65,17.5,h,n=14).cj(x,1.5,2,1.9,.35,14.5,g).cj(x,1.8,-1.5,1.3,5.2,2.2,h).cj(x,7,-1.5,1.7,.3,2.8,g)
        for k in range(5):o.cj(x,-14+k*3.1,-6.55,1.0,.07,.1,g)
    for i in range(n):
        x=(i-n/2+.5)*W;m=8;R=7.5;c=(-2.5+R,-3.5);A=[math.pi*.78+k/m*.62 for k in range(m+1)];q=[(c[0]+math.cos(a)*R,c[1]+math.sin(a)*R-1.5) for a in A]
        for u,v in zip(q,q[1:]):o.quad((x-2.33,u[1],u[0]),(x+2.33,u[1],u[0]),(x+2.33,v[1],v[0]),(x-2.33,v[1],v[0]),(0,.2,-1),'#a2402c')
        for d in(-1.5,0,1.5):[o.cj(x+d,min(u[1],v[1]),(u[0]+v[0])/2-.08,.16,abs(u[1]-v[1])+.02,.18,'#7a2f20') for u,v in zip(q,q[1:])]
        o.quad((x-2.35,-14,-1.5),(x+2.35,-14,-1.5),(x+2.35,-9.2,.8),(x-2.35,-9.2,.8),(0,.4,-1),g)
        for d in(-1.7,1.7):o.barra((x+d,-4,-2.2),(x+d,7,-1.6),.05,'#3a3d40',4)
    L=n*W+3;o.cj(0,7.3,-1.5,L,.5,3.4,h).cj(0,1.85,5.5,L,.6,6.6,'#a8a69c').baranda((-L/2,7.8,-3.1),(L/2,7.8,-3.1),1.0,1.5,'#d9c23a',.04).baranda((-L/2,2.45,2.3),(L/2,2.45,2.3),1.1,1.5,'#8d9496',.045)
    for i in range(n):x=(i-n/2+.5)*W;o.cj(x,7.8,-1.4,2.6,1.9,2.0,'#cfcabd').cj(x,9.7,-1.4,3.0,.22,2.5,'#8d9496').vano(x,8.35,-2.41,1.2,.8,est=2,simple=1)
    for l in(-1,1):o.cj(l*(L/2+2.4),-16,2,5,24,7,h).cj(l*(L/2+2.4),8,2,5.6,.5,7.6,g).cj(l*(L/2+2.4),8.5,2,4.2,3.2,5.4,'#cfcabd').cj(l*(L/2+2.4),11.7,2,4.8,.3,6.2,'#a2402c').vano(l*(L/2+2.4),9.1,-.72,2.6,1.6,est=2).vano(l*(L/2+2.4),2,-1.52,1.6,2.4,est=2)
    return o
def torre():# torre de toma metida en el agua, con pasarela
    o=Obra();h='#c9c5bb';o.tb(0,-16,0,3.4,20,h,n=26,t=.92).tb(0,4,0,4.0,.5,'#8f8d85',n=26).tb(0,4.5,0,2.9,3.6,'#e4e2da',n=22).tb(0,8.1,0,3.4,.3,'#8f8d85',n=22).tb(0,8.4,0,3.2,1.5,'#a2402c',n=22,t=.05)
    for y in range(-14,4,3):o.tb(0,y,0,3.44,.14,'#a59c8c',n=26,tapa=False)
    for i in range(8):A=i/8*6.283;o.cj(math.cos(A)*2.86,5.5,math.sin(A)*2.86,1.0,1.5,.14,'#24333a',r=-A+math.pi/2,mat='lisa')
    for i in range(18):A,B=i/18*6.283,(i+1)/18*6.283;o.baranda((math.cos(A)*3.8,4.5,math.sin(A)*3.8),(math.cos(B)*3.8,4.5,math.sin(B)*3.8),1.0,3,'#d9c23a',.035)
    o.cj(0,3.9,19,2.2,.45,32,'#a8a69c')
    for l in(-1,1):o.baranda((l*1.0,4.35,3.6),(l*1.0,4.35,35),1.0,1.6,'#8d9496',.035)
    for z in(12,22,32):o.cj(0,-16,z,1.1,19.9,1.6,h)
    return o
def hornear(o,nr=34,R=7.,piso=True):
    V=[];F=[];b=0;L=[]
    for k,g in o.g.items():v=np.concatenate(g[0]);f=np.concatenate(g[2]);V.append(v);F.append(f+b);b+=len(v)
    A=np.concatenate(V);T=BVHTree.FromPolygons(A.tolist(),np.concatenate(F).tolist());D=[]
    for i in range(nr):z=(i+.5)/nr;a=i*2.39996;r=math.sqrt(1-z*z);D.append((r*math.cos(a),r*math.sin(a),z))
    cache={};out=[]
    for (k,g),v in zip(o.g.items(),V):
        N=np.concatenate(g[1]);rn=np.concatenate(g[3]);f=np.concatenate(g[2]);ao=np.ones(len(v),'f')
        if k[0] not in('vidrio','luz'):
            # si el centro de una cara grande está libre pero la esquina toca otra pieza, corre el punto apenas hacia adentro
            ce=np.zeros_like(v);ct=np.zeros(len(v))
            for t in f:c=v[t].mean(0);ce[t]+=c;ct[t]+=1
            ce/=np.maximum(ct,1)[:,None]
            for i in range(len(v)):
                n=N[i];p=v[i]+(ce[i]-v[i])*min(.12,.25/max(.01,np.linalg.norm(ce[i]-v[i])))+n*.03;key=(round(p[0]*8),round(p[1]*8),round(p[2]*8),round(n[0]*2),round(n[1]*2),round(n[2]*2))
                if key in cache:ao[i]=cache[key];continue
                u=np.cross(n,(0,1,0) if abs(n[1])<.9 else (1,0,0));u/=np.linalg.norm(u);w=np.cross(n,u);s=0;q=Vector(p.tolist());tot=0
                for d in D:
                    e=u*d[0]+w*d[1]+n*d[2];wt=d[2]*.6+.4;tot+=wt;h=T.ray_cast(q,Vector(e.tolist()),R)
                    c=1 if h[0] is None else min(1,h[3]/R)**1.1
                    if piso and e[1]<-.05:c=min(c,.55+.45*min(1,max(0,p[1]+1)/4))
                    s+=wt*c
                ao[i]=cache[key]=s/tot
        else:ao=np.where(rn>=0,rn,.5)
        out.append(dict(m=k[0],c=k[1],V=v,N=N,F=f,O=ao.astype('f')))
    return out
if __name__=='__main__':
    pl=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/planos_edificios.json'));que=sys.argv[1:] or [*MAS,'contrafuerte','vertedero','central','compuertas','torre'];os.makedirs('/tmp/ed/np',exist_ok=True)
    for k in que:
        rs=np.random.RandomState(5)
        if k in MAS:o=Obra();arma(o,[] if k=='antena' else pl[k],OP.get(k,{}));MAS[k](o)
        else:o=globals()[k]()
        if k=='antena':
            arma(o,[c for c in pl[k] if c[0]!='cara'],OP['antena'])
        p=hornear(o);np.save(f'/tmp/ed/np/{k}.npy',np.array(p,dtype=object),allow_pickle=True);print(k,len(p),'partes',sum(len(q['V']) for q in p),'vértices',sum(len(q['F']) for q in p),'triángulos',flush=True)

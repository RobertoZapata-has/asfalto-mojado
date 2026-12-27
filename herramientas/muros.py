# Materiales de los edificios de cada departamento: texturas grises con relieve (el color lo pone el juego) y las ventanas
import cv2,numpy as np
T='/home/claude/asfalto-mojado/tex/';N=512;rg=np.random.default_rng(3)
fr=np.fft.fftfreq(N)*N;F=np.hypot(*np.meshgrid(fr,fr));F[0,0]=1
def ru(b,lo=0,sx=1,sy=1):
    fx,fy=np.meshgrid(fr*sx,fr*sy);G=np.hypot(fx,fy);G[0,0]=1;z=np.fft.ifft2(np.fft.fft2(rg.normal(0,1,(N,N)))*G**-b*(F>lo)).real;return ((z-z.mean())/z.std()).astype('f')
def bl(a,s):return cv2.GaussianBlur(np.tile(a,(3,3)),(0,0),s)[N:2*N,N:2*N]
Y,X=np.mgrid[0:N,0:N].astype('f')
def luz(h,k=1.): # luz de arriba a la izquierda y sombra en los huecos
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2;gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2;n=1/np.sqrt(1+(gx*k)**2+(gy*k)**2);return np.clip((.80+(gx*.45+gy*.75)*k)*n/.80,.35,1.45)*np.clip(1+(h-bl(h,7))*.10*k,.55,1.12)
def gris(n,al,h,k,q=80,tin=None):
    c=(al*luz(h,k));c=c/np.percentile(c,90)*.93;c=np.repeat(c[...,None],3,2)
    if tin is not None:c*=tin
    cv2.imwrite(T+n+'.jpg',(c.clip(0,1)*255).astype('u1'),[1,q])
def bloques(fil,col,j,des=.5,r=0): # hiladas trabadas: devuelve distancia al borde y un número por pieza
    H,W=N/fil,N/col;f=np.floor(Y/H);x=(X+(f%2)*W*des)%N;c=np.floor(x/W);dx=np.minimum(x-c*W,(c+1)*W-x);dy=np.minimum(Y-f*H,(f+1)*H-Y);R=rg.random((fil,col));return np.clip(np.minimum(dx,dy)/j,0,1),R[f.astype(int)%fil,c.astype(int)%col]
# ladrillo visto (32 hiladas x 8)
w=ru(1.1,8);b,r=bloques(28,8,3.2);b=np.clip(b+w*.10,0,1);gris('m_ladrillo',np.where(b>.55,.62+.42*r+w*.05,.98+w*.04)*(1+.07*ru(1.6)),bl(b,.8)*3+ru(.8,20)*.25,.55,82)
# piedra en bloques irregulares
b,r=bloques(8,5,5,.37);n=ru(1.5,3);b2=bl(np.clip(b+n*.12,0,1),1.2);gris('m_piedra',(.78+.18*r+n*.035+ru(.7,20)*.03)*(.55+.45*b2),b2*5+n*1.1+ru(.9,10)*.6,.34,82)
# teja colonial: canales verticales y escalones
ca=16;p=np.abs(np.sin(X/N*np.pi*ca));fi=16;q=(Y/N*fi)%1;r=rg.random((fi,ca*2))[(Y/N*fi).astype(int)%fi,(X/N*ca).astype(int)%(ca*2)];h=p**.7*9+(q)*4;gris('m_teja',(.55+.5*r+ru(1.4)*.06)*np.where(q<.10,.45,1)*(.5+.5*p),bl(h,.8),.30,82)
# chapa acanalada con chorreaduras de óxido
h=np.sin(X/N*2*np.pi*22)*2.6;ox=np.clip(ru(1.5,2,.16,1)-.7,0,1.5);jy=np.where((Y%256)<5,.62,1);tin=np.stack([1-.55*ox/1.5,1-.32*ox/1.5,1-.05*ox/1.5],-1);gris('m_chapa',(.88+.05*ru(1.2,2,.12,1))*jy,h,.42,80,tin)
# hormigón con encofrado de tablas y agujeros
ta=np.floor(Y/N*20);r=rg.random(20)[ta.astype(int)%20];hy=(Y/N*20)%1;ag=np.ones((N,N),'f')
for cx in(64,192,320,448):
    for cy in(64,192,320,448):cv2.circle(ag,(cx,cy),5,.35,-1,cv2.LINE_AA)
j=np.where((X%256<2.5)|(Y%256<2.5),.6,1.);gris('m_hormigon',(.80+.13*r+.06*ru(1.5)-.10*np.clip(ru(1.3,2,.10,1)-.3,0,2))*bl(ag,.7)*j,np.where(hy<.09,-1.6,0)+ru(.9,14)*.5+r*1.2,.55,80)
# adobe: barro alisado a mano, paja y grietas
n=ru(1.7,2);h=n*5+ru(1.,12)*.9;pj=np.zeros((N,N),'f')
for _ in range(1500):
    x,y=rg.integers(0,N,2);a=rg.normal(0,.9);l=rg.uniform(4,15);cv2.line(pj,(int(x),int(y)),(int(x+l*np.cos(a)),int(y+l*np.sin(a))),float(rg.uniform(.2,1)),1,cv2.LINE_AA)
gr=np.clip(1-np.abs(ru(1.6,3))*22,0,1)*(ru(1.6,1)>.4);gris('m_adobe',(.80+.10*n*.6+.16*pj)*(1-.5*gr),h-gr*4,.17,82)
# revoque: salpicado fino, manchas de humedad, chorreaduras y descascarados
n=ru(1.6,1);d=np.clip((ru(1.9,2)-1.9)*4,0,1);ch=np.clip(ru(1.5,3,.07,1)-.5,0,2);gris('m_revoque',(.90+.04*n-.07*ch)*(1-.13*d),ru(.75,24)*.55+n*.9-bl(d,1)*1.8,.34,82)
# tablas de madera
ta=8;r=rg.random(ta)[(X/N*ta).astype(int)%ta];hx=(X/N*ta)%1;v=ru(1.4,3,.05,1);v=np.sin(v*5+r*20)*.5;gris('m_madera',(.66+.28*r+.10*v+.05*ru(1.3,4,.08,1))*np.where((hx<.03)|(hx>.97),.35,1),v*.8+np.where((hx<.04)|(hx>.96),-3,0),.4,80)
# paneles claros (Le Parc, antena)
b,r=bloques(4,4,2.4,0);gris('m_panel',(.90+.08*r+.03*ru(1.6)-.05*np.clip(ru(1.4,2,.08,1),0,2))*(.5+.5*b),bl(b,.8)*2,.5,80)
# ── ventanas: 4 modelos; arriba prendidas, abajo apagadas (rgb)
V=256
def grad(a,b):t=np.linspace(0,1,V)[:,None,None];return (np.array(a)*(1-t)+np.array(b)*t)*np.ones((V,V,3))
def vent(k,on):
    im=np.zeros((V,V,3),'f');xx,yy=np.meshgrid(np.arange(V),np.arange(V));mar=np.array([.80,.76,.68])if k!=1 else np.array([.20,.30,.24])
    if on:
        g=grad([1.0,.80,.48],[.92,.58,.26]);g*=(1.15-.5*np.hypot((xx-V*.5)/V,(yy-V*.32)/V)[...,None]);cv2.circle(g,(int(V*.5),int(V*.26)),13,(1.6,1.4,1.0),-1,cv2.LINE_AA);cv2.rectangle(g,(0,int(V*.74)),(int(V*.38),V),(.30,.17,.09),-1);cv2.rectangle(g,(int(V*.62),int(V*.52)),(int(V*.80),V),(.36,.21,.11),-1);g=cv2.GaussianBlur(g.astype('f'),(0,0),2.2)
    else:
        g=grad([.36,.47,.56],[.07,.10,.13]);d=(xx+yy*.55)%300;g+=np.where((d>70)&(d<120)|(d>136)&(d<148),.10,0)[...,None]*np.linspace(1,.2,V)[:,None,None];g=g.astype('f')
    if k in(0,2): # cortinas
        for s in(0,1):
            w=V*(.27 if k==0 else .17);m=(xx<w+12*np.sin(yy/60.))if s==0 else(xx>V-w-12*np.sin(yy/50.+1));p=(.72+.28*np.sin(xx/3.4+np.sin(yy/70.)));c=np.array([1.,.86,.62])*1.0 if on else np.array([.55,.52,.47])*.72;g[m]=(c*p[...,None])[m]
    if k==1: # postigos de madera verde a medio abrir
        for a,b in((0,V*.24),(V*.76,V)):m=(xx>=a)&(xx<b);p=(.55+.45*((yy%11)/11.));c=np.array([.20,.33,.25])*(.75 if on else 1);g[m]=(c*p[...,None])[m]
    if k==3: # puerta de dos hojas con cuarterones
        t=.75+.25*np.sin(xx/2.1+np.sin(yy/33.)*1.5);g=(np.array([.42,.25,.13])*t[...,None]*(.9 if on else 1)).astype('f')
        for x0 in(18,140):
            for y0,y1 in((14,92),(104,168),(180,244)):
                cv2.rectangle(g,(x0,y0),(x0+98,y1),(.13,.075,.04),3,cv2.LINE_AA);cv2.line(g,(x0+3,y1+2),(x0+99,y1+2),(.62,.40,.22),2,cv2.LINE_AA);cv2.line(g,(x0+101,y0),(x0+101,y1),(.62,.40,.22),2,cv2.LINE_AA)
                if y0==14:cv2.rectangle(g,(x0+10,y0+10),(x0+88,y1-10),(1.,.75,.4)if on else(.14,.19,.23),-1)
        cv2.line(g,(128,0),(128,V),(.05,.03,.02),4);cv2.circle(g,(141,140),5,(.9,.75,.4),-1,cv2.LINE_AA);mar=np.array([.70,.66,.58])
    im=g
    if k!=3:
        for a,b in(((V*.5,0),(V*.5,V)),((0,V*.36),(V,V*.36)))+((((0,V*.68),(V,V*.68)),)if k==2 else()):
            p,q=tuple(map(int,a)),tuple(map(int,b));cv2.line(im,(p[0]+3,p[1]+4),(q[0]+3,q[1]+4),(.04,.04,.04),8,cv2.LINE_AA);cv2.line(im,p,q,tuple(mar*(.62 if on else .95)),8,cv2.LINE_AA);cv2.line(im,(p[0]-2,p[1]-2),(q[0]-2,q[1]-2),tuple(mar*(.8 if on else 1.15)),2,cv2.LINE_AA)
    e=14;f=mar*(.55 if on else .92);im[:e]=f*.62;im[:, :e]=f*.85;im[:, -e:]=f*1.05;im[-e-6:]=f*1.18;s=im[e:e+16,e:-e];s*=np.linspace(.35,1,16)[:,None,None];im[:, e:e+3]*=.5;im[-e-9:-e-6]*=.45;return im
A=np.vstack([np.hstack([vent(k,on) for k in range(4)]) for on in(1,0)]);cv2.imwrite(T+'m_ventana.jpg',(A[...,::-1].clip(0,1)*255).astype('u1'),[1,86])
L=[cv2.imread(T+f'm_{n}.jpg') for n in('ladrillo','piedra','teja','chapa','hormigon','adobe','revoque','madera','panel')];cv2.imwrite('/tmp/ar/mu.jpg',np.vstack([np.hstack([cv2.resize(x,(340,340),interpolation=3) for x in L[i:i+3]]) for i in(0,3,6)]+[cv2.resize(cv2.imread(T+'m_ventana.jpg'),(1020,510))]))

# olitas del embalse: mapa de relieve que se repite
fx,fy=np.meshgrid(fr,fr);K=np.hypot(fx,fy);K[0,0]=1;D=np.abs(fx*.8+fy*.6)/K;S=np.exp(-((K-11)/9)**2)*(.25+D**2)+.30*np.exp(-((K-34)/20)**2);h=np.fft.ifft2(np.fft.fft2(rg.normal(0,1,(N,N)))*S).real;h/=h.std()
gx=(np.roll(h,-1,1)-np.roll(h,1,1));gy=(np.roll(h,-1,0)-np.roll(h,1,0));e=np.hypot(gx,gy).std()*3.2;im=np.stack([np.clip((h+3)/6,0,1),np.clip(.5+gy/e*.5,0,1),np.clip(.5+gx/e*.5,0,1)],-1);cv2.imwrite(T+'agua-n.jpg',(im*255).astype('u1'),[1,88])

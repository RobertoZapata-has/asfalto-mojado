import numpy as np,cv2,re,math,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
rng=np.random.default_rng(4);D='/tmp/bl/'
def ruido(w,h,e,o=4):
    r=np.zeros((h,w),np.float32);a=1;s=0
    for k in range(o):
        n=rng.random((max(2,int(h/e*2**k))+2,max(2,int(w/e*2**k))+2)).astype(np.float32);r+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);s+=a;a*=.5
    return r/s
# madera del banco: tablones gastados con grasa
W=2600;m=np.zeros((W,W,3),np.float32);alt=np.zeros((W,W),np.float32);y=0;xs=np.arange(W)
while y<W:
    h=int(rng.integers(330,460));h=min(h,W-y);g=ruido(W,h,1,1) if 0 else cv2.resize(rng.random((h//3+1,26)).astype(np.float32),(W,h),interpolation=cv2.INTER_CUBIC)
    f=cv2.GaussianBlur(cv2.resize(rng.random((h,60)).astype(np.float32),(W,h),interpolation=cv2.INTER_CUBIC),(0,0),.8);o=ruido(W,h,500,3)
    anillo=.5+.5*np.sin((np.arange(h)[:,None]/h*9+o*9+g*1.4)*2*np.pi/1.6);t=.52+.22*anillo*.6+.35*(f-.5)+.3*(o-.5);t*=rng.uniform(.8,1.1)
    c=np.stack([t*.20,t*.34,t*.52],2);m[y:y+h]=c;alt[y:y+h]=t*.35+.5;b=np.minimum(np.arange(h),h-1-np.arange(h))[:,None];k=np.clip(b/9,0,1);m[y:y+h]*=(.15+.85*k)[:,:,None];alt[y:y+h]*=k**.6;y+=h
gr=np.clip((ruido(W,W,700)-.5)*4,0,1)[:,:,None];m*=1-.6*gr
for _ in range(130):
    x,yy=rng.integers(0,W,2);an=rng.normal(0,.35);l=rng.integers(40,420);cv2.line(alt,(int(x),int(yy)),(int(x+l*math.cos(an)),int(yy+l*math.sin(an))),.3,1,cv2.LINE_AA);cv2.line(m,(int(x),int(yy)),(int(x+l*math.cos(an)),int(yy+l*math.sin(an))),(.2,.3,.42),1,cv2.LINE_AA)
cv2.imwrite(D+'mad.png',np.clip(m,0,1)*255);cv2.imwrite(D+'mad_h.png',np.clip(alt,0,1)*255)
# tinta: texto a mano, letra por letra, con pulso y presión distintos
def mano(txt,ft,tam,W,H,pos,inter,pend=0,sem=1,gr=0):
    r=np.random.default_rng(sem);f=ImageFont.truetype(D+ft,tam);L=Image.new('L',(W,H),0);y=pos[1]
    for li in txt.split('\n'):
        x=pos[0]+r.uniform(-14,14);y0=y;pe=pend+r.normal(0,.006)
        for ch in li:
            aw=f.getlength(ch);
            if ch!=' ':
                g=Image.new('L',(int(aw+tam*1.6),int(tam*2.6)),0);ImageDraw.Draw(g).text((tam*.8,tam*.7),ch,font=f,fill=255,stroke_width=gr,stroke_fill=255);g=g.rotate(r.normal(0,1.7)-math.degrees(pe),resample=3,center=(tam*.8,tam*1.6));p=r.uniform(.78,1);g=g.point(lambda v:int(v*p));t=Image.new('L',(W,H),0);t.paste(g,(int(x-tam*.8),int(y0-tam*.7+r.normal(0,tam*.018))));L=Image.fromarray(np.maximum(np.asarray(L),np.asarray(t)))
            x+=aw*r.uniform(.96,1.03);y0+=aw*pe
        y+=inter
    return np.asarray(L).astype(np.float32)/255
# hoja de cuaderno
PW,PH=2100,1560;fi=ruido(PW,PH,260,5);fb=cv2.GaussianBlur(rng.random((PH,PW)).astype(np.float32),(0,0),1.1);p=np.ones((PH,PW,3),np.float32)*np.array([.74,.86,.91],np.float32)
p*=(1-.07*np.clip((fi-.42)*2.4,0,1))[:,:,None]**np.array([1.7,1.15,.8]);p*=(.955+.09*(fb-fb.mean())/fb.std()*.25+.045)[:,:,None]
yy,xx=np.mgrid[0:PH,0:PW].astype(np.float32);bo=np.minimum(np.minimum(xx,PW-xx),np.minimum(yy,PH-yy));q=np.exp(-bo/110)*(.6+.8*ruido(PW,PH,130));p*=(1-.16*q)[:,:,None]**np.array([1.6,1.15,.75])
I=212;Y0=292
for k in range(8):
    yl=Y0+k*I;cv2.line(p,(0,yl),(PW,yl+3),tuple(float(v) for v in p[min(yl,PH-1),PW//2]*np.array([.93,.80,.70])),3,cv2.LINE_AA)
cv2.line(p,(205,0),(202,PH),(.50,.52,.80),3,cv2.LINE_AA)
# mate: la marca redonda
def aro(cx,cy,R,f):
    d=np.hypot(xx-cx,yy-cy)+18*(ruido(PW,PH,240,2)-.5);an=np.arctan2(yy-cy,xx-cx);a=(np.exp(-((d-R)/9)**2)+.35*np.exp(-((d-R+16)/20)**2)*(d<R)+.10*(d<R))*(.55+.45*np.sin(an*1.3+1))*f;p[:]*=(1-np.clip(a,0,.8))[:,:,None]**np.array([1.7,1.0,.62])
aro(560,1330,235,.42)
for x,yq,s in[]: # dedo con grasa
    d=np.hypot((xx-x)/1,(yy-yq)/1.35);p*=(1-.38*np.exp(-(d/s)**4)*(.55+.45*np.sin(d*.42+ruido(PW,PH,90,2)*5)))[:,:,None]
FT=sys.argv[1] if len(sys.argv)>1 else 'nothing-you-could-do.ttf';TM=int(sys.argv[2]) if len(sys.argv)>2 else 118
asc=ImageFont.truetype(D+FT,TM).getmetrics()[0]
t=mano((['Dieciocho departamentos,\ndieciocho testigos. Que cada\nuno te cuente lo que vio.\nLa otra llave, a su tiempo.','Si estás leyendo esto, ya sabés\nla verdad. El freno lo dejé como\nestaba: sacale fotos antes de\narreglarlo. Después, corré.'][int(sys.argv[3])]),FT,TM,PW,PH,(255,Y0-asc+4),I,-.008,3,2)
z=mano('Z',FT,520,PW,PH,(1500,Y0+3*I+470-int(ImageFont.truetype(D+FT,520).getmetrics()[0])),0,0,5,3);cv2.ellipse(z,(1640,1475),(270,24),-5,172,350,1,8,cv2.LINE_AA)
ti=np.maximum(t,z);ti=np.clip(ti*(.80+.4*(ruido(PW,PH,46,3)-.5)*2)+.0,0,1);ti=np.clip(cv2.GaussianBlur(ti,(0,0),1.1)*1.12,0,1)[:,:,None];tin=np.array([.30,.13,.085],np.float32);p=p*(1-ti)+tin*ti*(.8+.3*fb[:,:,None])
al=np.ones((PH,PW),np.float32);# borde izquierdo arrancado y agujeros del espiral
bz=22+20*(ruido(3,PH,40,4)[:,1]-.5)*2
for r in range(PH):al[r,:int(max(0,bz[r]))]=0
for k in range(20):
    c=40+k*78;cv2.rectangle(al,(0,c),(int(34+rng.uniform(0,12)),c+26),0,-1)
al=cv2.GaussianBlur(al,(0,0),1.2);cv2.imwrite(D+'hoja.png',np.dstack([np.clip(p,0,1),al])*255)
# mapa viejo doblado
s=open('/home/claude/asfalto-mojado/index.html').read();i=s.index('const DEPTOS=');blk=s[i:s.index('\n',i)];ds=re.findall(r'\["(M[^"]+)"',blk)
import cairosvg
b=[float(v) for d in ds for v in re.findall(r'-?[\d.]+',d)];X=b[0::2];Y=b[1::2];x0,x1,y0_,y1=min(X),max(X),min(Y),max(Y);w=x1-x0+90;h=y1-y0_+90
cols=['#d9c79a','#cfc29b','#d8bd93','#c9c39a','#dccfa6'];svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0-45} {y0_-45} {w} {h}" width="1400" height="{1400*h/w}"><rect x="{x0-45}" y="{y0_-45}" width="{w}" height="{h}" fill="#e2d6b4"/>'+''.join(f'<path d="{d}" fill="{cols[k%5]}" stroke="#7b5c3c" stroke-width="1.6"/>' for k,d in enumerate(ds))+f'<path d="M{x0-20} {y0_+60}L{x1} {y0_+75}M{(x0+x1)/2} {y0_}L{(x0+x1)/2-30} {y1}M{x0} {y0_+200}L{x1} {y0_+170}" fill="none" stroke="#b03a2a" stroke-width="2.6"/></svg>'
cairosvg.svg2png(bytestring=svg.encode(),write_to=D+'mapa.png');mp=cv2.imread(D+'mapa.png').astype(np.float32)/255;H_,W_=mp.shape[:2];mp*=(1-.16*np.clip((ruido(W_,H_,420,5)-.45)*2.4,0,1))[:,:,None]
for k in(1,2):cv2.line(mp,(W_*k//3,0),(W_*k//3,H_),(.5,.62,.7),3)
cv2.line(mp,(0,H_//2),(W_,H_//2),(.5,.62,.7),3);cv2.imwrite(D+'mapa.png',mp*255)

import json
CW,CH=2000,680;a=np.ones((CH,CW,3),np.float32)*.62;br=cv2.resize(rng.random((CH,40)).astype(np.float32),(CW,CH),interpolation=cv2.INTER_CUBIC);a*=(.93+.14*br+.10*(ruido(CW,CH,300)-.5))[:,:,None];ox=np.clip((ruido(CW,CH,90,6)-.57)*5,0,1);a=a*(1-.55*ox[:,:,None])+np.array([.14,.22,.33],np.float32)*.55*ox[:,:,None];ro=.30+.45*ox+.15*br
for _ in range(260):
    x,y=rng.integers(0,CW),rng.integers(0,CH);an=rng.normal(0,1.2);l=rng.integers(20,260);c=float(rng.uniform(.4,.85));cv2.line(a,(int(x),int(y)),(int(x+l*math.cos(an)),int(y+l*math.sin(an))),(c,c,c),1,cv2.LINE_AA)
cv2.imwrite(D+'chapa.png',np.clip(a,0,1)*255);cv2.imwrite(D+'chapa_r.png',np.clip(ro,0,1)*255)
r=Image.new('L',(CW,CH),0);d=ImageDraw.Draw(r);f=ImageFont.truetype('/tmp/bl/placa.ttf',420);tx='18 MZA 02';w=d.textlength(tx,font=f);d.text(((CW-w)/2,CH/2),tx,font=f,fill=255,anchor='lm');d.rounded_rectangle((34,34,CW-34,CH-34),50,outline=255,width=16);r=np.asarray(r)[:,::-1].astype(np.float32)/255;cv2.imwrite(D+'chapa_h.png',(1-cv2.GaussianBlur(r,(0,0),6))*255)
for L in 'ELZURDOSTANP':
    r2=np.random.default_rng(ord(L));ft=ImageFont.truetype(D+'permanent-marker.ttf',730);g=Image.new('L',(CW,CH),0);ImageDraw.Draw(g).text((CW/2,CH/2),L,font=ft,fill=255,anchor='mm',stroke_width=9,stroke_fill=255);g=g.rotate(float(r2.normal(0,4)),resample=3,center=(CW/2,CH/2));k=np.asarray(g).astype(np.float32)/255;se=cv2.resize(r2.random((CH//2,CW//26)).astype(np.float32),(CW,CH),interpolation=cv2.INTER_CUBIC);M=cv2.getRotationMatrix2D((CW/2,CH/2),24,1.5);se=cv2.warpAffine(se,M,(CW,CH));k=k*np.clip(1.18-np.clip(se-.70,0,1)*3.2,0,1)
    if L in 'EZRTP':
        ys,xs=np.where(k>.8);x=int(np.quantile(xs,.3));y=int(ys[np.abs(xs-x)<6].max());cv2.line(k,(x,y-8),(x+2,y+int(r2.integers(50,95))),.95,9,cv2.LINE_AA);
    cv2.imwrite(D+f'let_{L}.png',np.clip(k,0,1)*255)

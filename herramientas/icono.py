import cv2,numpy as np,cairocffi as C,math
S=1024
n=cv2.imread('ico_n.png').astype(np.float32);b=cv2.imread('ico_b.png').astype(np.float32)
al=np.clip(1-(b-n).mean(2)/255,0,1);al[al<.03]=0
ys,xs=np.where(al>.5);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();print(x0,x1,y0,y1)
def rgb(h):return [int(h[i:i+2],16)/255 for i in(1,3,5)]
def fondo():
    s=C.ImageSurface(C.FORMAT_RGB24,S,S);c=C.Context(s)
    g=C.LinearGradient(0,0,0,640)
    for t,h in((0,'#e2341d'),(.45,'#ff7a1c'),(1,'#ffd21f')):g.add_color_stop_rgb(t,*rgb(h))
    c.set_source(g);c.paint()
    c.set_source_rgba(1,.93,.55,.95);c.arc(512,400,235,0,7);c.fill()
    def cerro(p,h):
        c.set_source_rgb(*rgb(h));c.move_to(0,S);[c.line_to(*q) for q in p];c.line_to(S,S);c.fill()
    cerro([(0,470),(90,400),(170,440),(300,300),(380,372),(440,330),(560,455),(690,350),(800,250),(900,345),(960,315),(1024,370)],'#7a2438')
    c.set_source_rgb(*rgb('#ffe9c8'))
    for p in([(300,300),(248,358),(280,350),(303,376),(326,348),(362,356)],[(800,250),(738,309),(772,304),(800,340),(830,305),(862,309)]):
        c.move_to(*p[0]);[c.line_to(*q) for q in p[1:]];c.fill()
    cerro([(0,560),(120,500),(260,560),(420,520),(620,570),(800,500),(930,545),(1024,505)],'#3d1a33')
    g=C.LinearGradient(0,600,0,S);g.add_color_stop_rgb(0,*rgb('#1c2c33'));g.add_color_stop_rgb(1,*rgb('#0a1417'));c.set_source(g);c.rectangle(0,610,S,414);c.fill()
    c.set_source_rgb(*rgb('#ffd21f'))
    for a,b_ in((-1,1),):
        for x in(-1,1):c.move_to(512+x*330,610);c.line_to(512+x*352,610);c.line_to(512+x*760,S);c.line_to(512+x*690,S);c.fill()
    return np.frombuffer(s.get_data(),np.uint8).reshape(S,S,4)[:,:,:3].astype(np.float32).copy()
def arma(ancho,base):
    f=fondo();k=ancho/(x1-x0);M=np.float32([[k,0,512-k*(x0+x1)/2],[0,k,base-k*y1]])
    N=cv2.warpAffine(n,M,(S,S),flags=cv2.INTER_AREA);A=cv2.warpAffine(al.astype(np.float32),M,(S,S),flags=cv2.INTER_LINEAR)[...,None]
    # reflejo en el asfalto mojado y sombra
    R=np.float32([[k,0,M[0,2]],[0,-k*.8,base+k*.8*y1-6]]);r=cv2.warpAffine(n,R,(S,S));ra=cv2.warpAffine(al.astype(np.float32),R,(S,S));r=cv2.GaussianBlur(r,(0,0),9);ra=cv2.GaussianBlur(ra,(0,0),9)[...,None]
    y=np.arange(S)[:,None,None];fa=np.clip(1-(y-base)/210,0,1)*(y>base-20)*.6
    f=f*(1-ra*fa)+r*fa
    sh=np.zeros((S,S),np.float32);cv2.ellipse(sh,(512,int(base-8)),(int(ancho*.5),26),0,0,360,1,-1);sh=cv2.GaussianBlur(sh,(0,0),14)[...,None];f*=1-.75*sh
    o=f*(1-A)+N
    # brillo de los faros
    m=((N.min(2)>225)&(np.arange(S)[:,None]>base-k*(y1-y0)*.62)&(np.arange(S)[:,None]<base-k*(y1-y0)*.2)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)).astype(np.float32)
    gl=cv2.GaussianBlur(m,(0,0),ancho*.022)*.75+cv2.GaussianBlur(m,(0,0),ancho*.07)*.8;o=o+gl[...,None]*np.float32([170,225,255])
    return np.clip(o,0,255).astype(np.uint8)
D='/home/claude/asfalto-mojado/'
a=arma(880,800);m=arma(720,730)
mk=np.zeros((S,S),np.uint8);q=190;cv2.rectangle(mk,(q,0),(S-q,S),255,-1);cv2.rectangle(mk,(0,q),(S,S-q),255,-1);[cv2.circle(mk,(x,y),q,255,-1,cv2.LINE_AA) for x in(q,S-1-q) for y in(q,S-1-q)]
A=np.dstack([a,mk])
for t in(512,192):cv2.imwrite(D+f'icono-{t}.png',cv2.resize(A,(t,t),interpolation=cv2.INTER_AREA))
cv2.imwrite(D+'icono-maskable.png',cv2.resize(m,(512,512),interpolation=cv2.INTER_AREA))
# prueba: grande, recorte redondo como en Android y tamaños reales
def pon(i,mask):return (i*(mask[...,None]/255)+240*(1-mask[...,None]/255)).astype(np.uint8)
ci=np.zeros((S,S),np.uint8);cv2.circle(ci,(512,512),410,255,-1)
z=[cv2.resize(pon(a,mk),(560,560)),cv2.resize(pon(m,ci)[102:922,102:922],(560,560))]
p=np.full((560,220,3),240,np.uint8)
for i,(im,ma) in enumerate(((a,mk),(m,ci))):
    w=pon(im,ma);w=w if i==0 else w[102:922,102:922]
    for j,t in enumerate((96,48)):p[40+i*240+j*120:40+i*240+j*120+t,60:60+t]=cv2.resize(w,(t,t),interpolation=cv2.INTER_AREA)
cv2.imwrite('m.jpg',np.hstack(z+[p]))

import cv2,numpy as np
T='/home/claude/asfalto-mojado/tex/'
def llena(i,osc=0): # estira el color de las hojas hacia lo transparente para que no queden bordes
    a=i[...,3].astype('f')/255;c=i[...,:3].astype('f')*a[...,None];o=i[...,:3].astype('f')
    A,C=a.copy(),c.copy();res=np.zeros_like(c);w=np.zeros_like(a)
    for s in(1.5,4,12,40,120):
        x=cv2.GaussianBlur(c,(0,0),s);y=cv2.GaussianBlur(a,(0,0),s);m=(w<.5)&(y>.02);res[m]=(x/np.maximum(y,1e-4)[...,None])[m];w[m]=1
    k=np.clip(a*3,0,1)[...,None];o=o*k+res*(1-k);H=len(o);
    if osc:o[int(H*.865):]*=.55
    return np.dstack([o,i[...,3]]).clip(0,255).astype(np.uint8)
def tira(n,s,q):
    x=np.hstack([llena(cv2.imread(f'pl_{n}{k}.png',-1),n=='alamo') for k in range(3)]);cv2.imwrite(T+s+'.webp',x,[cv2.IMWRITE_WEBP_QUALITY,q])
tira('alamo','alamos',82);tira('pino','pinos',82)
tira('jarilla','jarillas',80);tira('algarrobo','algarrobos',80)
cv2.imwrite(T+'parra.webp',llena(cv2.imread('pl_parra.png',-1)),[cv2.IMWRITE_WEBP_QUALITY,82])
for n in('tierra','pasto','nieve','roca','arena'):cv2.imwrite(T+n+'.jpg',cv2.resize(cv2.imread(f'pl_{n}.png')[...,:3],(768,768),interpolation=cv2.INTER_AREA),[1,80])

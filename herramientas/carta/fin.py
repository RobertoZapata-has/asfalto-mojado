import cv2,numpy as np,glob,json
T='/home/claude/asfalto-mojado/tex/'
r=lambda n:cv2.imread(f'/tmp/bl/r_{n}.png').astype(np.float32)
cv2.imwrite(T+'carta.webp',r('carta').astype(np.uint8),[64,84]);b=r('lisa');p=r('pintada');cv2.imwrite(T+'chapa.webp',b.astype(np.uint8),[64,84])
X0,X1,Y0,Y1=520,980,540,900;V=[]
for l in 'ELZURDOSTANP':
    m=cv2.GaussianBlur(r('m_'+l)[:,:,:1],(0,0),.6)/255;m=(m if m.ndim==2 else m[:,:,0]);ys,xs=np.where(m>.05);print(l,xs.min(),xs.max(),ys.min(),ys.max(),end=' | ')
    som=np.clip(m,0,1);o=np.dstack([p[Y0:Y1,X0:X1],som[Y0:Y1,X0:X1]*255*.95]).astype(np.uint8);cv2.imwrite(T+f'let_{l}.webp',o,[64,82])
    a=som[:,:,None]*.95;V.append(cv2.resize((b*(1-a)+p*a)[450:1000,300:1200],(450,275)))
g=np.vstack([np.hstack(V[i:i+4]) for i in range(0,12,4)]);c=cv2.resize(r('carta'),(825,825));cv2.imwrite('/tmp/bl/m.jpg',np.hstack([g,c]))

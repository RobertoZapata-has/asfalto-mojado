import cv2,numpy as np,re
s=open('/home/claude/asfalto-mojado/herramientas/laminas.py').read();exec(s[:s.index('def tira')])
for e in('platano','olivo','algarrobo'):
    L=[]
    for k in range(3):a=cv2.imread(f'/tmp/ar/pl_{e}{k}.png',-1);L.append(cv2.resize(llena(a),(704,704),interpolation=cv2.INTER_AREA))
    x=np.hstack(L);x[...,:3]=x[...,:3];cv2.imwrite(T+f'arb_{e}.webp',x,[cv2.IMWRITE_WEBP_QUALITY,80])

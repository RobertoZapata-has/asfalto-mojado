import numpy as np,cv2
T='/home/claude/asfalto-mojado/tex/'
L={k:np.load(f'h_{k}l.npy') for k in 'AB'};C={k:np.load(f'h_{k}c.npy') for k in 'AB'}
for k in 'AB':print(k,'luz media',L[k][L[k].sum(-1)>0].mean(),np.percentile(L[k],99),'color',C[k][C[k].sum(-1)>0].mean())
e=.62/np.percentile(L['A'][L['A'].sum(-1)>0],75)*1.42
for k,q in(('A',86),('B',84)):
    l=np.log1p(np.clip(L[k]*e,0,40)).astype('f');l=cv2.medianBlur(l,3);l=cv2.bilateralFilter(l,7,.14,2.2) if k=='B' else cv2.bilateralFilter(l,11,.12,3.5);l=np.expm1(cv2.resize(l,(2048,2048),interpolation=cv2.INTER_LINEAR));x=np.clip(C[k],0,1)*l
    x=x/(1+x*.18);x=np.where(x<.0031308,x*12.92,1.055*np.clip(x,1e-6,None)**(1/2.4)-.055);cv2.imwrite(T+f'taller_{k.lower()}.webp',(np.clip(x[...,::-1],0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])

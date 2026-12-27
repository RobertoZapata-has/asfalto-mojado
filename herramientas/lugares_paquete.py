# Junta los monumentos en mod/lugares.bin (posición de 16 bits + sombra, normal, índices)
import numpy as np,json,struct
J={};B=b''
for k in('redentor','rey','retorno','fuerte'):
    d=np.load(f'/tmp/lu/{k}.npz');L=[]
    for i in range(int(d['n'])):
        V,F,N,O=[d[f'{a}{i}'] for a in 'VFNO'];lo=V.min(0);s=float(np.ptp(V,0).max());p=np.c_[(V-lo)/s,O].clip(0,1);p=(p*65535).round().astype('<u2');n=np.c_[N*127,np.zeros(len(N))].round().astype('i1');F=F.astype('<u2');e={'m':str(d['m'][i]),'n':len(V),'f':len(F)*3,'l':[round(float(v),4) for v in lo],'s':round(s,5)}
        for q,x in(('p',p),('o',n),('i',F)):e[q]=len(B);B+=x.tobytes();B+=b'\0'*(-len(B)%4)
        L.append(e)
    J[k]=L
j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-(len(j)+4)%4);open('/home/claude/asfalto-mojado/mod/lugares.bin','wb').write(struct.pack('<I',len(j))+j+B);print(len(B))

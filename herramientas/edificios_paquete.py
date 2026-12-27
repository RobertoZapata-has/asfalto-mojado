# Suma los edificios (edificios.py) a mod/lugares.bin, junto a los monumentos. Cada pieza lleva color por vértice (k)
import numpy as np,json,struct,glob,os
R='/home/claude/asfalto-mojado/mod/lugares.bin';b=open(R,'rb').read();n=struct.unpack('<I',b[:4])[0];J0=json.loads(b[4:4+n]);D=b[4+n:];J={};B=bytearray()
def pon(x):
    o=len(B);B.extend(x);B.extend(b'\0'*(-len(B)%4));return o
for k in('redentor','rey','retorno','fuerte'):
    J[k]=[{**e,'p':pon(D[e['p']:e['p']+e['n']*8]),'o':pon(D[e['o']:e['o']+e['n']*4]),'i':pon(D[e['i']:e['i']+e['f']*2])} for e in J0[k]]
tot=0
for f in sorted(glob.glob('/tmp/ed/np/*.npy')):
    k='e_'+os.path.basename(f)[:-4];gr={}
    for p in np.load(f,allow_pickle=True):gr.setdefault(p['m'],[]).append(p)
    L=[]
    for m,ps in gr.items():
        V=np.concatenate([p['V'] for p in ps]);N=np.concatenate([p['N'] for p in ps]);O=np.concatenate([p['O'] for p in ps]);C=np.concatenate([np.tile([int(p['c'][i:i+2],16) for i in(1,3,5)]+[255],(len(p['V']),1)) for p in ps]).astype('u1');o=0;F=[]
        for p in ps:F.append(p['F']+o);o+=len(p['V'])
        F=np.concatenate(F)
        # une vértices iguales
        lo=V.min(0);s=float(max(np.ptp(V,0).max(),.01));p=(np.c_[(V-lo)/s,O].clip(0,1)*65535).round().astype('<u2');q=np.c_[N*127,np.zeros(len(N))].round().astype('i1');K=np.concatenate([p.view('u1').reshape(len(p),-1),q.view('u1'),C],1);_,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
        F=inv[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];assert len(ix)<65536,(k,m,len(ix))
        L.append({'m':m,'n':len(ix),'f':len(F)*3,'l':[round(float(v),3) for v in lo],'s':round(s,4),'p':pon(p[ix].tobytes()),'o':pon(q[ix].tobytes()),'k':pon(C[ix].tobytes()),'i':pon(F.astype('<u2').tobytes())});tot+=len(F)
    J[k]=L
j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-(len(j)+4)%4);open(R,'wb').write(struct.pack('<I',len(j))+j+bytes(B));print('bytes',len(B),'triángulos',tot)

# Alta montaña real para mapa-real: arma mapa-real/andes.bin con el relieve, los trazados y las alturas.
# Relieve: teselas "terrarium" zoom 12 (Mapzen/Tilezen Terrain Tiles, sobre datos SRTM), x 1250-1253, y 2443-2444,
# más 1251/2441-2442 para el Aconcagua; se guardan en metros en un npz con valle[512,1024] y acon[768,256].
# Trazado: OpenStreetMap (ruta 7, túnel, ruta chilena y caracoles del Cristo). A escala .34 y .42, con menos horquillas.
#   python3 herramientas/andes.py datos.npz
import sys,json,numpy as np
from math import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
D=np.load(sys.argv[1]);H=nd.gaussian_filter(D['valle'],.5);AC=D['acon'];BASE=D['base'];TR={'ruta':D['ruta'],'horcones':D['horcones'],'cristo':D['cristo']}
LA0,LO0=-32.82,-69.905;KX=111320*cos(radians(32.82));KZ=110905
met=lambda la,lo:np.array([(LO0-lo)*KX,(la-LA0)*KZ]) # x al oeste, z al norte, en metros reales
def pix(x,z,E):
    la=LA0+z/E/KZ;lo=LO0-x/E/KX;n=4096;return ((1-np.arcsinh(np.tan(np.radians(la)))/pi)/2*n-2443)*256-.5,((lo+180)/360*n-1250)*256-.5
alt=lambda x,z,E:nd.map_coordinates(H,pix(x,z,E),order=1,mode='nearest')*E
def remu(P,d):
    Q=np.vstack([P,P[:1]]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];n=int(round(s[-1]/d));t=np.linspace(0,s[-1],n,endpoint=False);return np.c_[np.interp(t,s,Q[:,0]),np.interp(t,s,Q[:,1])]
def ruido(x,z,e,s):
    g=np.random.default_rng(s).random((256,256));return nd.map_coordinates(g,[(z/e)%255,(x/e)%255],order=3,mode='grid-wrap')
# canaletas: por dónde bajaría el agua de cada ladera
def canaletas(h,c):
    nz,nx=h.shape;o=np.argsort(-h.ravel());f=h.ravel();a=np.ones(f.size);V=[(1,c),(-1,c),(nx,c),(-nx,c),(nx+1,c*1.414),(nx-1,c*1.414),(-nx+1,c*1.414),(-nx-1,c*1.414)]
    for i in o:
        x=i%nx
        if x in(0,nx-1) or i<nx or i>=f.size-nx:continue
        m=0;k=-1
        for d,l in V:
            t=(f[i]-f[i+d])/l
            if t>m:m=t;k=i+d
        if k>=0:a[k]+=a[i]
    return np.log2(a).reshape(nz,nx)
s3=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1))
def perfil(P,E,tu,g):
    z=alt(P[:,0],P[:,1],E);r=None
    if tu is not None:a,b=[np.linalg.norm(P-t,axis=1).argmin() for t in tu];z[a:b+1]=np.linspace(z[a],z[b],b-a+1);r=(int(a),int(b))
    z=nd.gaussian_filter1d(z,18,mode='wrap');J=(1,2,4,8,16,32,64,128)
    for k in range(60):
        for q in(1,-1):z=.5*np.minimum(z,np.min([np.roll(z,q*j)+g*2*j for j in J],0))+.5*np.maximum(z,np.max([np.roll(z,q*j)-g*2*j for j in J],0))
        z=nd.gaussian_filter1d(z,4,mode='wrap')
    return z,r
out={};pay=b''
def mete(a):
    global pay;o=len(pay);b=a.tobytes();b+=b'\0'*(-len(b)%4);pay+=b;return o
LAGO=[(-32.8047513,-69.9433028),(-32.8050771,-69.9436857),(-32.8056070,-69.9437791),(-32.8061801,-69.9438818),(-32.8064907,-69.9435689),(-32.8064668,-69.9433895),(-32.8060091,-69.9430492),(-32.8059089,-69.9426172),(-32.8055099,-69.9426579),(-32.8050140,-69.9428282),(-32.8047584,-69.9429818)]
CFG={'ruta':(.34,None,.12,130,.34),'horcones':(.34,None,.12,130,.34),'cristo':(.42,[met(-32.8054,-70.0725)*.42,met(-32.8268,-70.0920)*.42],.17,130,.42)}
INI={'ruta':(-32.8248,-69.9022),'horcones':(-32.8248,-69.9022),'cristo':(-32.8133,-70.0523)}
for n,(E,tu,g,mar,_) in CFG.items():
    P=remu(TR[n],2);i0=np.linalg.norm(P-met(*INI[n])*E,axis=1)
    d=np.roll(P,-1,0)-P;i0[d[:,0]<0]=1e9;i0=i0.argmin();P=np.roll(P,-i0,0) # arranca yendo al oeste
    y,tn=perfil(P,E,tu,g);base=np.floor(y.min())-2
    ce=np.round((P.min(0)+P.max(0))/2);M=len(P);fuera=np.ones(M,bool)
    if tn:fuera[tn[0]+1:tn[1]]=False
    Q=P[fuera];Y=y[fuera];T=cKDTree(Q)
    # el río va por el medio, entre la ruta y las vías
    rio=None;pte=None
    if n!='cristo':
        U=remu(BASE,2);ida=np.gradient(U[:,0])>0;V=cKDTree(U[~ida]);dd,ii=V.query(U[ida]);m=(U[ida]+U[~ida][ii])/2;ok=(dd>38);xs=m[ok][:,0];o=np.argsort(xs);m=m[ok][o];gx=np.arange(m[0,0]+16,m[-1,0]-16,8);bz=np.interp(gx,m[:,0],m[:,1]);bz=nd.gaussian_filter1d(bz,4);rio=np.c_[gx,bz];rio=rio[rio[:,0]<P[:,0].max()+60] if n=='horcones' else rio;gx=rio[:,0];k=np.abs(gx-met(-32.826,-69.9097)[0]*E).argmin();pte=rio[k];RT=cKDTree(remu(rio,3)[:len(rio)*3]) if 0 else cKDTree(np.vstack([rio+(np.r_[rio[1:],rio[-1:]]-rio)*f for f in(0,.33,.66)]))
    lag=None
    if n!='cristo':
        lag=np.array([met(*p)*E for p in LAGO]);lc=lag.mean(0);lag=lc+(lag-lc)*1.55;ly=float(Y[T.query_ball_point(lc,70)].min()-.9);le=np.vstack([lag+(np.roll(lag,-1,0)-lag)*f for f in np.linspace(0,.9,10)]);LT=cKDTree(le)
    def suelo(X,fin=None):
        h=alt(X[:,0],X[:,1],E)
        if fin:
            f=h.reshape(fin);q=X.reshape(*fin,2);r=lambda e,s:1-np.abs(2*ruido(X[:,0],X[:,1],e,s)-1).reshape(fin);gy,gx=np.gradient(f,8);pe=np.clip(np.hypot(gx,gy),0,1.1);f=f+pe*((r(46,1)-.6)*7+(r(23,2)-.6)*3.2);ca=nd.gaussian_filter(canaletas(f,8),.55);f=f-pe*np.clip(ca-1.2,0,6)*1.15;h=f.ravel()
        dd=T.query(X)[0];near=np.where(dd<95)[0]
        for a in range(0,len(near),400):
            ix=near[a:a+400];v=T.query_ball_point(X[ix],dd[ix]+46)
            for q,l in zip(ix,v):
                l=np.array(l);r=np.sum((Q[l]-X[q])**2,1)+1.;w=r**-3.;ht=(w*Y[l]).sum()/w.sum()
                h[q]+=(ht-h[q])*(1-s3((dd[q]-17)/(60 if n!='cristo' else 48)))
        if rio is not None:
            dr=RT.query(X)[0];k=s3((dd-15)/7);h-=k*2.4*np.exp(-(dr/7.5)**2);v=X-pte;r=np.hypot((v@np.array([-.878,-.479]))/26,(v@np.array([-.479,.878]))/46);h-=s3((dd-16)/16)*11.5*s3(1.3-r)
        if lag is not None:
            dl=LT.query(X)[0];an=np.arctan2(*(X-lc).T[::-1]);la=np.arctan2(*(lag-lc).T[::-1]);o=np.argsort(la);ra=np.interp(an,la[o],np.linalg.norm(lag-lc,axis=1)[o],period=2*pi);u=np.linalg.norm(X-lc,axis=1)-ra;k=s3((12-u)/13)*s3((dd-11)/6);h+=(ly+.5-2.2*s3((3-u)/9)-h)*k
        if tn: # detrás de cada boca el cerro arranca de golpe
            for b,s in((tn[0],1),(tn[1],-1)):
                t=P[(b+s*6)%M]-P[b];t/=np.linalg.norm(t);v=X-P[b];a=v@t;l=np.abs(v@np.array([-t[1],t[0]]));k=(a>8.5)&(a<90)&(l<60);u=y[b]+6.5+a*.62-np.maximum(l-20,0)*.45;h=np.where(k&(dd>9),np.maximum(h,u),h)
        return h,dd
    def grilla(c,mg):
        lo=P.min(0)-mg;hi=P.max(0)+mg;nx,nz=[int(ceil(v/c)) for v in hi-lo];gx,gz=np.meshgrid(lo[0]+np.arange(nx+1)*c,lo[1]+np.arange(nz+1)*c);h,dd=suelo(np.c_[gx.ravel(),gz.ravel()],(nz+1,nx+1) if c==8 else None);return dict(x0=round(float(lo[0]-ce[0]),2),z0=round(float(lo[1]-ce[1]),2),c=c,nx=nx,nz=nz),h,dd
    e=dict(E=E,base=float(base),largo=M*2,p=[[round(float(a),1),round(float(b),1)] for a,b in remu(P,10)-ce])
    N_=M//4;e['hz']=mete(np.round((np.interp(np.arange(N_)*M/N_,np.arange(M+1),np.r_[y,y[0]])-base)*50).astype('<i2'));e['nh']=N_
    G,h,dd=grilla(8,mar);G['h']=mete(np.round((h-base)*20).clip(-32000,32000).astype('<i2'));G['d']=mete(np.minimum(dd,255).astype('u1'));e['cerca']=G;hc=h
    if n!='horcones' :
        G,h,dd=grilla(26,1430);G['h']=mete(np.round((h-base)*20).clip(-32000,32000).astype('<i2'));e['lejos']=G
    else:e['lejos']='ruta'
    e['ce']=[float(c) for c in ce]
    if n=='cristo':a=np.linalg.norm(P-met(-32.8137,-70.0523)*E,axis=1);a[:M//2]=1e9;e['rip']=[[(tn[1]+45)/M,int(a.argmin())/M]]
    else:
        w=cKDTree(BASE[np.gradient(BASE[:,0])>0]).query(P)[0]>21;w=nd.binary_opening(nd.binary_closing(w,iterations=12),iterations=12);i=np.flatnonzero(np.diff(np.r_[0,w.astype(int),0]));e['rip']=[[int(a)/M,int(b)/M] for a,b in zip(i[::2],i[1::2])]
        e['lago']=dict(y=round(ly-base,2),p=[[round(float(v),1) for v in q] for q in lag-ce])
    print(n,'ripio',[[round(v,3) for v in q] for q in e['rip']])
    if tn:e['tunel']=[tn[0]/M,tn[1]/M]
    if rio is not None:
        h=suelo(rio)[0]-base;h=nd.gaussian_filter1d(h,2);h=np.minimum.accumulate(h[::-1])[::-1];e['rio']=[[round(float(a-ce[0]),1),round(float(b-ce[1]),1),round(float(c),2)] for (a,b),c in zip(rio,h)];e['pte']=[round(float(v),1) for v in pte-ce]
    L=dict(laguna=(-32.8056,-69.9433),parque=(-32.8236,-69.9424),inca=(-32.8258,-69.9105),aduana=(-32.8222,-69.9372),cuevas=(-32.8138,-70.0490),cristo=(-32.8250,-70.0708),arco=(-32.8137,-70.0523),cumbre=(-32.6532,-70.0109))
    e['lug']={k:[round(float(v),1) for v in met(*q)*E-ce] for k,q in L.items()}
    out[n]=e;print(n,'largo',M*2,'desnivel',round(float(np.ptp(y))),'pend',round(float(np.abs(np.diff(y)).max()/2),3),'cerca',e['cerca']['nx'],e['cerca']['nz'],'altura cerca',round(float(hc.min()-base)),round(float(hc.max()-base)),'bajo la calle',round(float((hc-base).min()),1))
# el Aconcagua y lo que lo tapa, cada 2 pixeles, en metros reales sobre el nivel del mar
r0,r1,c0,c1=30,560,0,255;q=AC[r0:r1:3,c0:c1:3];n=4096
def geo(r,c):lo=((c+.5)/256+1251)/n*360-180;la=degrees(atan(sinh(pi*(1-2*((r+.5)/256+2441)/n))));return met(la,lo)
a,b=geo(r0,c0),geo(r0+3,c0+3);out['acon']=dict(o=mete(np.round(q).astype('<i2')),nf=q.shape[0],nc=q.shape[1],x0=float(a[0]),z0=float(a[1]),dx=float(b[0]-a[0]),dz=float(b[1]-a[1]));print('acon',q.shape,q.max())
j=json.dumps(out,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
open(sys.path[0]+'/../mapa-real/andes.bin','wb').write(len(j).to_bytes(4,'little')+j+pay);print('KB',len(j)//1024,len(pay)//1024)

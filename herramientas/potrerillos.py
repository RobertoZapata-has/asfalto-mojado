# Potrerillos real para mapa-real: arma mapa-real/potrerillos.bin (mismo formato que andes.bin).
# Relieve: teselas "terrarium" zoom 12 x 1259-1262, y 2444-2446 (SRTM, de antes del dique: el fondo del lago es el valle verdadero) y zoom 10 314/611 para el Cordón del Plata.
# Trazados, lago y río: OpenStreetMap. Escalas .30 (vuelta al dique), .55 (rulos) y .75 (villa).
#   python3 herramientas/potrerillos.py datos_potrerillos.npz
import sys,json,re,numpy as np
from math import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
fu=open(sys.path[0]+'/andes.py').read();H_=None
D=np.load(sys.argv[1]);H=nd.gaussian_filter(D['H'],.5);PL=D['PL'];LA0,LO0=-32.98,-69.165;KX=111320*cos(radians(32.98));KZ=110905;NIV=1381.;CORO=1389.
met=lambda la,lo:np.array([(LO0-lo)*KX,(la-LA0)*KZ])
def pix(x,z,E):
    la=LA0+z/E/KZ;lo=LO0-x/E/KX;n=4096;return ((1-np.arcsinh(np.tan(np.radians(la)))/pi)/2*n-2444)*256-.5,((lo+180)/360*n-1259)*256-.5
alt=lambda x,z,E:nd.map_coordinates(H,pix(x,z,E),order=1,mode='nearest')*E
exec(fu[fu.index('def remu('):fu.index('def perfil(')]) # remu, ruido, canaletas, s3
def tramo(P,d): # como remu, pero para una línea abierta
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,s[-1],int(round(s[-1]/d))+1);return np.c_[np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])]
def suavePend(z,g,fijo=None):
    z=nd.gaussian_filter1d(z,14,mode='wrap');J=(1,2,4,8,16,32,64,128)
    for k in range(60):
        for q in(1,-1):z=.5*np.minimum(z,np.min([np.roll(z,q*j)+g*2*j for j in J],0))+.5*np.maximum(z,np.max([np.roll(z,q*j)-g*2*j for j in J],0))
        z=nd.gaussian_filter1d(z,4,mode='wrap')
        if fijo is not None:z[fijo[0]]=fijo[1]
    return nd.gaussian_filter1d(z,4,mode='wrap')
out={};pay=b''
def mete(a):
    global pay;o=len(pay);b=a.tobytes();b+=b'\0'*(-len(b)%4);pay+=b;return o
cI,cD=D['crI'],D['crD'];Lr=np.linalg.norm(cD-cI);u_=(cD-cI)/Lr;v_=np.array([-u_[1],u_[0]])
TUN=[np.array([-2884.,-2140.]),np.array([-2586.,-1912.])]
LUG={k:met(*q) for k,q in dict(nautico=(-32.9674,-69.1868),hotel=(-32.9606,-69.1925),villa=(-32.9614,-69.1974),cacheuta=(-33.0133,-69.1196),plata=(-33.0075,-69.455)).items()};LUG['presa']=(cI+cD)/2;LUG['torre']=cD+np.array([40.,-10.]);g_=radians(17);w_=(TUN[1]-TUN[0])/np.linalg.norm(TUN[1]-TUN[0]);LUG['submarino']=TUN[1]+570*np.array([w_[0]*cos(g_)-w_[1]*sin(g_),w_[0]*sin(g_)+w_[1]*cos(g_)]);LUG['embudo']=np.array([-3290.,-1635.])
CFG={'dique':(.30,.10,130,1430,26,(-318,-1375)),'rulos':(.55,.15,130,1430,26,(-3905,-3330)),'pueblo':(.75,.09,130,2400,34,(2300,1850))}
for n,(E,g,mar,ml,cl,ini) in CFG.items():
    P=remu((D[n][::-1] if n=='rulos' else D[n])*E,2);i0=np.linalg.norm(P-np.array(ini)*E,axis=1).argmin();P=np.roll(P,-i0,0);M=len(P);y=alt(P[:,0],P[:,1],E);nv=NIV*E
    if n=='rulos':a_=np.linalg.norm(P-cI*E,axis=1).argmin();b_=np.linalg.norm(P-TUN[1]*E,axis=1).argmin();arr=np.zeros(M,bool);arr[b_:a_]=1
    else:arr=np.ones(M,bool)
    y=np.where(arr,np.maximum(y,nv+3.2),y);t=(P-cI*E)@u_;l=np.abs((P-cI*E)@v_);co=(t>-6)&(t<Lr*E+6)&(l<9) if n!='pueblo' else np.zeros(M,bool);y[co]=CORO*E;tn=None
    if n=='rulos':
        a,b=[int(np.linalg.norm(P-q*E,axis=1).argmin()) for q in TUN];tn=(a,b);y[a:b+1]=np.linspace(y[a],y[b],b-a+1)
    rio=pte=RT=ip=None
    if n!='pueblo':
        rio=tramo(D['rio_'+n]*E,8);RT=cKDTree(tramo(rio,2));dr=RT.query(P)[0];ip=int(dr.argmin());pte=P[ip];k=np.exp(-((np.minimum(np.abs(np.arange(M)-ip),M-np.abs(np.arange(M)-ip))*2)/45.)**2);y=y+k*(4.5 if n=='dique' else 5.5)
    y=suavePend(y,g,(co,CORO*E) if co.any() else None);y=np.where(arr,np.maximum(y,nv+2.4),y);y=nd.gaussian_filter1d(y,3,mode='wrap')
    fuera=np.ones(M,bool)
    if tn:fuera[tn[0]+1:tn[1]]=False
    Q=P[fuera];Y=y[fuera];T=cKDTree(Q);ce=np.round((P.min(0)+P.max(0))/2)
    # el lago: contorno real un poco agrandado (la orilla la marca el terreno), cortado en la presa
    G=D['lago'];lc=int(D['lc']);gx,gz=np.meshgrid(D['lx0']+np.arange(G.shape[1])*lc,D['lz0']+np.arange(G.shape[0])*lc);W=nd.binary_dilation(G,iterations=9);tt=(gx-cI[0])*u_[0]+(gz-cI[1])*u_[1];ll=(gx-cI[0])*v_[0]+(gz-cI[1])*v_[1];W&=~((ll*np.sign((np.array([-157.,901.])-cI)@v_)<0)&(np.abs(tt-Lr/2)<900))
    W&=(gx>(P[:,0].min()-ml+60)/E)&(gx<(P[:,0].max()+ml-60)/E)&(gz>(P[:,1].min()-ml+60)/E)&(gz<(P[:,1].max()+ml-60)/E)
    if n=='dique':ro=D['rio_dique'];W&=cKDTree(ro[20:]).query(np.c_[gx.ravel(),gz.ravel()])[0].reshape(W.shape)>90
    import cv2
    W=np.pad(nd.binary_opening(W,iterations=2),1);cs,_=cv2.findContours(W.astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(cs,key=len);c=cv2.approxPolyDP(c,2.2,True)[:,0].astype(float)-1;lag=np.c_[D['lx0']+c[:,0]*lc,D['lz0']+c[:,1]*lc]*E;print(n,'puntos del lago',len(lag))
    def suelo(X,fin=None,rios=True):
        h=alt(X[:,0],X[:,1],E)
        if fin:
            f=h.reshape(fin);r=lambda e,s:1-np.abs(2*ruido(X[:,0],X[:,1],e,s)-1).reshape(fin);gy,gx_=np.gradient(f,8);pe=np.clip(np.hypot(gx_,gy),0,1.1);f=f+pe*((r(46,1)-.6)*7+(r(23,2)-.6)*3.2);ca=nd.gaussian_filter(canaletas(f,8),.55);f=f-pe*np.clip(ca-1.2,0,6)*1.15;h=f.ravel()
        dd=T.query(X)[0];near=np.where(dd<95)[0]
        for a in range(0,len(near),400):
            ix=near[a:a+400];v=T.query_ball_point(X[ix],dd[ix]+46)
            for q,l in zip(ix,v):
                l=np.array(l);r=np.sum((Q[l]-X[q])**2,1)+1.;w=r**-3.;ht=(w*Y[l]).sum()/w.sum();pr=n!='pueblo' and -14<(X[q]-cI*E)@u_<Lr*E+14 and abs((X[q]-cI*E)@v_)<90;h[q]+=(ht-h[q])*(1-(s3((dd[q]-11)/7) if pr else s3((dd[q]-17)/(56 if n=='pueblo' else 44))))
        if n!='pueblo': # el cuerpo de la presa: talud 1 en 1,45 a los dos lados del coronamiento
            t=(X-cI*E)@u_;l=np.abs((X-cI*E)@v_);k=(t>-20)&(t<Lr*E+20);h=np.where(k,np.maximum(h,CORO*E-np.maximum(l-10,0)*.69-1.3*s3((l-9)/5)-np.maximum(np.maximum(-t,t-Lr*E),0)*.8),h)
        if rio is not None:
            dr=RT.query(X)[0];k=s3((dd-15)/7);h-=k*2.4*np.exp(-(dr/7.5)**2);
            if BED is not None:h+=(np.minimum(h,BED[RT.query(X)[1]]+np.maximum(dr-6,0)*.35)-h)*s3((30-dr)/14)*s3((dd-11)/8)
            dp=np.linalg.norm(X-pte,axis=1);k=s3((16-dr)/9)*s3((75-dp)/30);h+=(np.minimum(h,y[ip]-6.5)-h)*k
        if tn:
            for b,s in((tn[0],1),(tn[1],-1)):
                t=P[(b+s*6)%M]-P[b];t/=np.linalg.norm(t);v=X-P[b];a=v@t;l=np.abs(v@np.array([-t[1],t[0]]));k=(a>8.5)&(a<90)&(l<60);u=y[b]+6.5+a*.62-np.maximum(l-20,0)*.45;h=np.where(k&(dd>9),np.maximum(h,u),h)
        return h,dd
    BED=None
    if rio is not None:q=tramo(rio,2);b=nd.gaussian_filter1d(suelo(q)[0],6);BED=nd.gaussian_filter1d(np.minimum.accumulate(b[::-1])[::-1],4)
    base=np.floor(min(y.min(),alt(rio[:,0],rio[:,1],E).min() if rio is not None else 1e9))-8
    def grilla(c,mg):
        lo=P.min(0)-mg;hi=P.max(0)+mg;nx,nz=[int(ceil(v/c)) for v in hi-lo];gx,gz=np.meshgrid(lo[0]+np.arange(nx+1)*c,lo[1]+np.arange(nz+1)*c);h,dd=suelo(np.c_[gx.ravel(),gz.ravel()],(nz+1,nx+1) if c==8 else None);return dict(x0=round(float(lo[0]-ce[0]),2),z0=round(float(lo[1]-ce[1]),2),c=c,nx=nx,nz=nz),h,dd
    e=dict(E=E,base=float(base),largo=M*2,p=[[round(float(a),1),round(float(b),1)] for a,b in remu(P,10)-ce]);N_=M//4
    e['hz']=mete(np.round((np.interp(np.arange(N_)*M/N_,np.arange(M+1),np.r_[y,y[0]])-base)*50).astype('<i2'));e['nh']=N_
    G_,h,dd=grilla(8,mar);G_['h']=mete(np.round((h-base)*20).clip(-32000,32000).astype('<i2'));G_['d']=mete(np.minimum(dd,255).astype('u1'));e['cerca']=G_;hc=h
    G_,h,dd=grilla(cl,ml);G_['h']=mete(np.round((h-base)*20).clip(-32000,32000).astype('<i2'));e['lejos']=G_
    e['ce']=[float(c) for c in ce];e['rip']=[];e['dique']=dict(y=round(nv-base,2),p=[[round(float(v),1) for v in q] for q in lag-ce])
    if n=='dique':
        # de ripio: toda la costa norte, del puente al paredón
        a=np.linalg.norm(P-cI*E,axis=1).argmin();e['rip']=[[(int(a)+30)/M,(ip-12)/M]]
    if n=='rulos':e['tunel']=[tn[0]/M,tn[1]/M];a=int(np.linalg.norm(P-cI*E,axis=1).argmin());e['rip']=[[(a+30)/M,(ip-14)/M]]
    if rio is not None:e['rio']=[[round(float(a),1),round(float(b),1),0] for a,b in rio-ce];e['ptes']=[[round((ip-13)/M,5),round((ip+13)/M,5)]]
    if n!='pueblo':e['presa']=[[round(float(v),1) for v in cI*E-ce],[round(float(v),1) for v in cD*E-ce],round(CORO*E-base,2)]
    e['leja']='plata';e['lug']={k:[round(float(v),1) for v in q*E-ce] for k,q in LUG.items()}
    out[n]=e;print(n,'largo',M*2,'desnivel',round(float(np.ptp(y))),'pend',round(float(np.abs(np.diff(y)).max()/2),3),'cerca',e['cerca']['nx'],e['cerca']['nz'],'altura',round(float(hc.min()-base)),round(float(hc.max()-base)),'lago',round(nv-base,1),'ripio',e['rip'],'tunel',e.get('tunel'),'pte',e.get('ptes'))
q=PL[:,:236:2][::2];nn=1024
def geo(r,c):lo=((c+.5)/256+314)/nn*360-180;la=degrees(atan(sinh(pi*(1-2*((r+.5)/256+611)/nn))));return met(la,lo)
a,b=geo(0,0),geo(2,2);out['plata']=dict(o=mete(np.round(q).astype('<i2')),nf=q.shape[0],nc=q.shape[1],x0=float(a[0]),z0=float(a[1]),dx=float(b[0]-a[0]),dz=float(b[1]-a[1]),b=1300);print('plata',q.shape,q.max())
j=json.dumps(out,separators=(',',':'),default=float).encode();j+=b' '*(-len(j)%4)
open(sys.path[0]+'/../mapa-real/potrerillos.bin','wb').write(len(j).to_bytes(4,'little')+j+pay);print('KB',len(j)//1024,len(pay)//1024)

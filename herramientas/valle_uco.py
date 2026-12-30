# Valle de Uco real para mapa-real: arma mapa-real/uco.bin (mismo formato que andes.bin).
# Manzano Histórico (escala .42), viñas de Tupungato (.50) y Laguna del Diamante (.33). Relieve: teselas "terrarium" zoom 12 (SRTM)
# y zoom 10 para las cumbres de fondo (volcán Tupungato, Cordón del Portillo y volcán Maipo). Trazados, arroyo y laguna: OpenStreetMap.
#   python3 herramientas/valle_uco.py herramientas/datos_uco.npz
import sys,json,cv2,numpy as np
from math import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
fu=open(sys.path[0]+'/andes.py').read();fp=open(sys.path[0]+'/potrerillos.py').read()
exec(fu[fu.index('def remu('):fu.index('def perfil(')]);exec(fp[fp.index('def tramo('):fp.index('out={};pay')])
D=np.load(sys.argv[1]);KZ=110915
REG={'manz':(-33.60,-69.35,1257,2453),'tup':(-33.395,-69.195,1259,2450),'lag':(-34.165,-69.70,1253,2461)}
out={};pay=b''
def mete(a):
    global pay;o=len(pay);b=a.tobytes();b+=b'\0'*(-len(b)%4);pay+=b;return o
def region(g):
    la0,lo0,tx,ty=REG[g];KX=111320*cos(radians(la0));H=nd.gaussian_filter(D[g],.5)
    met=lambda la,lo:np.array([(lo0-lo)*KX,(la-la0)*KZ])
    def alt(X,E):
        la=la0+X[:,1]/E/KZ;lo=lo0-X[:,0]/E/KX;n=4096;return nd.map_coordinates(H,[((1-np.arcsinh(np.tan(np.radians(la)))/pi)/2*n-ty)*256-.5,((lo+180)/360*n-tx)*256-.5],order=1,mode='nearest')*E
    return met,alt
CRI=(-33.60155,-69.38446) # la esquina de las rutas 89 y 94
#        dato, región, escala, pendiente, margen lejano, celda, arranque, telón, piso del telón, lon máx del telón
CFG={'ucmanz':('manzano','manz',.42,.11,1430,26,(-33.6145,-69.3215),'port',1700,-69.43),'uctup':('tupungato','tup',.50,.07,1430,26,(-33.4025,-69.1740),'tupu',1300,-69.262),'uclag':('laguna','lag',.33,.10,1430,26,(-34.1858,-69.7105),'maipo',3250,-69.783)}
LUG={'ucmanz':dict(cristo=CRI,monumento=(-33.60345,-69.38375),quebrada=(-33.5870,-69.3270),pueblo=(-33.6020,-69.3835)),'uctup':dict(peral=(-33.3885,-69.1935),bodega=(-33.3965,-69.1722),bodega2=(-33.4010,-69.1980),gualta=(-33.4040,-69.1995)),'uclag':dict(refugio=(-34.1838,-69.7180),maipo=(-34.1640,-69.8330),norte=(-34.1430,-69.6905),este=(-34.1735,-69.6660))}
for n,(tr,g,E,gr,ml,cl,ini,tel,pis,lmx) in CFG.items():
    met,alt=region(g);P=remu(D[tr]*E,2);P=np.roll(P,-np.linalg.norm(P-met(*ini)*E,axis=1).argmin(),0);M=len(P);y=alt(P,E);nv=None;rio=RT=None;ips=[]
    if n=='uclag':
        C=D['lago'];lc=10;x0,z0=C.min(0)-400;W=np.zeros([int(v/lc)+80 for v in (np.ptp(C,axis=0))[::-1]],'u1');cv2.fillPoly(W,[np.round((C-[x0,z0])/lc).astype('i4')],1);nv=float(np.median(alt(C[::7]*E,E)))+.2;Di=nd.distance_transform_edt(W)*lc*E;y=np.maximum(y,nv+2.6);print('nivel',nv/E)
    if n=='ucmanz':
        rio=tramo(D['rio_manzano']*E,8)[::-1];RT=cKDTree(tramo(rio,2));dr=RT.query(P)[0];cand=np.flatnonzero(dr<2.2);ips=[]
        for i in cand:
            if not ips or i-ips[-1][-1]>60:ips.append([i])
            else:ips[-1].append(i)
        ips=[int(k[int(np.argmin(dr[k]))]) for k in ips];print('puentes',ips,[round(i/M,3) for i in ips])
        for ip in ips:
            q=np.abs(np.arange(M)-ip);y=y+3.2*np.exp(-((np.minimum(q,M-q)*2)/45.)**2)
    y=suavePend(y,gr)
    if nv:y=np.maximum(y,nv+1.8);y=nd.gaussian_filter1d(y,3,mode='wrap')
    T=cKDTree(P);EXP=[];CR=None
    if n=='ucmanz':
        # explanadas: la esquina del Cristo (un poco más alta que la ruta) y la avenida del Retorno a la Patria
        c=int(T.query(met(*CRI)*E)[1]);v=P[c]-P[c-20];v/=np.linalg.norm(v);q=P[c].copy()
        while T.query(q)[0]<15.5:q+=v
        CR=[q[0],q[1],float(atan2(v[0],v[1]))];EXP.append((q,v,-1,56,27,y[c]+2.2,0.))
        X=met(*LUG[n]['monumento'])*E;c=int(T.query(X)[1]);t=P[(c+1)%M]-P[c-1];t/=np.linalg.norm(t);v=np.array([-t[1],t[0]]);v*=np.sign((X-P[c])@v);EXP.append((P[c],v,13,76,24,y[c]+.1,0.))
    ce=np.round((P.min(0)+P.max(0))/2);BED=None
    def suelo(X,fin=None):
        h=alt(X,E)
        if fin:
            f=h.reshape(fin);r=lambda e,s:1-np.abs(2*ruido(X[:,0],X[:,1],e,s)-1).reshape(fin);gy,gx_=np.gradient(f,8);pe=np.clip(np.hypot(gx_,gy),0,1.1);f=f+pe*((r(46,1)-.6)*7+(r(23,2)-.6)*3.2);ca=nd.gaussian_filter(canaletas(f,8),.55);f=f-pe*np.clip(ca-1.2,0,6)*1.15;h=f.ravel()
        dd=T.query(X)[0];near=np.where(dd<95)[0]
        for a in range(0,len(near),400):
            ix=near[a:a+400];v=T.query_ball_point(X[ix],dd[ix]+46)
            for q,l in zip(ix,v):l=np.array(l);r=np.sum((P[l]-X[q])**2,1)+1.;w=r**-3.;ht=(w*y[l]).sum()/w.sum();h[q]+=(ht-h[q])*(1-s3((dd[q]-17)/46))
        for q,v,a,b,w,h0,pe in EXP:
            d=X-q;z=d@v;u=np.abs(d@np.array([v[1],-v[0]]));k=s3((z-a+7)/7)*s3((b+16-z)/16)*s3((w+16-u)/16)*s3((dd-11)/5);h=h+(h0+pe*np.maximum(z-a,0)-h)*k
        if nv:
            di=nd.map_coordinates(Di,[(X[:,1]/E-z0)/lc,(X[:,0]/E-x0)/lc],order=1,mode='constant');h=np.where(di>0,np.minimum(h,nv-np.minimum(di*.16+.25,9)),np.where((dd>13)&(h<nv+.35),nv+.35,h))
        if rio is not None:
            dr,ir=RT.query(X);k=s3((dd-15)/7);h-=k*2.2*np.exp(-(dr/7.5)**2)
            if BED is not None:h+=(np.minimum(h,BED[ir]+np.maximum(dr-6,0)*.35)-h)*s3((30-dr)/14)*s3((dd-11)/8)
            for ip in ips:dp=np.linalg.norm(X-P[ip],axis=1);k=s3((14-dr)/8)*s3((60-dp)/26);h+=(np.minimum(h,y[ip]-5.2)-h)*k
        return h,dd
    if rio is not None:q=tramo(rio,2);b=nd.gaussian_filter1d(suelo(q)[0],6);BED=nd.gaussian_filter1d(np.minimum.accumulate(b[::-1])[::-1],4)
    base=np.floor(min(y.min(),(nv or 1e9)-9))-6
    def grilla(c,mg):
        lo=P.min(0)-mg;hi=P.max(0)+mg;nx,nz=[int(ceil(v/c)) for v in hi-lo];gx,gz=np.meshgrid(lo[0]+np.arange(nx+1)*c,lo[1]+np.arange(nz+1)*c);h,dd=suelo(np.c_[gx.ravel(),gz.ravel()],(nz+1,nx+1) if c==8 else None);return dict(x0=round(float(lo[0]-ce[0]),2),z0=round(float(lo[1]-ce[1]),2),c=c,nx=nx,nz=nz),h,dd
    e=dict(E=E,base=float(base),largo=M*2,p=[[round(float(a),1),round(float(b),1)] for a,b in remu(P,10)-ce]);N_=M//4
    e['hz']=mete(np.round((np.interp(np.arange(N_)*M/N_,np.arange(M+1),np.r_[y,y[0]])-base)*50).astype('<i2'));e['nh']=N_
    G_,h,dd=grilla(8,130);G_['h']=mete(np.round((h-base)*20).clip(-32000,32000).astype('<i2'));G_['d']=mete(np.minimum(dd,255).astype('u1'));e['cerca']=G_;hc=h
    G_,h,dd=grilla(cl,ml);G_['h']=mete(np.round((h-base)*20).clip(-32000,32000).astype('<i2'));e['lejos']=G_
    e['ce']=[float(c) for c in ce];e['lug']={k:[round(float(v),1) for v in met(*q)*E-ce] for k,q in LUG[n].items()};fr=lambda la,lo:round(int(np.linalg.norm(P-met(la,lo)*E,axis=1).argmin())/M,4)
    e['llano']=[[round(float(v),1) for v in q+w*k-ce]+[r] for q,w,_,b,r,_,_ in EXP for k in range(10,b,14)]
    if CR:e['lug']['cristoP']=[round(CR[0]-ce[0],1),round(CR[1]-ce[1],1),round(CR[2],4)]
    e['rip']=[]
    if n=='uctup':e['rip']=[[fr(-33.3893,-69.1952),fr(-33.4143,-69.1806)]] # las huellas entre viñas
    if n=='uclag':e['rip']=[[0,1]]
    if nv:
        W2=nd.binary_dilation(W,iterations=3).astype('u1');cs,_=cv2.findContours(W2,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=cv2.approxPolyDP(max(cs,key=len),1.6,True)[:,0].astype(float);lag=np.c_[x0+c[:,0]*lc,z0+c[:,1]*lc]*E;e['dique']=dict(y=round(nv-base,2),p=[[round(float(v),1) for v in q] for q in lag-ce]);print('puntos laguna',len(lag))
    if rio is not None:e['rio']=[[round(float(a),1),round(float(b),1),0] for a,b in rio-ce];e['ptes']=[[round((i-11)/M,5),round((i+11)/M,5)] for i in ips]
    e['leja']=tel;out[n]=e;print(n,'largo',M*2,'desnivel',round(float(np.ptp(y))),'pend',round(float(np.abs(np.diff(y)).max()/2),3),'cerca',e['cerca']['nx'],e['cerca']['nz'],'altura',round(float(hc.min()-base)),round(float(hc.max()-base)),'ripio',e['rip'],'pte',e.get('ptes'),'cumbre real',round(y.max()/E))
    # telón de cumbres
    q=D[tel] if tel=='maipo' else np.vstack([D['tupu'],D['port']]);ox,oy=(313,615) if tel=='maipo' else (313,612);lon=lambda c:((c+.5)/256+ox)/1024*360-180;nc=int(np.searchsorted(lon(np.arange(q.shape[1])),lmx));q=nd.maximum_filter(q,3)*.6+q*.4;s=4 if tel!='maipo' else 2;q=q[::s,:nc:s]
    if tel=='tupu':
        # el volcán Tupungato queda a 53 km y apenas asoma detrás del cordón: se lo agranda para que se reconozca
        i=np.unravel_index(q[:64].argmax(),q[:64].shape);R_,C_=np.mgrid[0:q.shape[0],0:q.shape[1]];q=q+(q-1300)*.46*np.exp(-(np.hypot(R_-i[0],C_-i[1])*.51/11)**2)
    ge=lambda r,c:met(degrees(atan(sinh(pi*(1-2*((r+.5)/256+oy)/1024)))),lon(c));a,b=ge(0,0),ge(s,s);out[tel]=dict(o=mete(np.round(q).astype('<i2')),nf=q.shape[0],nc=q.shape[1],x0=float(a[0]),z0=float(a[1]),dx=float(b[0]-a[0]),dz=float(b[1]-a[1]),b=pis);print(tel,q.shape,q.max())
j=json.dumps(out,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
open(sys.path[0]+'/../mapa-real/uco.bin','wb').write(len(j).to_bytes(4,'little')+j+pay);print('KB',len(j)//1024,len(pay)//1024)

# San Martín real para mapa-real: arma mapa-real/sanmartin.bin (mismo formato que andes.bin).
# Autódromo Jorge Ángel Pena (escala 1), Palmira (.85) y los callejones de Alto Salvador (.85).
# Relieve: teselas "terrarium" zoom 12 (SRTM). Trazados, vías y río: OpenStreetMap.
#   python3 herramientas/sanmartin.py herramientas/datos_sanmartin.npz
import sys,json,numpy as np
from math import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
fu=open(sys.path[0]+'/andes.py').read();fp=open(sys.path[0]+'/potrerillos.py').read()
exec(fu[fu.index('def remu('):fu.index('def perfil(')]);exec(fp[fp.index('def tramo('):fp.index('out={};pay')])
D=np.load(sys.argv[1]);KZ=110940
REG={'aut':(-33.0615,-68.499),'pal':(-33.045,-68.555),'alt':(-33.043,-68.455)};tx,ty=1267,2446
from matplotlib.path import Path
out={};pay=b''
def mete(a):
    global pay;o=len(pay);b=a.tobytes();b+=b'\0'*(-len(b)%4);pay+=b;return o
#        dato, región, escala, exageración, pendiente, blanda la banquina hasta, río, telón
CFG={'smauto':('auto','aut',1.0,1.0,.03,30,0,'nada'),'smpalm':('palmira','pal',.85,1.0,.04,26,0,'nada'),'smalto':('alto','alt',.85,1.0,.04,24,0,'nada')}
for n,(dato,g,E,VE,gr,bl,rn,tel) in CFG.items():
    la0,lo0=REG[g];KX=111320*cos(radians(la0));H=nd.gaussian_filter(D['rel'].astype(float),5);EV=E*VE;px=lambda k:D[k]
    def alt(X):la=la0+X[:,1]/E/KZ;lo=lo0-X[:,0]/E/KX;return nd.map_coordinates(H,[((1-np.arcsinh(np.tan(np.radians(la)))/pi)/2*4096-ty)*256-.5,((lo+180)/360*4096-tx)*256-.5],order=1,mode='nearest')*EV
    P=remu(D[dato]*E,2);P=np.roll(P,-np.linalg.norm(P-px('ini_'+g)*E,axis=1).argmin(),0);M=len(P);y=alt(P);TP=cKDTree(P);ix=np.arange(M);dci=lambda i:np.minimum(np.abs(ix-i),M-np.abs(ix-i))*2;rio=RT=None;ips=[]
    if rn:
        rio=tramo(D[rn]*E,6)[::-1];rio=nd.gaussian_filter1d(rio,3,axis=0,mode='nearest')
        Q2=np.roll(P,-1,0)
        for a,b in zip(rio,rio[1:]):
            d=b-a;s=Q2-P;w=P-a;de=d[0]*s[:,1]-d[1]*s[:,0]+1e-12;t=(w[:,0]*s[:,1]-w[:,1]*s[:,0])/de;u=(w[:,0]*d[1]-w[:,1]*d[0])/de
            for i in np.flatnonzero((t>=0)&(t<1)&(u>=0)&(u<1)):ips.append(int(i))
        # los cruces verdaderos vienen de a uno: los roces (entra y sale) se borran corriendo el río
        ips=sorted(ips);print(n,'cruces',ips,M);U=[]
        while ips:
            if len(ips)>1 and min(abs(ips[1]-ips[0]),M-abs(ips[1]-ips[0]))<70:ips=ips[2:]
            else:U.append(ips.pop(0))
        ips=U
        lado=lambda X:(lambda i:np.sign((X-P[i])[:,0]*-(P[(i+1)%M]-P[i-1])[:,1]+(X-P[i])[:,1]*(P[(i+1)%M]-P[i-1])[:,0]))(TP.query(X)[1])
        for k in range(12):
            d,i=TP.query(rio);le=nd.median_filter(lado(rio),41);t=P[(i+1)%M]-P[i-1];t/=np.linalg.norm(t,axis=1)[:,None];no=np.c_[-t[:,1],t[:,0]]*le[:,None];q=np.ones(len(rio))
            for ip in ips:q*=s3((np.linalg.norm(rio-P[ip],axis=1)-26)/30)
            v=((rio-P[i])*no).sum(1);rio=rio+no*(np.clip(40-v,0,None)*(d<60)*q)[:,None]*.6;rio=nd.gaussian_filter1d(rio,1.5,axis=0,mode='nearest')
        rio=tramo(rio,8);RT=cKDTree(tramo(rio,2));dr=RT.query(P)[0];ips=[int((ip-14+np.argmin(dr[np.arange(ip-14,ip+15)%M]))%M) for ip in ips]
        for ip in ips:y=y+3.2*np.exp(-(dci(ip)/42.)**2)
    LG=SE=None
    if g=='pal':SE=cKDTree(tramo(D['rio']*E,2))
    y=suavePend(y,gr);y=nd.gaussian_filter1d(y,3,mode='wrap');T=TP;ce=np.round((P.min(0)+P.max(0))/2);BED=None
    PZ=[]
    yp=[float(y[TP.query(c)[1]]) for c,_,_ in PZ]
    def suelo(X,fin=None,c=8):
        h=alt(X)
        if fin:
            f=h.reshape(fin);r=lambda e,s:1-np.abs(2*ruido(X[:,0],X[:,1],e,s)-1).reshape(fin);gy,g_=np.gradient(nd.gaussian_filter(f,1.2 if c==8 else .6),c);pe=np.clip(np.hypot(gy,g_),0,1.1)
            if g=='dun':f=f+(r(66,3)**2*7.5+r(27,5)*2.0*(c==8)-2.2)*s3((f-f.min())/(np.ptp(f)*.35+1e-6))
            elif c>8:f=f+(ruido(X[:,0],X[:,1],420,4).reshape(fin)-.5)*2
            elif g=='lag':f=f+(r(48,3)-.45)*1.5
            else:f=f+(ruido(X[:,0],X[:,1],58,4).reshape(fin)-.5)*1.2
            h=f.ravel()
        if LG is not None:
            d=LT.query(X)[0];de=LG.contains_points(X);h=np.where(de,np.minimum(h,nv-.25-np.minimum(d*.05,3)),np.where(d<70,nv+.12+np.minimum(d*.05,1.9)+(h-nv-2)*.25*s3((d-30)/40),np.maximum(h,nv+1.6)))
        dd=TP.query(X)[0]
        if SE is not None:h=h-2.6*np.exp(-(SE.query(X)[0]/10.)**2)*s3((dd-13)/9)
        near=np.where(dd<95)[0]
        for a in range(0,len(near),400):
            ix_=near[a:a+400];v=T.query_ball_point(X[ix_],dd[ix_]+46)
            for q,l in zip(ix_,v):l=np.array(l);r=np.sum((P[l]-X[q])**2,1)+1.;w=r**-3.;ht=(w*y[l]).sum()/w.sum();h[q]+=(ht-h[q])*(1-s3((dd[q]-16)/bl))
        for (c_,R,pr),y0 in zip(PZ,yp):d=np.linalg.norm(X-c_,axis=1);h=np.where(d<R*1.8,h+(y0+.6-h)*s3((R*1.8-d)/(R*.7)),h);h=np.minimum(h,np.where(d<R,y0+.6-pr*s3((R-d)/(R*.42)),1e9))
        if rio is not None:
            dr,ir=RT.query(X);k=s3((dd-14)/7);h-=k*3.0*np.exp(-(dr/17.)**2)
            if BED is not None:h+=(np.minimum(h,BED[ir]+np.maximum(dr-14,0)*.35)-h)*s3((42-dr)/16)*s3((dd-10)/7)
            for ip in ips:dp=np.linalg.norm(X-P[ip],axis=1);k=s3((14-dr)/8)*s3((60-dp)/26);h+=(np.minimum(h,y[ip]-5.4)-h)*k
        return h,dd
    if rio is not None:q=tramo(rio,2);b=nd.gaussian_filter1d(suelo(q)[0],6);BED=nd.gaussian_filter1d(np.minimum.accumulate(b[::-1])[::-1],4)
    base=np.floor(min(y.min(),BED.min() if BED is not None else 1e9))-30
    def grilla(c,mg):
        lo_=P.min(0)-mg;hi=P.max(0)+mg;nx,nz=[int(ceil(v/c)) for v in hi-lo_];gx,gz=np.meshgrid(lo_[0]+np.arange(nx+1)*c,lo_[1]+np.arange(nz+1)*c);h,dd=suelo(np.c_[gx.ravel(),gz.ravel()],(nz+1,nx+1),c);return dict(x0=round(float(lo_[0]-ce[0]),2),z0=round(float(lo_[1]-ce[1]),2),c=c,nx=nx,nz=nz),h,dd
    e=dict(E=EV,base=float(base),largo=M*2,p=[[round(float(a),1),round(float(b),1)] for a,b in remu(P,10)-ce]);N_=M//4
    e['hz']=mete(np.round((np.interp(np.arange(N_)*M/N_,np.arange(M+1),np.r_[y,y[0]])-base)*50).clip(0,65535).astype('<u2').view('<i2'));e['nh']=N_
    if (y.max()-base)*50>32700:print('  ojo: la ruta sube más de 654 m',y.max()-base)
    G_,h,dd=grilla(8,130);G_['h']=mete(np.round((h-base)*20).clip(-32000,32000).astype('<i2'));G_['d']=mete(np.minimum(dd,255).astype('u1'));e['cerca']=G_;hc=h
    G_,h,dd=grilla(26,1300);G_['h']=mete(np.round((h-base)*20).clip(-32000,32000).astype('<i2'));e['lejos']=G_;hl=h
    e['ce']=[float(c) for c in ce];e['leja']=tel;e['rip']=[[0,1]] if g=='alt' else [];e['lug']={k[4:]:[round(float(v),1) for v in D[k]*E-ce] for k in D.files if k.startswith(g+'_')}
    if g=='pal':e['seco']=[[round(float(a),1),round(float(b),1)] for a,b in tramo(D['rio']*E,8)-ce];e['vias']=[[round(float(a),1),round(float(b),1)] for a,b in tramo(D['vias']*E,8)-ce]
    if PZ:e['pozos']=[[round(float(c[0]-ce[0]),1),round(float(y0+.6-pr*.90-base),2),round(float(c[1]-ce[1]),1),R*.70] for (c,R,pr),y0 in zip(PZ,yp)]
    if rio is not None:e['rio']=[[round(float(a),1),round(float(b),1),0] for a,b in rio-ce]
    if ips:e['ptes']=[sorted([round((i-12)/M,5),round((i+12)/M,5)]) for i in ips]
    out[n]=e;print(n,'largo',M*2,'desnivel',round(float(np.ptp(y))),'pend',round(float(np.abs(np.diff(y)).max()/2),3),'cerca',e['cerca']['nx'],e['cerca']['nz'],'altura',round(float(hc.min()-base)),round(float(hc.max()-base)),'lejos',round(float(hl.max()-base)),'pte',e.get('ptes'),'reales',round(y.min()/EV),round(y.max()/EV))
j=json.dumps(out,separators=(',',':'),default=float).encode();j+=b' '*(-len(j)%4)
open(sys.path[0]+'/../mapa-real/sanmartin.bin','wb').write(len(j).to_bytes(4,'little')+j+pay);print('KB',len(j)//1024,len(pay)//1024)

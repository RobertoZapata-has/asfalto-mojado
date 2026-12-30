# La Paz real para mapa-real: arma mapa-real/lapaz.bin (mismo formato que andes.bin).
# La villa y la ruta 7 (escala .66), Villa Antigua con el río Tunuyán seco (.34) y Desaguadero con el arco y el puente de hierro (.84).
# Relieve: teselas "terrarium" zoom 10 (SRTM). Trazados, ríos y vías: OpenStreetMap.
#   python3 herramientas/lapaz.py herramientas/datos_lapaz.npz
import sys,json,numpy as np
from math import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
fu=open(sys.path[0]+'/andes.py').read();fp=open(sys.path[0]+'/potrerillos.py').read()
exec(fu[fu.index('def remu('):fu.index('def perfil(')]);exec(fp[fp.index('def tramo('):fp.index('out={};pay')])
D=np.load(sys.argv[1]);KZ=110940
REG={'vil':(-33.465,-67.555),'ant':(-33.485,-67.575),'des':(-33.408,-67.160)}
from matplotlib.path import Path
out={};pay=b''
def mete(a):
    global pay;o=len(pay);b=a.tobytes();b+=b'\0'*(-len(b)%4);pay+=b;return o
#        dato, región, escala, exageración, pendiente, blanda la banquina hasta, río, telón
CFG={'lpvil':('villa','vil',.66,1.0,.04,26,0,'nada'),'lpant':('antigua','ant',.34,1.0,.06,26,'r_ant','nada'),'lpdes':('arco','des',.84,1.0,.05,26,'r_des','nada')}
for n,(dato,g,E,VE,gr,bl,rn,tel) in CFG.items():
    la0,lo0=REG[g];KX=111320*cos(radians(la0));NA=False;H=nd.gaussian_filter(D['rel'].astype(float),9);tx,ty,TP_=1276,2448,128;EV=E*VE;px=lambda k:D[k]
    def alt0(X):la=la0+X[:,1]/E/KZ;lo=lo0-X[:,0]/E/KX;return nd.map_coordinates(H,[((1-np.arcsinh(np.tan(np.radians(la)))/pi)/2*4096-ty)*TP_-.5,((lo+180)/360*4096-tx)*TP_-.5],order=1,mode='nearest')*EV
    # el campo de Villa Antigua y Desaguadero es apenas ondulado: lomitas de arena
    def alt(X):
        h=alt0(X)
        if g=='vil':return h
        r=lambda e,s:1-np.abs(2*ruido(X[:,0],X[:,1],e,s)-1);return h+((r(110,3)**2-.4)*5+(r(44,3)-.5)*2.4)*(.8 if g=='ant' else .45)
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
        if g=='ant':vado=[ip for ip in ips if np.linalg.norm(P[ip]-px('ant_puente')*E)>120];ips=[ip for ip in ips if ip not in vado];print('vados',vado)
        MN=24 if g=='ant' else 40;cr_=ips+(vado if g=='ant' else [])
        lado=lambda X:(lambda i:np.sign((X-P[i])[:,0]*-(P[(i+1)%M]-P[i-1])[:,1]+(X-P[i])[:,1]*(P[(i+1)%M]-P[i-1])[:,0]))(TP.query(X)[1])
        for k in range(12):
            d,i=TP.query(rio);le=nd.median_filter(lado(rio),41);t=P[(i+1)%M]-P[i-1];t/=np.linalg.norm(t,axis=1)[:,None];no=np.c_[-t[:,1],t[:,0]]*le[:,None];q=np.ones(len(rio))
            for ip in cr_:q*=s3((np.linalg.norm(rio-P[ip],axis=1)-26)/30)
            v=((rio-P[i])*no).sum(1);rio=rio+no*(np.clip(MN-v,0,None)*(d<60)*q)[:,None]*.6;rio=nd.gaussian_filter1d(rio,1.5,axis=0,mode='nearest')
        rio=tramo(rio,8);RT=cKDTree(tramo(rio,2));dr=RT.query(P)[0];ips=[int((ip-14+np.argmin(dr[np.arange(ip-14,ip+15)%M]))%M) for ip in ips]
        for ip in ips:y=y+3.2*np.exp(-(dci(ip)/42.)**2)
    LG=SE=None
    if g=='car':
        nv=785.5*EV;lp=tramo(np.vstack([D['lago'],D['lago'][:1]])*E,7)[:-1];dq,iq=TP.query(lp);cerq=TP.data[iq];lp=cerq+(lp-cerq)*(np.maximum(dq,24)/np.maximum(dq,1e-6))[:,None]
        # el vertedero en abanico: una muesca redonda en la orilla, al lado de la presa
        RV=30.;dv_=np.linalg.norm(lp-D['car_vertedero']*E,axis=1)+np.where((np.maximum(dq,24)<46)|(np.maximum(dq,24)>75),1e4,0);cv=lp[dv_.argmin()].copy();print('vertedero a',TP.query(cv)[0],'de la ruta')
        de_=np.linalg.norm(lp-cv,axis=1)<RV;k0=int(dv_.argmin());a_=k0;b_=k0
        while de_[(a_-1)%len(lp)]:a_-=1
        while de_[(b_+1)%len(lp)]:b_+=1
        A0,B0=lp[(a_-1)%len(lp)],lp[(b_+1)%len(lp)];t0,t1=np.arctan2(*(A0-cv)[::-1]),np.arctan2(*(B0-cv)[::-1]);LG0=Path(lp);arcs=[]
        for sg in(1,-1):dt=(sg*(t1-t0))%(2*pi);T_=t0+sg*np.linspace(0,dt,26);arcs.append((LG0.contains_points(cv+np.c_[np.cos(T_),np.sin(T_)]*RV*.8).mean(),cv+np.c_[np.cos(T_),np.sin(T_)]*RV))
        arc=max(arcs,key=lambda e:e[0])[1];quedan=[k for k in range(len(lp)) if not((k-a_)%len(lp)<=(b_-a_)%len(lp)) ];ini=(b_+1)%len(lp);orden=[(ini+k)%len(lp) for k in range(len(quedan))];lp=np.vstack([arc,lp[orden]]);cen=arc.mean(0)-cv
        LG=Path(lp);LT=cKDTree(tramo(np.vstack([lp,lp[:1]]),3));dl=LT.query(P)[0];y=np.where(dl<110,np.maximum(y,nv+2.6),y);i0,i1=[int(TP.query(D[k]*E)[1]) for k in('car_ini','car_mirador')];assert i0<60 or i0>M-60;cr=s3((i1+30-ix)/60)+s3((ix-(M-60))/50);y=y+(nv+4.6-y)*np.clip(cr,0,1)
    y=suavePend(y,gr);y=nd.gaussian_filter1d(y,3,mode='wrap');T=TP;ce=np.round((P.min(0)+P.max(0))/2);BED=None
    PZ=[]
    yp=[float(y[TP.query(c)[1]]) for c,_,_ in PZ]
    def suelo(X,fin=None,c=8):
        h=alt(X)
        if fin:
            f=h.reshape(fin);r=lambda e,s:1-np.abs(2*ruido(X[:,0],X[:,1],e,s)-1).reshape(fin);gy,g_=np.gradient(nd.gaussian_filter(f,1.2 if c==8 else .6),c);pe=np.clip(np.hypot(gy,g_),0,1.1)
            if g=='dunx':f=f+(r(66,3)**2*7.5+r(27,5)*2.0*(c==8)-2.2)*s3((f-f.min())/(np.ptp(f)*.35+1e-6))
            elif c>8:f=f+(ruido(X[:,0],X[:,1],420,4).reshape(fin)-.5)*2
            elif NA:f=f+(r(17,3)-.5)*.9
            elif g=='car':f=f+((r(74,4)-.5)*7+(r(23,3)-.5)*1.8)*np.clip(.35+pe*3,.35,1.2)
            else:f=f+(ruido(X[:,0],X[:,1],58,4).reshape(fin)-.5)*1.2
            h=f.ravel()
        if LG is not None:
            d=LT.query(X)[0];de=LG.contains_points(X);h=np.where(de,np.minimum(h,nv-.25-np.minimum(d*.06,5)),h+(np.maximum(h,nv+.2+np.minimum(d*.06,1.9))-h)*s3((82-d)/34))
            d0=TP.query(X)[0];h=np.where(~de&(d<62)&(d0<75),h+(np.minimum(h,nv+.25+d*.055)-h)*s3((62-d)/18)*s3((75-d0)/20),h) # la costa baja, para que se vea el agua desde la huella
            dv=np.linalg.norm(X-cv,axis=1);dl_=((X-cv)*cen).sum(1)/np.linalg.norm(cen);h=np.where((dv<RV+1)&~de&(dl_>-9),np.minimum(h,nv-1.6-11*s3((RV+1-dv)/(RV*.45))),h)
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
            for ip in ips:dp=np.linalg.norm(X-P[ip],axis=1);k=s3((17-dr)/8)*s3((60-dp)/26);h+=(np.minimum(h,np.minimum(y[ip]-5.4,1e9 if BED is None else BED[ir]-.15+np.maximum(dr-7,0)*.12))-h)*k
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
    e['ce']=[float(c) for c in ce];e['leja']=tel;fr=lambda k:round(int(TP.query(px(g+'_'+k)*E)[1])/M,4);e['rip']=[[0,fr('r1')],[fr('r2'),1]] if g=='ant' else [[fr('r1'),fr('r2')]] if g=='des' else [];e['lug']={k[4:]:[round(float(v),1) for v in D[k]*E-ce] for k in D.files if k.startswith(g+'_')}
    if LG is not None:e['dique']=dict(y=round(float(nv-base),2),p=[[round(float(v),1) for v in q] for q in tramo(np.vstack([lp,lp[:1]]),9)[:-1]-ce]);e['verte']=[round(float(v),2) for v in (*(cv-ce),RV,np.arctan2(cen[0],cen[1]))]
    if 'v_'+g in D.files:e['vias']=[[round(float(a),1),round(float(b),1)] for a,b in tramo(D['v_'+g]*E,8)-ce if abs(a)<P[:,0].max()-ce[0]+500 and abs(b)<P[:,1].max()-ce[1]+500]
    if 'k_'+g in D.files:e['calle']=[[round(float(a),1),round(float(b),1)] for a,b in tramo(D['k_'+g]*E,8)-ce if abs(b)<P[:,1].max()-ce[1]+420 and abs(a)<P[:,0].max()-ce[0]+420]
    if PZ:e['pozos']=[[round(float(c[0]-ce[0]),1),round(float(y0+.6-pr*.90-base),2),round(float(c[1]-ce[1]),1),R*.70] for (c,R,pr),y0 in zip(PZ,yp)]
    if rio is not None:e['seco' if g=='ant' else 'rio']=[[round(float(a),1),round(float(b),1),0] for a,b in rio-ce]
    if g=='des':e['ra']=15
    if ips:e['ptes']=[sorted([round((i-12)/M,5),round((i+12)/M,5)]) for i in ips]
    out[n]=e;print(n,'largo',M*2,'desnivel',round(float(np.ptp(y))),'pend',round(float(np.abs(np.diff(y)).max()/2),3),'cerca',e['cerca']['nx'],e['cerca']['nz'],'altura',round(float(hc.min()-base)),round(float(hc.max()-base)),'lejos',round(float(hl.max()-base)),'pte',e.get('ptes'),'reales',round(y.min()/EV),round(y.max()/EV))
j=json.dumps(out,separators=(',',':'),default=float).encode();j+=b' '*(-len(j)%4)
open(sys.path[0]+'/../mapa-real/lapaz.bin','wb').write(len(j).to_bytes(4,'little')+j+pay);print('KB',len(j)//1024,len(pay)//1024)

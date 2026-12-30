# San Rafael real para mapa-real: arma mapa-real/sanrafael.bin (mismo formato que andes.bin).
# Tres vueltas: el túnel y el murallón de Valle Grande (escala .80, la vuelta existe de verdad), el cañón del Atuel por las dos orillas (.36)
# y la vuelta al embalse (.42). Relieve: teselas "terrarium" zoom 13 (2536-2537 / 4941-4943) y zoom 12 (1267-1269 / 2470-2472), SRTM. Trazados, río y embalse: OpenStreetMap.
#   python3 herramientas/sanrafael.py herramientas/datos_sanrafael.npz
import sys,json,cv2,numpy as np
from math import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
fu=open(sys.path[0]+'/andes.py').read();fp=open(sys.path[0]+'/potrerillos.py').read()
exec(fu[fu.index('def remu('):fu.index('def perfil(')]);exec(fp[fp.index('def tramo('):fp.index('out={};pay')])
D=np.load(sys.argv[1]);LA0,LO0=-34.835,-68.515;KX=111320*cos(radians(LA0));KZ=110930;NIV,CORO,PIE=841.,848.,793.
met=lambda la,lo:np.array([(LO0-lo)*KX,(la-LA0)*KZ])
Z12,Z13=[nd.gaussian_filter(D[k].astype(float),s) for k,s in(('z12',.4),('z13',.9))]
def alt(X,E,V,z=13):
    M,ox,oy=(Z13,2536,4941) if z==13 else (Z12,1267,2470);n=2**z;la=LA0+X[:,1]/E/KZ;lo=LO0-X[:,0]/E/KX
    return nd.map_coordinates(M,[((1-np.arcsinh(np.tan(np.radians(la)))/pi)/2*n-oy)*256-.5,((lo+180)/360*n-ox)*256-.5],order=1,mode='nearest')*E*V
out={};pay=b''
def mete(a):
    global pay;o=len(pay);b=a.tobytes();b+=b'\0'*(-len(b)%4);pay+=b;return o
cI,cD=D['crI'],D['crD'];Lr=np.linalg.norm(cD-cI);u_=(cD-cI)/Lr;v_=np.array([-u_[1],u_[0]]);lago=nd.binary_dilation(D['lago'],iterations=1)
px=lambda k:D[k]
v_*=1 if (px('p_submarino')-cI)@v_>0 else -1 # v_ apunta al lago
#        dato, escala, exageración vertical, zoom, pendiente, margen lejano, celda, arranque
CFG={'satunel':('tunel',.80,1.0,13,.13,1300,26,'p_ini1'),'sacanon':('canon',.36,1.6,12,.07,1300,26,'p_ini2'),'salago':('lago_',.42,1.15,12,.11,1300,26,'p_ini3')}
for n,(dato,E,VE,z,gr,ml,cl,ini) in CFG.items():
    EV=E*VE;P=remu(D[dato]*E,2);P=np.roll(P,-np.linalg.norm(P-px(ini)*E,axis=1).argmin(),0);M=len(P);y=alt(P,E,VE,z);nv=NIV*EV;co_=CORO*EV;pie=PIE*EV;ag=n!='sacanon';L_=Lr*E
    ix=np.arange(M);dci=lambda i:np.minimum(np.abs(ix-i),M-np.abs(ix-i))*2
    t=(P-cI*E)@u_;l=np.abs((P-cI*E)@v_);co=(t>-4)&(t<L_+4)&(l<12) if ag else np.zeros(M,bool);tn=None;fijo=(co,co_) if ag else None
    if ag:y[co]=co_
    if n=='satunel':
        a,b=[int(np.linalg.norm(P-px(q)*E,axis=1).argmin()) for q in('p_tun1','p_tun2')];tn=(a,b);y[a:b+1]=np.linspace(y[a],y[b],b-a+1)
    rio=RT=None;ips=[]
    if n!='salago':
        rio=tramo(px('rio_'+('tunel' if n=='satunel' else 'canon'))*E,8)[::-1];RT=cKDTree(tramo(rio,2));dr=RT.query(P)[0]
        for i in np.flatnonzero(dr<2.2):
            if co[i]:continue
            if not ips or i-ips[-1][-1]>40:ips.append([i])
            else:ips[-1].append(i)
        ips=[int(k[int(np.argmin(dr[k]))]) for k in ips]
        for ip in ips:y=y+3.4*np.exp(-(dci(ip)/42.)**2)
    if ag:arr=np.linalg.norm(P-((cI+cD)/2)*E,axis=1)<260 if n=='satunel' else np.ones(M,bool);y=np.where(arr&((P-cI*E)@v_>-6),np.maximum(y,nv+2.8),y)
    y=suavePend(y,gr,fijo)
    if n=='salago':y=np.maximum(y,nv+2.4)
    y=nd.gaussian_filter1d(y,3,mode='wrap')
    fuera=np.ones(M,bool);fuera[(t>7)&(t<L_-7)&co]=False
    if tn:fuera[tn[0]+1:tn[1]]=False
    Q=P[fuera];Y=y[fuera];T=cKDTree(Q);TP=cKDTree(P);ce=np.round((P.min(0)+P.max(0))/2);BED=None
    if ag:
        # el embalse, recortado en la presa y en el margen del mapa
        h_,w_=lago.shape;gx=np.stack([D['lx'],D['lz']],-1)*E;W=lago&~(((gx-cI*E)@v_<7)&(np.abs((gx-cI*E)@u_-L_/2)<L_*1.1));W&=np.all((gx>P.min(0)-ml+60)&(gx<P.max(0)+ml-60),-1)
        lc=8;lo=gx.reshape(-1,2).min(0);nx,nz=[int(v/lc)+2 for v in np.ptp(gx.reshape(-1,2),axis=0)];GX,GZ=np.meshgrid(lo[0]+np.arange(nx)*lc,lo[1]+np.arange(nz)*lc);_,k=cKDTree(gx.reshape(-1,2)).query(np.c_[GX.ravel(),GZ.ravel()]);W=W.ravel()[k].reshape(GX.shape)
        W=np.pad(nd.binary_opening(W,iterations=1),1);l_,m_=nd.label(W);W=l_==1+np.argmax([(l_==q+1).sum() for q in range(m_)]);Di=nd.distance_transform_edt(W)*lc;Dn=nd.distance_transform_edt(~W)*lc
    def suelo(X,fin=None,c=8):
        h=alt(X,E,VE,z)
        if fin:
            f=h.reshape(fin);r=lambda e,s:1-np.abs(2*ruido(X[:,0],X[:,1],e,s)-1).reshape(fin);gy,g_=np.gradient(nd.gaussian_filter(f,1.2 if c==8 else .6),c);pe=np.clip(np.hypot(gy,g_),0,1.1)
            if c==8:f=f+pe*((r(46,1)-.6)*9+(r(23,2)-.6)*4.);ca=nd.gaussian_filter(canaletas(f,8),.55);f=f-pe*np.clip(ca-1.2,0,6)*1.2
            # escalones de roca: la arenisca del cañón cae en estratos parejos
            st=11.;u=f/st+(ruido(X[:,0],X[:,1],240,5).reshape(fin)-.5)*2.2;fl=np.floor(u);f=f+(st*(fl+s3((u-fl-.38)/.24)-u))*s3((pe-.16)/.24)*.95;h=f.ravel()
        if ag:
            a=(X-cI*E)@u_;w=(X-cI*E)@v_;wl=w;S=np.clip(np.sin(np.clip(a/L_,0,1)*pi),0,1)**.55;pr=co_-3-(co_-3-pie)*S;kk=s3((a+14)/14)*s3((L_+14-a)/14)
            h=h+(np.minimum(h,pr+np.maximum(-w-75*E/.8,0)*.12)-h)*kk*s3((w+175*E/.8)/60)*(w<60) # por debajo y aguas abajo del muro
            di=nd.map_coordinates(Di,[(X[:,1]-lo[1])/lc+1,(X[:,0]-lo[0])/lc+1],order=1,mode='constant');h=np.where((di>0)&(w>7),np.minimum(h,nv-np.minimum(di*.22+.3,14)),h)
        dd=TP.query(X)[0];dq=T.query(X)[0];near=np.where(dq<95)[0]
        for a in range(0,len(near),400):
            ix_=near[a:a+400];v=T.query_ball_point(X[ix_],dq[ix_]+46)
            for q,l in zip(ix_,v):
                l=np.array(l);r=np.sum((Q[l]-X[q])**2,1)+1.;w=r**-3.;ht=(w*Y[l]).sum()/w.sum();h[q]+=(ht-h[q])*(1-s3((dq[q]-15)/(30 if n=='sacanon' else 36)))
        if n=='salago':dn=nd.map_coordinates(Dn,[(X[:,1]-lo[1])/lc+1,(X[:,0]-lo[0])/lc+1],order=1,mode='nearest');h=np.where((dd>13)&(h<nv+.35)&(di<=0)&(dn<70)&(wl>4),nv+.35,h)
        if rio is not None:
            dr,ir=RT.query(X);k=s3((dd-14)/7);h-=k*2.2*np.exp(-(dr/7.5)**2)
            if BED is not None:h+=(np.minimum(h,BED[ir]+np.maximum(dr-6,0)*.35)-h)*s3((30-dr)/14)*s3((dd-10)/7)
            for ip in ips:dp=np.linalg.norm(X-P[ip],axis=1);k=s3((14-dr)/8)*s3((60-dp)/26);h+=(np.minimum(h,y[ip]-5.6)-h)*k
        if tn:
            for b,s in((tn[0],1),(tn[1],-1)):
                t_=P[(b+s*6)%M]-P[b];t_/=np.linalg.norm(t_);v=X-P[b];a=v@t_;l=np.abs(v@np.array([-t_[1],t_[0]]));k=(a>8.5)&(a<90)&(l<60);u=y[b]+6.5+a*.70-np.maximum(l-20,0)*.45;h=np.where(k&(dq>9),np.maximum(h,u),h)
        return h,dd
    if rio is not None:q=tramo(rio,2);b=nd.gaussian_filter1d(suelo(q)[0],6);BED=nd.gaussian_filter1d(np.minimum.accumulate(b[::-1])[::-1],4)
    base=np.floor(min(y.min(),pie if ag else 1e9,BED.min() if BED is not None else 1e9,nv-14 if ag else 1e9))-6
    def grilla(c,mg):
        lo_=P.min(0)-mg;hi=P.max(0)+mg;nx,nz=[int(ceil(v/c)) for v in hi-lo_];gx,gz=np.meshgrid(lo_[0]+np.arange(nx+1)*c,lo_[1]+np.arange(nz+1)*c);h,dd=suelo(np.c_[gx.ravel(),gz.ravel()],(nz+1,nx+1),c);return dict(x0=round(float(lo_[0]-ce[0]),2),z0=round(float(lo_[1]-ce[1]),2),c=c,nx=nx,nz=nz),h,dd
    e=dict(E=EV,base=float(base),largo=M*2,p=[[round(float(a),1),round(float(b),1)] for a,b in remu(P,10)-ce]);N_=M//4
    e['hz']=mete(np.round((np.interp(np.arange(N_)*M/N_,np.arange(M+1),np.r_[y,y[0]])-base)*50).astype('<i2'));e['nh']=N_
    G_,h,dd=grilla(8,130);G_['h']=mete(np.round((h-base)*20).clip(-32000,32000).astype('<i2'));G_['d']=mete(np.minimum(dd,255).astype('u1'));e['cerca']=G_;hc=h
    G_,h,dd=grilla(cl,ml);G_['h']=mete(np.round((h-base)*20).clip(-32000,32000).astype('<i2'));e['lejos']=G_
    e['ce']=[float(c) for c in ce];e['leja']='nada';e['rip']=[];e['lug']={k[2:]:[round(float(v),1) for v in D[k]*E-ce] for k in D.files if k.startswith('p_') and k[2:5]!='ini'}
    if ag:
        i_=np.flatnonzero(co);a,b=int(i_.min()),int(i_.max());a,b=(a,b) if b-a<M/2 else (int(i_[i_>M/2].min()),int(i_[i_<M/2].max()));e['muro']=[round((a+4)/M,5),round((b-3)/M,5)];e['presa']=[[round(float(v),1) for v in cI*E-ce],[round(float(v),1) for v in cD*E-ce],round(co_-base,2),round(pie-base,2)]
        cs,_=cv2.findContours(nd.binary_dilation(W,iterations=2).astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=cv2.approxPolyDP(max(cs,key=len),1.0,True)[:,0].astype(float)-1;pl=lo+c*lc
        w=(pl-cI*E)@v_;t_=(pl-cI*E)@u_;s=(np.abs(t_-L_/2)<L_*.8)&(w<9);pl[s]+=((9-w[s])[:,None]*v_);e['dique']=dict(y=round(nv-base,2),p=[[round(float(v),1) for v in q] for q in pl-ce])
    if n=='salago':e['rip']=[[e['muro'][1]+.01,1.]] if e['muro'][0]<.05 else [[0,e['muro'][0]-.008],[e['muro'][1]+.008,1.]]
    if tn:e['tunel']=[tn[0]/M,tn[1]/M]
    if rio is not None:e['rio']=[[round(float(a),1),round(float(b),1),0] for a,b in rio-ce]
    if ips:e['ptes']=[[round((i-12)/M,5),round((i+12)/M,5)] for i in ips]
    out[n]=e;print(n,'largo',M*2,'desnivel',round(float(np.ptp(y))),'pend',round(float(np.abs(np.diff(y)).max()/2),3),'cerca',e['cerca']['nx'],e['cerca']['nz'],'altura',round(float(hc.min()-base)),round(float(hc.max()-base)),'lago',round(nv-base,1) if ag else '','ripio',e['rip'],'tunel',e.get('tunel'),'pte',e.get('ptes'),'muro',e.get('muro'),'ptos lago',len(e['dique']['p']) if ag else '')
    if tn:print('  roca sobre el túnel',np.round((alt(P[tn[0]:tn[1]:12],E,VE,z)-y[tn[0]:tn[1]:12])),'largo',(tn[1]-tn[0])*2)
j=json.dumps(out,separators=(',',':'),default=float).encode();j+=b' '*(-len(j)%4)
open(sys.path[0]+'/../mapa-real/sanrafael.bin','wb').write(len(j).to_bytes(4,'little')+j+pay);print('KB',len(j)//1024,len(pay)//1024)

# Motores de Asfalto Mojado: el Torino sale de dos grabaciones reales (karlosdearma, Pixabay) y el resto de un modelo propio de escape.
import numpy as np,scipy.io.wavfile as w,scipy.signal as sg,json,subprocess,sys
R=44100;OUT='son/' # se corre desde una carpeta con andando.wav y regulando.wav;rng=np.random.default_rng(11)
def fil(x,t,fc,o=2):return sg.sosfiltfilt(sg.butter(o,np.asarray(fc)/(R/2),t,output='sos'),x)
def circ(x,t,fc,o=2): # filtro en círculo: el loop no tiene corte
    return fil(np.tile(x,3),t,fc,o)[len(x):2*len(x)]
def volumen(x): # sonoridad aproximada: pesa más lo que se escucha en un celu
    f=np.fft.rfftfreq(len(x),1/R);X=np.abs(np.fft.rfft(x))/len(x);A=(f**2/(f**2+90**2))*(1/(1+(f/9000)**4));return np.sqrt(2*np.sum((X*A)**2))
# ── modelo: cada cilindro larga un pulso, viaja por su caño, se junta por ramal y rebota en el escape
def nivela(X,od,n): # reparte la energía entre los armónicos de la explosión de forma pareja en todas las capas
    Y=X.copy();ks=range(1,13);P=[]
    for k in ks:q=np.abs(od-k)<.12;P.append(np.sqrt((np.abs(X[q])**2).sum()) if q.any() else 0)
    P=np.array(P)+1e-9;m=np.array([1/k**.85*(1.0 if k>1 else .95) for k in ks]);d=np.log(m/m.sum())-np.log(P/P.sum());d=np.clip(d-d.max()*0,-1.8,1.8)*.72;g=np.exp(np.interp(od,[0,.5,*ks],[d[0]*.4-.25,d[0]*.6-.2,*d]));return Y*g
def motor(rpm,carga,fuego,ramal,litros,caño=2.6,sil=1500,raspa=1.0,adm=.25,mec=.12,turbo=0,asim=.10,seg=1.25,sem=1):
    g=np.random.default_rng(sem);cic=120/rpm;nc=max(4,int(round(seg/cic)));n=int(round(nc*cic*R));t=np.arange(n)/R;fr=np.fft.rfftfreq(n,1/R);jw=2j*np.pi*fr;nr=max(ramal)+1;tren=np.zeros((nr,n));adq=np.zeros(n);vc=litros/len(fuego)
    fijo=g.normal(size=len(fuego)) # cada cilindro tiene su maña
    for c in range(nc):
        for k,(a,b) in enumerate(zip(fuego,ramal)):
            fl=.05 if carga else .22;am=(1+.10*fijo[k]+g.normal()*fl)*(1 if carga else (.55 if g.random()<.86 else 1.25));p=((c+a/720)*cic+(.00035*fijo[k])+g.normal()*(.00006+.0025/rpm*(1 if carga else 3)))*R
            i=int(np.floor(p));f=p-i;tren[b,i%n]+=am*(1-f);tren[b,(i+1)%n]+=am*f;q=int(p+.42*cic*R)%n;adq[q]+=1+.2*g.normal()
    dur=(.0011+.0016*vc/.5)+(30/6/rpm);sub=.00022+.00018*(1-carga);P=1/(1+jw*dur)-1/(1+jw*(dur*2.6))*.78;P*=1/(1+jw*sub) # golpe y chupón del escape
    y=np.zeros(n);c0=480
    for b in range(nr):
        X=np.fft.rfft(tren[b])*P;L1=.62+.07*b;d=2*L1/c0;Rf=.38*np.exp(-(fr/2600)**2);X=X/(1+Rf*np.exp(-jw*d)) # múltiple
        x=np.fft.irfft(X,n);x=x/(np.abs(x).max()+1e-9);dr=(1.6+1.5*raspa)*(1 if carga else .55);x=np.tanh(x*dr+.18)-np.tanh(.18);y+=x*(1-asim*b)
    X=np.fft.rfft(y);d=2*caño/c0;Rf=.24*np.exp(-(fr/1300)**2);X=X/(1+Rf*np.exp(-jw*d));sc=sil*(1.0 if carga else .55)*(.8+.45*rpm/6000);X*=1/np.sqrt(1+(fr/sc)**3.2) # caño largo y silenciador
    X*=1+.30*np.exp(-((fr-130*(2.2/litros)**.25)/70)**2);X[fr<28]=0;ex=len(fuego)*rpm/120;od=fr/ex;X=nivela(X,od,n);y=np.fft.irfft(X,n);y/=np.sqrt((y**2).mean())+1e-9
    env=np.abs(sg.hilbert(y));env/=env.mean();r=g.normal(size=n);aire=circ(r,'band',[500,4200])*env**1.3;y=y+aire*(.10+.10*raspa)*(1 if carga else .6) # soplido del escape, atado a las explosiones
    A=np.fft.irfft(np.fft.rfft(adq)*(jw*.004/(1+jw*.004))/(1+jw*.0012)/(1+(jw*.00042)**2+jw*.00016),n);A/=np.sqrt((A**2).mean())+1e-9;y+=A*adm*carga # admisión
    me=np.zeros(n);pas=cic/(len(fuego)*2)*R
    for k in range(int(n/pas)):me[int(k*pas+g.normal()*4)%n]+=.6+.4*g.random()
    me=circ(me,'band',[1700,5200]);me/=np.sqrt((me**2).mean())+1e-9;y+=me*mec
    if turbo and carga:fw=round((2400+rpm*.62)/R*n)*R/n;y+=turbo*(np.sin(2*np.pi*fw*t)*.5+circ(g.normal(size=n),'band',[fw*.8,min(fw*1.25,15000)])*.55)
    return np.tanh(y*.42),cic
E4=([0,180,360,540],[0,0,0,0]);E4s=([0,180,360,540],[0,1,1,0]);E6=([0,120,240,360,480,600],[0,1,0,1,0,1]);V8=([0,90,180,270,360,450,540,630],[0,1,0,0,1,0,1,1]);V8p=([0,90,180,270,360,450,540,630],[0,1]*4);B4=([0,180,360,540],[0,0,1,1]);B6=([0,120,240,360,480,600],[0,1]*3)
M={ # [marcha lenta, tope], explosiones, litros y cómo es el escape
 'falcon':[900,5200,E6,dict(litros=3.6,caño=3.0,sil=1250,raspa=.8,adm=.30)],
 'tc':[1200,7400,E6,dict(litros=4.1,caño=1.5,sil=3600,raspa=1.7,adm=.55,mec=.16)],
 'fiat':[950,6600,E4,dict(litros=1.3,caño=2.1,sil=1700,raspa=1.1,adm=.34,mec=.20)],
 'r12':[1050,6700,E4s,dict(litros=1.4,caño=1.8,sil=2500,raspa=1.5,adm=.42,mec=.18)],
 'p504':[850,5800,E4,dict(litros=2.0,caño=3.0,sil=1150,raspa=.7,adm=.26,mec=.13)],
 'sierra':[950,6900,E4s,dict(litros=2.0,caño=2.4,sil=1900,raspa=1.2,adm=.22,mec=.12,turbo=.20)],
 'fuego':[900,6300,E4s,dict(litros=2.2,caño=2.7,sil=1500,raspa=1.0,adm=.30,mec=.13)],
 'v8':[800,6200,V8,dict(asim=.30,litros=5.7,caño=2.6,sil=1700,raspa=1.2,adm=.24)],
 'gt':[850,7000,V8p,dict(litros=4.2,caño=2.1,sil=2600,raspa=1.2,adm=.34)],
 'chango':[950,7900,E4s,dict(litros=1.6,caño=1.7,sil=2500,raspa=1.3,adm=.50,mec=.15)],
 'filo':[900,7400,B6,dict(litros=3.4,caño=1.3,sil=2800,raspa=1.2,adm=.36,mec=.20)],
 'chata':[700,4600,V8,dict(asim=.28,litros=5.0,caño=3.2,sil=1050,raspa=.8,adm=.20,mec=.16)],
 'campo':[750,4700,E6,dict(litros=4.2,caño=3.2,sil=1050,raspa=.7,adm=.28,mec=.16)],
 'aire':[900,5200,B4,dict(asim=.34,litros=1.6,caño=.9,sil=2300,raspa=1.3,adm=.24,mec=.32)]}
F=[0,.13,.30,.50,.73,.97]
# ── Torino: ciclos reales, puestos a vueltas fijas y mezclados para que no se note la repetición
def fuente(n):r,x=w.read(n+'.wav');x=x/32768;return fil(x,'high',38)
def linea(x,a,b,f0,tol=.12,ven=.09,paso=.01):
    n=int(ven*R);h=np.hanning(n);ts=np.arange(a,b,paso);o=[];f=f0;v=0;bn=R/(1<<16)
    for t in ts:
        i=int(t*R)-n//2;S=np.abs(np.fft.rfft(x[i:i+n]*h,1<<16));p=f+v;k0,k1=int(p*(1-tol)/bn),int(p*(1+tol)/bn);g=(k0+S[k0:k1].argmax())*bn;v=.7*v+.3*(g-f);f=g;o.append(f)
    return ts,np.convolve(np.pad(o,4,'edge'),np.ones(9)/9,'valid')
def curva(a,b,f0,fm,f1): # la acelerada sube suave: tres puntos alcanzan
    ts=np.arange(a,b,.005);return ts,np.exp(np.polyval(np.polyfit([0,.5,1],np.log([f0,fm,f1]),2),(ts-a)/(b-a)))
def capa(x,ts,f,a,b,rpm,seg=1.3,ord_=6,sem=3):
    g=np.random.default_rng(sem);t=np.arange(max(a,ts[0]),min(b,ts[-1]),1/R);ph=np.cumsum(np.interp(t,ts,f))/R/ord_ # en ciclos de 720°
    N_=int(round(120/rpm*R));gr=np.arange(0,ph[-1],1/N_);y=np.interp(np.interp(gr,ph,t),np.arange(len(x))/R,x);nc=len(y)//N_
    e=np.array([np.sqrt((y[k*N_:(k+2)*N_]**2).mean()) for k in range(nc-1)]);ok=[k for k in range(nc-1)];nl=int(round(seg*R/N_));o=np.zeros(nl*N_);ven=np.hanning(2*N_+1)[:-1];ul=[]
    for q in range(nl):
        c=[k for k in ok if k not in ul[-min(5,max(1,nc//3)):]] or ok;k=c[g.integers(len(c))];ul.append(k);i=np.arange(q*N_,(q+2)*N_)%len(o);o[i]+=y[k*N_:(k+2)*N_]*ven/(e[k]+1e-6)
    return o,nc
def parejo(o,ref,fuerza=.6): # acerca el color de una capa al de otra, para que el paso entre grabaciones no salte
    def esp(x):
        f,P=sg.welch(np.tile(x,2),R,nperseg=4096);b=np.geomspace(60,12000,26);return b,np.array([10*np.log10(P[(f>=c/1.25)&(f<=c*1.25)].mean()+1e-12) for c in b])
    b,A=esp(o);_,B=esp(ref);d=np.clip((B-B.mean())-(A-A.mean()),-9,9)*fuerza;X=np.fft.rfft(o);fr=np.fft.rfftfreq(len(o),1/R);X*=10**(np.interp(np.log(np.maximum(fr,1)),np.log(b),d)/20);return np.fft.irfft(X,len(o))
def torino():
    A,B=fuente('andando'),fuente('regulando');l={};c3=linea(A,7.0,8.6,65);c1=linea(A,1.5,4.2,80);c4=linea(A,9.0,10.5,112);r0=linea(B,5.3,14.2,94);s=curva(13.45,14.25,115,162.5,249);z=curva(14.3,15.0,231,154.4,130)
    print('subida',(s[1][::12]*20).round(),'bajada',(z[1][::12]*20).round())
    sub=lambda lo,hi:(s[0][np.argmax(s[1]*20>lo)],s[0][max(np.argmax(s[1]*20>hi),1)] if (s[1]*20>hi).any() else s[0][-1])
    baj=lambda hi,lo:(z[0][np.argmax(z[1]*20<hi)] if (z[1]*20<hi).any() else z[0][0],z[0][np.argmax(z[1]*20<lo)] if (z[1]*20<lo).any() else z[0][-1])
    on=[(B,*r0,5.4,14.0,1500),(B,*r0,5.4,14.0,1900),(A,*c4,9.0,10.45,2300),(A,*s,*sub(2350,3350),2850),(A,*s,*sub(3000,4100),3550),(A,*s,*sub(3700,4950),4350)]
    off=[(B,*r0,5.4,14.0,1500),(A,*c1,1.5,4.2,1700),(A,*c1,1.5,4.2,2100),(A,*z,*baj(3300,2620),2800),(A,*z,*baj(3900,2850),3400),(A,*z,*baj(4590,3150),4000)]
    sal=[]
    for L in(on,off):
        r=[]
        for q in L:o,nc=capa(q[0],q[1],q[2],q[3],q[4],q[5]);r.append([o,q[5]]);print(q[5],'ciclos',nc,'tramo',round(q[3],2),round(q[4],2))
        ref=r[4][0]
        for k in range(3):r[k][0]=parejo(r[k][0],ref,.45)
        sal.append(r)
    return sal
def arma(id,on,off,lo,hi,extra=None,kb=64):
    # cada capa va con un poco de sí misma antes y después, así el corte del mp3 no se escucha
    pos,p=[],[np.zeros(int(.1*R))];n=len(p[0]);pre=int(.09*R);L0=.30
    for q,L in enumerate((on,off)):
        for k,(x,rpm) in enumerate(L):
            x=x-x.mean();x=np.tanh(x/np.abs(x).max()*1.4)/np.tanh(1.4);v=L0*(.80+.20*k/5)*(1 if q==0 else .72);x=x*v/volumen(x);pk=np.abs(x).max();x=np.tanh(x/pk*1.0)*pk if pk<.9 else np.tanh(x*1.05/ .9)*.9
            p.append(np.concatenate([x[-pre:],x,x[:pre]]));pos.append([round((n+pre)/R,5),round(len(x)/R,5),rpm]);n+=len(p[-1])
    e=None
    if extra is not None:p.append(np.zeros(int(.1*R)));n+=len(p[-1]);e=[round(n/R,4),round(len(extra)/R,4)];p.append(extra)
    y=np.concatenate(p+[np.zeros(int(.1*R))]);assert np.abs(y).max()<=1,np.abs(y).max();w.write('sal/m_'+id+'.wav',R,(y*32767).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i','sal/m_'+id+'.wav','-c:a','libmp3lame','-b:a',f'{kb}k',OUT+'m_'+id+'.mp3'],check=True);return dict(lo=lo,hi=hi,c=pos,**({'x':e} if e else {}))
if __name__=='__main__':
    import os;os.makedirs('sal',exist_ok=True);T={};q=sys.argv[1].split(',') if len(sys.argv)>1 else ['torino',*M]
    if os.path.exists('tabla.json'):T=json.load(open('tabla.json'))
    for id in q:
        if id=='torino':
            on,off=torino();B=fuente('regulando');a=B[int(2.62*R):int(6.3*R)].copy();k=int(.9*R);a[-k:]*=np.linspace(1,0,k)**1.5;a[:400]*=np.linspace(0,1,400);a=a/np.abs(a).max()*.8;T[id]=arma(id,on,off,1000,5000,a)
        else:
            lo,hi,(fu,ra),o=M[id];r=[int(lo+(hi-lo)*f) for f in F];T[id]=arma(id,*[[(motor(rp,c,fu,ra,sem=k+5,**o)[0],rp) for k,rp in enumerate(r)] for c in(1,0)],lo,hi)
    json.dump(T,open('tabla.json','w'));print({k:len(v['c']) for k,v in T.items()})

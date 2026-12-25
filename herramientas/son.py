import numpy as np, subprocess, sys
from scipy import signal as sg
from scipy.io import wavfile
R=44100;rng=np.random.default_rng(5);OUT='/home/claude/asfalto-mojado/son/'
def guarda(n,x,kb,pico=.9):
    x=np.atleast_2d(x);x=x if x.shape[0]==2 else x
    x=x/np.abs(x).max()*pico;wavfile.write(n+'.wav',R,(x.T*32767).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i',n+'.wav','-c:a','libmp3lame','-b:a',f'{kb}k',OUT+n+'.mp3'],check=True)
hz=lambda m:440*2**((m-69)/12)
def saw(f,n,ph=0): # sierra sin aliasing audible
    t=(np.arange(n)*f/R+ph)%1;dt=f/R;y=2*t-1;a=t<dt;y[a]-=2*(t[a]/dt)-(t[a]/dt)**2-1;b=t>1-dt;q=(t[b]-1)/dt;y[b]-=q*q+2*q+1;return y
sq=lambda f,n,w=.5:saw(f,n)-saw(f,n,w)
def f_(x,tipo,fc,o=2):return sg.sosfilt(sg.butter(o,np.clip(np.asarray(fc)/(R/2),1e-4,.98),tipo,output='sos'),x)
def env(n,a,d,s=0,r=.01):
    t=np.arange(n)/R;e=np.minimum(t/a,1)*(s+(1-s)*np.exp(-np.maximum(t-a,0)/d));k=max(1,int(r*R));k=min(k,n);e[-k:]*=np.linspace(1,0,k);return e
class Pista: # todo se escribe en círculo, así el loop no tiene corte
    def __init__(s,bpm,comp):s.b=60/bpm;s.n=int(round(comp*4*s.b*R));s.v={}
    def pon(s,bus,x,beat,g=1,pan=0):
        b=s.v.setdefault(bus,np.zeros((2,s.n)));i=(int(beat*s.b*R)+np.arange(len(x)))%s.n;np.add.at(b[0],i,x*g*np.cos((pan+1)*np.pi/4)*1.41);np.add.at(b[1],i,x*g*np.sin((pan+1)*np.pi/4)*1.41)
    def circ(s,x,h):
        H=np.zeros((2,s.n));m=min(h.shape[1],s.n);H[:,:m]=h[:,:m];return np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(H),s.n)
    def rev(s,x,seg=1.6,claro=5000):
        n=int(seg*R*1.3);h=rng.normal(size=(2,n))*np.exp(-np.arange(n)/R*6.9/seg);h=f_(f_(h,'low',claro),'high',250);return s.circ(x,h/np.sqrt((h**2).sum(1,keepdims=True)))
    def eco(s,x,beats=.75,fb=.45):
        d=int(beats*s.b*R);h=np.zeros((2,d*9));
        for k in range(1,9):h[k%2,d*k-1]=fb**k
        return s.circ(x,h)
    def bomba(s,golpes,prof=.65,t=.16):
        e=np.ones(s.n);k=int(t*2.2*R);c=1-prof*np.exp(-np.arange(k)/R/t*2.2)
        for g in golpes:i=(int(g*s.b*R)+np.arange(k))%s.n;e[i]=np.minimum(e[i],c)
        return e
    def cierra(s,n,mezcla,kb=112):
        y=f_(np.hstack([mezcla[:,-R:],mezcla]),'high',28)[:,R:];y=y-.38*f_(y,'low',85)+.42*f_(y,'band',[900,3400],1);y/=np.sqrt((y**2).mean())*5.2;y=np.tanh(y*1.25);ex=int(.6*R);guarda(n,np.hstack([y,y[:,:ex]]),kb,.93);print(n,round(s.n/R,4),'s')
        return s.n/R
# ── batería
def bombo(p=52,l=.34,cl=1):n=int(l*R);t=np.arange(n)/R;f=p+170*np.exp(-t*42);x=np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*8.5);x[:300]+=rng.normal(size=300)*.4*cl*np.linspace(1,0,300);return np.tanh(x*2.1)*env(n,.0008,9,0,.03)
def caja(l=.26,t0=190,v=1):n=int(l*R);t=np.arange(n)/R;x=(np.sin(2*np.pi*t0*t*(1+.25*np.exp(-t*60)))+.6*np.sin(2*np.pi*t0*1.52*t))*np.exp(-t*24)*.8;r=f_(rng.normal(size=n),'band',[1100,9500]);return np.tanh((x+r*np.exp(-t*15)*.95*v)*1.7)*env(n,.0008,9,0,.04)
def hat(l=.05,ab=0):n=int((l+ab)*R);t=np.arange(n)/R;m=sum(np.sign(np.sin(2*np.pi*f*t+k)) for k,f in enumerate([3177,4391,5419,6733,8021]));return f_(m*.12+rng.normal(size=n)*.6,'high',7600,4)*np.exp(-t/(l*.33+ab*.35))
def plato():n=int(2.4*R);t=np.arange(n)/R;return f_(rng.normal(size=n),'high',4200)*np.exp(-t*1.9)*.8
def tom(p):n=int(.35*R);t=np.arange(n)/R;return np.tanh(np.sin(2*np.pi*np.cumsum(p*(1+.8*np.exp(-t*25)))/R)*np.exp(-t*8)*1.8)
# ── instrumentos
def bajo(m,l,abre=1500,sucio=2.4):
    n=int(l*R);f=hz(m);x=saw(f*1.004,n)+saw(f*.996,n,.4)+.7*sq(f/2,n);e=env(n,.004,.13);y=f_(x,'low',260)*(1-e)+f_(x,'low',abre)*e;return np.tanh(y*sucio*.5)*env(n,.004,.9,.7,.02)
def reese(m,l):
    n=int(l*R);f=hz(m);x=sum(saw(f*2**(c/1200),n,rng.random()) for c in(-19,-7,8,21));t=np.arange(n)/R;w=.5+.5*np.sin(2*np.pi*(2.9*t+rng.random()));y=f_(x,'low',380)*(1-w)+f_(x,'low',1500)*w;return np.tanh(y*.75)*env(n,.012,9,1,.03)+np.sin(2*np.pi*f/2*t)*.55*env(n,.01,9,1,.03)
def viola(m,l,mute=False): # guitarra: quintas saturadas por un gabinete
    n=int(l*R);f=hz(m);x=0
    for k,g in((0,1),(7,.9),(12,.6)):x=x+g*saw(f*2**(k/12)*2**(rng.uniform(-6,6)/1200),n,rng.random())
    x*=np.exp(-np.arange(n)/R*(13 if mute else 1.1));x=np.tanh(f_(x,'high',110)*4.5);x=np.tanh(x*1.6+.12);y=f_(f_(x,'low',4300,4),'high',95);return (y+f_(y,'band',[1700,3000],1)*.5)*env(n,.002,9,1,.02)
def pulso(m,l=.3,br=3200):n=int(l*R);f=hz(m);x=saw(f,n)+.6*sq(f*1.003,n,.3);e=np.exp(-np.arange(n)/R*22);return (f_(x,'low',500)*(1-e)+f_(x,'low',br)*e)*env(n,.002,l*.4,0,.02)
def colchon(ms,l,br=1300):
    n=int(l*R);o=[]
    for c in(0,1):o.append(f_(sum(saw(hz(m)*2**(d/1200),n,rng.random()) for m in ms for d in(-11,0,9)),'low',br))
    e=np.minimum(1,np.arange(n)/R/.5);k=int(.5*R);e[-k:]*=np.linspace(1,0,k);return np.array(o)*e/len(ms)
def solo(m,l,m0=None,br=3600):
    n=int(l*R);t=np.arange(n)/R;mm=m+((m0 or m)-m)*np.exp(-t*28)+.16*np.sin(2*np.pi*5.4*t)*np.clip(t*3-.6,0,1);f=hz(mm);ph=np.cumsum(f)/R;x=sum(sum(np.sin(2*np.pi*k*ph*d)/k for k in range(1,13)) for d in(1,1.006,.995));return np.tanh(f_(x,'low',br)*.9)*env(n,.012,.6,.75,.06)
def fuelle(m,l,g=1): # bandoneón: dos lengüetas en octava
    n=int(l*R);t=np.arange(n)/R;f=hz(m);y=0
    for o,a in((1,1),(2,.62)):
        w=sum(np.sin(2*np.pi*k*f*o*(1+.0009*(o-1))*t+k*k*.7)*a*(1/k**.85)*(1.6 if 700<k*f*o<2300 else .8) for k in range(1,16) if k*f*o<9000);y=y+w
    e=np.minimum(t/.045,1)*(.72+.28*np.sin(np.pi*np.minimum(t/l,1)));return y*e*env(n,.02,9,1,.07)*(1+.05*np.sin(2*np.pi*5.8*t))*g
def piano(m,l,v=1):n=int(l*R);t=np.arange(n)/R;f=hz(m);return v*sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0005*k*k)*t)*np.exp(-t*(1.1+k*.75))/k**1.25 for k in range(1,11))*env(n,.002,9,1,.08)
def ruidoSube(l,a=400,b=9000):
    n=int(l*R);x=rng.normal(size=n);o=np.zeros(n);k=16;s=n//k
    for i in range(k):
        p=max(0,i*s-2000);y=f_(x[p:(i+1)*s],'band',[a*(b/a)**(i/k)*.6,min(a*(b/a)**(i/k)*1.6,20000)]);o[i*s:(i+1)*s]=y[i*s-p:]
    return o*np.linspace(0,1,n)**2
DUR={}
def carrera():
    p=Pista(128,32);B=[0,4,2,5];ac=[[40,[52,55,59,64]],[36,[52,55,60,64]],[43,[50,55,59,62]],[38,[50,54,57,62]]]
    kicks=[]
    for c in range(32):
        s=c//8;b=c*4;ra,ch=ac[(c//2)%4];ult=c%8==7
        if s!=2 or c%8>=4:
            for q in((0,1,2,3) if s!=0 or c>=4 else (0,2.5)):
                if not(ult and q==3):p.pon('bat',bombo(),b+q,1);kicks.append(b+q)
            if c%2:p.pon('bat',bombo(),b+2.75,.6)
        if c>=4 and(s!=2 or c%8>=6):
            for q in(1,3):p.pon('caja',caja(),b+q,.85)
            p.pon('caja',caja(.12,230,.5),b+2.25 if c%2 else b+3.75,.22)
        for k in range(16):
            if s==2 and c%8<4 and k%4!=2:continue
            p.pon('hat',hat(.045 if k%4!=2 else .06,.16 if k%4==2 else 0),b+k/4+(.028 if k%2 else 0),(.55 if k%4==2 else .3 if k%2==0 else .2)*(.85+.3*rng.random()),.25*np.sin(k))
        if ult:
            for k,h in enumerate((170,150,120,95,170,120,95,80)):p.pon('caja',tom(h),b+2+k/4,.5,(k-4)/7)
        if c%8==0:p.pon('plato',plato(),b,.6)
        pat=[0,None,0,12,0,None,0,0,None,0,12,0,0,None,10,12] if c%2==0 else [0,None,0,12,0,None,0,0,3,None,3,0,7,0,12,0]
        if s==2 and c%8<4:
            p.pon('bajo',bajo(ra-12,3.8*p.b,500,1.6),b,.8)
        else:
            for k,v in enumerate(pat):
                if v is not None:p.pon('bajo',bajo(ra-12+v,.23*p.b,900+1500*(s/3)+500*(k%4==0)),b+k/4,.95)
        if s in(1,3):
            for k in(0,.75,1.5,2,2.75,3.5):p.pon('gui',viola(ra,.3*p.b if k not in(0,2) else .6*p.b,k not in(0,2)),b+k,.75,-.75);p.pon('gui',viola(ra,.3*p.b if k not in(0,2) else .6*p.b,k not in(0,2)),b+k+.006,.75,.75)
        elif s==0 and c>=4:
            for k in range(8):p.pon('gui',viola(ra,.25*p.b,True),b+k/2,.5,-.6 if k%2 else .6)
        if s!=0:
            for k in range(16):p.pon('arp',pulso(ch[[0,1,2,3,2,1,3,2][k%8]]+12,.24,1500+2600*((c%8)/8)),b+k/4,.32+.12*(k%4==0),.5*np.sin(k*1.9))
        if c%2==0:x=colchon([m+(0 if s!=2 else 12) for m in ch],8*p.b,900 if s!=2 else 1900);p.pon('pad',x[0],b,.6 if s!=2 else 1,-1);p.pon('pad',x[1],b,.6 if s!=2 else 1,1)
    mel=[(0,1.5,76),(1.5,.5,74),(2,1.5,71),(3.5,.5,74),(4,3,76),(7,1,79),(8,1.5,78),(9.5,.5,76),(10,2,74),(12,1,71),(13,1,74),(14,2,78)]
    for s in(8,12,24,28):
        a=None
        for q,l,m in mel:
            m2=m+(3 if s in(12,28) and q>=8 and m<76 else 0)
            for g,pa in((.55,-.3),(.55,.3)):p.pon('solo',solo(m2+(12 if s==28 and q>=14 else 0),l*p.b*.96,a),s*4+q,g,pa)
            a=m2
    for q,l,m in[(0,2,71),(2,1,74),(3,1,76),(4,3,79),(7,1,78),(8,2,76),(10,1,74),(11,1,71),(12,4,74)]:p.pon('fue',fuelle(m,l*p.b*.95),64+q,.5)
    for q in(28,60,92,124):p.pon('sube',ruidoSube(4*p.b),q,.6)
    v=p.v;bo=p.bomba(kicks);send=v['solo']*.35+v['fue']*.5+v['arp']*.25+v['caja']*.10+v['plato']*.2
    arp=v['arp']+p.eco(v['arp'],.75,.42)*.6;so=v['solo']+p.eco(v['solo'],.75,.35)*.45
    mx=v['bat']*1.05+v['caja']*.78+v['hat']*.42+v['plato']*.22+v['bajo']*.72*bo+v['gui']*.33*(.4+.6*bo)+arp*.30*bo+v['pad']*.26*bo+so*.27+(v['fue']+p.eco(v['fue'],1,.35)*.4)*.24+v['sube']*.18+p.rev(send,1.7)*.42*bo
    DUR['carrera']=p.cierra('carrera',mx)
def fuga():
    p=Pista(172,40);ac=[[38,[62,65,69]],[34,[62,65,70]],[41,[60,65,69]],[33,[61,64,69]]];kicks=[]
    for c in range(40):
        s=c//8;b=c*4;ra,ch=ac[(c//2)%4];ult=c%8==7;calma=s==2 and c%8<4
        if not calma:
            for q in((0,2.5) if c%2==0 else (0,.75,2.5)):p.pon('bat',bombo(56,.24),b+q,1);kicks.append(b+q)
            for q in(1,3):p.pon('caja',caja(.2,215),b+q,1)
            for q,g in((1.75,.25),(2.25,.3),(3.5,.22)):p.pon('caja',caja(.09,240,.6),b+q,g)
        else:
            for q in(0,1,2,3):p.pon('bat',tom(62),b+q,.8);p.pon('bat',tom(62),b+q+.5,.35)
        for k in range(16 if s in(1,3,4) else 8):q=k/(4 if s in(1,3,4) else 2);p.pon('hat',hat(.03,.09 if q%1==.5 else 0),b+q,(.5 if q%1==.5 else .26)*(.8+.4*rng.random()),.4*np.sin(k*2.1))
        if ult:
            for k in range(8):p.pon('caja',caja(.1,180+k*14,.7),b+2+k/4,.3+.07*k)
        if c%8==0:p.pon('plato',plato(),b,.7)
        for q,l,d in((0,1.45,0),(1.5,.95,0),(2.5,.7,12),(3.25,.7,3 if c%2 else 7)):p.pon('bajo',reese(ra-12+d,l*p.b),b+q,.85 if not calma else .5)
        if s!=0:
            for q in((0,.75,1.5,2.75) if c%2==0 else (.5,1.25,2,3,3.5)):
                for m in ch:p.pon('cu',f_(saw(hz(m),int(.32*p.b*R))+saw(hz(m)*1.006,int(.32*p.b*R),.3),'low',3800)*env(int(.32*p.b*R),.006,.12,.2,.03),b+q,.3,(m-65)/9)
        for k in range(16):p.pon('arp',pulso(ch[(k*2)%3]+(12 if k%3==0 else 0),.14,2300),b+k/4,.3,.7*np.sin(k*1.3))
        if s in(3,4):
            for q in(0,1.5,2.5):
                for pa in(-.8,.8):p.pon('gui',viola(ra+(0 if ra>36 else 0),.9*p.b),b+q,.7,pa)
        if c%2==0:x=colchon(ch,8*p.b,1100);p.pon('pad',x[0],b,1,-1);p.pon('pad',x[1],b,1,1)
    a=None
    for s in(8,12,24,28,32,36):
        for q,l,m in[(0,3,74),(3,1,77),(4,2.5,81),(6.5,1.5,79),(8,3,77),(11,1,76),(12,2,73),(14,2,76)]:
            for pa in(-.35,.35):p.pon('solo',solo(m+(12 if s in(28,36) and q>=12 else 0),l*p.b*.95,a),s*4+q,.5,pa)
            a=m
    for i,q in enumerate(range(64,80)): # bandoneón nervioso en la parte calma
        for j,m in enumerate((74,77,81,77)):p.pon('fue',fuelle(m-(1 if (i//4)%2 and m==74 else 0),.23*p.b),q+j/4,.42,.4*np.sin(j))
    for q in(28,60,76,92,124,156):p.pon('sube',ruidoSube(4*p.b),q,.7)
    v=p.v;bo=p.bomba(kicks,.55,.11);send=v['solo']*.35+v['cu']*.35+v['fue']*.45+v['caja']*.1+v['plato']*.2
    mx=v['bat']*1.1+v['caja']*.8+v['hat']*.42+v['plato']*.2+v['bajo']*.6*bo+v['cu']*.33*bo+(v['arp']+p.eco(v['arp'],.75,.4)*.5)*.22+v['gui']*.26*bo+v['pad']*.26*bo+(v['solo']+p.eco(v['solo'],1.5,.3)*.4)*.27+v['fue']*.3+v['sube']*.2+p.rev(send,1.3)*.4*bo
    DUR['fuga']=p.cierra('fuga',mx)
def menu():
    p=Pista(84,16);ac=[[33,[57,60,64,67]],[29,[57,60,65,69]],[38,[57,62,65,69]],[28,[56,59,62,68]]];k0=[]
    for c in range(16):
        b=c*4;ra,ch=ac[(c//2)%4]
        if c%2==0:x=colchon(ch,8*p.b,850);p.pon('pad',x[0],b,1,-1);p.pon('pad',x[1],b,1,1)
        for q,l,d in((0,1.4,0),(1.5,.9,0),(2.5,1.3,7 if c%2 else 12)):n=int(l*p.b*R);t=np.arange(n)/R;f=hz(ra+d-0);p.pon('bajo',np.tanh((np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*1.4)*env(n,.01,.8,.4,.05),b+q,.8)
        for j,q in enumerate((0,.75,1.5,2.25,3)):p.pon('pia',piano(ch[j%4]+12,1.8,.6-.05*j),b+q,.55,.5*np.sin(j*2))
        if c>=4:
            for q in(0,2.5):p.pon('bat',bombo(48,.4,.3),b+q,.8);k0.append(b+q)
            for q in(1,3):p.pon('caja',caja(.22,170,.6),b+q,.42)
            for k in range(8):p.pon('hat',hat(.035),b+k/2+(.04 if k%2 else 0),.25+.1*(k%2),.3)
    for q,l,m in[(0,1.5,76),(1.5,.5,77),(2,1,76),(3,1,72),(4,3,69),(8,1.5,74),(9.5,.5,76),(10,1,77),(11,1,74),(12,3,71),(15,1,74),(16,1.5,76),(17.5,.5,79),(18,1,77),(19,1,76),(20,2,72),(22,2,69),(24,1.5,71),(25.5,.5,72),(26,1,74),(27,1,68),(28,4,69)]:p.pon('fue',fuelle(m,l*p.b*.94),32+q,.6)
    for q,m in((8,81),(9.5,76),(24,80),(25.5,76)):p.pon('pia',piano(m,3,.8),q,.6,.4)
    v=p.v;bo=p.bomba(k0,.35,.2);mx=v['bat']*.8+v['caja']*.6+v['hat']*.3+v['bajo']*.6+v['pad']*.55*bo+v['pia']*.34+v['fue']*.23+p.rev(v['pia']*.5+v['fue']*.6+v['caja']*.2+v['pad']*.2,3,4200)*.5+p.eco(v['fue'],1.5,.3)*.08
    DUR['menu']=p.cierra('menu',mx,96)
# ── efectos: todo en un archivo con marcas
def motor(rpm,l=1.5): # seis en línea: tres explosiones por vuelta, escape, admisión y turbo
    rev=rpm/60;vu=round(rev*l/2)*2;n=int(round(vu/rev*R));t=np.arange(n)/n*vu;x=np.zeros(n);am=[1,.86,.95,.9,1.04,.82]
    for i in range(vu*3):
        c=(i/3+.012*((i*7)%5-2)/3)/vu*n;m=int(R/rev/3*1.6);k=np.arange(m);pul=np.exp(-k/(m*.13))-1.25*np.exp(-k/(m*.24));np.add.at(x,(int(c)+k)%n,pul*am[i%6]*(1+.05*rng.normal()))
    X=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/R);g=lambda c,w,a:a*np.exp(-((f-c)/w)**2)
    H=.25+g(115,60,1.5)+g(270,110,1.3)+g(560,200,.9)+g(1150,380,.55*(rpm/6000+.3))+g(2500,900,.30*(rpm/6000+.2));H=H*(1/(1+(f/ (2600+rpm*.35))**4));y=np.fft.irfft(X*H,n);y/=np.abs(y).max();y=np.tanh(y*(1.8+rpm/5000))
    ru=np.fft.irfft(np.fft.rfft(rng.normal(size=n))*(g(900,700,1)+g(3000,1500,.4)),n);ru/=np.abs(ru).max();y=y+ru*(.10+.12*rpm/8000)*(1+.6*y)
    y+=np.sin(2*np.pi*t*3)*.12+np.sin(2*np.pi*t*round(9.5*2)/2)*.035*rpm/6000;return y/np.sqrt((y**2).mean())*.2
def circ(x,fn):n=len(x);return fn(np.tile(x,2))[n:]
def efectos():
    marcas={};lista=[];pos=0
    def add(n,x,loop=False,niv=.7):
        nonlocal pos
        x=x/np.abs(x).max()*niv;d=len(x)/R
        if loop:k=int(.12*R);x=np.concatenate([x[-k:],x,x[:k]])
        marcas[n]=[round(pos/R+(.12 if loop else 0),4),round(d,4)];sil=np.zeros(int(.12*R));lista.extend([x,sil]);pos+=len(x)+len(sil)
    lista.append(np.zeros(int(.1*R)));pos=len(lista[0])
    for i,rpm in enumerate((1200,2200,3400,4800,6400,8000)):add(f'm{i}',motor(rpm),True,.72)
    n=2*R;t=np.arange(n)/R;w=rng.normal(size=n)
    ch=sum(np.sin(2*np.pi*np.cumsum(f*(1+.02*circ(rng.normal(size=n),lambda q:f_(q,'low',9)*30)))/R)*a for f,a in((880,1),(1185,.6),(1720,.4)));ch=ch*(.6+circ(w,lambda q:f_(q,'low',30)*12)*.4)+circ(w,lambda q:f_(q,'band',[700,2600]))*1.6
    h=int(.2*R);ch[-h:]=ch[-h:]*np.linspace(1,0,h)+ch[:h][::1]*0;ch[:h]*=np.linspace(0,1,h);ch=ch+np.roll(ch,R);add('derrape',ch,True)
    n=4*R;w=rng.normal(size=n);ll=circ(w,lambda q:f_(q,'band',[500,9000]))*.45+circ(rng.normal(size=n),lambda q:f_(q,'low',400))*.5
    for _ in range(900):k=int(rng.integers(90,420));i=(rng.integers(n)+np.arange(k))%n;ll[i]+=np.sin(2*np.pi*rng.uniform(1500,6500)*np.arange(k)/R)*np.exp(-np.arange(k)/k*6)*rng.uniform(.1,.9)**2*1.6
    add('lluvia',ll,True)
    n=2*R;add('viento',circ(rng.normal(size=n),lambda q:f_(q,'band',[150,900]))+.3*circ(rng.normal(size=n),lambda q:f_(q,'band',[1500,6000])),True)
    n=int(1.5*R);t=np.arange(n)/R;ni=circ(rng.normal(size=n),lambda q:f_(q,'band',[500,3800]))+.5*np.sin(2*np.pi*96*t)+.35*circ(rng.normal(size=n),lambda q:f_(q,'high',5000));add('nitro',ni,True)
    n=int(.7*R);t=np.arange(n)/R;x=rng.normal(size=n);e=np.sin(np.pi*np.minimum(t/.7,1)**.6)**2;add('nitro0',(f_(x,'band',[160,1100],1)*1.5+np.sin(2*np.pi*np.cumsum(55+45*t/.7)/R)*.5)*e,False,.5)
    def sirena(l,f0,f1,forma):
        n=int(l*R);t=np.arange(n)/n;c=(.5-.5*np.cos(2*np.pi*t)) if forma=='w' else np.where(t<.65,(t/.65)**.6,1-((t-.65)/.35));f=f0+(f1-f0)*c;f*=round(f.sum()/R)/(f.sum()/R);ph=np.cumsum(f)/R;x=sum(np.sin(2*np.pi*k*ph)/k**.9 for k in(1,2,3,4,5,7));return circ(np.tanh(x*1.4),lambda q:f_(q,'band',[650,3600]))
    add('sirena',sirena(3.6,560,1350,'w'),True);add('sirena2',np.concatenate([sirena(.36,620,1420,'y')]*4),True)
    def choque(g,l):
        n=int(l*R);t=np.arange(n)/R;x=np.sin(2*np.pi*np.cumsum(55+90*np.exp(-t*30))/R)*np.exp(-t*13)*1.6*g+f_(rng.normal(size=n),'low',2600)*np.exp(-t*20)*1.6
        for _ in range(int(9+14*g)):f=rng.uniform(280,4600);x+=np.sin(2*np.pi*f*t+rng.random()*6)*np.exp(-t*rng.uniform(9,38))*rng.uniform(.05,.3)
        for _ in range(int(26*g)):
            i=int(rng.exponential(.16)*R)+400;k=int(rng.integers(300,2500))
            if i+k<n:x[i:i+k]+=np.sin(2*np.pi*rng.uniform(2600,9000)*np.arange(k)/R)*np.exp(-np.arange(k)/k*6)*rng.uniform(.05,.35)
        return np.tanh(x*1.3)*env(n,.0006,9,1,.1)
    add('golpe1',choque(.35,.5));add('golpe2',choque(.7,.8));add('golpe3',choque(1.3,1.4),False,.9)
    n=int(.22*R);t=np.arange(n)/R;add('cambio',np.tanh((f_(rng.normal(size=n),'band',[120,1900])*np.exp(-t*24)*2.4+np.sin(2*np.pi*75*t)*np.exp(-t*26))*1.8))
    n=int(.4*R);x=np.zeros(n)
    for q,g in((0,1),(.07,.6),(.13,.8),(.21,.4)):i=int(q*R);k=int(.09*R);x[i:i+k]+=(f_(rng.normal(size=k),'low',1500)*np.exp(-np.arange(k)/R*60)*2+np.sin(2*np.pi*95*np.arange(k)/R)*np.exp(-np.arange(k)/R*45))*g
    add('petardo',np.tanh(x*1.7))
    n=int(.9*R);t=np.arange(n)/R;add('charco',f_(rng.normal(size=n),'band',[400,5200])*np.minimum(t/.05,1)*np.exp(-t*6)+.4*f_(rng.normal(size=n),'low',300)*np.exp(-t*9))
    n=int(.5*R);t=np.arange(n)/R;add('pasa',f_(rng.normal(size=n),'band',[250,2600])*np.exp(-((t-.2)/.075)**2))
    n=int(5*R);t=np.arange(n)/R;x=f_(rng.normal(size=n),'low',190,2)*2.6*np.exp(-t*.75)*(.5+.5*np.clip(np.interp(t,np.arange(0,5.1,.13),rng.random(40)*1.6),0,2));x[:int(.5*R)]+=f_(rng.normal(size=int(.5*R)),'low',2400)*np.exp(-np.arange(int(.5*R))/R*11)*.8;add('trueno',np.tanh(x)*env(n,.02,9,1,1),False,.85)
    def notas(ns,l,g=.5):
        T=int((max(q for q,_ in ns)+l)*R);x=np.zeros(T)
        for q,m in ns:i=int(q*R);y=pulso(m,l,5200)+.5*piano(m,l);y=y[:T-i];x[i:i+len(y)]+=y
        return x
    add('cuenta',notas([(0,64)],.3));add('dale',notas([(0,76),(0,71),(0,64)],.9));add('vuelta',notas([(0,76),(.09,83)],.5));add('gana',notas([(0,64),(.13,67),(.26,71),(.39,76),(.39,71),(.39,64)],1.6));add('pierde',notas([(0,64),(.2,62),(.4,59),(.62,52)],1.3));add('toque',notas([(0,81)],.09),False,.5)
    n=int(.55*R);t=np.arange(n)/R;y=f_(np.sign(np.sin(2*np.pi*1900*t))*((t%.11)<.05)+rng.normal(size=n)*.5,'band',[900,3200])*env(n,.004,9,1,.02);add('radio',y,False,.5)
    guarda('efectos',np.concatenate(lista),96,.9);return marcas
import json
M=efectos();menu();carrera();fuga()
json.dump({'mus':DUR,'fx':M},open('marcas.json','w'),ensure_ascii=False,separators=(',',':'))

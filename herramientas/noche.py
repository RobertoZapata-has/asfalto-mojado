# "Asfalto y luna": tema propio, 108 bpm, si menor, 48 compases que van creciendo
s_=open(__file__.replace('noche.py','son.py')).read();exec(s_[:s_.index('# ── efectos: todo en un archivo')])
rng=np.random.default_rng(11)
def palma():
    n=int(.3*R);t=np.arange(n)/R;x=f_(rng.normal(size=n),'band',[900,6500]);e=sum(np.where(t>d,np.exp(-(t-d)*160),0) for d in(0,.011,.022))+np.where(t>.03,np.exp(-(t-.03)*19),0)*.9;return x*e*env(n,.0008,9,1,.05)
def coro(ms,l,vocal='a'): # voces sin palabras: sierras desafinadas por los formantes de una vocal
    n=int(l*R);t=np.arange(n)/R;F={'a':((760,110,1),(1180,130,.6),(2750,220,.28)),'o':((430,90,1),(820,110,.55),(2600,220,.16))}[vocal];o=[]
    for lado in(0,1):
        x=np.zeros(n)
        for m in ms:
            for d in(-13,-4,6,14):
                fr=hz(m)*2**((d+7*np.sin(2*np.pi*(4.7+rng.random())*t+rng.random()*6))/1200);ph=np.cumsum(fr)/R+rng.random();x+=sum(np.sin(2*np.pi*k*ph)/k for k in range(1,11))
        o.append(sum(f_(x,'band',[f-w,f+w],1)*a for f,w,a in F)+f_(x,'low',420)*.25)
    e=np.minimum(1,t/.35);k=int(.45*R);e=e.copy();e[-k:]*=np.linspace(1,0,k);return np.array(o)*e/len(ms)
def noche():
    p=Pista(108,48);B=p.b;kicks=[]
    ac=[[35,[54,59,62,66]],[31,[55,59,62,67]],[38,[54,57,62,66]],[33,[52,57,61,64]]]
    for c in range(48):
        s=c//8;b=c*4;ra,ch=ac[(c//2)%4];fin=c%8==7;resp=32<=c<36;sube=36<=c<40;pleno=s in(3,5)
        # batería
        if c>=4 and not resp:
            gol=(0,2) if c<8 else (0,1,2,3)
            for q in gol:
                if not(fin and q==3 and c!=7):p.pon('bat',bombo(49,.38,.8),b+q,1 if c>=8 else .75);kicks.append(b+q)
            if s in(2,3,5) and c%2:p.pon('bat',bombo(49,.3,.5),b+3.5,.55);kicks.append(b+3.5)
        if 8<=c and not resp and not sube:
            for q in(1,3):p.pon('caja',caja(.3,178,.8),b+q,.8);p.pon('caja',palma(),b+q,.6,.1)
        if c>=8 and not resp:
            for k in range(16 if c>=16 else 8):
                q=k/(4 if c>=16 else 2);ab=q%1==.5;p.pon('hat',hat(.04,.15 if ab else 0),b+q+(.018 if k%2 else 0),(.5 if ab else .22)*(.82+.32*rng.random()),.3*np.sin(k*1.7))
        elif 4<=c<8:
            for k in range(4):p.pon('hat',hat(.05),b+k+.5,.3,.2)
        if sube:
            n=[4,4,8,16][c-36]
            for k in range(n):p.pon('caja',caja(.13,170+10*(c-36),.7),b+k*4/n,.16+.1*(c-36)+.12*k/n)
        if fin and s in(1,2,3,5):
            for k,h in enumerate((165,165,130,130,100,100,78,78)):p.pon('bat',tom(h),b+2+k/4,.42 if k%2 else .55,(3.5-k)/6)
        if c in(8,16,24,40):p.pon('plato',plato(),b,.8);p.pon('bat',tom(48),b,.7)
        # bajo: corcheas que se van abriendo
        if c>=8 and not resp:
            for k in range(8):
                d=12 if (k==7 and c%2) or (k==3 and pleno) else 0;p.pon('bajo',bajo(ra+d,.44*B,600+260*s+(350 if k%2==0 else 0),2.1),b+k/2,.95 if k%2==0 else .75)
        elif c%2==0:p.pon('bajo',bajo(ra,7.6*B,360,1.3),b,.6)
        # arpegio, que nunca para
        orden=[0,2,1,3,2,3,1,2,0,2,3,1,3,2,1,3];ab=.35+.65*min(1,c/20) if not resp else .4
        for k in range(16):
            m=ch[orden[k]]+12+(12 if pleno and k%8 in(3,6) else 0);p.pon('arp',pulso(m,.26,900+3300*ab*(.75+.25*np.sin(c*.8))),b+k/4,.34+.14*(k%4==0),.6*np.sin(k*2.3))
        if c%2==0:
            x=colchon(ch+([ch[1]+12] if pleno else []),8*B,700+250*s);g=1 if not pleno else 1.15;p.pon('pad',x[0],b,g,-1);p.pon('pad',x[1],b,g,1)
            if c>=32 or s==3:x=coro([ch[1],ch[2],ch[3]] if s!=5 else [ch[1]+12,ch[2],ch[3]],8*B,'o' if resp or s==3 else 'a');p.pon('coro',x[0],b,1,-1);p.pon('coro',x[1],b,1,1)
        # piano: marca el clima al principio y en el respiro
        if s in(0,1) or resp:
            for q,i,g in((0,0,.8),(1.5,2,.6),(3,3,.65)) if c%2==0 else ((.5,2,.55),(2,1,.6)):p.pon('pia',piano(ch[i]+12,2.6,g),b+q,.6,.35*np.sin(q*3+c))
        # guitarras
        if s==2 or sube:
            for k in range(8):p.pon('gui',viola(ra if ra>34 else ra+12,.24*B,True),b+k/2,.42,-.65 if k%2 else .65)
        if pleno and c%2==0:
            for pa in(-.8,.8):
                for q,l in((0,3.4),(3.5,.45),(4,2.4),(6.5,1.4)):p.pon('gui',viola(ra+12 if ra<34 else ra,l*B),b+q+(.008 if pa>0 else 0),.62,pa)
    T1=[(0,3,78),(3,1,76),(4,2,74),(6,2,73),(8,3,74),(11,1,76),(12,4,71),(16,3,78),(19,1,81),(20,2,78),(22,2,74),(24,3,73),(27,1,74),(28,4,76)]
    T2=[(0,1.5,83),(1.5,1.5,81),(3,1,78),(4,3,78),(7,1,76),(8,1.5,79),(9.5,1.5,78),(11,1,74),(12,4,74),(16,1.5,81),(17.5,1.5,78),(19,1,74),(20,3,78),(23,1,81),(24,1.5,81),(25.5,1.5,79),(27,1,76),(28,2,76),(30,2,78)]
    a=None
    for ini,te,g in((16,T1,.5),(24,T2,.52),(40,T2,.58)):
        for q,l,m in te:
            for pa in(-.35,.35):p.pon('solo',solo(m,l*B*.96,a,2900 if te is T1 else 3900),ini*4+q,g,pa)
            if ini==40:p.pon('solo',solo(m-12,l*B*.96,a and a-12,2400),ini*4+q,.32)
            a=m
    for q,l,m in((0,1,78),(1,1,81),(2,2,83),(4,2,81),(6,2,78),(8,2,79),(10,1,78),(11,1,76),(12,4,74)):p.pon('fue',fuelle(m-12,l*B*.95),128+q,.55)
    for q,l,m in((0,4,66),(4,4,69),(8,4,73),(12,3.5,76)):p.pon('fue',fuelle(m,l*B*.97),144+q,.45)
    for q,l,m in((8,3,71),(12,3,74),(24,3,69),(28,3,73)):p.pon('fue',fuelle(m,l*B),64+q,.3,.4)
    for q,l in((28,4),(60,4),(92,4),(144,16)):p.pon('sube',ruidoSube(l*B),q,.7)
    v=p.v;bo=p.bomba(kicks,.5,.17);arp=v['arp']+p.eco(v['arp'],.75,.45)*.6;so=v['solo']+p.eco(v['solo'],.75,.35)*.45
    send=v['solo']*.4+v['fue']*.6+v['arp']*.22+v['pia']*.5+v['coro']*.6+v['caja']*.2+v['plato']*.2
    mx=v['bat']*1.05+v['caja']*.72+v['hat']*.36+v['plato']*.2+v['bajo']*.68*bo+arp*.32*bo+v['pad']*.36*bo+v['pia']*.3+v['coro']*.5*(.4+.6*bo)+v['gui']*.27*(.4+.6*bo)+so*.25+(v['fue']+p.eco(v['fue'],1.5,.3)*.4)*.27+v['sube']*.16+p.rev(send,2.4,4600)*.42*bo
    DUR['noche']=p.cierra('noche',mx,112)
noche();import json;print(json.dumps(DUR))

 // ── Valle de Uco ──
 // Cristo de la Hermandad, en la esquina de las rutas 89 y 94: el de chapa de Oscar "Kisy" Pintos (2025), sobre la cruz de caño, con el oratorio de piedra atrás y la rotonda adelante
 uccristo:{w:34,d:36,h(O){const C='#8a4e2c',C2='#cf8650',N='#15120f',P='#8d8578',G='#a9a49a',Y='#d8ac1e',z=20,y0=2.1;MAT_[P]='piedra';MAT_[G]??='revoque';O.luces={[C]:[.17,.075,.032],[C2]:[.46,.21,.085]};
  // base trapezoidal
  O.caja(0,-2,z,6.4,2.4,4.6,P,{t:.97}).caja(0,.35,z,4.8,1.75,3.4,P,{t:[.72,.78]}).caja(0,y0,z,3.0,.16,2.2,G);
  // la cruz de caño
  cano(O,[0,y0,z],[0,y0+13.2,z],.36,C,12);cano(O,[-4.3,y0+9.5,z],[4.3,y0+9.5,z],.33,C,12);for(const e of[-1,1])cano(O,[e*4.3,y0+9.5,z],[e*4.42,y0+9.5,z],.42,C2,12);cano(O,[0,y0+13.2,z],[0,y0+13.32,z],.45,C2,12);
  O.caja(0,y0+11.5,z-.5,2.0,.95,.10,N);
  // aureola doble
  for(const[r,g]of[[1.42,.075],[1.12,.055]])for(let k=0;k<22;k++){const a=k/22*2*PI,b=(k+1)/22*2*PI;cano(O,[Math.cos(a)*r,y0+9.75+Math.sin(a)*r,z-.52],[Math.cos(b)*r,y0+9.75+Math.sin(b)*r,z-.52],g,C2,5)}
  // la figura: silueta negra y planos de cobre soldados encima
  const e=1.02,q=l=>l.map(([x,y])=>[x*e,y0+2.55+y*e]);
  chapa(O,q([[-.18,0],[.22,0],[.36,.55],[.33,1.35],[.46,2.2],[.44,2.65],[.64,3.4],[.70,3.95],[.58,4.35],[.80,5.0],[.92,5.5],[1.65,5.92],[2.35,6.38],[2.72,6.78],[2.86,7.18],[2.66,7.30],[2.44,7.02],[2.1,6.80],[1.35,6.46],[.72,6.20],[.40,6.24],[.42,6.55],[.40,7.0],[.12,7.34],[-.22,7.30],[-.46,6.95],[-.44,6.45],[-.34,6.22],[-.72,6.20],[-1.35,6.46],[-2.1,6.80],[-2.44,7.02],[-2.66,7.30],[-2.86,7.18],[-2.72,6.78],[-2.35,6.38],[-1.65,5.92],[-.92,5.5],[-.80,5.0],[-.58,4.35],[-.98,3.9],[-1.12,3.1],[-.92,2.35],[-.72,2.5],[-.46,2.2],[-.34,1.3],[-.34,.5]]),z-.60,N);
  for(const s of[-1,1]){const m=l=>q(l.map(([x,y])=>[x*s,y]));
   chapa(O,m([[.86,5.62],[1.60,6.04],[2.28,6.46],[2.20,6.70],[1.42,6.34],[.80,6.08]]),z-.68,C2);chapa(O,m([[2.40,6.56],[2.62,6.84],[2.72,7.10],[2.56,6.98],[2.34,6.74]]),z-.68,C2);
   chapa(O,m([[.06,5.20],[.62,5.12],[.80,5.52],[.68,6.06],[.10,6.08]]),z-.68,s>0?C2:C);chapa(O,m([[.05,4.36],[.46,4.44],[.66,5.0],[.06,5.08]]),z-.68,s>0?C:C2);
   chapa(O,m([[.05,2.62],[.36,2.70],[.52,3.28],[.05,3.20]]),z-.68,C2);chapa(O,m([[.05,1.40],[.24,1.40],[.36,2.18],[.32,2.48],[.05,2.48]]),z-.68,C);chapa(O,m([[.04,.24],[.20,.26],[.26,.60],[.22,1.28],[.05,1.28]]),z-.68,C2)}
  chapa(O,q([[-.52,4.24],[.52,4.24],[.62,3.92],[.55,3.42],[-.30,3.34],[-.58,3.62]]),z-.72,C2);chapa(O,q([[-.60,4.10],[-.90,3.84],[-1.02,3.14],[-.88,2.56],[-.68,3.30]]),z-.72,C);
  chapa(O,q([[-.34,6.50],[-.10,6.30],[.18,6.36],[.30,6.62],[.28,6.96],[.05,7.16],[-.20,7.10],[-.34,6.86]]),z-.70,C2);chapa(O,q([[-.10,6.30],[.18,6.36],[.10,6.60],[-.14,6.56]]),z-.76,N);chapa(O,q([[-.38,6.92],[.34,6.98],[.10,7.30],[-.22,7.26]]),z-.76,N);
  // el oratorio: pared en semicírculo, revoque gris con piedra bola pegada
  for(let k=0;k<17;k++){const a=PI*(.02+k/16*.96),x=Math.cos(a)*11.5,Z=z+1+Math.sin(a)*9.5,r=Math.atan2(Math.cos(a)*9.5,Math.sin(a)*11.5),h=2.3+Math.sin(a)*.5;O.caja(x,-2,Z,2.35,h+2,.7,G,{r}).caja(x,h,Z,2.45,.16,.95,'#8b867c',{r});for(let j=0;j<7;j++){const s=.45+rnd()*.5,u=(rnd()-.5)*1.7,px=x+Math.cos(r)*u-Math.sin(r)*.36,pz=Z-Math.sin(r)*u-Math.cos(r)*.36;O.caja(px,.15+rnd()*(h-.9),pz,s,s*.8,.12,[P,'#6f675c','#a39a8a'][j%3],{r,t:.8})}}
  O.caja(0,-1.9,z+1,21,2.0,17,'#b0a99b');
  // rotonda de cordón amarillo, coirones y piedras
  for(let k=0;k<20;k++){const a=(k+.5)/20*2*PI;O.caja(Math.cos(a)*7.4,-.6,7.6+Math.sin(a)*5.2,2.45,.95,.34,Y,{r:Math.atan2(Math.cos(a)*5.2,Math.sin(a)*7.4)})}O.tubo(0,-1.4,7.6,1,1.5,'#7a6c52',{n:18});for(let k=0;k<18;k++){const a=k/18*2*PI,b=(k+1)/18*2*PI;O.cara([0,.22,7.6],[Math.cos(a)*7.2,.12,7.6+Math.sin(a)*5],[Math.cos(b)*7.2,.12,7.6+Math.sin(b)*5],[0,.22,7.6],[0,1,0],'#7d6f52')}
  for(let k=0;k<9;k++){const a=rnd()*6.28,d=Math.sqrt(rnd())*.8,s=.5+rnd()*.9;O.caja(Math.cos(a)*7*d,.02,7.6+Math.sin(a)*4.8*d,s*1.4,s,s*1.2,P,{t:.6,r:rnd()*3})}for(let k=0;k<26;k++){const a=rnd()*6.28,d=Math.sqrt(rnd())*.88,x=Math.cos(a)*7*d,Z=7.6+Math.sin(a)*4.8*d,s=.6+rnd()*.5;for(let j=0;j<5;j++){const b=j/5*PI,c=Math.cos(b)*s*.8,f=Math.sin(b)*s*.8;O.cara([x-.08,.1,Z],[x+.08,.1,Z],[x+c,s*1.1,Z+f],[x-c,s*1.1,Z-f],[0,1,0],j%2?'#b5a35c':'#8f8a48')}}
  for(const x of[-13,13])O.caja(x,-1,9,.18,8.4,.18,'#8d9496').caja(x-Math.sign(x)*.9,7.2,9,2.0,.14,.16,'#8d9496').caja(x-Math.sign(x)*1.7,7.0,9,.8,.18,.36,0,{em:O.noc?[3.4,2.6,1.5]:[.3,.3,.28]});
  if(O.noc)for(const x of[-2.6,2.6])O.caja(x,.4,z-3.2,.5,.3,.3,0,{em:[3.2,2.7,1.9]})},mas:g=>g.add(letrero(1.8,.75,0,14.1,19.42,(c,w,h)=>{c.clearRect(0,0,w,h);c.fillStyle='#c98a55';c.textAlign='center';c.textBaseline='middle';c.font=`700 ${h*.82}px Georgia,serif`;c.fillText('INRI',w/2,h*.54,w*.92)}))},
 // avenida de entrada al monumento: veredones blancos y mástiles
 ucavenida:{w:16,d:30,h(O){for(let k=0;k<7;k++)for(const e of[-1,1])O.caja(e*4.4,-.8,1+k*4.4,.34,1.55,.34,'#efece4',{t:.8});for(let k=0;k<3;k++)for(const e of[-1,1])O.caja(e*6.4,-1,5+k*9,.13,9.6,.13,'#dfe2e2');O.cara([-3.6,.14,0],[3.6,.14,0],[3.6,.14,34],[-3.6,.14,34],[0,1,0],'#a59d90')},mas(g){for(let k=0;k<3;k++)for(const e of[-1,1])g.add(bandera(e*6.4,8.5,5+k*9))}},
 uccartel:{w:9,d:3,h(O){for(const e of[-1,1])O.caja(e*2.8,-1,1,.18,5,.18,'#9fa5a8');O.caja(0,1.6,1,7.4,2.8,.12,'#5d5f60')},mas:g=>g.add(cartelV('MANZANO HISTÓRICO','Altura 1.700 m'))},
 uccartel2:{w:9,d:3,h(O){for(const e of[-1,1])O.caja(e*2.8,-1,1,.18,5,.18,'#9fa5a8');O.caja(0,1.6,1,7.4,2.8,.12,'#5d5f60')},mas:g=>g.add(cartelV('EL PERAL','Tupungato'))},
 uccartel3:{w:9,d:3,h(O){for(const e of[-1,1])O.caja(e*2.8,-1,1,.18,5,.18,'#9fa5a8');O.caja(0,1.6,1,7.4,2.8,.12,'#5d5f60')},mas:g=>g.add(cartelV('LAGUNA DEL DIAMANTE','Altura 3.300 m'))},
 // bodega moderna del valle: piedra del lugar, hormigón, alero largo y tanques de acero (inventada, al estilo de las de Gualtallary)
 ucbodega:{w:74,d:36,h(O){const P='#9a8468',H='#b9b3a6',M='#6b4526',A='#c3c9cc',ne=O.noc?[1.25,.82,.38]:[.05,.06,.07];MAT_[P]='piedra';MAT_[H]='hormigon';MAT_[M]='madera';
  O.caja(0,-4,20,70,4.3,30,H).caja(-15,.3,22,34,7.6,20,P,{t:[.985,.96]}).caja(-15,7.9,20.5,38,.75,26,H).caja(20,.3,22,26,5.2,18,H).caja(20,5.5,21,29,.6,22,H);
  for(let k=0;k<9;k++)O.vano(-29.4+k*3.6,1.1,11.55,3.1,5.4,{em:k%4===3?[.09,.055,.03]:ne});for(let k=0;k<30;k++)O.caja(8+k*.86,.4,12.6,.22,5.1,.35,M);O.vano(20,.3,12.9,5.4,4.0,{em:ne});
  O.caja(-1.2,0,14,4.6,12.6,9,P,{t:[.96,.96]}).caja(-1.2,12.6,14,5.2,.4,9.6,H);O.caja(-1.2,5,9.45,.5,5.6,.1,0,{em:O.noc?[1.6,1.1,.5]:[.10,.11,.12]});
  for(let k=0;k<6;k++){const x=36.5,z=13+k*3.6;O.tubo(x,.2,z,1.45,6.2,A,{n:14}).tubo(x,6.4,z,1.45,.9,A,{n:14,t:.25})}
  for(let k=0;k<8;k++){const x=-29+k*1.5;cano(O,[x,.95,7.8],[x,.95,9.4],.62,M,10);for(const z of[8.1,9.1])cano(O,[x,.95,z-.06],[x,.95,z+.06],.655,'#3c3a38',10)}
  O.caja(0,-1,2.2,66,2.0,.7,P)},mas:g=>g.add(letrero(17,2.0,-15,8.35,7.3,(c,w,h)=>{c.clearRect(0,0,w,h);c.fillStyle='#33291f';c.textAlign='center';c.textBaseline='middle';c.font=`600 ${h*.62}px Georgia,serif`;c.fillText('Bodega Valle de Uco',w/2,h*.54,w*.94)}))},
 // refugio de guardaparques de la laguna: piedra, techo de chapa verde y mástil
 ucrefugio:{w:30,d:18,h(O){const P='#8a7a68',T='#3f6148',B='#d8cdb6',M='#5a3a22',ne=O.noc?[1.2,.80,.36]:[.04,.05,.055];MAT_[P]='piedra';MAT_[T]='chapa';MAT_[B]??='revoque';MAT_[M]='madera';
  O.caja(-3,-3,9,16,3.4,9.4,P).caja(-3,.4,9,15.4,2.9,8.8,B).caja(-3,.4,4.5,15.6,1.2,.3,P);tejado(O,-3,3.3,8.6,18,3.4,11.6,T);for(const e of[-1,1])O.cara([-3+e*7.7,3.3,4.6],[-3+e*7.7,3.3,13.4],[-3+e*7.7,6.2,9],[-3+e*7.7,6.2,9],[e,0,0],B);O.vano(-7,1.5,4.55,1.7,1.3,{em:ne}).vano(1.2,1.5,4.55,1.7,1.3,{em:ne}).caja(-3,.4,4.5,1.4,2.5,.14,M);O.caja(3.4,3.4,10,1.3,4.6,1.3,P);
  aguasZ(O,10,2.6,6,12.5,6.4,2.5,T,B,.6);O.caja(10,-3,9.2,6.2,5.6,6.4,P);O.caja(10,.2,5.95,1.3,2.2,.12,M);
  O.caja(-13,-1,3,.14,10,.14,'#dfe2e2');for(const e of[-1,1])O.caja(5+e*2.4,-1,1.2,.26,4.2,.26,M);O.caja(5,1.3,1.2,5.6,1.9,.16,M)},mas(g){g.add(bandera(-13,8.9,3),letrero(5.4,1.68,5,2.25,1.0,(c,w,h)=>{c.fillStyle='#4a2f1c';c.fillRect(0,0,w,h);c.fillStyle='#f0e2bf';c.textAlign='center';c.textBaseline='middle';c.font=`700 ${h*.30}px "Barlow Condensed",sans-serif`;c.fillText('LAGUNA DEL DIAMANTE',w/2,h*.36,w*.92);c.font=`600 ${h*.21}px "Barlow Condensed",sans-serif`;c.fillText('Área Natural Protegida · Guardaparques',w/2,h*.72,w*.9)}))}},
 // monolito que recuerda a Henri Guillaumet, el aviador que cayó acá en 1930
 ucguillaumet:{w:6,d:5,h(O){const P='#8a7a68';MAT_[P]='piedra';O.caja(0,-1,2.5,3.6,1.5,2.8,P,{t:.9}).caja(0,.5,2.5,2.4,2.6,1.5,P,{t:[.62,.7]}).caja(0,1.0,1.76,1.3,.9,.08,'#a8793a')},mas:g=>g.add(letrero(1.2,.8,0,1.45,1.70,(c,w,h)=>{c.clearRect(0,0,w,h);c.fillStyle='#2c1c0c';c.textAlign='center';c.textBaseline='middle';c.font=`700 ${h*.24}px Georgia,serif`;c.fillText('HENRI',w/2,h*.24,w*.9);c.fillText('GUILLAUMET',w/2,h*.50,w*.94);c.fillText('1930',w/2,h*.78,w*.9)}))}
};

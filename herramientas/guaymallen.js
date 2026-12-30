 // ── Guaymallén ──
 // Terminal de Ómnibus (1972, renovada): la U abierta al sur, el ala norte con el techo curvo, las alas con la faja de parasoles grises, la playa con sus islas y la torre de control de ladrillo
 glterminal:{w:220,d:250,sigue:1,h(O){const G='#7f8f9e',G2='#6f7f8e',N='#3b3f43',B='#a4603f',W='#eceae2',V=O.noc?[.75,.62,.38]:[.055,.075,.09],DK=[.022,.023,.026],AS='#4a4b4e',GC='#a9b6c2';MAT_[W]??='panel';MAT_[G]='chapa';MAT_[G2]='chapa';MAT_[GC]='chapa';MAT_[AS]??='lisa';
  // playa de estacionamiento del frente, dársenas y playa de maniobras
  O.caja(0,-1,14,204,.96,25,AS).caja(0,-1,152,146,.96,176,AS);for(let i=0;i<34;i++)for(const z of[5,21])O.caja(-99+i*6,-.05,z,.12,.03,5,'#e4e2da');
  // ala norte: cuerpo vidriado, columnas en V y el techo de medio cañón
  O.caja(0,-1,48,196,6.4,26,N).caja(0,5.4,52,204,1.1,30,G,{techo:G2});for(let i=0;i<24;i++){const x=-94.5+i*8.2;if(Math.abs(x)<9)continue;O.cara([x-3.7,.2,34.9],[x+3.7,.2,34.9],[x+3.7,4.6,34.9],[x-3.7,4.6,34.9],[0,0,-1],0,V)}
  {const n=9,R=z=>z,arc=i=>{const a=i/n*PI*.5;return[9.9*Math.sin(a)+1.9,48-19*Math.cos(a)]},L=88;for(let i=0;i<n;i++){const[y0,z0]=arc(i),[y1,z1]=arc(i+1),l=Math.hypot(y1-y0,z1-z0),ny=(z1-z0)/l,nz=-(y1-y0)/l;for(let k=0;k<20;k++){const x0=-L+k*8.8,x1=x0+8.8;O.cara([x0,y0,z0],[x1,y0,z0],[x1,y1,z1],[x0,y1,z1],[0,ny,nz],G);O.cara([x0-.16,y0+.12*ny,z0+.12*nz],[x0+.16,y0+.12*ny,z0+.12*nz],[x0+.16,y1+.12*ny,z1+.12*nz],[x0-.16,y1+.12*ny,z1+.12*nz],[0,ny,nz],'#d5d8d8')}}
   for(let k=0;k<20;k++){const x0=-L+k*8.8;O.cara([x0,11.8,48],[x0+8.8,11.8,48],[x0+8.8,6.4,63],[x0,6.4,63],[0,.94,.34],G2)}
   // tímpanos vidriados de las puntas y los apoyos inclinados del frente
   for(const e of[-1,1])for(let i=0;i<n;i++){const[y0,z0]=arc(i),[y1,z1]=arc(i+1);O.cara([e*L,1.9,48],[e*L,y0,z0],[e*L,y1,z1],[e*L,1.9,48],[e,0,0],0,V)}
   for(let k=0;k<=20;k++){const x=-L+k*8.8;if(Math.abs(x)<8)continue;for(const e of[-1,1])O.cara([x+e*2.3-.18,-.1,31.5],[x+e*2.3+.18,-.1,31.5],[x+.18,3.4,29.6],[x-.18,3.4,29.6],[0,0,-1],N)}}
  // pórtico blanco del acceso principal
  for(const e of[-1,1])O.caja(e*7.6,-1,25.5,.8,7.2,7,W);O.caja(0,6.2,25.5,16,.9,7.6,W).caja(0,4.2,22.2,14.4,2,.3,'#2d3034');O.cara([-7,.1,28.9],[7,.1,28.9],[7,4.3,28.9],[-7,4.3,28.9],[0,0,-1],0,V);for(const x of[-3.5,0,3.5])O.caja(x,.1,28.8,.14,4.2,.12,W);
  // alas este y oeste: planta baja oscura con locales, estructura en V y arriba la faja de parasoles
  for(const e of[-1,1]){const x=e*86;O.caja(x,-1,139,24,5.2,148,N).caja(x,4.2,139,31,.5,154,'#c9c5bb').caja(x,7.6,139,31,.4,154,G,{techo:GC}).caja(x,8,139,29,.35,152,GC,{t:[.9,1]});
   for(let i=0;i<9;i++)O.caja(x,4.75+i*.33,139,31.3,.15,154.3,i%2?G:GC);for(let k=0;k<=24;k++)for(const s of[-1,1])O.caja(x+s*15.75,4.5,62.5+k*6.375,.16,3.4,.16,'#d5d8d8');for(const s of[-1,1])for(let k=0;k<4;k++)O.caja(x-11+k*7.3,4.5,139+s*77.2,.16,3.4,.16,'#d5d8d8');
   // hacia la calle: carteles de las empresas; hacia la playa: andenes
   const cs=['#b5301f','#2d6f9a','#e0a928','#f2f0e8','#557036','#a2402c'];for(let k=0;k<18;k++){const z=70+k*8,s=e*12.06+x;O.cara([s,.1,z-3.4],[s,.1,z+3.4],[s,2.7,z+3.4],[s,2.7,z-3.4],[e,0,0],0,V);O.caja(s+e*.1,2.9,z,.18,.95,6.6,cs[(k*5+(e>0?2:0))%6]);for(const q of[-1,1])O.cara([s+e*3.1,0,z+4+q*1.9-.16],[s+e*3.1,0,z+4+q*1.9+.16],[s+e*3.1,4.3,z+4+.16],[s+e*3.1,4.3,z+4-.16],[e,0,0],N)}
   for(let k=0;k<14;k++)O.caja(x-e*20,-1,72+k*10,8,1.15,.6,'#b3b1a8')}
  // edificio del sur, de ladrillo, con la planta alta vidriada, y la torre de control
  O.caja(4,-1,226,62,5.6,18,B).caja(4,4.6,226,65,.5,21,GC).caja(4,5.1,229,46,4.6,10,W).caja(4,9.7,229,48,.4,12,G);for(const s of[-1,1])for(let k=0;k<13;k++)O.cara([-17.6+k*3.6-1.5,5.7,229+s*5.06],[-17.6+k*3.6+1.5,5.7,229+s*5.06],[-17.6+k*3.6+1.5,9.1,229+s*5.06],[-17.6+k*3.6-1.5,9.1,229+s*5.06],[0,0,s],0,V);
  for(const s of[-1,1])for(let k=0;k<9;k++)O.cara([-22+k*6.5-2,1,226+s*9.06],[-22+k*6.5+2,1,226+s*9.06],[-22+k*6.5+2,3.2,226+s*9.06],[-22+k*6.5-2,3.2,226+s*9.06],[0,0,s],0,V);
  O.caja(-33,-1,226,4.4,17,4.4,B).caja(-33,16,226,5,.5,5,'#b3b1a8').caja(-33,12.6,226,4.5,1.6,4.5,0,{em:V});
  // islas de la playa y los colectivos
  for(const[x,z,w,d]of[[0,96,74,22],[-26,142,34,7],[26,142,34,7],[-26,170,34,7],[26,170,34,7]]){O.caja(x,-1,z,w,1.18,d,'#c9c5bb',{techo:'#7f9a58'})}
  const bus=(x,z,r,c)=>{const co=Math.cos(r),s=Math.sin(r),b=(u,y,v,w,h,d,k,o={})=>O.caja(x+u*co+v*s,y,z-u*s+v*co,w,h,d,k,{r,...o});b(0,.45,0,2.6,2.95,12.4,c);b(0,3.4,0,2.3,.25,11.6,'#d9d4c4');b(0,1.65,0,2.66,1.15,11.4,0,{em:O.noc?[.5,.42,.26]:[.03,.036,.042]});b(0,1.1,0,2.67,.28,12.44,'#e6e1d2');b(0,1.35,-6.2,2.3,1.5,.1,0,{em:[.03,.036,.042]});for(const v of[-3.9,3.6])b(0,0,v,2.5,.95,1,0,{em:[.012,.012,.013]})},col=['#f2f0e8','#b5301f','#2d6f9a','#e6e1d2','#a2402c','#5f7a3e','#f2f0e8'];
  let q=0;for(const e of[-1,1])for(const k of[0,1,3,4,6,8,9,11,12])bus(e*63.5,77+k*10,e*PI/2,col[q++%7]);for(const[x,z]of[[-40,126],[-30,128],[-18,126],[16,127],[28,126],[40,128],[-34,155],[-20,156],[22,155],[34,156],[-8,192],[14,196]])bus(x,z,.35+(q%3-1)*.06,col[q++%7])},
  mas(g){g.add(letrero(14.2,1.8,0,5.2,21.98,(c,w,h)=>{c.fillStyle='#2d3034';c.fillRect(0,0,w,h);c.fillStyle='#f4f2ea';c.textAlign='center';c.textBaseline='middle';c.font=`700 ${h*.74}px "Barlow Condensed",sans-serif`;c.fillText('TERMINAL DE ÓMNIBUS',w/2,h*.54,w*.95)}))}},
 // Los Toneles (1922): la torre cuadrada con cornisa crema, las naves bajas de chapa colorada, el frontón escalonado, la galería, los olivos y los huevos de hormigón
 gltoneles:{w:122,d:66,sigue:1,h(O){const T='#bb8163',T2='#9c6349',C='#e6d9ba',R='#8a4c3a',H='#b3b1a8',P='#4d5358',ne=[.022,.020,.019],z0=24;for(const c of[T,T2,C])MAT_[c]??='revoque';MAT_[R]??='chapa';
  // nave larga, con el techo a dos aguas
  O.caja(24,-1,z0+13,70,6.4,24,T).caja(24,-1,z0+.9,70.4,1.7,.5,T2).caja(24,4.9,z0+13,70.8,.5,24.8,C);tejado(O,24,5.4,z0+13,72,4.6,26,R);
  // nave de punta, con frontón escalonado
  O.caja(-36,-1,z0+16,24,6.8,36,T);O.caja(-36,5.8,z0+16,.5,4.6,36,T,{t:[1,1]});for(const e of[-1,1])O.cara([-36,10.2,z0-1.6],[-36+e*12.6,5.7,z0-1.6],[-36+e*12.6,5.7,z0+34.5],[-36,10.2,z0+34.5],[e*.34,.94,0],R);
  [[24.6,6.2],[18.6,7.9],[12.4,9.5],[6,11]].forEach(([w,y],i)=>{const y0=i?[6.2,7.9,9.5][i-1]:5.2;O.caja(-36,y0,z0-2,w,y-y0,.9,T).caja(-36,y,z0-2,w+.5,.32,1.3,C)});for(const e of[-1,1])O.caja(-36+e*11.7,-1,z0-2.1,1.1,7,.9,C);O.caja(-36,-1,z0-1.9,24,6.4,.6,T).vano(-36,.1,z0-2.26,4.2,5.0,{arco:1,em:O.noc?[.55,.32,.12]:[.05,.03,.02]});for(const e of[-1,1])O.vano(-36+e*7,1.6,z0-2.26,1.8,2.4,{arco:1});O.tubo(-36,0,0,.001,.001,C);for(let i=0;i<12;i++){const a=i/12*2*PI;O.caja(-36+Math.cos(a)*.95,8.1+Math.sin(a)*.95,z0-2.5,.34,.34,.14,C)}
  // la torre
  O.caja(-16,-1,z0+2,8.4,14.4,8.4,T).caja(-16,-1,z0+2,8.8,1.7,8.8,T2);for(const[y,s]of[[4.4,.35],[8.7,.35],[12.4,.9]])O.caja(-16,y,z0+2,8.4+s,.42,8.4+s,C);O.caja(-16,13.4,z0+2,9.8,.4,9.8,C).caja(-16,13.8,z0+2,8.2,1.1,8.2,T).caja(-16,14.9,z0+2,8.6,.3,8.6,C);for(const e of[-1,1])O.caja(-16+e*3.9,0,z0-2.32,.7,13.4,.24,C);
  O.vano(-16,.1,z0-2.26,2.8,3.9,{arco:1,em:O.noc?[.55,.32,.12]:[.05,.03,.02]});for(const y of[5.6,9.8]){O.vano(-16,y,z0-2.26,1.5,2.1);for(const r of[1,3])O.caja(-16+(r>1?-1:1)*4.24,y,z0+2,.06,2.1,1.5,0,{em:O.ven})}
  // galería de hierro sobre la nave larga
  O.caja(24,3.7,z0-2.4,66,.18,5.6,R,{t:[1,.98]}).caja(24,3.5,z0-5.1,66,.22,.14,P);for(let i=0;i<14;i++)O.caja(-8.4+i*5,-.1,z0-5.1,.14,3.7,.14,P);for(let i=0;i<9;i++)i===4?O.vano(24,.1,z0+.6,3.2,3.4,{arco:1,em:ne}):O.vano(-6+i*7.5,1.1,z0+.96,1.9,1.9);
  O.caja(24,-1,z0-2.4,68,1.12,6.4,'#c9b28e').caja(0,-1,8,118,.97,16,'#cdbb9a');
  // huevos de hormigón
  for(let i=0;i<4;i++){const x=43+i*3.7,z=9;O.tubo(x,.1,z,.75,.35,H,{n:10}).tubo(x,.45,z,1.0,.8,H,{n:16,t:1.32}).tubo(x,1.25,z,1.32,.9,H,{n:16,t:1.02}).cupula(x,2.15,z,1.35,H,{n:16,k:1.35})}
  O.caja(4,-1,2.6,1.1,3.4,1.1,T).caja(-11,-1,2.6,1.1,3.4,1.1,T);for(const e of[-1,1])O.caja(e*36+(e>0?1:-1)*0,-1,2.6,46,1.55,.45,T).caja(e*36,.55,2.6,46.2,.16,.7,C)},
  mas(g){g.add(letrero(21,2.1,22,6.9,23.9,(c,w,h)=>{c.clearRect(0,0,w,h);c.fillStyle='#f1e7cd';c.textAlign='center';c.textBaseline='middle';c.font=`700 ${h*.72}px Georgia,serif`;c.fillText('LOS TONELES',w/2,h*.54,w*.96)}))}},
 // Parroquia San José: sin foto a mano; es una iglesia tipo, puesta en su lugar frente a la plaza
 glsanjose:{w:28,d:34,h(O){modelo(O,'e_iglesia',undefined,0,0,0,1)}}};

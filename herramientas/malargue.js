 // ── Malargüe: La Payunia, Castillos de Pincheira y Las Leñas ──
 macartel1:{w:9,d:3,h(O){for(const e of[-1,1])O.caja(e*2.8,-1,1,.18,5,.18,'#9fa5a8');O.caja(0,1.6,1,7.4,2.8,.12,'#5d5f60')},mas:g=>g.add(cartelV('LA PAYUNIA','Reserva Provincial · Malargüe'))},
 macartel2:{w:9,d:3,h(O){for(const e of[-1,1])O.caja(e*2.8,-1,1,.18,5,.18,'#9fa5a8');O.caja(0,1.6,1,7.4,2.8,.12,'#5d5f60')},mas:g=>g.add(cartelV('CASTILLOS DE PINCHEIRA','Río Malargüe'))},
 macartel3:{w:9,d:3,h(O){for(const e of[-1,1])O.caja(e*2.8,-1,1,.18,5,.18,'#9fa5a8');O.caja(0,1.6,1,7.4,2.8,.12,'#5d5f60')},mas:g=>g.add(cartelV('POZO DE LAS ÁNIMAS','Ruta Provincial 222'))},
 macartel4:{w:9,d:3,h(O){for(const e of[-1,1])O.caja(e*2.8,-1,1,.18,5,.18,'#9fa5a8');O.caja(0,1.6,1,7.4,2.8,.12,'#5d5f60')},mas:g=>g.add(cartelV('LAS LEÑAS','Centro de esquí · 2.250 m'))},
 // hotel de montaña: basamento de piedra, balcones de madera y techo nevado
 mahotel:{w:46,d:26,h(O){const P='#7d7268',B='#d9cbb0',M='#5a3a22',N='#e9eef4',ne=O.noc?[1.25,.82,.38]:[.05,.06,.07];MAT_[P]='piedra';MAT_[B]??='revoque';MAT_[M]='madera';
  O.caja(0,-4,13,42,7.4,17,P).caja(0,3.4,13,41,9.6,16,B);tejado(O,0,13,13,46,7.6,21,M);tejado(O,0,13.55,13,46.6,7.7,21.6,N);
  for(const x of[-13,0,13]){O.caja(x,3.4,4.6,9,12.4,1.6,B);aguasZ(O,x,15.6,3.4,13,9.6,4.6,N,B,.9);O.vano(x,16.2,3.32,2.2,1.8,{em:ne})}
  for(let f=0;f<3;f++){O.caja(0,3.5+f*3.1,3.2,40,.22,1.7,M).caja(0,4.4+f*3.1,2.45,40,.16,.12,M);for(let k=0;k<20;k++)O.caja(-19+k*2,3.7+f*3.1,2.45,.12,.75,.1,M);for(let k=0;k<12;k++)O.vano(-17.9+k*3.25,4.0+f*3.1,3.74+(Math.abs(((k*3.25-17.9+6.5+39)%13)-6.5)<4.4?0:1.2),1.7,2.0,{em:(k*7+f*5)%4?ne:[.03,.035,.04]})}
  O.vano(0,-.2,4.45,7,2.9,{em:ne});for(let k=0;k<6;k++)O.vano(-17+k*3.1+(k>2?18.8:0),.3,4.45,2.2,2,{em:ne});O.caja(0,3.0,1.6,9,.35,6,M);for(const x of[-4,4])O.caja(x,-.5,-.9,.5,3.6,.5,M);O.caja(-17,13,16,2,8,2,P).caja(14,13,17,2,8,2,P)}},
 // cabaña alpina de techo hasta el piso, con nieve
 macabana:{w:16,d:14,h(O){const M='#6b4526',P='#7d7268',N='#e9eef4',ne=O.noc?[1.25,.82,.38]:[.05,.055,.06];MAT_[M]='madera';MAT_[P]='piedra';O.caja(0,-3,7.5,11,3.2,9,P);aguasZ(O,0,.2,3.4,12.2,11,8.2,N,M,.7);O.vano(0,.9,3.3,4.6,2.0,{em:ne}).vano(0,3.7,3.3,2.4,1.7,{em:ne}).caja(0,3.2,2.6,6.4,.2,1.8,M);O.caja(3,4,9,1.1,5.2,1.1,P);for(let k=0;k<4;k++)O.caja(-4.6+k*.5,.2,2.9,.16,2.1,.1,['#c8402c','#1f6fb0','#e9c23a','#2f7a3a'][k])}},
 // baranda del mirador del pozo
 mapozo:{w:30,d:4,h(O){const M='#6b4526';MAT_[M]='madera';for(let k=0;k<11;k++)O.caja(-14+k*2.8,-1,1.5,.2,2.2,.2,M);for(const y of[.55,1.05])O.caja(0,y,1.5,28.4,.14,.14,M);O.caja(-11,-.5,2.4,.16,2.6,.16,M).caja(-11,1.4,2.4,2.6,1.2,.12,M)}},
 // puesto de veranada: rancho de piedra con techo de paja y corral de pircas
 mapuesto:{w:30,d:20,h(O){const P='#8a7a68',T='#9a8146',M='#5a3a22',ne=O.noc?[1.2,.78,.34]:[.03,.035,.04];MAT_[P]='piedra';MAT_[T]='madera';MAT_[M]='madera';O.caja(-7,-2,7,10,4.6,6,P);tejado(O,-7,2.6,7,11.4,1.9,7.6,T);O.caja(-7,0,3.95,1.4,2.2,.14,M).vano(-4,1,3.95,.9,.8,{em:ne}).caja(-11,2.6,7,1.1,2.6,1.1,P);
  for(let k=0;k<18;k++){if(k===13)continue;const a=k/18*2*PI,x=7+Math.cos(a)*6.4,z=9+Math.sin(a)*6.4;O.caja(x,-1,z,2.5,2.1+rnd()*.25,.8,P,{r:Math.atan2(Math.cos(a),Math.sin(a)),t:.9})}for(let k=0;k<5;k++)O.caja(-1+k*.8,-.5,3,.12,1.9,.12,M)}}
};

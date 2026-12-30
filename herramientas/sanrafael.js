 // ── San Rafael: Valle Grande y el Cañón del Atuel ──
 // boca del túnel, tallada en la piedra, con su refuerzo de hormigón
 saportal:{w:60,d:14,h(O){bocaTunel(O,'#a9a294','#93836f');for(const e of[-1,1])O.caja(e*11.4,-1,-9,.2,6.6,.2,'#9fa5a8').caja(e*10.4,5.4,-9,2.2,.14,.3,'#9fa5a8').caja(e*9.6,5.2,-9,.8,.2,.4,0,{em:O.noc?[3.4,2.5,1.3]:[.3,.3,.28]})}},
 sacartel1:{w:9,d:3,h(O){for(const e of[-1,1])O.caja(e*2.8,-1,1,.18,5,.18,'#9fa5a8');O.caja(0,1.6,1,7.4,2.8,.12,'#5d5f60')},mas:g=>g.add(cartelV('VALLE GRANDE','Dique · Túnel'))},
 sacartel2:{w:9,d:3,h(O){for(const e of[-1,1])O.caja(e*2.8,-1,1,.18,5,.18,'#9fa5a8');O.caja(0,1.6,1,7.4,2.8,.12,'#5d5f60')},mas:g=>g.add(cartelV('CAÑÓN DEL ATUEL','Ruta Provincial 173'))},
 sacartel3:{w:9,d:3,h(O){for(const e of[-1,1])O.caja(e*2.8,-1,1,.18,5,.18,'#9fa5a8');O.caja(0,1.6,1,7.4,2.8,.12,'#5d5f60')},mas:g=>g.add(cartelV('EMBALSE VALLE GRANDE','San Rafael'))},
 // parador de rafting: quincho de palos, mostrador y gomones apilados
 sarafting:{w:26,d:14,h(O){const M='#6b4526',T='#a98a4a',B='#d8cdb6',ne=O.noc?[1.25,.82,.38]:[.05,.055,.06];MAT_[M]='madera';MAT_[T]??='madera';MAT_[B]??='revoque';
  O.caja(-5,-2,7,13,2.2,9,'#a59d90');for(const x of[-10.6,-5,.6])for(const z of[3.4,10.6])O.caja(x,.2,z,.3,3.4,.3,M);tejado(O,-5,3.6,7,14.4,2.3,10.4,T);O.caja(-5,.2,9.8,11,3.2,1.4,B).caja(-5,.2,5.2,7,1.1,.7,M).vano(-5,1.5,9.08,8,1.3,{em:ne});
  for(let k=0;k<3;k++){const c=['#e8641c','#1f6fb0','#e8641c'][k],y=.2+k*.75,z=7;for(const e of[-1,1])cano(O,[7.4+e*1.0,y+.35,z-2.1],[7.4+e*1.0,y+.35,z+2.1],.36,c,7);for(const e of[-1,1])cano(O,[6.4,y+.4,z+e*2.1],[8.4,y+.4,z+e*2.1],.36,c,7)}
  O.caja(-12.6,-1,2,.12,7,.12,'#dfe2e2')},mas(g){g.add(bandera(-12.6,5.9,2),letrero(6.4,1.1,-5,3.55,1.72,(c,w,h)=>{c.fillStyle='#14506e';c.fillRect(0,0,w,h);c.fillStyle='#fff';c.textAlign='center';c.textBaseline='middle';c.font=`800 ${h*.68}px "Barlow Condensed",sans-serif`;c.fillText('RAFTING · ATUEL',w/2,h*.54,w*.92)}))}},
 // embarcadero del dique: explanada, muelle y catamarán
 samuelle:{w:26,d:12,h(O){const M='#7a5a38';MAT_[M]='madera';O.caja(0,-2,4,24,2.1,8,'#a59d90');for(let k=0;k<7;k++)O.caja(-9+k*3,.1,7.7,.14,1.0,.14,'#e6e2d8');O.caja(0,.95,7.7,19,.1,.14,'#e6e2d8');O.caja(6,.1,4.6,5,2.7,3.2,'#d8cdb6').caja(6,2.8,4.6,5.8,.25,4.0,'#8a4a32').vano(6,1.0,2.98,3.4,1.2,{em:O.noc?[1.2,.8,.36]:[.05,.055,.06]})}},
 sacatamaran:{w:14,d:20,h(O){const B='#f2f0ea',A='#1f6fb0';for(const e of[-1,1])O.caja(e*2.6,-.7,0,1.3,1.6,13,B,{t:[.95,.9]}).caja(e*2.6,-.2,0,1.36,.3,13.05,A).caja(e*2.6,-.7,7.2,.8,1.4,1.8,B,{t:[.6,.4]});O.caja(0,.9,0,6.8,.3,12,B);for(const e of[-1,1])for(let k=0;k<6;k++)O.caja(e*3.2,1.2,-5+k*2,.12,2.3,.12,B);O.caja(0,3.5,0,7,.22,11.6,B).caja(0,3.72,0,7.02,.1,11.62,A).caja(0,1.2,4.4,3,1.9,1.8,B).caja(0,2.0,4.4,3.05,.7,1.85,0,{em:[.05,.08,.10]});for(let k=0;k<4;k++)for(const e of[-1,1])O.caja(e*1.7,1.2,-4.4+k*2,1.6,.45,.7,A)}}
};

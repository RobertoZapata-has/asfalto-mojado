iglesia:{w:28,d:34,h(O){modelo(O,'e_iglesia',undefined,0,0,0,1)}},
 // San Vicente Ferrer: neogótica, con la aguja sobre el frente
 gciglesia:{w:28,d:50,h(O){const C='#d3b78c',L='#e8d5b2',T='#8d7a62',N=[0,0,-1];for(const c of[C,L])MAT_[c]??='revoque';const osc=O.noc?[.95,.62,.24]:[.035,.04,.055],
  ojiva=(x,y,z,w,h,em,col)=>{const r=w/2,b=y+h-w*.87,f=[];for(let i=0;i<=6;i++){const a=i/6*PI/3;f.push([x+r-w+w*Math.cos(a),b+w*Math.sin(a)])}for(let i=5;i>=0;i--){const a=i/6*PI/3;f.push([x-r+w-w*Math.cos(a),b+w*Math.sin(a)])}O.cara([x-r,y,z],[x+r,y,z],[x+r,b,z],[x-r,b,z],N,col??0,em);for(let i=0;i<f.length-1;i++)O.cara([x,b,z],[f[i][0],f[i][1],z],[f[i+1][0],f[i+1][1],z],[x,b,z],N,col??0,em)},
  tri=(x0,x1,y,yt,z,c)=>O.cara([x0,y,z],[x1,y,z],[(x0+x1)/2,yt,z],[x0,y,z],N,c),pin=(x,y,z,k=1)=>{O.tubo(x,y,z,.62*k,.35*k,L,{n:8}).tubo(x,y+.35*k,z,.40*k,1.7*k,C,{n:8}).tubo(x,y+2.05*k,z,.55*k,.25*k,L,{n:8}).tubo(x,y+2.3*k,z,.42*k,3.4*k,C,{n:8,t:.03})};
  // nave central y las dos laterales
  for(let y=1.5;y<20;y+=1.5)for(const e of[-1,1])O.caja(e*4.35,y,.0,3.1,.05,.06,'#b3966c');O.caja(0,-1,25,12.6,21,49.6,C).caja(0,20,25,13.2,3.5,49.4,T,{t:[.02,1]});tri(-6.3,6.3,20,23.6,.18,C);
  for(const e of[-1,1]){O.caja(e*9.6,-1,25.4,6.7,16,48.6,C);O.cara([e*6.3,15,1.1],[e*12.95,15,1.1],[e*6.3,17.8,1.1],[e*6.3,15,1.1],N,C).cara([e*12.95,15,1.1],[e*6.3,17.8,1.1],[e*6.3,17.8,49.6],[e*12.95,15,49.6],[e*.4,.9,0],T);
    O.caja(e*6.4,-1,.2,1.0,22,1.1,C);pin(e*6.4,21,.2);O.caja(e*12.9,-1,1.2,.95,17,1.0,C);pin(e*12.9,16,1.2,.85);
    for(let k=0;k<7;k++){const x=e*(6.9+k*.92),y=17.5-k*.40;O.caja(x,y-1.5,1.02,.16,1.45,.2,L).caja(x+e*.46,y-.40,1.02,.92,.22,.2,L)}
    ojiva(e*9.6,3.4,1.04,1.5,5.2,osc);for(let k=0;k<6;k++)O.caja(e*13.2,-1,8+k*7.4,.9,14,.9,L)}
  for(let k=-5;k<=5;k++){const y=22.9-Math.abs(k)*.62;O.caja(k*1.08,y-1.8,.06,.17,1.7,.22,L)}for(const e of[-1,1])for(let k=0;k<6;k++)O.caja(e*(.55+k*1.08),23.1-k*.62,.02,1.12,.26,.42,L);
  // ventanal, portal con gablete y cruz
  ojiva(0,8.2,.10,4.5,9.6,null,L);ojiva(0,8.4,.04,3.7,8.8,O.noc?[1.1,.80,.20]:[.10,.11,.05]);for(const x of[-.95,0,.95])O.caja(x,8.4,-.02,.13,5.9,.12,L);O.caja(0,10.6,-.02,3.6,.16,.12,L);for(const[x,y]of[[-.62,14.3],[.62,14.3],[0,15.4]])for(let i=0;i<8;i++){const a=i*PI/4;O.caja(x+Math.cos(a)*.42,y+Math.sin(a)*.42,-.02,.17,.17,.12,L)}
  O.caja(0,-1,-.5,7,1.25,2.6,T);O.caja(0,5.4,-.35,6.6,4.8,1.1,C,{t:[.02,1]});for(const e of[-1,1]){O.caja(e*3.1,0,-.35,1.0,6.4,1.1,C);pin(e*3.4,6.4,-.35,.62)}for(let k=0;k<4;k++)ojiva(0,.2,-.94+k*-.012,4.9-k*.55,7.0-k*.5,null,k%2?C:L);ojiva(0,.2,-.99,2.8,5.2,[.045,.026,.014]);O.caja(0,10.2,-.35,.16,1.4,.16,L).caja(0,10.9,-.35,.75,.16,.16,L);
  // torre octogonal, campanario y aguja
  const o={n:8,g:.5},z=3.6;O.tubo(0,19.5,z,3.55,5.2,C,o).tubo(0,24.7,z,3.85,.45,L,o).tubo(0,25.15,z,3.15,1.5,C,o).tubo(0,26.65,z,3.35,.3,L,o).tubo(0,26.95,z,2.75,6.6,C,o).tubo(0,33.55,z,3.0,.35,L,o);
  for(let k=0;k<8;k++){const a=k*PI/4,s=Math.sin(a),c=Math.cos(a),q=2.56,x=-s*q,w=z-c*q;O.caja(x,27.6,w,1.05,4.6,.12,'#2a2620',{r:a,em:osc}).caja(x-s*.05,27.6,w-c*.05,.13,4.6,.12,L,{r:a}).caja(x-s*.1,32.0,w-c*.1,2.0,3.0,.3,L,{r:a,t:[.03,1]});const b=a+PI/8;O.tubo(-Math.sin(b)*2.8,26.95,z-Math.cos(b)*2.8,.24,7.6,L,{n:6}).tubo(-Math.sin(b)*2.8,34.55,z-Math.cos(b)*2.8,.26,1.7,L,{n:6,t:.04})}
  O.tubo(0,33.9,z,2.35,13.4,C,{...o,t:.05});for(let j=1;j<6;j++)O.tubo(0,33.9+j*2.1,z,2.45*(1-j*2.1/14.1),.16,L,o);O.caja(0,47.1,z,.16,2,.16,'#4d5358').caja(0,48.1,z,.9,.16,.16,'#4d5358')}},
 // Cine Teatro Plaza: frente racionalista bordó con el gran ventanal
 gccine:{w:26,d:40,h(O){const R='#8c2a30',B='#ece6d8',G='#9fa5a8',cr=O.noc?[1.05,.78,.42]:[.075,.095,.11];MAT_[R]??='revoque';
  O.caja(0,-1,20.4,25.4,13.6,39,'#b9ada0').caja(0,-1,.9,25.4,15.4,1.6,R).caja(0,14.3,.9,15.8,2.9,1.6,R);O.caja(0,4.6,-.02,.95,15.4,1.4,B);for(const e of[-1,1]){O.caja(e*12.7,-1,.7,.9,16.6,1.9,B).caja(e*7.6,4.8,-.02,.3,7.8,.3,B);
    O.caja(e*4.0,5.6,.06,6.3,5.6,.12,0,{em:cr});for(let k=0;k<=6;k++)O.caja(e*(.85+k*1.05),5.6,-.04,.09,5.6,.1,'#b98a86');for(let j=0;j<=6;j++)O.caja(e*4.0,5.6+j*.93,-.04,6.3,.09,.1,'#b98a86');for(let k=0;k<3;k++)O.caja(e*(2.6+k*1.9),13.0,.05,.62,1.25,.16,0,{em:cr})}
  O.caja(0,12.0,-.9,18.4,.4,2.2,B);for(const x of[-6.2,-3.4,3.4,6.2])O.caja(x,11.4,-.5,.3,.6,1.2,B);O.caja(0,3.9,-1.4,20.6,1.5,3.4,B);O.caja(0,-1,.04,25,5,.2,B);for(const e of[-1,1])for(let k=0;k<4;k++){const x=e*(1.7+k*1.95);O.caja(x,0,-.10,1.8,3.7,.12,G).caja(x,.25,-.17,1.45,3.2,.1,0,{em:O.noc?[1.1,.85,.5]:[.05,.06,.07]});if(k%2===0)O.caja(x,1.1,-.24,.8,1.3,.05,k?'#7a3b8a':'#c9a03a')}
  O.caja(-7.2,0,-3.6,1.5,4.6,.5,'#6a3a7c')},
  mas(g){const m=letrero(8.4,2.5,0,6.15,-3.2,(c,w,h)=>{c.clearRect(0,0,w,h);c.font=`italic 700 ${h*.86}px "Brush Script MT","Segoe Script","Dancing Script",Georgia,serif`;c.textAlign='center';c.textBaseline='middle';c.lineJoin='round';c.strokeStyle='#5a4048';c.lineWidth=h*.13;c.strokeText('Plaza',w/2,h*.52,w*.94);c.fillStyle='#e6d3d6';c.fillText('Plaza',w/2,h*.52,w*.94)});g.add(m)}},
 // Municipalidad: la casona rosa de esquinas blancas, con su reja
 gcmuni:{w:44,d:36,h(O){const R='#b4576b',B='#f2efe6',M=[.24,.12,.05];MAT_[R]??='revoque';const cu=(x,y0,y1,z,w,d)=>{for(let y=y0,k=0;y<y1-.3;y+=.62,k++)O.caja(x,y,z,w*(k%2?.72:1),.56,d*(k%2?.72:1),B)},cuerpo=(x,z,w,d,h)=>{O.caja(x,-1,z+d/2,w,h+1,d,R).caja(x,h-1.5,z+d/2,w+.5,.32,d+.5,B).caja(x,h-.25,z+d/2,w+.4,.4,d+.4,B).caja(x,h+.15,z+d/2,w-.2,.9,d-.2,R).caja(x,h+1.05,z+d/2,w+.1,.25,d+.1,B);for(const e of[-1,1])cu(x+e*(w/2-.35),.1,h-1.6,z+.3,1.05,.95)};
  cuerpo(-9.5,10,15,18,6.6);cuerpo(9.5,10,15,18,6.6);cuerpo(0,8.4,8,18,7.6);
  O.caja(0,.0,8.32,2.2,4.6,.2,B).vano(0,.2,8.18,1.7,4.1,{arco:1,em:M});O.caja(0,7.2,8.2,6,1.9,.7,B,{t:[.03,1]}).caja(0,7.35,7.9,4.4,1.2,.3,R,{t:[.03,1]});O.caja(0,-1,7,7,1.2,2.8,'#c9c5bb');
  for(const e of[-1,1])for(const x of[-3.6,0,3.6]){const u=e*9.5+x;O.caja(u,.1,9.95,2.0,4.0,.16,B).caja(u,.2,9.85,1.4,3.5,.16,'#7a4a26',{em:M}).caja(u,4.1,9.85,2.4,.24,.5,B).caja(u,4.34,9.85,2.3,.7,.4,B,{t:[.03,1]})}
  // reja con pilares
  for(let k=0;k<=8;k++){const x=-22+k*5.5;O.caja(x,-1,.2,.62,4.4,.62,'#cfc5b0').caja(x,3.4,.2,.85,.22,.85,'#8d8578');if(k<8&&k!==4){O.caja(x+2.75,-1,.2,4.9,1.7,.4,'#cfc5b0');for(let j=0;j<14;j++)O.caja(x+.5+j*.345,.7,.2,.05,2.3,.05,0,{em:[.015,.015,.017]});for(const y of[1.0,2.6])O.caja(x+2.75,y,.2,4.9,.06,.06,0,{em:[.015,.015,.017]})}}
  O.caja(0,-1,4.4,43,1.06,7,'#7d8f55')}}};

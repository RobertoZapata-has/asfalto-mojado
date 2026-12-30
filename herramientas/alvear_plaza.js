
// ── General Alvear: la rotonda del Km 0 y la plaza departamental ──
function rotondaKm0(x,z,caja,pasto){const g=new THREE.CircleGeometry(13.6,48).rotateX(-PI/2).translate(x,.02,z),u=g.attributes.uv,p=g.attributes.position;for(let k=0;k<u.count;k++)u.setXY(k,p.getX(k)/7,p.getZ(k)/7);suelo.add(new THREE.Mesh(g,pasto));
  const O=obra(0);for(let k=0;k<40;k++){const a=(k+.5)/40*2*PI;O.caja(Math.cos(a)*13.7,-.4,Math.sin(a)*13.7,2.16,.62,.4,k%2?'#f1efe6':'#e0b62a',{r:-a+PI/2})}for(let k=0;k<12;k++){const a=(k+.5)/12*2*PI;O.cupula(Math.cos(a)*11.3,0,Math.sin(a)*11.3,.75,'#5d7f3c',{n:8,k:.9})}const w=O.fin();w.position.set(x,0,z);mundo.add(w);
  ponerObra('alrotonda',x,z,-PI/2);caja(x-5.5,x+5.5,z-6.5,z+6.5)}
// tres palmeras con las bandas coloradas, el busto y el escenario de velas blancas, como en la foto
function plazaAlvear(cx,cz,caja){const x=cx+21,z=cz-21,O=obra(0),H='#efece4',R='#a8432f',P='#c9b9a2';for(const c of[H,R,P])MAT_[c]??='revoque';
  O.tubo(0,-1,0,10.5,1.10,P,{n:36,techo:'#cdbca4'});const pa=[[-6.6,3.5,9.6],[0,5.6,10.6],[6.6,3.5,8.6]];for(const[u,v,h]of pa){O.tubo(u,-.2,v,1.5,.75,H,{n:14,techo:'#7d6a4c'});for(let k=0;k<7;k++)O.tubo(u,.9+k*.62,v,.62,.24,R,{n:12})}
  O.caja(0,-.2,-3.2,1.9,.9,1.9,H).caja(0,.7,-3.2,1.25,2.3,1.25,H,{t:.86}).caja(0,3.0,-3.2,1.4,.2,1.4,H);modelo(O,'p_sanmartin',undefined,0,3.2,-3.2,.98,0,new THREE.Color('#e9e2d4').multiplyScalar(1.3));
  for(const s of[-1,1]){O.caja(s*7.6,.2,-3.6,3.0,.12,.75,'#a9713f').caja(s*7.6,-.2,-3.6,2.4,.42,.4,'#8f8d85')}
  const g=O.fin();g.add(palmeras(pa,1.5));g.position.set(x,0,z);g.rotation.y=-PI/4;mundo.add(g);caja(x-1.4,x+1.4,z-1.4,z+1.4);for(const[u,v]of pa){const c=Math.SQRT1_2,a=x+u*c-v*c,b=z+u*c+v*c;caja(a-1.3,a+1.3,b-1.3,b+1.3)}
  // el escenario, del otro lado del camino
  const X=cx-24,Z=cz+24,E=obra(0),V_='#f3f1ea',C='#8f9698';MAT_[V_]??='revoque';E.caja(0,-1,3,15,1.9,8,P,{techo:'#a08c74'}).caja(0,.9,6.6,14,3.2,.35,V_);for(const s of[-1,1]){cano(E,[s*6.4,.8,.2],[s*8.6,6.6,-1.6],.13,C,6);cano(E,[s*6.4,.8,6.4],[s*7.6,5.6,7],.13,C,6);cano(E,[0,.9,6.6],[0,4.4,3.4],.11,C,6);
    E.cara([0,4.4,3.4],[s*8.6,6.6,-1.6],[s*7.6,5.6,7],[0,4.4,3.4],[0,1,0],V_).cara([0,4.36,3.4],[s*7.6,5.56,7],[s*8.6,6.56,-1.6],[0,4.36,3.4],[0,-1,0],'#cfcabd')}
  const q=E.fin();q.position.set(X,0,Z);q.rotation.y=PI*.75;mundo.add(q);caja(X-6,X+6,Z-6,Z+6);
  return{mx:x,mz:z,mo:(a,b)=>Math.hypot(a-x,b-z)<13.5||Math.hypot(a-X,b-Z)<12||Math.abs((a-cx)-(b-cz))*Math.SQRT1_2<15}}
const tomaKm0=()=>{const[i,j]=ZR.rot,x=RX[i],z=RZ[j],y=(a,h,b)=>new V(x+a,enReal(x+a,z+b)+h,z+b),X=y(0,10,0);return[[y(96,58,-62),X],[y(66,34,-34),X],[y(40,15,-14),X],[y(31,7,-7),X]]};

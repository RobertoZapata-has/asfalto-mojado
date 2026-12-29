# Arma mapa-real/index.html (la prueba con las calles reales del centro) a partir del index.html del juego, sin tocarlo.
# Calles y plazas: © colaboradores de OpenStreetMap (ODbL). Altura: SRTM 30 m (plano ajustado sobre 25 puntos).
import os,re
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
s=open(D+'index.html').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]);s=s.replace(a,b)
# ── página aparte: comparte archivos con el juego pero no su partida guardada ni su copia sin internet
s=s.replace('<head>','<head><base href="../">',1);assert '<base href' in s
s=s.replace("'asfalto.'+k","'asfmapa.'+k").replace("'asfalto.rep'","'asfmapa.rep'")
r("const reparar=async()=>{","const reparar=async()=>{location.replace(location.pathname+\"?r=\"+Date.now());return;")
r("if(!marco&&location.protocol==='https:'){","if(false){")
s=re.sub(r'<title>.*?</title>','<title>Mapa real · Asfalto Mojado</title>',s,count=1)
a="const leer=(k,d)=>{try{return JSON.parse(localStorage.getItem('asfmapa.'+k))??d}catch{return d}};"
r(a,a+"""
{const d={zaino:1,autos:['centella','remate','dona','lancha','cajon','cumbre','guanaco','rapido','surco','chivo','sombra'],auto:'zaino',azarH:0,climaP:'seco',momento:'tarde',carreras:5};if(leer('v',0)!==1){for(const k in d)guardar(k,d[k]);guardar('v',1)}}""")
# ── las calles reales, en metros: x crece al oeste y z al norte. (0,0) es San Martín y Colón
r("const LX=[0,128,262,384,512],LZ=[0,122,238,372,488,612];","const LX=[0,125,243.8,364.9,489.6,613.2,733.7,853.3],LZ=[0,126.8,247.1,366.5,491.5,616.3,735.2,857.6,981.1];")
r("// Atajos: [nodo donde sale","""const RX=[0,125,243.8,364.9,489.6,613.2,733.7,853.3],RZ=[0,126.8,247.1,366.5,491.5,616.3,735.2,857.6,981.1];
const NX=['San Martín','9 de Julio','España','Patricias Mendocinas','Mitre','Chile','25 de Mayo','Perú'],NZ=['Colón','San Lorenzo','Montevideo','Rivadavia','Sarmiento','Espejo','Gutiérrez','Necochea','Las Heras'];
// una vuelta por esquinas reales: rectas y curvas de 17 m de radio, largando a mitad de la primera cuadra larga
const vueltaReal=(n,ini)=>{const Q=n.map(([i,j])=>[RX[i],RZ[j]]),m=Q.length,o=[],R=17;for(let k=0;k<m;k++){const a=Q[(k+m-1)%m],b=Q[k],c=Q[(k+1)%m],u=[Math.sign(b[0]-a[0]),Math.sign(b[1]-a[1])],v=[Math.sign(c[0]-b[0]),Math.sign(c[1]-b[1])];for(let q=0;q<=4;q++){const t=q/4*Math.PI/2,e=R*(1-Math.sin(t)),f=R*(1-Math.cos(t));o.push([b[0]-u[0]*e+v[0]*f,b[1]-u[1]*e+v[1]*f])}
    const d=Math.hypot(c[0]-b[0],c[1]-b[1])-2*R,w=Math.max(1,Math.round(d/15));for(let q=1;q<w;q++)o.push([b[0]+v[0]*(R+d*q/w),b[1]+v[1]*(R+d*q/w)])}
  let g=0,mj=1e9;o.forEach((p,k)=>{const e=Math.hypot(p[0]-ini[0],p[1]-ini[1]);if(e<mj){mj=e;g=k}});return[...o.slice(g),...o.slice(0,g)]};
const RUTAS={km0:[[0,8],[0,3],[3,3],[3,8]],plazas:[[2,1],[2,7],[6,7],[6,5],[5,5],[5,3],[7,3],[7,1]],avenidas:[[0,8],[0,0],[7,0],[7,8]]};
const pReal={...PISTAS.centro,real:1,clima:'seco'};
PISTAS.km0={...pReal,n:'Vuelta al Km 0',d:'San Martín, Rivadavia, Patricias y Las Heras.',p:vueltaReal(RUTAS.km0,[0,860])};
PISTAS.plazas={...pReal,n:'Las cinco plazas',d:'Pasa al lado de las cinco plazas del centro.',p:vueltaReal(RUTAS.plazas,[RX[2],560])};
PISTAS.avenidas={...pReal,n:'Las avenidas',d:'San Martín, Colón, Perú y Las Heras: a fondo.',p:vueltaReal(RUTAS.avenidas,[0,850])};
PISTAS.paseo={...pReal,n:'Paseo libre',d:'Andá por donde quieras.',zona:'real',p:vueltaReal(RUTAS.avenidas,[0,850])};
// Atajos: [nodo donde sale""")
s=s.replace("PISTAS[leer('pista','centro')]?leer('pista','centro'):'centro'","PISTAS[leer('pista','km0')]?leer('pista','km0'):'km0'")
r("function levantar(){ubicarDique();","const enReal=(x,z)=>(x*.01289-z*.01081);// la pendiente del centro: baja hacia el este y hacia el norte\nfunction levantar(){ubicarDique();")
r("hs=P.map(q=>relF(q.x,q.z));\n","if(pista.real)relF=enReal;hs=P.map(q=>relF(q.x,q.z));\n")
r("function yDe(x,z,sinSalto){","function yDe(x,z,sinSalto){if(pista.real)return enReal(x,z);")
r("const pisoDe=a=>a.at?","const pisoDe=a=>ZO&&pista.real?enReal(a.x,a.z):a.at?")
r("cuestaDe=a=>{if(!a.at)return cuesta(a.s);","cuestaDe=a=>{if(!a.at&&!(ZO&&pista.real))return cuesta(a.s);")
r("rumbo=a.at?1:","rumbo=a.at||ZO&&pista.real?1:")
r("(yo.at?yDe(","(yo.at||ZO&&pista.real?yDe(")
# ── armado
r("if(q.zona){levantarZona();lugaresZona();cosechadoras()}else{","if(q.zona){levantarReal(1);relieve(mundo);relieve(suelo)}else{")
r("nf=an>9?5:1;","nf=q.real?0:an>9?5:1;")
r("  if(q.tipo==='vinas'||q.tipo==='ciudad'||q.tipo==='industria'){const t2","  if(q.real)levantarReal(0);else if(q.tipo==='vinas'||q.tipo==='ciudad'||q.tipo==='industria'){const t2")
r("lugares();if(q.tipo==='ciudad'||q.tipo==='industria')urbano();","if(!q.real)lugares();if(!q.real&&(q.tipo==='ciudad'||q.tipo==='industria'))urbano();")
r("caja2=new THREE.Box3().setFromPoints(P);","caja2=new THREE.Box3().setFromPoints(q.real&&ZO?[new V(RX[0],0,RZ[0]),new V(RX[7],0,RZ[8])]:P);calles_=null;if(q.real){}")
r("rutaA=ATS.length?new Path2D():null;","rutaA=ATS.length?new Path2D():null;if(q.real&&!ZO){rutaA=new Path2D();rutaA.fina=1;const l=(x,z,u,v)=>{rutaA.moveTo(...mp(x,z));rutaA.lineTo(...mp(u,v))};for(const x of RX)l(x,0,x,RZ[8]);for(const z of RZ)l(0,z,RX[7],z)}")
r("caja2.max.z-caja2.min.z);ruta=","caja2.max.z-caja2.min.z)*(q.real?1.04:1);ruta=")
r("// ── consultas","""let calles_=null;
// ───────── El centro de Mendoza con sus calles reales ─────────
const PLAZAS=[[1,2,6,7,'San Martín'],[1,2,1,2,'España'],[6,7,6,7,'Chile'],[6,7,1,2,'Italia'],[3,5,3,5,'Independencia']];
function levantarReal(libre){const X=LX,Z=LZ,nx=X.length-1,nz=Z.length-1,noc=pista.m==='noche',dia=pista.m==='dia',S=4,D=15,ed=[],ar=[],verde=[],peat=[],post=[],pt=[],val=[],K_=RZ[4],cajas=[],caja=(x0,x1,z0,z1,chica)=>{if(libre)cajas.push({x0,x1,z0,z1,chica})};
  const SF=[[12,63,K_-19,K_+51],[-54,-12,K_-34,K_+8]],pisa=(x0,x1,z0,z1)=>SF.some(e=>x1>e[0]&&x0<e[1]&&z1>e[2]&&z0<e[3]);
  const enPlaza=(x,z)=>PLAZAS.find(p=>x>X[p[0]]&&x<X[p[1]]&&z>Z[p[2]]&&z<Z[p[3]]);
  // las cuadras de San Martín, Colón y Las Heras son más altas; adentro, casas bajas y alguna torre
  const alto=(x,z)=>{const av=Math.min(Math.abs(x),Math.abs(z),Math.abs(z-Z[8]))<30,q=rnd();return q<(av?.22:.42)?5.1+Math.floor(rnd()*2)*3.3:q<(av?.72:.84)?11.7+Math.floor(rnd()*4)*3.3:q<.95?25+rnd()*12:40+rnd()*16};
  const tramo=(h,fijo,a,b)=>{if(b-a<6)return;const n=Math.max(1,Math.round((b-a)/17)),w=(b-a)/n;for(let i=0;i<n;i++){const c=a+w*(i+.5),x=h?c:fijo,z=h?fijo:c,mx=h?w/2:D/2,mz=h?D/2:w/2;if(pisa(x-mx+.3,x+mx-.3,z-mz+.3,z+mz-.3))continue;ed.push({x,z,h:h?PI/2:0,an:w-.05,pr:D,al:alto(x,z),s:rnd()});caja(x-mx,x+mx,z-mz,z+mz)}};
  for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const x0=X[i]+ANCHO+S,x1=X[i+1]-ANCHO-S,z0=Z[j]+ANCHO+S,z1=Z[j+1]-ANCHO-S;if(enPlaza((x0+x1)/2,(z0+z1)/2))continue;
    tramo(0,x0+D/2,z0,z1);tramo(0,x1-D/2,z0,z1);tramo(1,z0+D/2,x0+D,x1-D);tramo(1,z1-D/2,x0+D,x1-D);
    for(let n=0;n<3;n++){const w=16+rnd()*8,x=lerp(x0+D+w/2,x1-D-w/2,rnd()),z=lerp(z0+D+w/2,z1-D-w/2,rnd());if(!pisa(x-14,x+14,z-14,z+14)&&ed.slice(-n||ed.length).every(e=>n===0||Math.hypot(e.x-x,e.z-z)>24))ed.push({x,z,h:rnd()<.5?0:PI/2,an:w,pr:18,al:n?9+rnd()*8:18+rnd()*rnd()*42,s:rnd()})}}
  // alrededor sigue la ciudad: una hilera de edificios del otro lado de las calles del borde
  const X0=-ANCHO-S,X1=X[nx]+ANCHO+S,Z0=-ANCHO-S,Z1=Z[nz]+ANCHO+S;tramo(0,X0-D/2,Z0-D,Z1+D);tramo(0,X1+D/2,Z0-D,Z1+D);tramo(1,Z0-D/2,X0,X1);tramo(1,Z1+D/2,X0,X1);
  for(let q=0;q<70;q++){const l=q%4,u=rnd(),e=34+rnd()*60,x=l===0?X0-e:l===1?X1+e:lerp(X0,X1,u),z=l===2?Z0-e:l===3?Z1+e:lerp(Z0,Z1,u);if(!pisa(x-16,x+16,z-16,z+16))ed.push({x,z,h:l<2?0:PI/2,an:18+rnd()*10,pr:20,al:14+rnd()*rnd()*50,s:rnd()})}
  // ── piso: vereda, asfalto de todas las calles, plazas y peatonal
  const basico=(tx,c)=>new THREE.MeshBasicMaterial({map:tx,color:tono(c,pista.f),polygonOffset:true,polygonOffsetFactor:2,polygonOffsetUnits:8}),
   losa=(x0,x1,z0,z1,y,mat,rep)=>{const g=new THREE.PlaneGeometry(x1-x0,z1-z0,Math.max(1,Math.ceil((x1-x0)/200)),Math.max(1,Math.ceil((z1-z0)/200))).rotateX(-PI/2).translate((x0+x1)/2,y,(z0+z1)/2),u=g.attributes.uv,p=g.attributes.position;for(let k=0;k<u.count;k++)u.setXY(k,p.getX(k)/rep,p.getZ(k)/rep);suelo.add(new THREE.Mesh(g,mat))};
  losa(-700,1560,-700,1690,-.12,basico(TEX.vereda,pista.suelo),6);
  const calle=[],yc=libre?0:-.03,tira=(x0,x1,z0,z1,h)=>{const l=(h?x1-x0:z1-z0)/16;calle.push(h?{p:[[x0,yc,z0],[x1,yc,z0],[x1,yc,z1],[x0,yc,z1]],u:[0,0,0,l,1,l,1,0]}:{p:[[x0,yc,z0],[x0,yc,z1],[x1,yc,z1],[x1,yc,z0]],u:[0,0,0,l,1,l,1,0]})};
  const hay=(h,k,q)=>{const a=h?(X[q]+X[q+1])/2:X[k],b=h?Z[k]:(Z[q]+Z[q+1])/2;return !enPlaza(a,b)&&!(h&&k===4&&q<3)};// Sarmiento es peatonal entre San Martín y Patricias
  for(let k=0;k<=nx;k++)for(let q=0;q<nz;q++)if(hay(0,k,q))tira(X[k]-ANCHO,X[k]+ANCHO,Z[q]+ANCHO,Z[q+1]-ANCHO,0);
  for(let k=0;k<=nz;k++)for(let q=0;q<nx;q++)if(hay(1,k,q))tira(X[q]+ANCHO,X[q+1]-ANCHO,Z[k]-ANCHO,Z[k]+ANCHO,1);
  X.forEach((x,i)=>Z.forEach((z,j)=>{if(!enPlaza(x,z))calle.push({p:[[x-ANCHO,yc,z-ANCHO],[x-ANCHO,yc,z+ANCHO],[x+ANCHO,yc,z+ANCHO],[x+ANCHO,yc,z-ANCHO]],u:[.14,.1,.14,.7,.2,.7,.2,.1]})}));
  suelo.add(quads(calle,matCalle));
  const pasto=basico(TEX.pasto,0x9aa878),sendero=basico(TEX.vereda,0xc9b596),arbol=(x,z,h)=>{ar.push({x,z,h});caja(x-.45,x+.45,z-.45,z+.45,1)};
  for(const[a,b,c,d,n]of PLAZAS){const x0=X[a]+ANCHO+3,x1=X[b]-ANCHO-3,z0=Z[c]+ANCHO+3,z1=Z[d]-ANCHO-3,cx=(x0+x1)/2,cz=(z0+z1)/2,R=b-a>1?24:12;losa(x0,x1,z0,z1,-.07,pasto,7);
    // senderos: cruz, diagonales y rotonda del medio
    const cam=[],L_=(ax,az,bx,bz,w)=>{const q=Math.hypot(bx-ax,bz-az),u=-(bz-az)/q*w/2,v=(bx-ax)/q*w/2;cam.push({p:[[ax+u,-.03,az+v],[bx+u,-.03,bz+v],[bx-u,-.03,bz-v],[ax-u,-.03,az-v]],u:[0,0,q/6,0,q/6,w/6,0,w/6]})};
    L_(x0,cz,x1,cz,7);L_(cx,z0,cx,z1,7);L_(x0,z0,x1,z1,5);L_(x0,z1,x1,z0,5);suelo.add(quads(cam,sendero));
    const di=new THREE.Mesh(new THREE.CircleGeometry(R,40).rotateX(-PI/2),sendero);di.position.set(cx,-.01,cz);{const u=di.geometry.attributes.uv,p=di.geometry.attributes.position;for(let k=0;k<u.count;k++)u.setXY(k,p.getX(k)/6,p.getZ(k)/6)}suelo.add(di);
    // fuente
    const f=new THREE.Group(),r=R*.42,lu=pista.f+.12;f.position.set(cx,0,cz);f.add(new THREE.Mesh(new THREE.CylinderGeometry(r,r,.8,36,1,true).translate(0,.4,0),new THREE.MeshBasicMaterial({color:tono(0xa9a294,lu),side:2})),new THREE.Mesh(new THREE.CircleGeometry(r,36).rotateX(-PI/2).translate(0,.6,0),new THREE.MeshBasicMaterial({color:tono(0x5fa3b5,lu)})),new THREE.Mesh(new THREE.CylinderGeometry(.25,r*.42,b-a>1?6.5:3.6,18,1,true).translate(0,b-a>1?3.6:2.3,0),new THREE.MeshBasicMaterial({color:tono(0xe4f2f4,lu*1.1),transparent:true,opacity:.55,depthWrite:false})));mundo.add(f);caja(cx-r,cx+r,cz-r,cz+r);
    const G=11;for(let x=x0+5;x<x1-3;x+=G)for(let z=z0+5;z<z1-3;z+=G){const u=x+(rnd()-.5)*5,v=z+(rnd()-.5)*5,q=Math.abs((u-cx)*(z1-z0)/(x1-x0));if(Math.hypot(u-cx,v-cz)<R+3||Math.abs(u-cx)<5||Math.abs(v-cz)<5||Math.abs(q-Math.abs(v-cz))<4.5||rnd()<.12)continue;arbol(u,v,8+rnd()*5)}
    const m=letrero(9,1.5,0,3.3,0,(c,w,h)=>{c.fillStyle='#16382c';c.fillRect(0,0,w,h);c.strokeStyle='#e9dfc4';c.lineWidth=h*.05;c.strokeRect(h*.08,h*.08,w-h*.16,h*.84);c.fillStyle='#f4ecd6';c.textAlign='center';c.textBaseline='middle';c.font=`700 ${h*.56}px "Barlow Condensed",sans-serif`;c.fillText('Plaza '+n,w/2,h*.54)});
    for(const[u,v,g]of[[x0+8,z0+1.5,PI],[x1-8,z1-1.5,0],[x0+1.5,z1-8,-PI/2],[x1-1.5,z0+8,PI/2]]){const e=m.clone();e.position.set(u,3.3,v);e.rotation.y=g;mundo.add(e);const e2=m.clone();e2.position.set(u-Math.sin(g)*.12,3.3,v-Math.cos(g)*.12);e2.rotation.y=g+PI;mundo.add(e2)}}
  // peatonal Sarmiento, de 9 de Julio a Patricias
  for(const q of[1,2])losa(X[q]+ANCHO,X[q+1]-ANCHO,K_-ANCHO-S,K_+ANCHO+S,-.05,basico(TEX.vereda,0xa79aa4),4);for(let x=X[1]+20;x<X[3]-14;x+=13)if(Math.abs(x-X[2])>17)for(const l of[-6,6])arbol(x,K_+l,8+rnd()*2);
  // ── los dos del Km 0, donde van
  ponerObra('pasaje',ANCHO+5,K_+16,PI/2);ponerObra('gomez',-ANCHO-5,K_-19.5,-PI/2,20);caja(14,60,K_-18,K_+50);caja(-50,-14,K_-32.5,K_-6.5);caja(-17,-13.4,K_-7,K_+7);
  // ── arboleda de la vereda, faroles y carteles de calle
  const pas=calidad?19:27,libreA=(x,z)=>libre||lejosP(x,z)>ANCHO+1.6,FA=pista.farol,vereda=(h,k,q)=>{const a=h?X[q]:Z[q],b=h?X[q+1]:Z[q+1],c=h?Z[k]:X[k];for(const l of[-1,1])for(let u=a+18+(l>0?pas/2:0);u<b-14;u+=pas){const x=h?u:c+l*(ANCHO+2),z=h?c+l*(ANCHO+2):u;if(!pisa(x-3,x+3,z-3,z+3)&&libreA(x,z))arbol(x,z,7+rnd()*3.4)}
    if(libre)for(let u=a+24,n=0;u<b-14;u+=36,n++){const l=n%2?1:-1;post.push(h?{x:u,z:c+l*(ANCHO+1),r:l>0?PI/2:-PI/2}:{x:c+l*(ANCHO+1),z:u,r:l>0?PI:0});pt.push(h?[u,7.2,c+l*(ANCHO-1.4)]:[c+l*(ANCHO-1.4),7.2,u])}};
  for(let k=0;k<=nx;k++)for(let q=0;q<nz;q++)if(hay(0,k,q))vereda(0,k,q);for(let k=0;k<=nz;k++)for(let q=0;q<nx;q++)if(hay(1,k,q))vereda(1,k,q);
  mallaEdif(ed);mundo.add(arboles('arb_platano',ar,1,noc?1.25:.88));
  if(post.length){mundo.add(varios(new THREE.CylinderGeometry(.07,.12,7.4,6).translate(0,3.7,0),new THREE.MeshBasicMaterial({color:new THREE.Color(0x2a3536).multiplyScalar(dia?2.4:1)}),post),varios(new THREE.BoxGeometry(2.6,.12,.3).translate(1.2,7.4,0),new THREE.MeshBasicMaterial({color:0x5b4a34}),post));
    if(!dia){mundo.add(luces(pt,[FA[1],FA[2],FA[3]],2.9));const c=quads(pt.map(([x,,z])=>({p:[[x-9,.03,z-9],[x+9,.03,z-9],[x+9,.03,z+9],[x-9,.03,z+9]]})),new THREE.MeshBasicMaterial({map:texHalo,color:new THREE.Color(FA[1],FA[2],FA[3]).multiplyScalar(.14),transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,side:2,polygonOffset:true,polygonOffsetFactor:-2}));c.renderOrder=1;suelo.add(c)}}
  // chapas con el nombre: una por calle en dos esquinas de cada cruce
  const chapa=t=>new THREE.MeshBasicMaterial({side:2,map:lienzo(512,96,(c,w,h)=>{c.fillStyle='#123a6b';c.fillRect(0,0,w,h);c.strokeStyle='#fff';c.lineWidth=5;c.strokeRect(6,6,w-12,h-12);c.fillStyle='#fff';c.textAlign='center';c.textBaseline='middle';c.font='700 62px "Barlow Condensed",sans-serif';c.fillText(t,w/2,h/2+4,w-36)}),color:new THREE.Color(1,1,1).multiplyScalar(noc?1.1:.95)}),pos=[],pl=(n,l)=>{const g=new THREE.PlaneGeometry(3.4,.64),m=varios(g,chapa(n),l);m.userData.sinSombra=1;mundo.add(m)};
  const esq=(x,z)=>[[1,1],[-1,-1]].map(([a,b])=>[x+a*(ANCHO+.8),z+b*(ANCHO+.8),a,b]).filter(([u,v])=>(libre||lejosP(u,v)>ANCHO+.6)&&!pisa(u-1,u+1,v-1,v+1));
  const cruces=X.map(x=>Z.map(z=>enPlaza(x,z)?[]:esq(x,z)));
  // la chapa va de canto a su calle, así se lee de frente cuando venís por la otra
  X.forEach((x,i)=>pl(NX[i],cruces[i].flatMap(l=>l.map(([u,v,a,b])=>({x:u,y:3.3,z:v+b*1.6,r:PI/2})))));Z.forEach((z,j)=>pl(NZ[j],cruces.flatMap(f=>f[j].map(([u,v,a])=>({x:u+a*1.6,y:4.05,z:v,r:0})))));
  mundo.add(varios(new THREE.CylinderGeometry(.06,.06,4.5,6).translate(0,2.25,0),new THREE.MeshBasicMaterial({color:tono(0x8d9496,pista.f+.1)}),cruces.flat(2).map(([x,z])=>({x,z}))));
  // ── corriendo: vallas en las bocacalles que no son parte de la vuelta
  if(!libre)X.forEach((x,i)=>Z.forEach((z,j)=>{if(enPlaza(x,z)||lejosP(x,z)>8)return;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const u=x+a*40,v=z+b*40;if(lejosP(u,v)<12||i+a<0||i+a>nx||j+b<0||j+b>nz||enPlaza(x+a*60,z+b*60)||pisa(u-1,u+1,v-1,v+1))continue;let d=ANCHO+3;while(lejosP(x+a*d,z+b*d)<ANCHO+2.4&&d<30)d+=1;for(let q=-4;q<=4;q++)val.push({x:x+a*d+(b?q*2.1:0),z:z+b*d+(a?q*2.1:0),y:.5,r:b?0:PI/2,c:q%2?0xf4f1ea:0xd8301f})}}));
  if(val.length)mundo.add(varios(new THREE.BoxGeometry(2,1,.45),lam({}),val));
  if(libre){const Q=ZO={tipo:'real',X,Z,cajas,hash:new Map(),esc:[],tapa:[],blo:[],muros:cajas.filter(c=>!c.chica)};cajas.forEach((c,i)=>{for(let a=Math.floor((c.x0-3)/20);a<=Math.floor((c.x1+3)/20);a++)for(let b=Math.floor((c.z0-3)/20);b<=Math.floor((c.z1+3)/20);b++){const k=a*1000+b;let l=Q.hash.get(k);if(!l)Q.hash.set(k,l=[]);l.push(i)}})}}
// en qué calle estás y entre cuáles
function calleDe(x,z,h){const c=(A,v)=>{let m=0;A.forEach((q,i)=>{if(Math.abs(q-v)<Math.abs(A[m]-v))m=i});return m},i=c(RX,x),j=c(RZ,z),dx=Math.abs(RX[i]-x),dz=Math.abs(RZ[j]-z),W=ANCHO+3,p=PLAZAS.find(p=>x>RX[p[0]]+W&&x<RX[p[1]]-W&&z>RZ[p[2]]+W&&z<RZ[p[3]]-W);if(p)return'Plaza '+p[4];
  const ns=Math.abs(Math.cos(h))>.7;if(dx<W&&(ns||dz>=W)){const a=dz<W+8?'y '+NZ[j]:'';return NX[i]+(a?' '+a:'')}if(dz<W)return NZ[j]+(dx<W+8?' y '+NX[i]:'');return''}
// ── consultas""")
r("const DEF_=","",0) if 0 else None
# ── paseo libre: usa el manejo de las persecuciones, sin policía
r("fuga:{n:'Fuga',d:'Perdelos y escondete',riv:0,fuga:1}","fuga:{n:'Paseo libre',d:'Sin apuro',riv:0,fuga:1}")
r("circuito:{n:'Circuito',d:'2 vueltas contra 5 rivales',vueltas:2,riv:5,poli:1}","circuito:{n:'Circuito',d:'2 vueltas contra 5 rivales',vueltas:2,riv:5}")
r("  if(M.fuga){llamarPoli();return}","  if(M.fuga)return;")
r("ponerPista(MODOS[m].fuga?'zcentro':'centro',momento)","ponerPista(MODOS[m].fuga?'paseo':'km0',momento)")
r("ponerZ(yo,LX[1],LZ[1]+16,0,30)","ponerZ(yo,3.6,RZ[5]+78,PI,12)")
r("else if(M.solo){pu.textContent=reloj(E.t);","else if(M.fuga){pu.textContent=reloj(E.t);inf.textContent='Paseo libre'}else if(M.solo){pu.textContent=reloj(E.t);")
r("  mc.clearRect(0,0,192,192);","  {const c=E.estado==='fin'||E.vuelo?'':calleDe(yo.x,yo.z,yo.h),e=$('calle');if(e.textContent!==c){e.textContent=c;e.hidden=!c}}\n  mc.clearRect(0,0,192,192);")
r('<div id="tuto" hidden>','<div id="calle" hidden></div>\n<div id="tuto" hidden>')
# ── portada propia
i=s.index('<div id="menu" class="pan" hidden>');j=s.index('<div id="historia" class="pan" hidden>')
s=s[:i]+'''<div id="menu" class="pan" hidden>
  <div class="mCab"><h1>Mendoza, mapa real</h1><p>Prueba con las calles verdaderas del centro. Tu juego no cambia. <a id="osm" href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">Mapa: © colaboradores de OpenStreetMap</a></p></div>
  <div id="mL"></div>
  <div class="fila"><button class="chip" id="bAuto">Cambiar de auto</button><button class="chip" id="bHora"></button><button class="chip" id="bCal"></button><button class="chip" id="bMan"></button><button class="chip" id="bSon"></button><button class="chip" id="bPel" hidden></button><button class="chip" id="bInst" hidden></button><button class="chip" id="bCre" hidden></button><button id="bHist" hidden></button><button id="bJugar" hidden></button></div>
</div>
'''+s[j:]
s=s.replace('</style>','''
#menu::before{background:none;animation:none}#menu::after{background:linear-gradient(180deg,#0a1719e0,#0a171999 45%,#0a1719e8)}
#menu .mCab h1{font-size:clamp(30px,11vh,54px);line-height:1;margin:0}#menu .mCab p{margin:4px 0 0;font:500 clamp(15px,4.4vh,19px)/1.2 "Barlow Condensed",sans-serif;color:#dfe8e4}
#mL{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;flex:1;min-height:0;margin:8px 0;touch-action:manipulation}
#mL button{display:flex;flex-direction:column;align-items:center;gap:4px;min-height:0;padding:8px 6px 9px;border:0;border-radius:12px;background:linear-gradient(180deg,#24444a,#152d32);box-shadow:0 4px 0 #08181b,inset 0 1px 0 #ffffff33;color:#fff;font:inherit;text-align:center}#mL button:active{transform:translateY(3px);box-shadow:0 1px 0 #08181b}
#mL svg{flex:1;min-height:0;width:100%}#mL b{font:italic 800 clamp(18px,5.6vh,25px)/1 "Barlow Condensed",sans-serif;color:var(--y)}#mL span{font:600 15px/1.1 "Barlow Condensed",sans-serif;color:#dfe8e4}
#osm{color:#9fd3e8;white-space:nowrap}
#calle{position:fixed;z-index:3;left:50%;bottom:calc(10px + env(safe-area-inset-bottom));transform:translateX(-50%);padding:4px 14px;border-radius:5px;background:#123a6b;border:2px solid #fff;color:#fff;font:700 clamp(15px,4.6vh,19px)/1.15 "Barlow Condensed",sans-serif;white-space:nowrap;pointer-events:none}#calle[hidden]{display:none}
@media (orientation:portrait){#mL{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style>''',1)
r("function aMenu(p='menu'){","""const HORAS=['tarde','dia','noche'],verHora=()=>{$('bHora').textContent='Hora: '+{tarde:'atardecer',dia:'día',noche:'noche'}[momento]};
function verMapas(){const e=100/RZ[8],W=RX[7]*e,q=(x,z)=>[(W-x*e+8).toFixed(1),(108-z*e).toFixed(1)],l=(a,b,c,d)=>`M${q(a,b)}L${q(c,d)}`,g=RX.map(x=>l(x,0,x,RZ[8])).join('')+RZ.map(z=>l(0,z,RX[7],z)).join(''),pz=PLAZAS.map(([a,b,c,d])=>{const[x,y]=q(RX[b],RZ[d]),[u,v]=q(RX[a],RZ[c]);return`<rect x="${+x+1}" y="${+y+1}" width="${u-x-2}" height="${v-y-2}" fill="#5d9a55"/>`}).join('');
  $('mL').innerHTML=['km0','plazas','avenidas','paseo'].map(k=>{const p=PISTAS[k],c=new THREE.CatmullRomCurve3(p.p.map(p=>new V(p[0],0,p[1])),true,'centripetal');return`<button data-k="${k}" aria-label="${p.n}. ${p.d}"><svg viewBox="0 0 ${(W+16).toFixed(0)} 116" aria-hidden="true"><path d="${g}" stroke="${p.zona?'#ffd21f':'#9fb3b0'}" stroke-width="${p.zona?2.2:1.6}" fill="none"/>${pz}${p.zona?'':`<path d="M${RUTAS[k].map(([i,j])=>q(RX[i],RZ[j])).join('L')}Z" fill="none" stroke="#0a1719" stroke-width="7" stroke-linejoin="round"/><path d="M${RUTAS[k].map(([i,j])=>q(RX[i],RZ[j])).join('L')}Z" fill="none" stroke="#ffd21f" stroke-width="4" stroke-linejoin="round"/>`}<circle cx="${q(0,RZ[4])[0]}" cy="${q(0,RZ[4])[1]}" r="3.4" fill="#ff4b3a" stroke="#fff" stroke-width="1.2"/></svg><b>${p.n}</b><span>${p.zona?'Sin rivales ni policía':(c.getLength()/1000).toFixed(1).replace('.',',')+' km · 5 rivales'}</span></button>`}).join('');verHora()}
$('mL').onclick=e=>{const b=e.target.closest('button');if(!b)return;const k=b.dataset.k;E.cap=null;$('velo').style.opacity=0;ponerPista(k,momento,0,'seco');guardar('pista',k);vuDe='';empezar(k==='paseo'?'fuga':'circuito')};
$('bHora').onclick=()=>{const m=HORAS[(HORAS.indexOf(momento)+1)%3];ponerPista(pistaId,m,0,'seco');guardar('momento',m);aMenu()};$('bAuto').onclick=()=>pantalla('garaje');
function aMenu(p='menu'){$('calle').hidden=true;$('calle').textContent='';if(p==='pistas'||p==='sModo'||p==='menu'){p='menu';verMapas()}""")
r('data-a="pistas" aria-label="Volver"','data-a="menu" aria-label="Volver"')
r("await aplicarCalidad();aMenu();","E.modo=pista.zona?'fuga':'circuito';ponerPista(pistaId,momento,0,'seco');await aplicarCalidad();aMenu();")
r("const q=LUG[0],mod=i=>","const q=pistaId==='plazas'?null:LUG[0],mod=i=>")
r("window.__juego={","window.__juego={calleDe,RX,RZ,PLAZAS,aMenu,")
s=s.replace("&&enPan==='menu'&&++quieta%40)return;",")") if 0 else s.replace("E.estado==='menu'&&enPan==='menu'&&++quieta%40","false")
open(D+'mapa-real/index.html','w').write(s);print(len(s))

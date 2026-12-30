# Arma mapa-real/index.html (la prueba con las calles reales, por zonas: centro, Godoy Cruz, Maipú, Luján de Cuyo, Guaymallén y la alta montaña de Las Heras) a partir del index.html del juego, sin tocarlo.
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
r("const LX=[0,128,262,384,512],LZ=[0,122,238,372,488,612];","let LX=[0,125,243.8,364.9,489.6,613.2,733.7,853.3],LZ=[0,126.8,247.1,366.5,491.5,616.3,735.2,857.6,981.1];")
r("// Atajos: [nodo donde sale","""// cada zona: calles (x crece al oeste, z al norte), nombres, plazas, pendiente del terreno y cuadras donde no hay calle
const ZONAS={centro:{id:1,n:'Centro',X:[0,125,243.8,364.9,489.6,613.2,733.7,853.3],Z:[0,126.8,247.1,366.5,491.5,616.3,735.2,857.6,981.1],sx:.01289,sz:.01081,ini:[3.6,694.3,Math.PI],km:[0,491.5],
  PZ:[[1,2,6,7,'San Martín'],[1,2,1,2,'España'],[6,7,6,7,'Chile'],[6,7,1,2,'Italia'],[3,5,3,5,'Independencia']],sin:(h,k,q)=>h&&k===4&&q<3,// Sarmiento es peatonal entre San Martín y Patricias
  NX:['San Martín','9 de Julio','España','Patricias Mendocinas','Mitre','Chile','25 de Mayo','Perú'],NZ:['Colón','San Lorenzo','Montevideo','Rivadavia','Sarmiento','Espejo','Gutiérrez','Necochea','Las Heras'],nom:0,vueltas:['km0','plazas','avenidas','paseo']},
 godoy:{id:2,n:'Godoy Cruz',X:[0,103,196,276,341,409,541,680,845],Z:[0,142,274,416,549,688,764],sx:.00807,sz:.01666,ini:[848.6,520,Math.PI],nt:[8,2,3],km:[494,464],rell:1,
  PZ:[[5,6,3,4,'Godoy Cruz'],[2,4,4,6,'Pescarmona','Parque Pescarmona']],
  // 0 = esa cuadra no existe. Primero las que van de norte a sur (una fila por calle, de sur a norte), después las que van de este a oeste
  NS:['111100','111000','111011','111100','000011','111111','111111','111100','111111'],EO:['11111111','11111101','00000111','11111111','11111111','00001100','00000111'],sin(h,k,q){return(h?this.EO:this.NS)[k][q]==='0'},
  NX:['Florencio Sánchez','Figueroa Alcorta','Bernardo Ortiz','Sargento Cabral','Balcarce','Perito Moreno','Colón','Las Heras','Av. San Martín'],NZ:['Álvarez Thomas','Bouchard','Urquiza','Azopardo','Rivadavia','Monteagudo','De la Rosa'],
  // hay calles que cambian de nombre al cruzar Rivadavia o Perito Moreno
  nom:(h,k,q)=>h?q>=5&&({0:'Leguizamón',1:'Güemes',3:'Lavalle'})[k]:q>=4&&({2:'Mitre',5:'Antonio Tomba',6:'Belgrano'})[k],vueltas:['gcplaza','gcparque','gcgrande','gcpaseo'],
  OB:[['gciglesia',484,403,Math.PI,470,498,351,404],['gccine',554,499,Math.PI/2,553,595,485,513],['gcmuni',396,499,-Math.PI/2,359,397,476,522]],canal:[209,328,754,768]},
 // Maipú: el centro con sus distancias reales; del 5 de Abril al este se acortó para que las viñas queden a mano
 maipu:{id:3,n:'Maipú',X:[0,290,560,705,849,988,1131,1273,1420],Z:[0,144,286,429,575,819,1054,1214,1488,1640],sx:.01213,sz:.00945,ini:[1423.6,760,Math.PI],nt:[8,4,5],km:[1202,215],rell:1,
  PZ:[[6,7,1,2,'12 de Febrero']],
  NS:['111111111','111111111','111111111','111000000','111111100','111111000','111111111','111111111','111111111'],EO:['11111111','00111111','00111111','00111111','00111111','01111111','00111111','11011111','00011111','11111111'],sin(h,k,q){return(h?this.EO:this.NS)[k][q]==='0'},
  NX:['Callejón Mitre','Gerónimo Ruiz','5 de Abril','Ejército Libertador','Godoy Cruz','Patricias Argentinas','Pescara','Padre Vázquez','Ozamis'],NZ:['Tropero Sosa','Sarmiento','San Martín','Perón','Mitre','Barcala','Matienzo','Eulogio Sáenz','Genara de Jofré','José Correa'],
  nom:(h,k,q)=>h?q<2?({0:'Zanichelli',5:'Lisandro Moyano',7:'Callejón Mitre'})[k]||k===9&&q<1&&'Roca':k===8&&q===7&&'Sánchez':k===2&&q>=5&&'Mariano Boedo',vueltas:['maiplaza','maivino','maivinas','maipaseo'],
  // las dos columnas del este son campo: v viña, o olivos (de sur a norte)
  campo:['oovvvvvvv','vvovvvvvv'],tierra:[0,1214,560],
  OB:[['maimerced',1286,215,Math.PI/2,1285,1333,195,235],['maimuni',1118,215,-Math.PI/2,1075,1119,190,240],['maimuseo',1433,1313,Math.PI/2,1432,1480,1289,1337],['maigiol',1433,1419,Math.PI/2,1432,1480,1397,1441],['maibodega',1434,1566,Math.PI/2,1433,1463,1535,1597],['maiaceite',277,500,-Math.PI/2,252,278,476,524]]},
 // Luján de Cuyo: el centro con sus distancias reales; San Martín va derecha hasta el río y se acortó el tramo hasta Perdriel. rio = desde y hasta qué z va el lecho
 lujan:{id:4,n:'Luján',X:[0,300,582,702,815,937,1045,1170,1292,1412],Z:[0,800,945,1060,1180,1350,1450,1570],sx:.01267,sz:.00267,ini:[1048.6,735,Math.PI],nt:[6,0],km:[926,1010],rell:1,rio:[300,600],
  PZ:[[5,6,2,3,'Gral. San Martín','Plaza San Martín'],[1,2,4,5,'Ferri','Parque Ferri']],
  NS:['1111100','0001100','0111100','0011111','0111111','0111111','1111111','0111110','0111110','0111110'],EO:['111111000','001111111','001111111','011111111','011111111','111111111','000001111','000111000'],sin(h,k,q){return(h?this.EO:this.NS)[k][q]==='0'},
  NX:['Acceso Sur','Gascón','República de Siria','Paso de los Andes','J. L. Bustamante','Santa María de Oro','Av. San Martín','Taboada','Patricios','Guiñazú'],NZ:['Quintana','9 de Julio','20 de Septiembre','González Balcarce','Colombres','Azcuénaga','Belgrano','Sarmiento'],
  nom:(h,k,q)=>h?q>=6&&[0,'Aráoz de Lamadrid','Carlos M. de Alvear','Roque Sáenz Peña','España','Mariano Moreno','Córdoba'][k]:k===2&&q===4&&'Sargento Cabral'||k===3&&q>=5&&'Seba Hernández',vueltas:['lujplaza','lujpuentes','lujparque','lujpaseo'],
  OB:[['lujbasilica',924,1010,-Math.PI/2,870,925,983,1037],['lujmuni',984,932,Math.PI,959,1009,890,933],['lujrobino',200,-14,Math.PI,168,232,-66,-13]]},
 // Guaymallén: San José y Dorrego con sus distancias reales, enderezadas. ac = fila donde empieza el Acceso Este (dos manos con el cantero al medio); cnl = columna del canal, entre las dos manos de la Costanera
 guaymallen:{id:6,n:'Guaymallén',X:[0,150,307,411,514,624,772,896,1040,1204,1450,1502],Z:[0,213,297,357,470,634,754,873,992,1091,1211,1327],sx:.00997,sz:.01106,ini:[153.6,1185,Math.PI],nt:[1,9],km:[112,1269],rell:1,ac:2,cnl:10,
  PZ:[[1,6,2,3,'Cóndor','Predio del Cóndor'],[6,9,2,3,'Acceso 2','Acceso Este'],[9,10,2,3,'Acceso 3','Acceso Este'],[0,1,2,3,'Virgen','Predio de la Virgen'],[0,1,9,10,'Belgrano'],[6,7,5,6,'Lencinas','Plaza J. N. Lencinas']],
  NS:['11111111111','11111111111','00000111111','00000001111','10000111111','10000111111','11111111111','10011111111','10010001111','11111111111','11111111111','11111111111'],EO:['11111111111','11111111110','11111111111','11111111111','00000011100','11111111111','00111100000','11111111111','00111101111','10111100000','11111111111','11111111111'],sin(h,k,q){return(h?this.EO:this.NS)[k][q]==='0'},
  NX:['Las Cañas','Bartolomé Mitre','Gregorio de las Heras','J. E. Pedernera','Mariano Necochea','Juan Galo de Lavalle','Carlos Pellegrini','Francisco de la Reta','12 de Octubre','Juan B. Alberdi','Costanera','Costanera'],NZ:['Adolfo Calle','25 de Mayo','Acceso Este','Acceso Este','Martín Güemes','Bandera de los Andes','Juan José Viamonte','Cornelio Saavedra','Pascual Toso','Patricias Mendocinas','Tomás Godoy Cruz','Jorge O’Brien'],
  nom:(h,k,q)=>h?k===8&&q>6&&'Estanislao del Campo':k===0?q>9?'Rafael Obligado':q>6?'Diego Márquez':q>3&&'Fray Luis Beltrán':q<3?({1:'Acceso Sur',4:'Paso de los Patos',5:'Córdoba',6:'Juan F. Cobos',7:'Guayaquil',8:'Leandro N. Alem',9:'Dorrego'})[k]:q<5&&({7:'Yapeyú',8:'Arístides Villanueva'})[k],vueltas:['glparc','glacceso','gldorrego','glpaseo'],
  OB:[['parc',138,1269,-Math.PI/2,102,139,1235,1303],['glterminal',1327,620,Math.PI,1218,1436,371,621],['gltoneles',75,371,0,14,136,370,437],['glsanjose',834,620,Math.PI,817,851,584,621]]}};
let ZR=ZONAS.centro,{X:RX,Z:RZ,PZ:PLAZAS}=ZR;
const usarZona=z=>{ZR=z;RX=z.X;RZ=z.Z;PLAZAS=z.PZ},enPlazaR=(x,z)=>PLAZAS.find(p=>x>RX[p[0]]&&x<RX[p[1]]&&z>RZ[p[2]]&&z<RZ[p[3]]),
  hayTramo=(h,k,q)=>q>=0&&k>=0&&k<(h?RZ:RX).length&&q<(h?RX:RZ).length-1&&!ZR.sin(h,k,q)&&!enPlazaR(h?(RX[q]+RX[q+1])/2:RX[k],h?RZ[k]:(RZ[q]+RZ[q+1])/2),
  nomR=(h,k,q)=>ZR.nom&&ZR.nom(h,k,q)||(h?ZR.NZ:ZR.NX)[k];
// una vuelta por esquinas reales [calle, calle] o puntos sueltos {x,z,r}: rectas unidas con curvas de radio r
const vueltaReal=(n,ini)=>{const Q=n.map(e=>Array.isArray(e)?{x:RX[e[0]],z:RZ[e[1]]}:e),m=Q.length,o=[],C=Q.map((b,k)=>{const a=Q[(k+m-1)%m],c=Q[(k+1)%m],u=[b.x-a.x,b.z-a.z],v=[c.x-b.x,c.z-b.z],lu=Math.hypot(...u),lv=Math.hypot(...v);u[0]/=lu;u[1]/=lu;v[0]/=lv;v[1]/=lv;const g=Math.acos(Math.max(-1,Math.min(1,u[0]*v[0]+u[1]*v[1]))),R=b.r||(g>1.4?17:46),t=R*Math.tan(g/2);return{b,u,v,g,R,t}});
  C.forEach(({b,u,v,g,R,t},k)=>{const w=C[(k+1)%m],pa=Math.max(3,Math.ceil(R*g/9)),s=u[0]*v[1]-u[1]*v[0]>0?1:-1,x=b.x-u[0]*t,z=b.z-u[1]*t,ox=x-u[1]*s*R,oz=z+u[0]*s*R;for(let q=0;q<=pa;q++){const e=g*q/pa*s,c=Math.cos(e),n_=Math.sin(e),h=x-ox,l=z-oz;o.push([ox+h*c-l*n_,oz+h*n_+l*c])}
    const A=[b.x+v[0]*t,b.z+v[1]*t],d=Math.hypot(w.b.x-b.x,w.b.z-b.z)-t-w.t,q_=Math.max(1,Math.round(d/15));for(let q=1;q<q_;q++)o.push([A[0]+v[0]*d*q/q_,A[1]+v[1]*d*q/q_])});
  let g=0,mj=1e9;o.forEach((p,k)=>{const e=Math.hypot(p[0]-ini[0],p[1]-ini[1]);if(e<mj){mj=e;g=k}});return[...o.slice(g),...o.slice(0,g)]};
// las plazas son parte del circuito: las chicas se cruzan en diagonal y en la Independencia se rodea la fuente
const RUTAS={km0:[[0,6],[0,3],[3,3],{x:440,z:435,r:60},{x:440,z:548,r:60},[3,5],[3,7],[2,7],[1,6]],
  plazas:[[2,1],[1,2],[1,6],[2,7],[6,7],[7,6],[7,5],{x:613.2,z:616.3,r:90},{x:440,z:548,r:52},{x:440,z:435,r:52},{x:613.2,z:366.5,r:90},[7,3],[7,2],[6,1]],
  avenidas:[[0,8],[0,0],[6,0],[6,1],[7,2],[7,6],[6,7],[6,8]]};
const pReal={...PISTAS.centro,real:ZONAS.centro,clima:'seco'};
PISTAS.km0={...pReal,n:'Vuelta al Km 0',d:'El Km 0, la fuente de la Independencia y la plaza San Martín por adentro.',p:vueltaReal(RUTAS.km0,[0,640])};
PISTAS.plazas={...pReal,n:'Las cinco plazas',d:'Cruza las cinco plazas por adentro, al lado de cada monumento.',p:vueltaReal(RUTAS.plazas,[RX[1],560])};
PISTAS.avenidas={...pReal,n:'Las avenidas',d:'San Martín, Colón, Perú y Las Heras a fondo, con las plazas Italia y Chile.',p:vueltaReal(RUTAS.avenidas,[0,850])};
PISTAS.paseo={...pReal,n:'Paseo libre',d:'Andá por donde quieras.',zona:'real',p:vueltaReal(RUTAS.avenidas,[0,850])};
usarZona(ZONAS.godoy);{const g={...pReal,real:ZR},gr=[[8,0],[8,6],[5,6],[5,4],[0,4],[0,0]];
  PISTAS.gcplaza={...g,n:'La plaza de Godoy Cruz',d:'Cruza la plaza al lado del monumento, con la iglesia San Vicente Ferrer atrás.',p:vueltaReal([[5,1],[5,3],[6,4],[6,6],[8,6],[8,3],[7,3],[7,2],[6,2],[6,1]],[845,620])};
  PISTAS.gcparque={...g,n:'El parque y la plaza',d:'Corta por adentro del parque Pescarmona y después por la plaza.',p:vueltaReal([[0,4],[2,4],[4,5],[6,5],[6,4],[5,3],[5,0],[0,0]],[0,240])};
  PISTAS.gcgrande={...g,n:'Vuelta grande',d:'San Martín, De la Rosa y Rivadavia a fondo.',p:vueltaReal(gr,[845,300])};
  PISTAS.gcpaseo={...g,n:'Paseo libre',d:'Andá por donde quieras.',zona:'real',p:vueltaReal(gr,[845,300])}}
usarZona(ZONAS.maipu);{const g={...pReal,real:ZR},gr=[[6,1],[7,2],[7,3],[8,3],[8,9],[0,9],[0,7],[1,7],[1,5],[2,5],[2,1]];
  PISTAS.maiplaza={...g,n:'La plaza de Maipú',d:'Cruza la plaza 12 de Febrero al lado de la fuente, con la iglesia de la Merced enfrente.',p:vueltaReal([[6,1],[7,2],[7,5],[4,5],[4,1]],[849,500])};
  PISTAS.maivino={...g,n:'El camino del vino',d:'De la plaza a los chalets de Giol y Gargantini, y de ahí a las viñas.',vueltas:1,p:vueltaReal(gr,[560,560])};
  PISTAS.maivinas={...g,n:'Entre viñedos',d:'Pura viña y álamos, con el callejón Mitre de tierra.',p:vueltaReal([[2,5],[1,5],[1,7],[0,7],[0,9],[2,9]],[560,1300])};
  PISTAS.maipaseo={...g,n:'Paseo libre',d:'Andá por donde quieras.',zona:'real',p:vueltaReal(gr,[560,560])}}
usarZona(ZONAS.lujan);{const g={...pReal,real:ZR},gr=[[6,0],[6,1],[5,1],[5,2],[6,3],[6,5],[0,5],[0,0]];
  PISTAS.lujplaza={...g,n:'La plaza de Luján',d:'Cruza la plaza San Martín, con la basílica y la municipalidad al lado.',p:vueltaReal([[5,2],[6,3],[6,7],[4,7],[4,1],[5,1]],[1045,1400])};
  PISTAS.lujpuentes={...g,n:'Los dos puentes',d:'Cruza el puente de hierro de 1898, la plaza, y vuelve por el Acceso Sur y las viñas.',vueltas:1,p:vueltaReal(gr,[1045,120])};
  PISTAS.lujparque={...g,n:'El parque y la plaza',d:'Corta por adentro del parque Ferri y de la plaza.',p:vueltaReal([[1,3],[1,4],[2,5],[8,5],[8,3],[6,3],[5,2],[5,1],[2,1],[2,3]],[900,1350])};
  PISTAS.lujpaseo={...g,n:'Paseo libre',d:'Andá por donde quieras.',zona:'real',p:vueltaReal(gr,[1045,120])}}
usarZona(ZONAS.guaymallen);{const g={...pReal,real:ZR},gr=[[1,10],[1,3],[10,3],[10,10]];
  PISTAS.glparc={...g,n:'Le Parc y las plazas',d:'Pasa por Le Parc y cruza las plazas Belgrano y Lencinas por adentro.',p:vueltaReal([[1,11],[1,10],[0,9],[0,7],[6,7],[6,6],[7,5],[9,5],[9,11]],[600,1327])};
  PISTAS.glacceso={...g,n:'El Acceso a fondo',d:'El Acceso Este con el cóndor, la Terminal, la Costanera con el canal y vuelta por San José.',vueltas:1,p:vueltaReal(gr,[150,900])};
  PISTAS.gldorrego={...g,n:'San José y Dorrego',d:'Cruza la plaza Lencinas, pasa la Terminal y baja por Dorrego hasta Adolfo Calle.',p:vueltaReal([[7,5],[9,5],[9,0],[6,0],[6,6]],[1000,634])};
  PISTAS.glpaseo={...g,n:'Paseo libre',d:'Andá por donde quieras.',zona:'real',p:vueltaReal(gr,[150,900])}}
usarZona(ZONAS.centro);
// Atajos: [nodo donde sale""")
r('const ATAJOS={','''// en el mapa real van por puntos: de dónde sale, adónde vuelve y cuánto se abre la curva
const CORTES={plazas:[[562,594,562,388,1]]};
const ATAJOS={''')
r('function abrirAtajos(){ATS=(ATAJOS[pistaId]||[])','''const cercaDe=(x,z)=>{let m=1e9,k=0;P.forEach((p,i)=>{const e=Math.hypot(p.x-x,p.z-z);if(e<m){m=e;k=i}});return k};
function abrirAtajos(){ATS=(CORTES[pistaId]?CORTES[pistaId].map(c=>[cercaDe(c[0],c[1]),cercaDe(c[2],c[3]),c[4]]):ATAJOS[pistaId]||[])''')
r('function atajos(){if(!ATS.length)return;','function atajos(){if(!ATS.length||pista.real)return;')
s=s.replace("PISTAS[leer('pista','centro')]?leer('pista','centro'):'centro'","PISTAS[leer('pista','km0')]?leer('pista','km0'):'km0'")
r("pistaId=id;momento=m;pista=ambiente(id,m,cl);","pistaId=id;momento=m;pista=ambiente(id,m,cl);if(pista.real){usarZona(pista.real);LX=RX;LZ=RZ}")
r("function levantar(){ubicarDique();","const enReal=(x,z)=>(x*ZR.sx-z*ZR.sz);// la pendiente real: baja hacia el este y hacia el norte\nfunction levantar(){ubicarDique();")
r("hs=P.map(q=>relF(q.x,q.z));if(PR)","if(pista.real)relF=enReal;hs=P.map(q=>relF(q.x,q.z));if(PR)")
r("function yDe(x,z,sinSalto){","function yDe(x,z,sinSalto){if(pista.real)return enReal(x,z);")
r("const pisoDe=a=>a.at?","const pisoDe=a=>pista.real?enReal(a.x,a.z)+(a.at?.05:0):a.at?")
r("cuestaDe=a=>{if(!a.at)return cuesta(a.s);","cuestaDe=a=>{if(!a.at&&!(ZO&&pista.real))return cuesta(a.s);")
r("rumbo=a.at?1:","rumbo=a.at||ZO&&pista.real?1:")
r("(yo.at?yDe(","(yo.at||ZO&&pista.real?yDe(")
# ── armado
r('for(const x of LX)l(x,0,x,LZ[LZ.length-1]);for(const z of LZ)l(0,z,LX[LX.length-1],z)','if(q.real)cuadrasR(l);else{for(const x of LX)l(x,0,x,LZ[LZ.length-1]);for(const z of LZ)l(0,z,LX[LX.length-1],z)}')
r("if(q.zona){levantarZona();lugaresZona();cosechadoras()}else{","if(q.zona){levantarReal(1);relieve(mundo);relieve(suelo)}else{")
r("nf=an>9?5:1;","nf=q.real?0:an>9?5:1;")
r("  if(q.tipo==='vinas'||q.tipo==='ciudad'||q.tipo==='industria'){const t2","  if(q.real)levantarReal(0);else if(q.tipo==='vinas'||q.tipo==='ciudad'||q.tipo==='industria'){const t2")
r("lugares();if(q.tipo==='ciudad'||q.tipo==='industria')urbano();","if(!q.real)lugares();if(!q.real&&(q.tipo==='ciudad'||q.tipo==='industria'))urbano();")
r("caja2=new THREE.Box3().setFromPoints(P);","caja2=new THREE.Box3().setFromPoints(q.real&&ZO?[new V(RX[0],0,RZ[0]),new V(RX.at(-1),0,RZ.at(-1))]:P);")
r("rutaA=ATS.length?new Path2D():null;","verdes_=null;if(q.real){verdes_=new Path2D();for(const[a,b,c,d]of PLAZAS){const[x,y]=mp(RX[b],RZ[d]),[u,v]=mp(RX[a],RZ[c]);verdes_.rect(x,y,u-x,v-y)}}rutaA=ATS.length?new Path2D():null;if(q.real&&!ZO){rutaA=new Path2D();rutaA.fina=1;const l=(x,z,u,v)=>{rutaA.moveTo(...mp(x,z));rutaA.lineTo(...mp(u,v))};cuadrasR(l)}")
r("caja2.max.z-caja2.min.z);ruta=","caja2.max.z-caja2.min.z)*(q.real?1.04:1);ruta=")
r("// ── consultas","""// ───────── El centro de Mendoza con sus calles reales ─────────
const cuadrasR=l=>{const c=ZR.id===1;if(c){for(const x of RX)l(x,0,x,RZ.at(-1));for(const z of RZ)l(0,z,RX.at(-1),z);return}RX.forEach((x,k)=>RZ.forEach((z,q)=>hayTramo(0,k,q)&&l(x,z,x,RZ[q+1])));RZ.forEach((z,k)=>RX.forEach((x,q)=>hayTramo(1,k,q)&&l(x,z,RX[q+1],z)))};
function levantarReal(libre){const CE=ZR.id===1,RIO=ZR.rio,RJ=RIO?1:0,RU=ZR.campo?2:0,XR=RU?RX[RU]:-1e9,OB=ZR.OB||[],X=RX,Z=RZ,nx=X.length-1,nz=Z.length-1,noc=pista.m==='noche',dia=pista.m==='dia',S=4,D=15,ed=[],ar=[],verde=[],peat=[],post=[],pt=[],val=[],aceq=[],tx_=[],K_=RZ[4],cajas=[],caja=(x0,x1,z0,z1,chica)=>{if(libre)cajas.push({x0,x1,z0,z1,chica})};
  const SF=CE?[[12,63,K_-19,K_+51],[-54,-12,K_-34,K_+8]]:OB.map(o=>o.slice(4)),pisa=(x0,x1,z0,z1)=>SF.some(e=>x1>e[0]&&x0<e[1]&&z1>e[2]&&z0<e[3]);
  const enPlaza=enPlazaR,hay=hayTramo;
  // las cuadras de San Martín, Colón y Las Heras son más altas; adentro, casas bajas y alguna torre
  const alto=(x,z)=>{if(!CE){const q=rnd(),av=x>X[7]+20||Math.abs(z-Z[4])<30;return q<(av?.45:.66)?4.8+Math.floor(rnd()*2)*3.3:q<(av?.9:.95)?11.4+Math.floor(rnd()*3)*3.3:24+rnd()*14}const av=Math.min(Math.abs(x),Math.abs(z),Math.abs(z-Z[8]))<30,q=rnd();return q<(av?.22:.42)?5.1+Math.floor(rnd()*2)*3.3:q<(av?.72:.84)?11.7+Math.floor(rnd()*4)*3.3:q<.95?25+rnd()*12:40+rnd()*16};
  const tramo=(h,fijo,a,b,D=15)=>{if(b-a<6)return;if(!CE)for(const e of SF){const[u0,u1,v0,v1]=h?e:[e[2],e[3],e[0],e[1]];if(v1>fijo-D/2+.3&&v0<fijo+D/2-.3&&u1>a+.3&&u0<b-.3){tramo(h,fijo,a,u0,D);tramo(h,fijo,u1,b,D);return}}const n=Math.max(1,Math.round((b-a)/17)),w=(b-a)/n;for(let i=0;i<n;i++){const c=a+w*(i+.5),x=h?c:fijo,z=h?fijo:c,mx=h?w/2:D/2,mz=h?D/2:w/2;if(pisa(x-mx+.3,x+mx-.3,z-mz+.3,z+mz-.3))continue;ed.push({x,z,h:h?PI/2:0,an:w-.05,pr:D,al:alto(x,z),s:rnd()});caja(x-mx,x+mx,z-mz,z+mz)}};
  for(let j=RJ;j<nz;j++)for(let i=RU;i<nx;i++){const x0=X[i]+ANCHO+S,x1=X[i+1]-ANCHO-S,z0=Z[j]+ANCHO+S,z1=Z[j+1]-ANCHO-S;if(enPlaza((x0+x1)/2,(z0+z1)/2)||i===ZR.cnl)continue;
    if(!CE&&x1-x0<56){tramo(1,z0+D/2,x0,x1);tramo(1,z1-D/2,x0,x1);tramo(0,x0+D/2,z0+D,z1-D);tramo(0,x1-D/2,z0+D,z1-D)}else{tramo(0,x0+D/2,z0,z1);tramo(0,x1-D/2,z0,z1);tramo(1,z0+D/2,x0+D,x1-D);tramo(1,z1-D/2,x0+D,x1-D)}
    if(CE||x1-x0>62&&z1-z0>62)for(let n=0;n<(CE?3:2);n++){const w=16+rnd()*8,x=lerp(x0+D+w/2,x1-D-w/2,rnd()),z=lerp(z0+D+w/2,z1-D-w/2,rnd());if(!pisa(x-14,x+14,z-14,z+14)&&ed.slice(-n||ed.length).every(e=>n===0||Math.hypot(e.x-x,e.z-z)>24))ed.push({x,z,h:rnd()<.5?0:PI/2,an:w,pr:18,al:!CE?6+rnd()*rnd()*24:n?9+rnd()*8:18+rnd()*rnd()*42,s:rnd()})}}
  // donde la calle real no existe, la cuadra sigue cerrada
  if(ZR.rell){const m=ANCHO+S,CA=ZR.canal,agua=(x,z)=>CA&&x>CA[0]-14&&x<CA[1]+14&&z>CA[2]-20;
    for(let k=0;k<=nx;k++)for(let q=RJ;q<nz;q++)if((!RU||k>RU)&&!hay(0,k,q)&&!enPlaza(X[k],(Z[q]+Z[q+1])/2)){const a=Z[q]+m,b=Z[q+1]-m;tramo(1,a+D/2,X[k]-m,X[k]+m);tramo(1,b-D/2,X[k]-m,X[k]+m);tramo(0,X[k],a+D,b-D,2*m)}
    for(let k=RJ;k<=nz;k++)for(let q=0;q<nx;q++){const c=(X[q]+X[q+1])/2;if(q>=RU&&q!==ZR.cnl&&!hay(1,k,q)&&!enPlaza(c,Z[k])&&!agua(c,Z[k])){const a=X[q]+m,b=X[q+1]-m;tramo(0,a+D/2,Z[k]-m,Z[k]+m);tramo(0,b-D/2,Z[k]-m,Z[k]+m);tramo(1,Z[k],a+D,b-D,2*m)}}
    X.forEach((x,i)=>Z.forEach((z,j)=>{if((!RU||i>RU)&&j>=RJ&&!enPlaza(x,z)&&!agua(x,z)&&!hayCruce(i,j))tramo(0,x,z-m,z+m,2*m)}))}
  // alrededor sigue la ciudad: una hilera de edificios del otro lado de las calles del borde
  const X0=-ANCHO-S,X1=X[nx]+ANCHO+S,Z0=Z[RJ]-ANCHO-S,Z1=Z[nz]+ANCHO+S;if(!RU)tramo(0,X0-D/2,Z0-D,Z1+D);tramo(0,X1+D/2,Z0-D,Z1+D);if(!RIO)tramo(1,Z0-D/2,RU?XR+ANCHO+S:X0,X1);tramo(1,Z1+D/2,RU?XR+ANCHO+S:X0,X1);
  for(let q=0;q<70;q++){const l=q%4,u=rnd(),e=34+rnd()*60,x=l===0?X0-e:l===1?X1+e:lerp(X0,X1,u),z=l===2?Z0-e:l===3?Z1+e:lerp(Z0,Z1,u);if(x>XR+30&&(!RIO||z>Z0+20)&&!pisa(x-16,x+16,z-16,z+16))ed.push({x,z,h:l<2?0:PI/2,an:18+rnd()*10,pr:20,al:(14+rnd()*rnd()*50)*(CE?1:.6),s:rnd()})}
  // ── piso: vereda, asfalto de todas las calles, plazas y peatonal
  const basico=(tx,c)=>new THREE.MeshBasicMaterial({map:tx,color:tono(c,pista.f),polygonOffset:true,polygonOffsetFactor:2,polygonOffsetUnits:8}),
   losa=(x0,x1,z0,z1,y,mat,rep)=>{const g=new THREE.PlaneGeometry(x1-x0,z1-z0,Math.max(1,Math.ceil((x1-x0)/200)),Math.max(1,Math.ceil((z1-z0)/200))).rotateX(-PI/2).translate((x0+x1)/2,y,(z0+z1)/2),u=g.attributes.uv,p=g.attributes.position;for(let k=0;k<u.count;k++)u.setXY(k,p.getX(k)/rep,p.getZ(k)/rep);suelo.add(new THREE.Mesh(g,mat))};
  if(ZR.cnl){const v=basico(TEX.vereda,pista.suelo);losa(-700,X[ZR.cnl]+19,-700,Z[nz]+708.9,-.12,v,6);losa(X[ZR.cnl+1]-19,X[nx]+706.7,-700,Z[nz]+708.9,-.12,v,6)}else losa(RU?XR-ANCHO-1:-700,X[nx]+706.7,RIO?Z[1]-ANCHO-1:-700,Z[nz]+708.9,-.12,basico(TEX.vereda,pista.suelo),6);if(RU)losa(-700,XR-ANCHO-1,-700,Z[nz]+708.9,-.12,basico(TEX.pasto,0x9a8a62),9);
  const calle=[],yc=libre?0:-.03,tira=(x0,x1,z0,z1,h)=>{const l=(h?x1-x0:z1-z0)/16;calle.push(h?{p:[[x0,yc,z0],[x1,yc,z0],[x1,yc,z1],[x0,yc,z1]],u:[0,0,0,l,1,l,1,0]}:{p:[[x0,yc,z0],[x0,yc,z1],[x1,yc,z1],[x1,yc,z0]],u:[0,0,0,l,1,l,1,0]})};
  for(let k=0;k<=nx;k++)for(let q=0;q<nz;q++)if(hay(0,k,q))tira(X[k]-ANCHO,X[k]+ANCHO,Z[q]+ANCHO,Z[q+1]-ANCHO,0);
  for(let k=0;k<=nz;k++)for(let q=0;q<nx;q++)if(hay(1,k,q))tira(X[q]+ANCHO,X[q+1]-ANCHO,Z[k]-ANCHO,Z[k]+ANCHO,1);
  X.forEach((x,i)=>Z.forEach((z,j)=>{if(!enPlaza(x,z)&&hayCruce(i,j))calle.push({p:[[x-ANCHO,yc,z-ANCHO],[x-ANCHO,yc,z+ANCHO],[x+ANCHO,yc,z+ANCHO],[x+ANCHO,yc,z-ANCHO]],u:[.14,.1,.14,.7,.2,.7,.2,.1]})}));
  suelo.add(quads(calle,matCalle));
  const pasto=basico(TEX.pasto,0x9aa878),sendero=basico(TEX.vereda,ZR.id===4?0xc98a72:0xc9b596),arbol=(x,z,h)=>{if(deAtajo(x,z)<ANAT+1.6||!libre&&lejosP(x,z)<ANCHO+1.6)return;ar.push({x,z,h});caja(x-.45,x+.45,z-.45,z+.45,1)};
  const MO=OB.map(([k,x,z,g,...c])=>{const s=-Math.sin(g),o=-Math.cos(g),w=(Math.abs(s)>.5?c[3]-c[2]:c[1]-c[0])/2;return(u,v)=>{const a=(u-x)*s+(v-z)*o,l=Math.abs((u-x)*o-(v-z)*s);return a>-2&&a<46&&l<w+1}}),OV=MO.slice();for(const[a,b,c,d,n,nom_]of PLAZAS){const x0=X[a]+ANCHO+3,x1=X[b]-ANCHO-3,z0=Z[c]+ANCHO+3,z1=Z[d]-ANCHO-3,cx=(x0+x1)/2,cz=(z0+z1)/2,R=b-a>1?24:n==='San Martín'?12:n==='Gral. San Martín'?11:14;if(c===ZR.ac){canteroAcceso(n,x0,x1,z0,z1,losa,pasto,arbol,caja);continue}losa(x0,x1,z0,z1,-.07,pasto,7);
    const{mo,mx,mz}=monumento(n,cx,cz,caja);MO.push(mo);
    // senderos: cruz, diagonales y rotonda alrededor del monumento
    const SE=[[x0,mz],[x1,mz],[mx,z0],[mx,z1],[x0,z0],[x1,z1],[x0,z1],[x1,z0]],enSen=(u,v)=>SE.some(([a,b])=>{const p=mx-a,q=mz-b,t=clamp(((u-a)*p+(v-b)*q)/(p*p+q*q),0,1);return Math.hypot(u-a-p*t,v-b-q*t)<4.6});
    const cam=[],L_=(ax,az,bx,bz,w)=>{const q=Math.hypot(bx-ax,bz-az),u=-(bz-az)/q*w/2,v=(bx-ax)/q*w/2;cam.push({p:[[ax+u,-.03,az+v],[bx+u,-.03,bz+v],[bx-u,-.03,bz-v],[ax-u,-.03,az-v]],u:[0,0,q/6,0,q/6,w/6,0,w/6]})};
    SE.forEach(([a,b],k)=>L_(a,b,mx,mz,k<4?7:5));suelo.add(quads(cam,sendero));
    const di=new THREE.Mesh(new THREE.CircleGeometry(R,40).rotateX(-PI/2),sendero);di.position.set(cx,-.01,cz);{const u=di.geometry.attributes.uv,p=di.geometry.attributes.position;for(let k=0;k<u.count;k++)u.setXY(k,p.getX(k)/6,p.getZ(k)/6)}suelo.add(di);
    // fuente
    di.position.set(mx,-.01,mz);
    const G=ZR.id===4&&n!=='Ferri'?9.5:11;for(let x=x0+5;x<x1-3;x+=G)for(let z=z0+5;z<z1-3;z+=G){const u=x+(rnd()-.5)*5,v=z+(rnd()-.5)*5,q=0;if(Math.hypot(u-mx,v-mz)<R+3||mo(u,v)||OV.some(f=>f(u,v))||enSen(u,v)||rnd()<.12)continue;arbol(u,v,(ZR.id===4?10:8)+rnd()*5)}
    const m=letrero(9,1.5,0,3.3,0,(c,w,h)=>{c.fillStyle='#16382c';c.fillRect(0,0,w,h);c.strokeStyle='#e9dfc4';c.lineWidth=h*.05;c.strokeRect(h*.08,h*.08,w-h*.16,h*.84);c.fillStyle='#f4ecd6';c.textAlign='center';c.textBaseline='middle';c.font=`700 ${h*.56}px "Barlow Condensed",sans-serif`;c.fillText(nom_||'Plaza '+n,w/2,h*.54,w*.86)});
    for(const[u,v,g]of[[x0+8,z0+1.5,PI],[x1-8,z1-1.5,0],[x0+1.5,z1-8,-PI/2],[x1-1.5,z0+8,PI/2]]){const e=m.clone();if(deAtajo(u,v)<ANAT+6||!libre&&lejosP(u,v)<ANCHO+6)continue;e.position.set(u,3.3,v);e.rotation.y=g;mundo.add(e);const e2=m.clone();e2.position.set(u-Math.sin(g)*.12,3.3,v-Math.cos(g)*.12);e2.rotation.y=g+PI;mundo.add(e2)}}
  // peatonal Sarmiento, de 9 de Julio a Patricias
  if(CE)for(const q of[1,2])losa(X[q]+ANCHO,X[q+1]-ANCHO,K_-ANCHO-S,K_+ANCHO+S,-.05,basico(TEX.vereda,0xa79aa4),4);if(CE)for(let x=X[1]+20;x<X[3]-14;x+=13)if(Math.abs(x-X[2])>17)for(const l of[-6,6])arbol(x,K_+l,8+rnd()*2);
  // ── los dos del Km 0, donde van
  if(CE){ponerObra('pasaje',ANCHO+5,K_+16,PI/2);ponerObra('gomez',-ANCHO-5,K_-19.5,-PI/2,20);caja(14,60,K_-18,K_+50);caja(-50,-14,K_-32.5,K_-6.5);caja(-17,-13.4,K_-7,K_+7)}else{for(const[k,x,z,g,...c]of OB){const o=ponerObra(k,x,z,g);if(OBRAS[k].sigue)seguirPiso(o);caja(...c)}if(ZR.canal)canalMaure(caja);if(ZR.cnl)viasGuaymallen(caja,losa,basico,ar)}
  // ── arboleda de la vereda, faroles y carteles de calle
  const libreA=(x,z)=>libre||lejosP(x,z)>ANCHO+1.6,FA=pista.farol,vereda=(h,k,q)=>{const a=h?X[q]:Z[q],b=h?X[q+1]:Z[q+1],c=h?Z[k]:X[k],m=(a+b)/2,enR=libre||lejosP(h?m:c,h?c:m)<8,sm=CE&&!h&&k===0,pas=(enR?9.5:21)*(calidad?1:1.45);if(RU&&(h?q<RU:k<RU)||RIO&&(h?k:q)<1){alamos(h,a,b,c);return}
    // plátanos grandes a los dos lados: las copas se juntan arriba de la calle
    for(const l of[-1,1])for(let u=a+14+(l>0?pas/2:0);u<b-13;u+=pas){const e=u+(rnd()-.5)*2,x=h?e:c+l*(ANCHO+2.3),z=h?c+l*(ANCHO+2.3):e;if(RU&&!h&&k===RU&&l<0||ZR.ac&&sinArbol(h,k,q,l))continue;if(!pisa(x-2,x+2,z-2,z+2)&&libreA(x,z)&&!MO.some(f=>f(x,z)))arbol(x,z,(sm?17:15)+rnd()*3)}
    // acequias
    if(libre)for(const l of[-1,1]){const d=l*(ANCHO+.75);aceq.push({p:h?[[a+13,-.02,c+d-.4],[b-13,-.02,c+d-.4],[b-13,-.02,c+d+.4],[a+13,-.02,c+d+.4]]:[[c+d-.4,-.02,a+13],[c+d-.4,-.02,b-13],[c+d+.4,-.02,b-13],[c+d+.4,-.02,a+13]],u:[0,0,1,0,1,1,0,1]})}
    if(libre)for(let u=a+24,n=0;u<b-14;u+=36,n++){const l=n%2?1:-1;post.push(h?{x:u,z:c+l*(ANCHO+1),r:l>0?PI/2:-PI/2}:{x:c+l*(ANCHO+1),z:u,r:l>0?PI:0});pt.push(h?[u,7.2,c+l*(ANCHO-1.4)]:[c+l*(ANCHO-1.4),7.2,u])}};
  // ── el campo: hileras de parra, olivos y la doble fila de álamos
  const al=[],alamos=(h,a,b,c)=>{const pas=calidad?7:10;for(const l of[-1,1])for(let u=a+13;u<b-11;u+=pas){if(rnd()<.08||RIO&&!h&&u>RIO[0]-10&&u<RIO[1]+10)continue;const d=l*(ANCHO+3.3+rnd()*.5),x=h?u:c+d,z=h?c+d:u;if(libreA(x,z)&&!pisa(x-1,x+1,z-1,z+1)&&!MO.some(f=>f(x,z))){al.push({x,z,h:13+rnd()*7});caja(x-.4,x+.4,z-.4,z+.4,1)}}};
  if(RU||RIO){const ol=[],TI=basico(TEX.tierra,0xa88c74);let mv=null;const vina=(x0,x1,z0,z1,k)=>{if(k!=='o')losa(x0,x1,z0,z1,-.05,TI,6);const hil=[];
      if(k==='o'){for(let x=x0+6;x<x1-3;x+=9)for(let z=z0+6;z<z1-3;z+=9){const u=x+(rnd()-.5)*1.5,v=z+(rnd()-.5)*1.5;if(pisa(u-3,u+3,v-3,v+3)||MO.some(f=>f(u,v))||!libre&&lejosP(u,v)>130)continue;ol.push({x:u,z:v,h:4.2+rnd()*1.5});caja(u-.5,u+.5,v-.5,v+.5,1)}return}
      for(let x=x0+3;x<x1-2;x+=calidad?4.4:6.4)for(let z=z0+7;z<z1-5;z+=9.24){if(pisa(x-2,x+2,z-5,z+5)||!libre&&lejosP(x,z)>190)continue;hil.push({x,z,r:0,sy:.9+rnd()*.25,c:[0xffffff,0xf0e8c8,0xe0f0c8][Math.floor(rnd()*3)]})}
      if(!hil.length)return;if(!mv){mv=new THREE.MeshBasicMaterial({map:TEX.parra,alphaTest:.4,side:2,color:tonoPlanta(.95)});mv.onBeforeCompile=q=>{q.fragmentShader=q.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\\n'+recorte(0,1024,560))}}const e=varios(geoParra(),mv,hil);e.userData.inclina=1;e.frustumCulled=true;suelo.add(e)};
    const g=ANCHO+6.5;if(RIO){const xs=X[6];for(let i=0;i<4;i++)vina(g+(xs-2*g)*i/4,g+(xs-2*g)*(i+1)/4,g,RIO[0]-9,i===2?'o':'v');vina(xs+g,X[nx]+70,g,RIO[0]-9,'v');vina(-g-120,-g,g,RIO[0]-9,'v');for(let i=0;i<4;i++)vina(-60+(xs+60)*i/4+3,-60+(xs+60)*(i+1)/4-3,-g-84,-g,i===1?'o':'v');rioMendoza(caja,basico,losa,arbol,libre);
      const L=X[nx]+ANCHO+26;caja(-60,L,-g-20,-ANCHO-6);caja(-g-20,-ANCHO-6,-40,Z0-D);caja(L-10,L+10,-40,Z0)}
    for(let i=0;i<RU;i++)for(let j=0;j<nz;j++)vina(X[i]+g,X[i+1]-g,Z[j]+(hay(1,j,i)?g:0),Z[j+1]-(hay(1,j+1,i)?g:0),ZR.campo[i][j]);
    // sigue el campo más allá del mapa
    if(RU)for(let j=0;j<nz;j+=2)vina(-g-66,-g,Z[j],Z[Math.min(nz,j+2)],'v');for(let i=0;i<RU;i++){vina(X[i]+g,X[i+1]-g,-g-60,-g,'o');vina(X[i]+g,X[i+1]-g,Z[nz]+g,Z[nz]+g+66,'v')}
    if(ol.length)mundo.add(arboles('arb_olivo',ol,1,.95));if(RU){caja(-g-20,-ANCHO-6,-60,Z[nz]+60);caja(-60,XR+ANCHO,-g-20,-ANCHO-6);caja(-60,XR+ANCHO,Z[nz]+ANCHO+6,Z[nz]+g+20)}}
  for(let k=0;k<=nx;k++)for(let q=0;q<nz;q++)if(hay(0,k,q))vereda(0,k,q);for(let k=0;k<=nz;k++)for(let q=0;q<nx;q++)if(hay(1,k,q))vereda(1,k,q);
  if(aceq.length){const m=quads(aceq,new THREE.MeshBasicMaterial({color:tono(dia?0x3f5a5c:noc?0x0c1a20:0x6a4a40,1),side:2,polygonOffset:true,polygonOffsetFactor:-2}));suelo.add(m)}
  if(RU)for(let z=6;z<Z[nz];z+=calidad?7:10)if(rnd()<.92){const x=XR-ANCHO-3.4;if(libreA(x,z)&&!Z.some((q,j)=>Math.abs(q-z)<13&&hay(1,j,1))){al.push({x,z,h:13+rnd()*7});caja(x-.4,x+.4,z-.4,z+.4,1)}}
  if(al.length)mundo.add(arboles('alamos',al,.5,1));if(ZR.id===3){const p=[[1168,180],[1236,252],[1180,262],[1226,172],[1160,232]].filter(([x,z])=>libre||lejosP(x,z)>ANCHO+3).map(([x,z],i)=>[x,z,i%2?10:7.5]);losa(X[nx]+ANCHO+5,X[nx]+150,1240,1480,-.07,pasto,7);for(let x=X[nx]+72;x<X[nx]+140;x+=12)for(let z=1246;z<1476;z+=12)ar.push({x:x+rnd()*6,z:z+rnd()*6,h:10+rnd()*6});mundo.add(palmeras(p,1));p.forEach(([x,z])=>caja(x-.5,x+.5,z-.5,z+.5,1))}
  caminoPlaza();mallaEdif(ed);mundo.add(arboles('arb_platano',ar,1,noc?1.25:.88));
  if(post.length){mundo.add(varios(new THREE.CylinderGeometry(.07,.12,7.4,6).translate(0,3.7,0),new THREE.MeshBasicMaterial({color:new THREE.Color(0x2a3536).multiplyScalar(dia?2.4:1)}),post),varios(new THREE.BoxGeometry(2.6,.12,.3).translate(1.2,7.4,0),new THREE.MeshBasicMaterial({color:0x5b4a34}),post));
    if(!dia){mundo.add(luces(pt,[FA[1],FA[2],FA[3]],2.9));const c=quads(pt.map(([x,,z])=>({p:[[x-9,.03,z-9],[x+9,.03,z-9],[x+9,.03,z+9],[x-9,.03,z+9]]})),new THREE.MeshBasicMaterial({map:texHalo,color:new THREE.Color(FA[1],FA[2],FA[3]).multiplyScalar(.14),transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,side:2,polygonOffset:true,polygonOffsetFactor:-2}));c.renderOrder=1;suelo.add(c)}}
  // chapas con el nombre: una por calle en dos esquinas de cada cruce
  const chapa=t=>new THREE.MeshBasicMaterial({map:lienzo(512,96,(c,w,h)=>{c.fillStyle='#123a6b';c.fillRect(0,0,w,h);c.strokeStyle='#fff';c.lineWidth=5;c.strokeRect(6,6,w-12,h-12);c.fillStyle='#fff';c.textAlign='center';c.textBaseline='middle';c.font='700 62px "Barlow Condensed",sans-serif';c.fillText(t,w/2,h/2+4,w-36)}),color:new THREE.Color(1,1,1).multiplyScalar(noc?1.1:.95)}),pos=[],pl=(n,l)=>{const g=new THREE.PlaneGeometry(3.4,.64),m=varios(g,chapa(n),l.flatMap(e=>[0,PI].map(q=>({...e,x:e.x+Math.sin(e.r+q)*.05,z:e.z+Math.cos(e.r+q)*.05,r:e.r+q}))));m.userData.sinSombra=1;mundo.add(m)};
  const esq=(x,z)=>[[1,1],[-1,-1]].map(([a,b])=>[x+a*(ANCHO+.8),z+b*(ANCHO+.8),a,b]).filter(([u,v])=>(libre||lejosP(u,v)>ANCHO+.6)&&!pisa(u-1,u+1,v-1,v+1));
  const cruces=X.map(x=>Z.map((z,j)=>enPlaza(x,z)||!hayCruce(X.indexOf(x),j)?[]:esq(x,z)));
  // la chapa va de canto a su calle, así se lee de frente cuando venís por la otra
  {const CH={},su=(n,e)=>(CH[n]??=[]).push(e),cu=(h,k,q)=>hay(h,k,q)?q:hay(h,k,q-1)?q-1:CE?0:-1;
  X.forEach((x,i)=>Z.forEach((z,j)=>{for(const[u,v,a,b]of cruces[i][j]){const p=cu(0,i,b>0?j:j-1<0?0:j),q=cu(1,j,i);if(p>=0)su(nomR(0,i,p),{x:u,y:3.3,z:v+b*1.6,r:PI/2});if(q>=0)su(nomR(1,j,q),{x:u+a*1.6,y:4.05,z:v,r:0})}}));for(const n in CH)pl(n,CH[n])}
  mundo.add(varios(new THREE.CylinderGeometry(.06,.06,4.5,6).translate(0,2.25,0),new THREE.MeshBasicMaterial({color:tono(0x8d9496,pista.f+.1)}),cruces.flat(2).map(([x,z])=>({x,z}))));
  // ── corriendo: vallas en las bocacalles que no son parte de la vuelta
  if(!libre)X.forEach((x,i)=>Z.forEach((z,j)=>{if(enPlaza(x,z)||lejosP(x,z)>8)return;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const u=x+a*40,v=z+b*40;if(lejosP(u,v)<12||i+a<0||i+a>nx||j+b<0||j+b>nz||enPlaza(x+a*60,z+b*60)||!CE&&!hay(a?1:0,a?j:i,a?Math.min(i,i+a):Math.min(j,j+b))||pisa(u-1,u+1,v-1,v+1))continue;let d=ANCHO+3;while(lejosP(x+a*d,z+b*d)<ANCHO+2.4&&d<30)d+=1;if(lejosP(x+a*(d+7),z+b*(d+7))>18&&rnd()<.7)tx_.push([x+a*(d+7)-b*3.8,z+b*(d+7)+a*3.8,Math.atan2(-a,-b)+(rnd()-.5)*.1]);for(let q=-4;q<=4;q++)val.push({x:x+a*d+(b?q*2.1:0),z:z+b*d+(a?q*2.1:0),y:.5,r:b?0:PI/2,c:q%2?0xf4f1ea:0xd8301f})}}));
  if(val.length)mundo.add(varios(new THREE.BoxGeometry(2,1,.45),lam({}),val));
  if(!libre)flechasCurva();
  TAX=[];OBS=[];if(libre){const n=calidad?14:7;for(let k=0;k<n;k++){const h=k%2,i=h?Math.floor(rnd()*nx):Math.floor(rnd()*(nx+1)),j=h?Math.floor(rnd()*(nz+1)):Math.floor(rnd()*nz);if(!hay(h,h?j:i,h?i:j)||!h&&(CE?i===0&&(j===4||j===5):i===ZR.nt[0]&&ZR.nt.includes(j,1))){k--;continue}const s_=rnd()<.5?-1:1,t={i:h&&s_<0?i+1:i,j:!h&&s_<0?j+1:j,di:h?s_:0,dj:h?0:s_,on:true,taxi:1,v:9,s:0,d:0};t.h=Math.atan2(t.di,t.dj);t.x=X[t.i]+t.di*(35+rnd()*50)-t.dj*4.6;t.z=Z[t.j]+t.dj*(35+rnd()*50)+t.di*4.6;t.y=enReal(t.x,t.z);TAX.push(t);OBS.push(t)}hayCalle=(i,j,di,dj)=>{const a=i+di,b=j+dj;return a>=0&&a<=nx&&b>=0&&b<=nz&&hay(di?1:0,di?j:i,di?Math.min(i,a):Math.min(j,b))}}
  else tx_.forEach(([x,z,h],k)=>{if(k%2===0||calidad)TAX.push({x,z,h,y:enReal(x,z),quieto:1})});
  ponerTaxis();
  if(libre){const Q=ZO={tipo:'real',X,Z,cajas,hash:new Map(),esc:[],tapa:[],blo:[],muros:cajas.filter(c=>!c.chica)};cajas.forEach((c,i)=>{for(let a=Math.floor((c.x0-3)/20);a<=Math.floor((c.x1+3)/20);a++)for(let b=Math.floor((c.z0-3)/20);b<=Math.floor((c.z1+3)/20);b++){const k=a*1000+b;let l=Q.hash.get(k);if(!l)Q.hash.set(k,l=[]);l.push(i)}})}}
// el camino que corta por adentro de una plaza: baldosa y ligustrinas a los costados
function caminoPlaza(){if(!ATS.length)return;const cam=[],li=[],bz=(q,k,l)=>[q.P[k].x-q.T[k].z*l*(ANAT+q.boca[k]),.03,q.P[k].z+q.T[k].x*l*(ANAT+q.boca[k])],LA=[-1,-.5,0,.5,1];
  for(const q of ATS){for(let k=0;k<q.n;k++){if(soloPista(q.P[k].x,q.P[k].z)<ANCHO-ANAT-1&&soloPista(q.P[k+1].x,q.P[k+1].z)<ANCHO-ANAT-1)continue;const v=k*q.paso/5,w=(k+1)*q.paso/5;for(let e=0;e<4;e++){const a=LA[e],b=LA[e+1];cam.push({p:[bz(q,k,a),bz(q,k+1,a),bz(q,k+1,b),bz(q,k,b)],u:[a,v,a,w,b,w,b,v]})}}
    for(let k=2;k<q.n-1;k++)for(const l of[-1,1]){const d=l*(ANAT+q.boca[k]+.45),x=q.P[k].x-q.T[k].z*d,z=q.P[k].z+q.T[k].x*d;if(soloPista(x,z)>ANCHO+1.2)li.push({x,z,r:Math.atan2(q.T[k].x,q.T[k].z),sy:.9+rnd()*.2,c:[0x5f8a3e,0x567f38,0x6a9446][Math.floor(rnd()*3)]})}}
  // la baldosa termina justo donde empieza el asfalto
  const mc=new THREE.MeshBasicMaterial({map:TEX.vereda,color:tono(0xd8b48c,pista.f*1.05),side:2,polygonOffset:true,polygonOffsetFactor:-6,polygonOffsetUnits:-30}),mm=quads(cam,mc),po=mm.geometry.attributes.position,bo=new Float32Array(po.count);for(let k=0;k<po.count;k++)bo[k]=soloPista(po.getX(k),po.getZ(k))-ANCHO;mm.geometry.setAttribute('bo',new THREE.BufferAttribute(bo,1));
  mc.onBeforeCompile=q=>{q.vertexShader='attribute float bo;varying float vB;\\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\\nvB=bo;');q.fragmentShader='varying float vB;\\n'+q.fragmentShader.replace('#include <map_fragment>','if(vB<.15)discard;\\n#include <map_fragment>')};suelo.add(mm);
  if(li.length)mundo.add(varios(new THREE.BoxGeometry(.8,.85,2.3).translate(0,.42,0),lam({map:TEX.pasto}),li))}
// taxis mendocinos: negros, con techo, puertas de atrás y paragolpes amarillos
let TAX=[],taxM=[],hayAutos=false,hayCalle=()=>false;const hayCruce=(i,j)=>hayTramo(0,i,j)||hayTramo(0,i,j-1)||hayTramo(1,j,i)||hayTramo(1,j,i-1);const oT=new THREE.Object3D();
function ponerTaxis(){taxM=[];if(!TAX.length||!hayAutos)return;const g=new THREE.Group(),n=TAX.length,std=o=>new THREE.MeshStandardMaterial({side:2,roughness:.36,metalness:.35,envMap:AMB,envMapIntensity:1.2,...o}),pin=std({});
  pin.onBeforeCompile=q=>{q.vertexShader='varying vec3 vT;\\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\\nvT=position;');q.fragmentShader='varying vec3 vT;\\n'+q.fragmentShader.replace('#include <map_fragment>','{float am=max(step(.93,vT.y)*step(-1.75,vT.z)*step(vT.z,.95),max(step(-1.0,vT.z)*step(vT.z,-.18),step(1.75,abs(vT.z))*step(vT.y,.52)));diffuseColor.rgb=mix(vec3(.012,.013,.016),vec3(.86,.47,.015),am);}')};
  const pz=[['rapido_pintado_b',pin],['rapido_negro_b',matNegro],['rapido_vidrio_b',matVid],['rapido_cromo_b',matCromo],['rapido_faros_b',new THREE.MeshBasicMaterial({color:pista.m==='noche'?0xfff2d0:0xb8b8ae,side:2})],['rapido_stops_b',new THREE.MeshBasicMaterial({color:0xb01208,side:2})]];
  for(const[k,m]of pz)if(G[k])taxM.push([new THREE.InstancedMesh(G[k],m,n),0]);
  taxM.push([new THREE.InstancedMesh(new THREE.BoxGeometry(.5,.16,.2).translate(0,1.55,-.3),new THREE.MeshBasicMaterial({color:new THREE.Color(1.5,1.1,.2)}),n),0],[new THREE.InstancedMesh(new THREE.PlaneGeometry(3.3,6.2).rotateX(-PI/2).translate(0,.05,0),matSombra,n),0]);
  for(const[x,z]of[[1,1],[1,-1],[-1,1],[-1,-1]])taxM.push([new THREE.InstancedMesh(G.rueda_b,matRueda,n),1,x*.74,.325,z*1.276,x]);
  for(const[m]of taxM){m.frustumCulled=false;m.userData.quieto=1;g.add(m)}g.userData.quieto=1;g.userData.sinEspejo=1;mundo.add(g);verTaxis()}
function verTaxis(){TAX.forEach((t,i)=>{const s=Math.sin(t.h),c=Math.cos(t.h),pe=Math.atan(s*ZR.sx-c*ZR.sz);for(const[m,r,x,y,z,k]of taxM){oT.rotation.set(-pe,t.h,0,'YXZ');if(r){oT.position.set(t.x+c*x+s*z,t.y+y+pe*z,t.z-s*x+c*z);oT.scale.set(k*.96,.96,.96)}else{oT.position.set(t.x,t.y,t.z);oT.scale.set(1,1,1)}oT.updateMatrix();m.setMatrixAt(i,oT.matrix)}});for(const[m]of taxM)m.instanceMatrix.needsUpdate=true}
// en el paseo andan por la derecha, eligen calle en cada esquina y frenan si tienen algo adelante
function moverTaxis(dt){if(!ZO||!TAX.length)return;for(const t of TAX){const a=(RX[t.i+t.di]-t.x)*t.di+(RZ[t.j+t.dj]-t.z)*t.dj;
    if(!t.sig&&a<30){const o=[[t.di,t.dj],[t.di,t.dj],[-t.dj,t.di],[t.dj,-t.di]].filter(([u,v])=>hayCalle(t.i+t.di,t.j+t.dj,u,v));t.sig=o.length?o[Math.floor(Math.random()*o.length)]:[-t.di,-t.dj]}
    const g=t.sig&&(t.sig[0]!==t.di||t.sig[1]!==t.dj),der=g&&t.sig[0]===-t.dj&&t.sig[1]===t.di;
    if(t.sig&&a<(g?(der?10:2):0)){t.i+=t.di;t.j+=t.dj;[t.di,t.dj]=t.sig;t.sig=null}
    // apunta a su carril, unos metros más adelante
    const x=t.di?t.x+t.di*8:RX[t.i]-t.dj*4.6,z=t.dj?t.z+t.dj*8:RZ[t.j]+t.di*4.6,e=ang(Math.atan2(x-t.x,z-t.z)-t.h),s=Math.sin(t.h),c=Math.cos(t.h);let ob=Math.abs(e)>.25||g&&a<22?6.5:12;
    for(const o of[yo,...TAX])if(o!==t){const u=o.x-t.x,v=o.z-t.z,ad=u*s+v*c,la=Math.abs(-u*c+v*s);if(ad>0&&ad<13&&la<1.9&&(o===yo||Math.cos(o.h-t.h)>-.3))ob=Math.min(ob,Math.max(0,(ad-6.2)*1.6))}
    t.v+=clamp(ob-t.v,-14*dt,5*dt);t.h+=clamp(e*2.4,-1.5,1.5)*dt*Math.min(1,t.v/5);t.x+=Math.sin(t.h)*t.v*dt;t.z+=Math.cos(t.h)*t.v*dt;t.y=enReal(t.x,t.z)}verTaxis()}
// flechas luminosas del lado de afuera de cada curva: la luz corre hacia donde hay que doblar
function flechasCurva(){const L=[],pie=[],n=Math.round(6/ds),dob=k=>{const a=T[(k-n+N)%N],b=T[(k+n)%N];return Math.atan2(a.z*b.x-a.x*b.z,a.x*b.x+a.z*b.z)/(2*n*ds)},pas=Math.max(1,Math.round(2/ds)),lar=Math.round(5/ds)||1;
  for(let k=0;k<N;k+=lar){const c=dob(k);if(Math.abs(c)<1/70)continue;const l=c>0?1:-1,e=(i,f)=>{const q=((k+i)%N+N)%N,d=f*l*(ANCHO+.95);return[P[q].x-T[q].z*d,P[q].z+T[q].x*d]};
    // el lado de afuera es el más largo entre los dos bordes
    const g=f=>{const a=e(0,f),b=e(lar,f);return Math.hypot(a[0]-b[0],a[1]-b[1])},f=g(1)>g(-1)?1:-1,a=e(0,f),b=e(lar,f),w=Math.hypot(b[0]-a[0],b[1]-a[1]),m=[(a[0]+b[0])/2,(a[1]+b[1])/2];if(w<2||deAtajo(m[0],m[1])<ANAT+3||soloPista(m[0],m[1])<ANCHO+.4)continue;
    const h=(b[0]-a[0])/w,v=(b[1]-a[1])/w,q=w/2-.12,A=[m[0]-h*q,m[1]-v*q],B=[m[0]+h*q,m[1]+v*q];const y1=1/Math.abs(c)<34?3.7:2.15,an=y1>3?2.5:1.25;L.push({p:[[A[0],1.1,A[1]],[B[0],1.1,B[1]],[B[0],y1,B[1]],[A[0],y1,A[1]]],u:[0,0,w/an,0,w/an,1,0,1]});pie.push({x:m[0],z:m[1],r:Math.atan2(h,v)})}
  if(!L.length)return;const br=pista.m==='noche'?1.5:pista.m==='tarde'?1.25:1.05,mt=new THREE.ShaderMaterial({side:2,uniforms:{t:{value:0},br:{value:br}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform float t,br;varying vec2 u;void main(){float y=abs(u.y-.5)*2.,x=fract(u.x+y*.42),i=floor(u.x+y*.42),f=smoothstep(.16,.20,x)*smoothstep(.62,.58,x)*step(y,.86),l=.45+.75*pow(.5+.5*sin(6.2832*(t*1.5-(i+x)*.34)),3.);vec3 c=mix(vec3(.022,.024,.03),vec3(1.,.58,.03)*l*br,f);c=mix(c,vec3(.75,.12,.05)*br*.8,step(.93,y));gl_FragColor=vec4(c,1.);}'}),me=quads(L,mt);me.onBeforeRender=()=>{mt.uniforms.t.value=performance.now()/1000%600};me.userData.sinSombra=1;mundo.add(me,varios(new THREE.BoxGeometry(.12,1.3,3.6).translate(0,.55,0),new THREE.MeshBasicMaterial({color:tono(0x3a3f44,1)}),pie))}
// ── monumentos de las plazas (herramientas/plazas.py), con su fuente
function azulejos(){Object.assign(ESCALA,{azulejo:1.3});LUZ_.azulejo=1.18;MAT_['#f4f3ee']='azulejo'; TEX.m_azulejo=lienzo(256,256,(c,w)=>{const q=w/2;c.fillStyle='#ece9df';c.fillRect(0,0,w,w);for(const x of[0,1])for(const y of[0,1]){c.save();c.translate((x+.5)*q,(y+.5)*q);c.strokeStyle='#22408f';c.lineWidth=7;c.strokeRect(-q/2+3,-q/2+3,q-6,q-6);for(let k=0;k<8;k++){c.rotate(PI/4);c.fillStyle=k%2?'#2f56b0':'#c08a2e';c.beginPath();c.moveTo(0,-8);c.lineTo(13,-30);c.lineTo(0,-47);c.lineTo(-13,-30);c.fill()}c.fillStyle='#a8382a';c.beginPath();c.arc(0,0,11,0,7);c.fill();c.restore()}});TEX.m_azulejo.wrapS=TEX.m_azulejo.wrapT=THREE.RepeatWrapping;}
// agua: cada gota sale con su velocidad y cae sola; un dibujo por plaza
function chorros(L){let n=0;for(const e of L)n+=e.n;const po=new Float32Array(n*3),v=new Float32Array(n*3),f=new Float32Array(n*3);let k=0;
  for(const e of L)for(let i=0;i<e.n;i++,k++){const j=e.j??.05,vy=e.v[1]*(1-j+rnd()*j*1.3);po.set(e.o,k*3);v.set([e.v[0]*(1-j+rnd()*2*j)+(rnd()-.5)*(e.a??.35),vy,e.v[2]*(1-j+rnd()*2*j)+(rnd()-.5)*(e.a??.35)],k*3);f.set([rnd(),(vy+Math.sqrt(vy*vy+19.6*(e.h||0)))/9.8,(e.s||.2)*(.7+rnd()*.7)],k*3)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(po,3));g.setAttribute('v',new THREE.BufferAttribute(v,3));g.setAttribute('f',new THREE.BufferAttribute(f,3));
  const c=pista.m==='noche'?[.62,.72,.86]:pista.m==='tarde'?[1,.82,.66]:[.93,.97,1],m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:{value:0},al:{value:400},c:{value:new THREE.Vector3(...c)}},vertexShader:'attribute vec3 v,f;uniform float t,al;varying float a;void main(){float q=fract(f.x+t/f.y)*f.y;vec3 p=position+v*q;p.y-=4.9*q*q;vec4 e=modelViewMatrix*vec4(p,1.);a=exp(e.z*.007)*(.35+.65*smoothstep(0.,.12,q));gl_Position=projectionMatrix*e;gl_PointSize=clamp(f.z*(1.+q*.9)*al/-e.z,1.,46.);}',fragmentShader:'uniform vec3 c;varying float a;void main(){float d=length(gl_PointCoord-.5);if(d>.5)discard;gl_FragColor=vec4(c,a*.30*smoothstep(.5,.05,d));}'});
  const p=new THREE.Points(g,m);p.frustumCulled=false;p.renderOrder=3;p.onBeforeRender=(r,_,cam)=>{m.uniforms.t.value=performance.now()/1000%3600;const T_=r.getRenderTarget();m.uniforms.al.value=(T_?T_.height:r.domElement.height)*cam.projectionMatrix.elements[5]*.5};return p}
// palmeras: tronco y corona de hojas arqueadas; cada una [x, z, alto]
function palmeras(l,e){const g=new THREE.BufferGeometry(),p=[],c=[],f=pista.m==='noche'?[.10,.13,.10]:pista.m==='tarde'?[.42,.30,.13]:[.24,.36,.13],n=26,t=pista.m==='noche'?[.09,.08,.07]:pista.m==='tarde'?[.42,.27,.17]:[.36,.29,.21];
  for(const[X,Z,H]of l){for(let k=0;k<10;k++){const a=k/10*2*PI,b=(k+1)/10*2*PI,h=[[0,.50],[.8,.38],[H-.6,.33],[H,.52]];for(let i=0;i<3;i++){const[ya,ra]=h[i],[yb,rb]=h[i+1],v=(u,y,r)=>[X+Math.cos(u)*r*e,y,Z+Math.sin(u)*r*e],s=.62+.38*Math.max(0,Math.cos(a-2.2));for(const q of[v(a,ya,ra),v(b,ya,ra),v(b,yb,rb),v(a,ya,ra),v(b,yb,rb),v(a,yb,rb)]){p.push(...q);c.push(...t.map(w=>w*s))}}}
    for(let k=0;k<n;k++){const a=k*2.39996,el=.95-1.55*(k/n),R=(3.1+.5*Math.sin(k*3))*e,ca=Math.cos(a),sa=Math.sin(a),P_=u=>[X+ca*R*u*Math.cos(el*.55),H+R*(Math.sin(el)*u-.62*u*u*(1.15-el*.4)),Z+sa*R*u*Math.cos(el*.55)],m=5,s=.72+.5*(k%5)/5,an=u=>.62*Math.sin(PI*Math.min(1,.18+u*.86))*e;for(let i=0;i<m;i++){const A=P_(i/m),B=P_((i+1)/m),wa=an(i/m),wb=an((i+1)/m);for(const l_ of[-1,1]){const L=(q,w)=>[q[0]-sa*w*l_,q[1]-w*.55,q[2]+ca*w*l_];[A,B,L(B,wb),A,L(B,wb),L(A,wa)].forEach((q,z)=>{p.push(...q);const w=s*(z===0||z===1||z===3?1.25:.62);c.push(...f.map(v=>v*w))})}}}}
  g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(new Array(p.length).fill(0),3));return new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,side:2}))}
// el Canal Maure, del lado norte del parque
function canalMaure(caja){const[a,b,c,d]=ZR.canal,O=obra(0),h='#b3b1a8';for(const z of[c,d])O.caja((a+b)/2,-1,z,b-a,1.75,.5,h);const g=O.fin(),w=new THREE.Mesh(new THREE.PlaneGeometry(b-a,d-c-.4).rotateX(-PI/2).translate((a+b)/2,.12,(c+d)/2),new THREE.MeshBasicMaterial({color:new THREE.Color(...(pista.m==='noche'?[.012,.030,.045]:pista.m==='tarde'?[.13,.09,.07]:[.10,.13,.12]))}));g.add(w);mundo.add(g);caja(a-1,b+1,c-.4,d+.4)}
// el río Mendoza: barrancas, lecho de piedra con los brazos de agua, el puente de hierro de 1898, el nuevo que le hacen al lado y los del Acceso Sur
function rioMendoza(caja,basico,losa,arbol,libre){const[a,b]=ZR.rio,XA=-700,XB=RX.at(-1)+706,Y=-7.4,SM=RX[6],m=(a+b)/2,cr=[0,SM],zt=RZ[1]-ANCHO-1;
  losa(XA,XB,-700,a,-.12,basico(TEX.pasto,0x9a8a62),9);losa(XA,XB,b,zt+.5,-.12,basico(TEX.pasto,0x93a06a),8);
  texLecho();
  losa(XA,XB,a+9,b-9,Y,basico(TEX.lecho,0xb9b0aa),13);{const q=[];for(let k=0;k<46;k++){const x=lerp(-160,RX.at(-1)+200,rnd()),z=lerp(a+22,b-22,rnd()),l=18+rnd()*46,w=3+rnd()*7,n=12,p=t=>[x+Math.cos(t)*l*(1+.12*Math.sin(t*3+k)),Y+.03,z+Math.sin(t)*w*(1+.18*Math.cos(t*2+k))];for(let i=0;i<n;i++){const t=i/n*2*PI,u=(i+1)/n*2*PI;q.push({p:[[x,Y+.03,z],p(t),p(u),[x,Y+.03,z]],u:[.5,.5,.5+Math.cos(t)*l/18,.5+Math.sin(t)*w/18,.5+Math.cos(u)*l/18,.5+Math.sin(u)*w/18,.5,.5]})}}suelo.add(quads(q,basico(TEX.tierra,0xa39a90)))}
  // barrancas: tierra que baja en escalones irregulares
  {const L=[],p=16,on=(x,s)=>3.4*Math.sin(x*.043+s)+2.6*Math.sin(x*.117+s*2.3)+1.5*Math.sin(x*.31+s);for(const[z0,s]of[[a,1],[b,-1]])for(let x=XA;x<XB;x+=p){const F_=(u,k)=>[u,[-.12,-3.6,Y-.1][k],z0+s*[0,5.4+on(u,s)*.42,13+on(u,s+4)][k]];for(let k=0;k<2;k++)L.push({p:[F_(x,k),F_(x+p,k),F_(x+p,k+1),F_(x,k+1)],u:[x/11,k*.62,(x+p)/11,k*.62,(x+p)/11,(k+1)*.62,x/11,(k+1)*.62]})}suelo.add(quads(L,new THREE.MeshBasicMaterial({map:TEX.tierra,color:tono(0xa39a92,pista.f*.92),side:2})))}
  // los brazos del río: color marrón grisáceo, corren hacia el este
  {const W=[],H=[],br=[[.25,24,.0093,1.1,7],[.52,34,.0071,3.2,11.5],[.78,20,.0112,5.0,5]],
    ej=(x,[f,am,k,s])=>a+(b-a)*f+am*Math.sin(x*k+s)+am*.45*Math.sin(x*k*2.7+s*3),an=(x,[,,,s,w])=>w*(.62+.38*Math.sin(x*.019+s*5));for(const r of br)for(let x=XA;x<XB;x+=12){const f=(L,y,e)=>{const c=ej(x,r),d=ej(x+12,r),w=an(x,r)+e,v=an(x+12,r)+e;L.push({p:[[x,y,c-w],[x+12,y,d-v],[x+12,y,d+v],[x,y,c+w]],u:[x/38,0,(x+12)/38,0,(x+12)/38,1,x/38,1]})};f(H,Y+.05,2.6);f(W,Y+.12,0)}
    suelo.add(quads(H,basico(TEX.lecho,0x86796c)));const C_=pista.m==='noche'?[[.006,.010,.014],[.030,.045,.070]]:pista.m==='tarde'?[[.085,.062,.045],[.62,.36,.22]]:[[.150,.140,.110],[.46,.58,.68]],ma=new THREE.ShaderMaterial({side:2,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-4,uniforms:{t:{value:0},f:{value:NIEBLA},ca:{value:new V(...C_[0])},cb:{value:new V(...C_[1])},d:uDens},vertexShader:'varying vec3 w;varying vec2 u;varying float z;void main(){u=uv;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;vec4 m=viewMatrix*p;z=-m.z;gl_Position=projectionMatrix*m;}',fragmentShader:`varying vec3 w;varying vec2 u;varying float z;uniform vec3 f,ca,cb;uniform float t,d;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),q=fract(p);q=q*q*(3.-2.*q);return mix(mix(h(i),h(i+vec2(1.,0.)),q.x),mix(h(i+vec2(0.,1.)),h(i+1.),q.x),q.y);}
   float ol(vec2 p){return n(p*vec2(.35,1.1)+vec2(t*1.5,0.))*.6+n(p*vec2(1.1,2.9)+vec2(t*2.6,3.))*.4;}
   void main(){vec2 p=w.xz;float le=exp(-z*.012),a=ol(p),b=ol(p+vec2(.25,0.)),c=ol(p+vec2(0.,.25));vec3 N=normalize(vec3((a-b)*1.6*le,1.,(a-c)*1.6*le)),v=normalize(cameraPosition-w);float fr=pow(1.-max(dot(N,v),0.),3.);vec3 k=mix(ca*(.75+.6*a),cb,.16+.80*fr);float bo=min(u.y,1.-u.y);float es=smoothstep(.60,.78,a+.55*smoothstep(.16,.0,bo));k=mix(k,cb*1.25+.04,es*.45*le);k=mix(k,f,1.-exp(-pow(z*d,2.)));gl_FragColor=vec4(k,1.);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   }`}),me=quads(W,ma);me.onBeforeRender=()=>{ma.uniforms.t.value=performance.now()/1000%3600};suelo.add(me);
    const pi=[],mt=[],lejosR=x=>!libre&&lejosP(x,m)>260;for(let k=0;k<(calidad?260:130);k++){const x=lerp(-120,XB-600,rnd()),z=lerp(a+15,b-15,rnd()),e=.35+rnd()**3*1.5;if(lejosR(x)||br.some(r=>Math.abs(z-ej(x,r))<an(x,r)))continue;pi.push({x,z,y:Y+e*.18,r:rnd()*6,sx:e*(1+rnd()*.5),sy:e*.62,sz:e,c:[0xb8a894,0x9a8c80,0xc4a48c,0x867c74][Math.floor(rnd()*4)]})}
    for(let k=0;k<(calidad?420:200);k++){const s=rnd()<.5,x=lerp(-100,XB-620,rnd()),z=s?a-1-rnd()*6:b+1+rnd()*6;if(lejosR(x)||cr.some(c=>Math.abs(x-c)<ANCHO+3)||Math.abs(x-SM-30)<11)continue;mt.push({x,z,h:1.3+rnd()*2.1})}
    if(pi.length)mundo.add(varios(new THREE.IcosahedronGeometry(1,1),lam({}),pi));if(mt.length)mundo.add(arboles('arb_olivo',mt,1.5,1))}
  // la costanera: césped, plátanos y un sendero
  {const g=calidad?21:28,q=[];for(let x=-90;x<RX.at(-1)+90;x+=g)for(let z=b+14;z<zt-12;z+=g){const u=x+(rnd()-.5)*10,v=z+(rnd()-.5)*9;if(cr.some(c=>Math.abs(u-c)<ANCHO+9)||Math.abs(v-(b+zt)/2)<6||!libre&&lejosP(u,v)>130||rnd()<.18)continue;arbol(u,v,8+rnd()*6)}for(let x=-90;x<RX.at(-1)+90;x+=40)if(!cr.some(c=>x+40>c-ANCHO&&x<c+ANCHO)){const z=(b+zt)/2;q.push({p:[[x,-.05,z-2.4],[x+40,-.05,z-2.4],[x+40,-.05,z+2.4],[x,-.05,z+2.4]],u:[0,0,7,0,7,.8,0,.8]})}suelo.add(quads(q,basico(TEX.vereda,0xcbbfae)))}
  // ── puentes: un tramo modelado y repetido
  const G='#4f5f66',G2='#7c898b',A='#c08a2a',Y_='#e8be1c',PI_='#a08f7a',HO='#b9b6ae',H2='#a3a097',L=50,n=Math.round((b-a)/L);for(const c of[G,G2,A,Y_])MAT_[c]='lisa';for(const c of[HO,H2])MAT_[c]??='revoque';
  const barra=(O,p,q,w,h,c)=>{const d=new V(q[0]-p[0],q[1]-p[1],q[2]-p[2]).normalize(),u=Math.abs(d.x)<.5&&Math.abs(d.y)>.02?new V(1,0,0):new V(0,1,0),v=new V().crossVectors(d,u).normalize();u.multiplyScalar(w/2);v.multiplyScalar(h/2);const e=(r,s,t)=>[r[0]+u.x*s+v.x*t,r[1]+u.y*s+v.y*t,r[2]+u.z*s+v.z*t];for(const[s,t,S_,T_]of[[-1,-1,1,-1],[1,-1,1,1],[1,1,-1,1],[-1,1,-1,-1]]){const N_=new V().addScaledVector(u,s+S_).addScaledVector(v,t+T_).normalize();O.cara(e(p,s,t),e(q,s,t),e(q,S_,T_),e(p,S_,T_),[N_.x,N_.y,N_.z],c)}},
   repetir=(O,x,z=0)=>{const g=O.fin();for(let k=0;k<n;k++){const e=k?g.clone():g;e.position.set(x,0,a+L*(k+.5));e.rotation.set(ZR.sz,0,ZR.sx);mundo.add(e)}},
   pila=(O,z,w,c)=>O.caja(0,Y-2,z,w,-Y+.6,2.2,c,{t:[.97,.8]});
  if(libre||lejosP(SM,m)<500){// reticulado de hierro: montantes gris azulado, tensores y barandas amarillas
    const O=obra(0),X_=10.3,H=7.2,p=L/8,z=k=>-L/2+p*k;O.caja(0,-1.05,0,2*X_+.5,.9,L,H2);pila(O,-L/2+1.1,24,PI_);
    for(const e of[-1,1]){const x=e*X_;O.caja(x,H-.3,0,.55,.55,L-2*p+.5,G).caja(x,-1.0,0,.5,.75,L,G);for(let k=1;k<8;k++)O.caja(x,-.4,z(k),.36,H+.2,.42,G).caja(x-e*.24,1.5,z(k),.06,.9,.6,G2);for(const s of[-1,1]){barra(O,[x,-.2,s*L/2],[x,H,s*(L/2-p)],.55,.6,G2);for(let k=1;k<4;k++)barra(O,[x-e*.1,H-.2,s*(L/2-p*k)],[x-e*.1,-.1,s*(L/2-p*(k+1))],.10,.24,A);barra(O,[x+e*.1,H-.2,0],[x+e*.1,-.1,s*p],.08,.16,A)}
      for(const y of[.42,.86])O.caja(e*9.6,y,0,.14,.26,L,Y_);for(let k=0;k<8;k++)O.caja(e*9.75,-.2,z(k)+.3,.14,1.3,.2,G)}
    for(let k=1;k<8;k++){O.caja(0,H-.25,z(k),2*X_,.32,.32,G);if(k<7)for(const s of[-1,1])barra(O,[s*X_,H+.05,z(k)],[-s*X_,H+.05,z(k+1)],.10,.22,A)}for(const s of[-1,1]){O.caja(0,H-.9,s*(L/2-p),2*X_,.95,.25,G2);for(let k=-4;k<4;k++)barra(O,[k*2.5,H-.9,s*(L/2-p+.1)],[(k+1)*2.5,H,s*(L/2-p+.1)],.1,.16,A)}
    repetir(O,SM);
    // el puente nuevo, todavía en obra: vigas y losa de hormigón al lado
    const Q=obra(0);Q.caja(0,-.1,0,16,.55,L,HO);for(let k=-2;k<3;k++)Q.caja(k*3.1,-1.5,0,.65,1.4,L-.3,H2);for(const e of[-1,1])Q.caja(e*7.75,.45,0,.42,.95,L,HO,{t:[.55,1]});Q.caja(0,-2.6,-L/2+.9,15.4,1.1,1.7,H2);for(const e of[-5.4,0,5.4])Q.tubo(e,Y-1,-L/2+.9,.72,-Y-1.5,HO,{n:12});repetir(Q,SM+31);
    const T=obra(0);for(const z_ of[a-1.5,b+1.5]){T.caja(0,-3,z_-m,16.4,3.4,3,HO);for(let k=-3;k<=3;k++)T.caja(k*2.2,.4,z_-m,2.1,.95,.4,k%2?'#d8301f':'#f4f1ea')}const t=T.fin();t.position.set(SM+31,0,m);t.rotation.set(ZR.sz,0,ZR.sx);mundo.add(t);
    const c=letrero(6.4,1.7,0,0,0,(c,w,h)=>{c.fillStyle='#f2a51c';c.fillRect(0,0,w,h);c.strokeStyle='#1b1b1b';c.lineWidth=h*.05;c.strokeRect(h*.06,h*.06,w-h*.12,h*.88);c.fillStyle='#1b1b1b';c.textAlign='center';c.textBaseline='middle';c.font=`700 ${h*.34}px "Barlow Condensed",sans-serif`;c.fillText('NUEVO PUENTE',w/2,h*.33,w*.86);c.fillText('LUJÁN – PERDRIEL',w/2,h*.69,w*.86)});for(const[z_,g]of[[b+9,0],[a-9,PI]]){const e=c.clone();e.position.set(SM+24,2.6,z_);e.rotation.y=g+PI*0;mundo.add(e);const e2=c.clone();e2.position.set(SM+24,2.6,z_+(g?-.12:.12)*-1);e2.rotation.y=g+PI;mundo.add(e2)}}
  if(libre||lejosP(0,m)<500){const O=obra(0);O.caja(0,-1.05,0,20.4,.9,L,H2);for(let k=-3;k<4;k++)O.caja(k*2.9,-2.2,0,.6,1.3,L-.3,H2);for(const e of[-1,1])O.caja(e*9.75,-.15,0,.5,1.05,L,HO,{t:[.55,1]}).caja(e*9.75,1.25,0,.12,.14,L,G2).caja(e*9.75,.8,0,.1,.5,.1,G2);O.caja(0,-3.2,-L/2+.9,19,1.1,1.8,H2);for(const e of[-7,0,7])O.tubo(e,Y-1,-L/2+.9,.85,-Y-2,HO,{n:12});repetir(O,0);
    const Q=obra(0);Q.caja(0,-.95,0,12,.9,L,HO);for(const e of[-1,1])Q.caja(e*5.75,-.1,0,.45,1.0,L,HO,{t:[.55,1]});Q.caja(0,-3.0,-L/2+.9,11,2,1.8,H2);for(const e of[-3.6,3.6])Q.tubo(e,Y-1,-L/2+.9,.85,-Y-2,HO,{n:12});repetir(Q,-23)}
  // nadie se cae al río: se pasa sólo por los puentes
  {const w=ANCHO+.35,xs=[-60,-w,w,SM-w,SM+w,RX.at(-1)+60];for(let k=0;k<6;k+=2)caja(xs[k],xs[k+1],a-1.5,b+1.5)}}
function monumento(n,cx,cz,caja){if(n==='Pescarmona'||n==='Ferri')return{mx:cx,mz:cz,mo:()=>false};if(ZR.id===6)return plazaGuaymallen(n,cx,cz,caja);if(!MAT_['#f4f3ee'])azulejos();const dx={'San Martín':-1,'España':-1,'Italia':1,'Chile':1,'Independencia':-1,'Godoy Cruz':1,'12 de Febrero':1,'Gral. San Martín':1}[n],dz={'San Martín':1,'España':-1,'Italia':-1,'Chile':1,'Independencia':1,'Godoy Cruz':-1,'12 de Febrero':-1,'Gral. San Martín':-1}[n],gr=n==='Independencia',ap={'San Martín':[0,-1],'España':[1,0],'Italia':[0,1],'Chile':[-1,0],'Independencia':[1,0],'Godoy Cruz':[0,1],'12 de Febrero':[0,1],'Gral. San Martín':[0,1]}[n],kx=cx+dx*(gr?124:60),kz=cz+dz*(gr?125:60),la=gr?300:165;{const f=gr?0:n==='Gral. San Martín'?15:22;cx+=dx*f;cz+=dz*f}const gi={'San Martín':-PI/2,'España':-PI*.75,'Italia':PI*.75,'Chile':PI/4,'Independencia':PI/2,'Godoy Cruz':PI*.75,'12 de Febrero':PI*.75,'Gral. San Martín':PI*.75}[n],O=obra(gi),co=Math.cos(gi),si=Math.sin(gi),W=(x,z)=>[cx+x*co+z*si,cz-x*si+z*co],ex=[],ch=[],verdes=[],q_=calidad?1:.5,
   bloque=(x,z,w,d)=>{if(Math.abs(co*si)>.1){const i=Math.ceil(w/2.2),j=Math.ceil(d/2.2);for(let p=0;p<i;p++)for(let q=0;q<j;q++){if(p&&q&&p<i-1&&q<j-1)continue;const[u,v]=W(x-w/2+(p+.5)*w/i,z-d/2+(q+.5)*d/j);caja(u-1.2,u+1.2,v-1.2,v+1.2)}return}const[u,v]=W(x,z),a=(Math.abs(co)*w+Math.abs(si)*d)/2,b=(Math.abs(si)*w+Math.abs(co)*d)/2;caja(u-a,u+a,v-b,v+b)},lu=pista.f+.12,B=(c,o={})=>new THREE.MeshBasicMaterial({color:tono(c,lu),side:2,...o}),cl=(c,k)=>new THREE.Color(c).multiplyScalar(k),tra='#ece2cc',gra='#a59c8c',
   ch_=(x,y,z,vx,vy,vz,n_,o={})=>ch.push({o:[x,y,z],v:[vx,vy,vz],n:Math.max(4,Math.round(n_*q_)),...o}),mas=[],carte=(w,h,x,y,z,f)=>{const m=letrero(w,h,x,y,z,f);mas.push(m);return m},agua_=g=>mas.push(new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:new THREE.Color(...(pista.m==='noche'?[.012,.035,.055]:pista.m==='tarde'?[.10,.085,.085]:[.045,.16,.20])),side:2}))),
   mata=(x,z,r,c)=>{const[u,v]=W(x,z);verdes.push({x:u,z:v,y:.45,r:rnd()*6,sx:r,sy:r*.85,sz:r,c})};
  if(n==='San Martín'){// a caballo sobre la roca, mirando a la cordillera
    O.tubo(0,-1,0,9.6,1.38,'#b39378',{n:40,techo:'#6d8a48'});modelo(O,'p_roca',undefined,0,.2,0,1.05,0,cl(0xcdae90,.92));modelo(O,'p_jinete',undefined,0,6.50,.1,1.85,0,cl(0x574b3c,1.2));
    for(const[x,y,w,h,z]of[[0,1.5,1.7,1.1,-3.95],[-1.2,3.6,.9,.7,-3.12],[1.1,3.9,.8,.55,-3.12]])O.caja(x,y,z,w,h,.3,'#4a3d33');
    for(let k=0;k<26;k++){const a=k/26*2*PI+rnd()*.1,r=7+rnd()*1.5;if(Math.abs(Math.sin(a/2))>.985)continue;mata(Math.sin(a)*r,-Math.cos(a)*r,.55+rnd()*.5,k%3===0?0xb23a2e:k%3===1?0x55803a:0x47702f)}bloque(0,0,13,13)}
  if(n==='España'){// estanque escalonado de mayólicas, tres copas y el mural con el monumento atrás
    const H='#f4f3ee',p=[[-2.2,-13],[2.2,-13],[2.2,-12],[3.2,-12],[3.2,-11],[4.2,-11],[4.2,3],[3.2,3],[3.2,4],[-3.2,4],[-3.2,3],[-4.2,3],[-4.2,-11],[-3.2,-11],[-3.2,-12],[-2.2,-12]];
    p.forEach((a,i)=>{const b=p[(i+1)%p.length],h=a[1]===b[1],w=Math.abs(b[0]-a[0])+(h?.5:0),d=Math.abs(b[1]-a[1])+(h?0:.5);O.caja((a[0]+b[0])/2,-.6,(a[1]+b[1])/2,h?w:.5,1.28,h?.5:d,H,{techo:'#2d4f9e'})});
    {const s=new THREE.Shape(p.map(([x,z])=>new THREE.Vector2(x,-z)));agua_(new THREE.ShapeGeometry(s).rotateX(-PI/2).translate(0,.42,0))}
    for(const[z,h]of[[-8.5,1.5],[-4.5,2.2],[-.5,1.5]]){O.tubo(0,0,z,.38,h,H,{n:12}).tubo(0,h,z,1.15,.5,H,{n:20,techo:'#6fb0c0'});for(let k=0;k<14;k++){const a=k/14*2*PI;ch_(Math.sin(a)*.9,h+.5,z+Math.cos(a)*.9,Math.sin(a)*.9,1.1,Math.cos(a)*.9,9,{h:h,a:.1,s:.13})}ch_(0,h+.5,z,0,4.2,0,50,{s:.16})}
    O.caja(0,-1,9.2,20.6,1.45,1.6,'#a9713f'.length?'#b86f52':0).caja(0,.4,9.4,20,2.15,.7,H,{techo:'#2d4f9e'});for(const e of[-1,1])O.caja(e*9.6,-.6,9.1,1.5,3.35,1.3,H,{techo:'#2d4f9e'});
    const esc=[['#e6b86a','#8a5a34','#5a3524'],['#9cc3cf','#6f8d5a','#7a3b2a'],['#efd79a','#a8793f','#3f4f7a'],['#b7d0c0','#5f7f55','#8a4a30'],['#e8c08a','#7d8f50','#4a3a5a']];
    esc.forEach(([a,b,d],k)=>carte(k===2?4.6:2.7,1.55,[-7.2,-4.0,0,4.0,7.2][k],1.5,9.02,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,a);g.addColorStop(1,'#f3e6c4');c.fillStyle=g;c.fillRect(0,0,w,h);c.fillStyle=b;c.beginPath();c.moveTo(0,h);for(let x=0;x<=w;x+=w/24)c.lineTo(x,h*(.62-.12*Math.sin(x/w*7+k)-.05*Math.sin(x/w*19)));c.lineTo(w,h);c.fill();if(k%2===0){c.fillStyle='#f6f0dc';c.fillRect(w*.62,h*.34,w*.16,h*.3);c.fillStyle='#a5482e';c.beginPath();c.moveTo(w*.60,h*.35);c.lineTo(w*.70,h*.20);c.lineTo(w*.80,h*.35);c.fill()}for(let i=0;i<(k===2?11:6);i++){const x=w*(.08+.84*i/(k===2?10:5)),e=h*(.30+.05*Math.sin(i*2.7));c.fillStyle=[d,'#8c2f26','#2f4a7c','#d9cdb0'][i%4];c.beginPath();c.ellipse(x,h*.80,e*.20,e*.52,0,0,7);c.fill();c.fillStyle='#c98f63';c.beginPath();c.arc(x,h*.80-e*.62,e*.13,0,7);c.fill()}c.strokeStyle='rgba(60,50,40,.28)';c.lineWidth=2;for(let x=0;x<w;x+=h/5){c.beginPath();c.moveTo(x,0);c.lineTo(x,h);c.stroke()}for(let y=0;y<h;y+=h/5){c.beginPath();c.moveTo(0,y);c.lineTo(w,y);c.stroke()}c.strokeStyle='#24459a';c.lineWidth=h*.07;c.strokeRect(h*.035,h*.035,w-h*.07,h-h*.07)}));
    O.caja(0,-1,12,5.4,3.6,3.4,tra);modelo(O,'p_espana',undefined,0,2.6,12,1.3,0,cl(0xe9e2d4,1.5));ex.push([0,11,12,6]);bloque(0,-4.5,9,18);bloque(0,10.6,21,5)}
  if(n==='Italia'){// Roma de bronce, los dos hombres de mármol y los relieves de los inmigrantes
    for(let i=0;i<4;i++){O.caja(0,-1,3,17-i*1.4,1.3+i*.3,8.6-i*1.2,gra).caja(0,-1,1.2,9.4-i*.9,1.3+i*.3,8.4-i*1.2,gra)}
    O.caja(0,1.2,4,12,1.7,2.4,tra).caja(0,1.2,3.4,6.6,1.7,3.6,tra).caja(0,1.2,1.5,3,1.5,1,tra,{t:[1,.5]});for(const e of[-1,1]){O.caja(e*4.5,2.9,4.3,3.9,1.95,1.7,tra).caja(e*4.5,4.8,4.2,4.1,.22,2.1,'#e6dfd0');modelo(O,'p_relieves',e<0?1:0,e*4.5,2.93,3.36,1.06,0,cl(0x7a6450,1.7));O.caja(e*4.5,1.6,2.78,1.1,1,.06,'#6f8a8c').caja(e*2.0,2.9,2.7,1.5,.22,1.6,'#e6dfd0');O.caja(e*2.0,2.9,4.5,1.7,3.1,1.2,tra).caja(e*1.05,2.9,5,.9,5.5,1.1,tra);modelo(O,'p_italianos',e<0?1:0,e*2.0,3.12,2.75,1.78,0,cl(0xe9e2d4,1.45))}
    O.caja(0,2.9,3.1,2.3,2.9,2.3,tra).caja(0,5.8,3.1,2.5,.25,2.5,'#e6dfd0').caja(0,2.9,5,1.6,6.2,1.1,tra);modelo(O,'p_roma',undefined,0,6.05,3,1.85,0,cl(0x5c4d40,1.5));
    carte(1.8,2.5,0,4.4,1.92,(c,w,h)=>{c.fillStyle='#dcd2be';c.fillRect(0,0,w,h);c.strokeStyle='#a3957d';for(let k=0;k<15;k++){const a=-PI+PI*(k+.5)/15;c.lineWidth=w*.022;c.beginPath();c.moveTo(w/2,h*.66);c.lineTo(w/2+Math.cos(a)*w*.8,h*.66+Math.sin(a)*w*1.1);c.stroke()}for(const x of[.32,.68]){c.fillStyle='#c4b79e';c.beginPath();c.arc(w*x,h*.82,w*.15,0,7);c.fill();c.lineWidth=w*.02;c.stroke()}c.lineWidth=w*.04;c.strokeRect(0,0,w,h)});
    O.caja(0,-1,-7,14.4,1.25,4.6,gra);for(const[x,z,w,d]of[[0,-9.2,14,.4],[0,-4.8,14,.4],[-6.8,-7,.4,4.4],[6.8,-7,.4,4.4]])O.caja(x,0,z,w,.8,d,'#f4f3ee',{techo:'#2d4f9e'});agua_(new THREE.PlaneGeometry(13.2,4).rotateX(-PI/2).translate(0,.58,-7));for(let k=-5;k<=5;k++)ch_(k*1.15,.6,-7,0,4.6-Math.abs(k)*.32,0,46,{s:.15,a:.3});ex.push([0,4,10,6]);bloque(0,3,15,8);bloque(0,-7,14.4,5)}
  if(n==='Chile'){// fuente redonda con la guarda azul y roja, y los dos próceres
    O.tubo(0,-1,0,6.2,1.5,gra,{n:40,techo:'#8c816e'});agua_(new THREE.CircleGeometry(5.8,40).rotateX(-PI/2).translate(0,.52,0));agua_(new THREE.CircleGeometry(3.2,32).rotateX(-PI/2).translate(0,1.72,0));
    const tx=lienzo(1024,256,(c,w,h)=>{c.fillStyle='#ece6d6';c.fillRect(0,0,w,h);const z=(y,col,f)=>{c.strokeStyle=col;c.lineWidth=h*.10;c.lineJoin='miter';c.beginPath();for(let k=0;k<=4;k++){const x=k*w/4;[[0,0],[.18,0],[.32,1],[.68,1],[.82,0],[1,0]].forEach(([a,b],i)=>{const u=x+a*w/4-(f?w/8:0),v=y+b*h*.36;k||i?c.lineTo(u,v):c.moveTo(u,v)})}c.stroke()};z(h*.32,'#22397f',0);z(h*.32,'#c23a2c',1);c.fillStyle='#22397f';c.fillRect(0,0,w,h*.07);c.fillStyle='#c23a2c';c.fillRect(0,h*.93,w,h*.07);for(let k=0;k<2;k++){const x=w*(.125+.5*k),y=h*.5;c.fillStyle='#22397f';c.fillRect(x-h*.15,y-h*.15,h*.3,h*.3);c.fillStyle='#fff';c.beginPath();for(let i=0;i<10;i++){const a=-PI/2+i*PI/5,r=h*(i%2?.05:.125);c.lineTo(x+Math.cos(a)*r,y+Math.sin(a)*r)}c.fill()}});tx.wrapS=THREE.RepeatWrapping;tx.repeat.x=2;
    mas.push(new THREE.Mesh(new THREE.CylinderGeometry(3.3,3.3,1.5,40,1,true).translate(0,1.05,0),new THREE.MeshBasicMaterial({map:tx,color:tono(0xffffff,pista.f*.72),side:2})));O.tubo(0,1.55,0,3.42,.24,gra,{n:40,techo:'#7fb4c0'});
    ch_(0,1.8,0,0,10.6,0,420,{s:.34,a:.7,j:.10});for(let k=0;k<30;k++){const a=k/30*2*PI;ch_(Math.sin(a)*3.1,1.8,Math.cos(a)*3.1,Math.sin(a)*1.9,3.4,Math.cos(a)*1.9,13,{h:1.2,s:.13,a:.08})}
    O.caja(5.6,-1,-15.5,3,1.15,2.4,gra).caja(5.6,.15,-15.5,2.4,2.8,1.5,'#cfa07c');modelo(O,'p_proceres',undefined,5.6,3.05,-15.4,1.95,0,0xcdb182);carte(2.3,1.9,5.6,2.0,-16.27,(c,w,h)=>{c.clearRect(0,0,w,h);c.fillStyle='#6b4a34';c.font=`600 ${h*.17}px "Barlow Condensed",sans-serif`;c.textAlign='center';c.textBaseline='middle';['AMISTAD INMORTAL',"O'HIGGINS · SAN MARTÍN",'ARGENTINA · CHILE'].forEach((t,i)=>c.fillText(t,w/2,h*(.22+.28*i),w*.96))});ex.push([5.6,-17,5,7]);bloque(0,0,10.5,10.5);bloque(5.6,-15.5,2.8,2)}
  if(n==='Independencia'){// el gran espejo de agua con el muro de la bandera de los Andes
    const el=(a,b,y)=>new THREE.CircleGeometry(1,48).rotateX(-PI/2).scale(a,1,b).translate(0,y,-3);agua_(el(16.4,9.6,.42));for(let k=0;k<44;k++){const a=k/44*2*PI,b=(k+1)/44*2*PI,p=(t,r,y)=>[Math.cos(t)*(16.4+r),y,-3+Math.sin(t)*(9.6+r)],m=(a+b)/2,N_=[Math.cos(m),0,Math.sin(m)];O.cara(p(a,.7,-.8),p(b,.7,-.8),p(b,.7,.62),p(a,.7,.62),N_,'#b39378').cara(p(a,0,.62),p(b,0,.62),p(b,.7,.62),p(a,.7,.62),[0,1,0],'#d9ae8a').cara(p(a,0,.2),p(b,0,.2),p(b,0,.62),p(a,0,.62),N_.map(v=>-v),'#b39378')}
    for(let k=-8;k<=8;k++){const x=k*2.3,z=10.4-Math.abs(k)**1.7*.05,m=Math.abs(k);O.caja(x,-1,z,2.36,m<6?4.7:4.3,1.1,m<6?'#b9ccd0':m<7?'#cfc5b0':'#a59c8c',{r:-Math.sign(k)*m**.7*.022})}
    modelo(O,'p_pano',1,0,.45,9.62,1.12,0,cl(0xeeeade,1.35));for(const e of[-1,1]){modelo(O,'p_pano',0,e*1.72,.45,9.66,1.12,0,cl(0xa9c6d2,1.3));modelo(O,'retorno',3,e*5.6,1.1,9.36,1.18,0,cl(0x7a6450,1.6))}
    for(const x of[-6,0,6])ch_(x,.45,-3,0,x?8.6:11.4,0,x?230:380,{s:.32,a:.7,j:.09});for(const e of[-1,1])for(const z of[-7,1])ch_(e*14.5,.5,z,-e*5.2,8.2,(-3-z)*.25,150,{s:.24,a:.3});for(let k=0;k<44;k++){const a=k/44*2*PI;ch_(Math.cos(a)*11,.45,-3+Math.sin(a)*5.6,0,2.6,0,9,{s:.13,a:.1})}
    bloque(0,-3,28,15);bloque(0,10,38,3)}
  if(n==='12 de Febrero'){// la fuente de hierro: tres platos, figuras al pie y el agua que cae de uno al otro
    const F='#3d4a48',F2='#56645f',V_=8.2;O.tubo(0,-1,0,V_,1.85,'#5f7a78',{n:36,techo:'#8a9c96'});agua_(new THREE.CircleGeometry(V_-.55,40).rotateX(-PI/2).translate(0,.88,0));O.tubo(0,.8,0,2.6,.45,F2,{n:8,g:.5}).tubo(0,1.2,0,1.5,.5,F,{n:16,t:.7}).tubo(0,1.7,0,.72,1.5,F2,{n:14,t:.8}).tubo(0,3.2,0,.6,.5,F,{n:14,t:1.7});
    O.tubo(0,3.6,0,1.0,.55,F2,{n:26,t:3.3}).tubo(0,4.15,0,3.4,.22,F,{n:26,techo:'#6fa7ac'}).tubo(0,4.3,0,.62,.4,F,{n:14}).tubo(0,4.7,0,.42,1.55,F2,{n:12}).tubo(0,6.2,0,.35,.35,F,{n:12,t:1.6}).tubo(0,6.5,0,.55,.4,F2,{n:22,t:3.1}).tubo(0,6.9,0,1.75,.17,F,{n:22,techo:'#6fa7ac'}).tubo(0,7.0,0,.3,1.25,F2,{n:12,t:.75}).tubo(0,8.2,0,.25,.25,F,{n:16,t:2.7}).tubo(0,8.45,0,.7,.12,F,{n:16,techo:'#6fa7ac'});
    for(let k=0;k<12;k++){const a=k/12*2*PI;O.caja(Math.cos(a)*3.38,4.05,Math.sin(a)*3.38,.34,.38,.34,F2,{r:-a})}for(let k=0;k<4;k++){const a=k*PI/2+PI/4;modelo(O,'p_alegoria',undefined,-Math.sin(a)*1.25,1.2,-Math.cos(a)*1.25,1.15,a,cl(0x4a5552,1.5))}for(let k=0;k<3;k++){const a=k*2.094;modelo(O,'p_italianos',k%2,-Math.sin(a)*.5,4.62,-Math.cos(a)*.5,.86,a,cl(0x4a5552,1.5))}
    const cae=(r,y,n_,v,q)=>{for(let k=0;k<n_;k++){const a=(k+.5)/n_*2*PI;ch_(Math.sin(a)*r,y,Math.cos(a)*r,Math.sin(a)*v,.9,Math.cos(a)*v,q,{h:y-.9,s:.13,a:.07})}};cae(3.4,4.3,24,1.15,20);cae(1.75,7,16,.8,12);cae(.7,8.55,8,.5,8);ch_(0,8.5,0,0,4.0,0,60,{s:.17,a:.25});for(let k=0;k<26;k++){const a=k/26*2*PI;ch_(Math.sin(a)*7.2,.95,Math.cos(a)*7.2,-Math.sin(a)*1.9,4.3,-Math.cos(a)*1.9,18,{s:.13,a:.1})}
    for(let k=0;k<64;k++){const a=k/64*2*PI;O.caja(Math.cos(a)*10.2,0,Math.sin(a)*10.2,.06,1.15,.06,'#2c3436')}for(let k=0;k<32;k++){const a=k/32*2*PI,b=(k+1)/32*2*PI,P_=(t,y)=>[Math.cos(t)*10.2,y,Math.sin(t)*10.2];for(const y of[.25,.95])O.cara(P_(a,y),P_(b,y),P_(b,y+.09),P_(a,y+.09),[Math.cos(a),0,Math.sin(a)],'#2c3436')}
    for(let k=0;k<34;k++){const a=k/34*2*PI;mata(Math.sin(a)*14.4,-Math.cos(a)*14.4,.42+rnd()*.3,k%3===0?0xf0c23a:0x86b85a)}bloque(0,0,18.6,18.6)}
  if(n==='Gral. San Martín'){// San Martín de bronce, de Miguel Ángel Sugo, sobre pedestal escalonado; atrás, el estanque largo y los pórticos de hierro con las placas
    const H='#d9cdb8',H2='#c2b49c',R='#7c3a28',N='#3b3d40';for(const c of[H,H2,R])MAT_[c]??='revoque';for(let i=0;i<3;i++)O.caja(0,-1,0,8.4-i*1.4,1.28+i*.28,8.4-i*1.4,H2);O.caja(0,.8,0,3.6,2.9,3.6,H,{t:.90}).caja(0,3.7,0,3.7,.35,3.7,H2);modelo(O,'p_sanmartin',undefined,0,4.05,.1,2.35,0,cl(0x574b3c,1.3));
    carte(2.4,1.0,0,2.3,-1.84,(c,w,h)=>{c.fillStyle='#4e3f2b';c.fillRect(0,0,w,h);c.strokeStyle='#c9a868';c.lineWidth=h*.03;c.strokeRect(h*.05,h*.05,w-h*.1,h*.9);c.fillStyle='#e7cf98';c.textAlign='center';c.textBaseline='middle';c.font=`600 ${h*.25}px "Barlow Condensed",sans-serif`;c.fillText('GENERAL JOSÉ',w/2,h*.33);c.fillText('DE SAN MARTÍN',w/2,h*.67)});
    O.caja(-10,-1,-1,3.4,1.55,12,R).caja(-10,.55,-1,3.9,.18,12.5,N);agua_(new THREE.PlaneGeometry(2.9,11.4).rotateX(-PI/2).translate(-10,.76,-1));for(const z of[-8.6,6.6])for(const e of[-1.6,1.6])O.caja(-10+e*1.9,-1,z,.55,4,.55,R).caja(-10+e*1.9,3,z,.62,.5,1.3,R).caja(-10+e*1.9,3.05,z-.68,.4,.38,.05,'#c9a868');
    for(const[x,z]of[[7.4,-5],[7.4,3],[-5.8,6.8]])O.caja(x,.42,z,.7,.1,2.6,'#d9a92c').caja(x+.36,.6,z,.1,.55,2.6,'#d9a92c').caja(x,-.1,z-1,.6,.52,.2,'#2b2d30').caja(x,-.1,z+1,.6,.52,.2,'#2b2d30');for(let k=0;k<20;k++){const a=k/20*2*PI;mata(Math.sin(a)*5.6,-Math.cos(a)*6.2,.42+rnd()*.25,k%3===0?0xd85a48:0x9cc868)}bloque(0,0,8.4,9.6);bloque(-10,-1,4,13)}
  if(n==='Godoy Cruz'){// pedestal blanco que se afina, las dos figuras sentadas y Tomás Godoy Cruz jurando la Independencia; alrededor, la fuente
    const H='#fdfbf5',H2='#efeae0';MAT_[H]??='revoque';MAT_[H2]??='revoque';
    O.tubo(0,-1,0,8.6,1.55,'#b3a894',{n:36,techo:'#cfc6b4'});agua_(new THREE.RingGeometry(4.6,8.1,40).rotateX(-PI/2).translate(0,.58,0));O.tubo(0,-1,0,4.7,1.85,H2,{n:8,g:.5});
    for(let i=0;i<3;i++)O.caja(0,.85+i*.3,0,6.4-i*.5,.3,5.4-i*.5,H2);O.caja(0,1.75,0,5.0,2.3,3.9,H,{t:.95}).caja(0,4.05,0,5.2,.28,4.1,H2).caja(0,4.33,0,3.1,.7,3.1,H,{t:.94});
    O.caja(0,5.03,0,2.75,4.5,2.75,H,{t:.80}).caja(0,9.53,0,2.7,.22,2.7,H2).caja(0,9.75,0,2.4,.35,2.4,H).caja(0,10.1,0,2.0,.25,2.0,H2);
    for(let i=0;i<9;i++)O.caja((i-4)*.30,5.05,-1.40,.17,.28,.10,H2);
    modelo(O,'p_godoy',undefined,0,10.4,0,1.85,0,cl(0x8a6f48,1.55));for(const e of[-1,1])modelo(O,'p_alegoria',undefined,e*1.98,4.33,-.25,1.38,-e*.75,cl(0x8a6f48,1.45));
    // escudo de bronce y las placas de homenaje
    O.tubo(0,0,0,.001,.001,H);for(let i=0;i<14;i++){const a=i/14*2*PI;O.caja(Math.cos(a)*.42,7.15+Math.sin(a)*.54,-1.24,.17,.17,.12,'#7d6236')}O.caja(0,6.85,-1.23,.52,.72,.1,'#8f7142').caja(0,7.74,-1.18,.3,.22,.1,'#8f7142');
    [[-1.7,2.9,.7,.5],[-.75,2.95,.6,.45],[1.7,2.85,.7,.6],[.85,2.95,.5,.45],[-1.7,2.15,.6,.45],[-.8,2.1,.75,.5],[.75,2.1,.5,.55],[1.6,2.1,.6,.4]].forEach(([x,y,w,h],i)=>O.caja(x,y,-1.90,w,h,.12,i%3?'#5a4a34':'#8f7142'));
    carte(1.7,.9,0,3.35,-1.985,(c,w,h)=>{c.fillStyle='#4e3f2b';c.fillRect(0,0,w,h);c.strokeStyle='#c9a868';c.lineWidth=h*.03;c.strokeRect(h*.05,h*.05,w-h*.1,h*.9);c.fillStyle='#e7cf98';c.textAlign='center';c.textBaseline='middle';c.font=`600 ${h*.25}px "Barlow Condensed",sans-serif`;c.fillText('A TOMÁS',w/2,h*.32);c.fillText('GODOY CRUZ',w/2,h*.66)});
    for(let k=0;k<20;k++){const a=(k+.5)/20*2*PI;ch_(Math.sin(a)*7.6,.6,Math.cos(a)*7.6,-Math.sin(a)*1.35,5.2,-Math.cos(a)*1.35,26,{s:.15,a:.12})}
    for(let k=0;k<30;k++){const a=k/30*2*PI;mata(Math.sin(a)*9.5,-Math.cos(a)*9.5,.5+rnd()*.35,k%3===0?0xe0503c:0x86b85a)}bloque(0,0,13.5,13.5)}
  const g=O.fin();mas.forEach(m=>g.add(m));if(ch.length)g.add(chorros(ch));g.position.set(cx,0,cz);if(n==='12 de Febrero')g.scale.setScalar(1.3);g.rotation.y=gi;mundo.add(g);if(verdes.length)mundo.add(varios(new THREE.IcosahedronGeometry(1,1),lam({map:TEX.pasto}),verdes));
  // deja libre la vista desde el camino que corta la plaza y no planta encima de nada
  // vista abierta entre el monumento y la diagonal por donde pasa el circuito; en la Independencia, alrededor de la fuente
  return{mx:cx,mz:cz,mo:(x,z)=>{const u=x-cx,v=z-cz,a=(u*dx+v*dz)*.7071,l=Math.abs(u*dz-v*dx)*.7071;return (gr?Math.hypot(u*1.15,v)<74&&u<30:n==='Gral. San Martín'?a<4&&a>-26&&l<17:a<4&&a>-36&&l<64)||ex.some(([ex_,ez,w,d])=>{const[p,q]=W(ex_,ez),A=Math.abs(co)*w+Math.abs(si)*d,D_=Math.abs(si)*w+Math.abs(co)*d;return Math.abs(x-p)<A&&Math.abs(z-q)<D_})}}}
// en qué calle estás y entre cuáles
function calleDe(x,z,h){const c=(A,v)=>{let m=0;A.forEach((q,i)=>{if(Math.abs(q-v)<Math.abs(A[m]-v))m=i});return m},i=c(RX,x),j=c(RZ,z),dx=Math.abs(RX[i]-x),dz=Math.abs(RZ[j]-z),W=ANCHO+3;if(ZR.rio&&z>ZR.rio[0]&&z<ZR.rio[1])return x<500?'Puente del Acceso Sur':'Puente de hierro (1898)';const p=PLAZAS.find(p=>x>RX[p[0]]+W&&x<RX[p[1]]-W&&z>RZ[p[2]]+W&&z<RZ[p[3]]-W);if(p)return p[5]||'Plaza '+p[4];
  const ns=Math.abs(Math.cos(h))>.7,qz=z>RZ[j]?j:j-1,qx=x>RX[i]?i:i-1,Q=(o,k,q)=>hayTramo(o,k,q)?nomR(o,k,q):hayTramo(o,k,q+1)?nomR(o,k,q+1):hayTramo(o,k,q-1)?nomR(o,k,q-1):ZR.id===1?nomR(o,k,q):'',A=dx<W&&(ZR.id!==6||dz>=W+8||[j,j-1].some(e=>hayTramo(0,i,e)))&&Q(0,i,qz),B=dz<W+8&&Q(1,j,qx),y=(a,b)=>a+(b?' y '+b:'');
  if(A&&(ns||dz>=W||!B))return y(A,B);if(B&&dz<W)return y(B,dx<W+8&&Q(0,i,qz));return A||''}
// ── consultas""")
r("const DEF_=","",0) if 0 else None
r("uniform sampler2D ar;uniform vec3 lz;${GL_SOL}","uniform sampler2D ar;uniform vec3 lz;uniform float real,hoja;uniform vec4 ti;${GL_SOL}")
r(" if(are>.5){vec3 S="," float tie=real>2.5?max(step(abs(w.x-ti.x),9.2),step(abs(w.z-ti.y),9.2)*step(w.x,ti.z)):0.;if(tie>.5){float le=exp(-z*.02),hx=abs(w.x-ti.x)<9.2&&!(abs(w.z-ti.y)<9.2&&w.x<ti.z)?w.x-ti.x:w.z-ti.y,al=abs(w.x-ti.x)<9.2?w.z:w.x;float hu=0.;for(int i=0;i<4;i++){float q=i<2?-6.+float(i)*1.9:2.6+float(i-2)*1.9,x=hx-q-(n(vec2(al*.05,float(i)*7.))-.5)*.9;hu+=exp(-x*x*5.);}vec3 S=mix(vec3(.30,.215,.150),vec3(.42,.315,.225),n(w.xz*.28)*.6+n(w.xz*1.9)*.4*le);S*=.80+.34*mix(.5,n(w.xz*7.),le);float pi=step(.93,h(floor(w.xz*5.)))*le;S=mix(S,vec3(.40,.37,.33),pi*.55);S*=1.-.26*min(hu,1.);S=mix(S,vec3(.20,.20,.09),smoothstep(7.4,9.2,abs(hx)+n(w.xz*.6)*1.6)*.7);vec3 k=sombrea(S*.92*lz,w);gl_FragColor=vec4(bruma(k,w),1.);\n  #include <tonemapping_fragment>\n  #include <colorspace_fragment>\n  return;}\n if(are>.5){vec3 S=")
r("uniforms:{ar:{value:TEX.arena},","uniforms:{real:{value:0},hoja:{value:0},ar:{value:TEX.arena},")
r("float man=n(w.xz*.09)*.65","float ad=step(abs(real-1.),.1)*step(abs(w.x),9.2),ju=0.;vec2 adn=vec2(0.);if(ad>.5){vec2 q=vec2(w.x/.24,w.z/.42);q.y+=.5*mod(floor(q.x),2.);vec2 b=fract(q)-.5;float le=exp(-z*.036);ju=max(smoothstep(.36,.5,abs(b.x)),smoothstep(.42,.5,abs(b.y)))*le;float to=h(floor(q));vec3 A=mix(vec3(.060,.060,.066),vec3(.105,.098,.096),mix(.5,to,le))*(.75+.5*n(w.xz*.35));c=mix(A,vec3(.018,.017,.016),ju*.85);adn=b*le*.55;pin=0.;}\n float man=n(w.xz*.09)*.65")
r("vec2 g=w.xz*1.5,id=floor(g);","nn+=adn*ad;if(hoja>0.){float s1=smoothstep(.40,.60,n(w.xz*.42+n(w.xz*1.7)*.9)*.6+n(w.xz*1.35)*.4);c*=mix(1.,.42+.86*s1,hoja);}\n vec2 g=w.xz*1.5,id=floor(g);")
r("a.at?[.30,.22,.15]","a.at&&!pista.real?[.30,.22,.15]")
r("r.mana=E.jefe&&i===0?TERR[E.cap].mana:''","r.mana=E.jefe&&i===0?TERR[E.cap].mana:CORTES[pistaId]&&i%2===0?'atajos':''")
r("choques();altura(yo,q)","choques();moverTaxis(q);altura(yo,q)")
r("matCalle.uniforms.are.value=enArena()?1:0;","matCalle.uniforms.are.value=enArena()?1:0;matCalle.uniforms.real.value=pista.real?pista.real.id:0;matCalle.uniforms.hoja.value=!pista.real||pista.m==='noche'?0:pista.m==='dia'?.8:.5;")
r("const MODELO=await(async()=>{const b=await traerBin('mod/lugares.bin?v=3','e_gomez'),","const LEER_=async(u,k_)=>{const b=await traerBin(u,k_),")
r("e.i=new Uint16Array(b.slice(z+e.i,z+e.i+e.f*2))}return j})();","e.i=new Uint16Array(b.slice(z+e.i,z+e.i+e.f*2))}return j},MODELO=Object.assign(...await Promise.all([LEER_('mod/lugares.bin?v=3','e_gomez'),LEER_('mapa-real/plazas.bin?v=3','p_jinete')]));")
r("let caja2,esM,ruta,rutaA;","let caja2,esM,ruta,rutaA,verdes_=null;")
r("mc.clearRect(0,0,192,192);mc.lineJoin='round';","mc.clearRect(0,0,192,192);mc.lineJoin='round';if(verdes_){mc.fillStyle='#35d457';mc.fill(verdes_)}")
r("mc.lineWidth=13;mc.strokeStyle='#0a1719cc';mc.stroke(ruta)","mc.lineWidth=verdes_?9:13;mc.strokeStyle='#0a1719cc';mc.stroke(ruta)")
r(",hoja:{value:0},",",hoja:{value:0},pz:{value:[0,1,2,3,4].map(()=>new THREE.Vector4())},")
r("uniform float real,hoja;","uniform float real,hoja;uniform vec4 pz[5];")
r("uniforms:{real:{value:0},","uniforms:{ti:{value:new THREE.Vector4(9e5,9e5,0,0)},real:{value:0},")
r("float man=n(w.xz*.09)*.65","if(real>.5){float pl=0.;for(int i=0;i<5;i++)pl=max(pl,step(pz[i].x,w.x)*step(w.x,pz[i].y)*step(pz[i].z,w.z)*step(w.z,pz[i].w));if(pl>.5){vec2 q=w.xz/.9,b=abs(fract(q)-.5);float le=exp(-z*.03),e=max(smoothstep(.45,.5,b.x),smoothstep(.45,.5,b.y))*le;c=mix(mix(vec3(.118,.082,.057),vec3(.165,.124,.087),mix(.5,h(floor(q)),le)),vec3(.07,.055,.045),e)*(.8+.35*n(w.xz*.3));pin=0.;}}\n float man=n(w.xz*.09)*.65")
r("matCalle.uniforms.real.value=pista.real?pista.real.id:0;","matCalle.uniforms.real.value=pista.real?pista.real.id:0;matCalle.uniforms.ti.value.set(...(ZR.tierra||[1e6,1e6,0]),0);cielo.material.uniforms.ce.value=pista.real&&ZR.id===4?1.12:.95;cielo.material.uniforms.sm.value=/^(uco|sanrafael|malargue)$/.test(pista.zr||'')?0:1;matCalle.uniforms.pz.value.forEach((v,i)=>{const p=PLAZAS[i];p?v.set(RX[p[0]]+12,RX[p[1]]-12,RZ[p[2]]+12,RZ[p[3]]-12):v.set(9e5,9e5,9e5,9e5)});")
r("iglesia:{w:28,d:34,h(O){modelo(O,'e_iglesia',undefined,0,0,0,1)}}};",open(D+'herramientas/godoy.js').read().rstrip()[:-2]+',\n'+open(D+'herramientas/maipu.js').read().rstrip()[:-2]+',\n'+open(D+'herramientas/lujan.js').read().rstrip()[:-2]+',\n'+open(D+'herramientas/guaymallen.js').read().rstrip()[:-2]+',\n'+open(D+'herramientas/potrerillos.js').read().rstrip()[:-2].rstrip()+',\n'+open(D+'herramientas/uco.js').read().rstrip()[:-2].rstrip()+',\n'+open(D+'herramientas/sanrafael.js').read().rstrip()[:-2].rstrip()+',\n'+open(D+'herramientas/malargue.js').read().rstrip()[:-2].rstrip()+',\n'+open(D+'herramientas/lasheras.js').read())
r('// ── consultas\n',open(D+'herramientas/guaymallen_vias.js').read()+'// ── consultas\n')
r('uniform vec4 pz[5]','uniform vec4 pz[6]');r('for(int i=0;i<5;i++)pl=','for(int i=0;i<6;i++)pl=');r('pz:{value:[0,1,2,3,4].map(','pz:{value:[0,1,2,3,4,5].map(')
r('az:uClima.az,...SOL},\n vertexShader:\'varying vec3 p;','az:uClima.az,ce:{value:.95},sm:{value:1},...SOL},\n vertexShader:\'varying vec3 p;')
r('uniform vec2 sF;uniform float az;uniform sampler2D m;','uniform vec2 sF;uniform float az,ce,sm;uniform sampler2D m;')
r('e=asin(y)/.95','e=asin(y)/ce')
r(' float ro=a-.75;ro-=floor(ro+.5);float mo=1.-smoothstep(.13,.27,abs(ro)+.012*sin(ro*61.)+.007*sin(ro*137.)),x=',' float ro=a-.75;ro-=floor(ro+.5);float mo=sm*(1.-smoothstep(.13,.27,abs(ro)+.012*sin(ro*61.)+.007*sin(ro*137.))),x=')
r('c=mix(c,mix(cl,vec3(.86,.90,.95),nu*.75),az*smoothstep(.20,.42,e));','c=mix(c,mix(cl,vec3(.86,.90,.95),nu*mix(.38,.75,sm)),az*mix(smoothstep(-.02,.10,e),smoothstep(.20,.42,e),sm));')
# ── paseo libre: usa el manejo de las persecuciones, sin policía
r("fuga:{n:'Fuga',d:'Perdelos y escondete',riv:0,fuga:1}","fuga:{n:'Paseo libre',d:'Sin apuro',riv:0,fuga:1}")
r("circuito:{n:'Circuito',d:'2 vueltas contra 5 rivales',vueltas:2,riv:5,poli:1}","circuito:{n:'Circuito',d:'2 vueltas contra 5 rivales',vueltas:2,riv:5}")
r("  if(M.fuga){llamarPoli();return}","  if(M.fuga)return;")
r("ponerPista(MODOS[m].fuga?'zcentro':'centro',momento)","ponerPista(MODOS[m].fuga?'paseo':'km0',momento)")
r("ponerZ(yo,LX[1],LZ[1]+16,0,30)","ponerZ(yo,...ZR.ini,12)")
r("else if(M.solo){pu.textContent=reloj(E.t);","else if(M.fuga){pu.textContent=reloj(E.t);inf.textContent='Paseo libre'}else if(M.solo){pu.textContent=reloj(E.t);")
r("  mc.clearRect(0,0,192,192);","  {const c=E.estado==='fin'||E.vuelo?'':calleDe(yo.x,yo.z,yo.h),e=$('calle');if(e.textContent!==c){e.textContent=c;e.hidden=!c;e.classList.toggle('la',c.length>22)}}\n  mc.clearRect(0,0,192,192);")
r('<div id="tuto" hidden>','<div id="calle" hidden></div>\n<div id="tuto" hidden>')
r("function empezar(m){audio();","function empezar(m){MODOS.circuito.vueltas=pista.vueltas||2;audio();")
# ── portada propia
i=s.index('<div id="menu" class="pan" hidden>');j=s.index('<div id="historia" class="pan" hidden>')
s=s[:i]+'''<div id="menu" class="pan" hidden>
  <div class="mCab" id="mC"><h1>Mendoza, mapa real</h1><div id="mZ" role="group" aria-label="Zona"></div><div id="mS" role="group" aria-label="Parte del departamento" hidden></div><p><span>Prueba con las calles verdaderas. Tu juego no cambia. </span><a id="osm" href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">Mapa: © colaboradores de OpenStreetMap</a></p></div>
  <div id="mL"></div>
  <div class="fila"><button class="chip" id="bAuto">Cambiar de auto</button><button class="chip" id="bHora"></button><button class="chip" id="bCal"></button><button class="chip" id="bMan"></button><button class="chip" id="bSon"></button><button class="chip" id="bPel" hidden></button><button class="chip" id="bInst" hidden></button><button class="chip" id="bCre" hidden></button><button id="bHist" hidden></button><button id="bJugar" hidden></button></div>
</div>
'''+s[j:]
s=s.replace('</style>','''
#menu::before{background:none;animation:none}#menu::after{background:linear-gradient(180deg,#0a1719e0,#0a171999 45%,#0a1719e8)}
#menu .mCab h1{font-size:clamp(30px,11vh,54px);line-height:1;margin:0}#menu .mCab p{margin:4px 0 0;font:500 clamp(15px,4.4vh,19px)/1.2 "Barlow Condensed",sans-serif;color:#dfe8e4}
#mC{display:grid;grid-template-columns:1fr auto;align-items:center;gap:2px 12px}#menu #mC h1{font-size:clamp(28px,min(10vh,4.4vw),50px);white-space:nowrap}#mC p{grid-column:1/-1}
#mS{display:flex;gap:6px;grid-column:1/-1}#mS[hidden]{display:none}#mC.sub #mS{grid-column:1}#mC.sub p{grid-column:2;margin:0}#mC.sub p span{display:none}#mZ{display:flex;flex-wrap:wrap;gap:6px}#mS button{min-height:44px;padding:0 14px;border:2px solid #4d747a;border-radius:9px;background:#152d32;color:#fff;font:700 clamp(16px,4.6vh,19px)/1 "Barlow Condensed",sans-serif}#mS button[aria-pressed=true]{border-color:var(--y);color:var(--y)}#mZ button{min-height:44px;padding:0 16px;border:0;border-radius:9px;background:#24444a;color:#fff;font:700 clamp(17px,5vh,21px)/1 "Barlow Condensed",sans-serif}#mZ button[aria-pressed=true]{background:var(--y);color:#14242a}
#mL{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;flex:1;min-height:0;margin:8px 0;touch-action:manipulation}
#mL button{display:flex;flex-direction:column;align-items:center;gap:4px;min-height:0;padding:8px 6px 9px;border:0;border-radius:12px;background:linear-gradient(180deg,#24444a,#152d32);box-shadow:0 4px 0 #08181b,inset 0 1px 0 #ffffff33;color:#fff;font:inherit;text-align:center}#mL button:active{transform:translateY(3px);box-shadow:0 1px 0 #08181b}
#mL svg{flex:1;min-height:0;width:100%}#mL b{font:italic 800 clamp(18px,5.6vh,25px)/1 "Barlow Condensed",sans-serif;color:var(--y)}#mL span{font:600 15px/1.1 "Barlow Condensed",sans-serif;color:#dfe8e4}
#osm{color:#9fd3e8;white-space:nowrap}
#calle{position:fixed;z-index:3;left:50%;bottom:calc(10px + env(safe-area-inset-bottom));transform:translateX(-50%);padding:4px 14px;border-radius:5px;background:#123a6b;border:2px solid #fff;color:#fff;font:700 clamp(15px,4.6vh,19px)/1.15 "Barlow Condensed",sans-serif;white-space:nowrap;pointer-events:none}#calle[hidden]{display:none}#calle.la{font-size:clamp(13px,3.6vh,15px);padding:5px 10px}
@media (orientation:landscape) and (max-height:520px){#mC,#mC.sub{grid-template-columns:auto auto minmax(0,1fr);gap:7px 14px}#menu #mC h1{font-size:clamp(24px,7.4vh,36px);grid-area:1/1}#mC #mS,#mC.sub #mS{grid-area:1/2}#mC p,#mC.sub p{grid-area:1/3;margin:0;font-size:13px;line-height:1.25;text-align:right}#mC p span{display:none}#mC #osm{white-space:normal;font-size:13px}#mZ{grid-area:2/1/3/4;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:5px}#mZ button{min-height:38px;padding:0 4px;font-size:clamp(15px,2.05vw,18px)}}
@media (orientation:portrait){#menu #mC h1{font-size:min(8.2vw,50px)}#mC{grid-template-columns:minmax(0,1fr)}#mC.sub p{grid-column:1}#mL{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style>''',1)
r("function aMenu(p='menu'){","""const HORAS=['tarde','dia','noche'],verHora=()=>{$('bHora').textContent='Hora: '+{tarde:'atardecer',dia:'día',noche:'noche'}[momento]};
function verMapas(){$('mZ').innerHTML=Object.entries(ZONAS).filter(([,z])=>!z.de).map(([k,z])=>`<button data-z="${k}" aria-pressed="${z===ZR||ZR.de===k}">${z.n}</button>`).join('');{const b=$('mZ').querySelector('[aria-pressed=true]');if(b)$('mZ').scrollLeft=b.offsetLeft-$('mZ').offsetLeft-60}{const p=ZR.de||Object.keys(ZONAS).find(k=>ZONAS[k]===ZR),h=Object.entries(ZONAS).filter(([,z])=>z.de===p);$('mS').hidden=!h.length;$('mC').classList.toggle('sub',!!h.length);$('mS').innerHTML=h.length?[[p,{...ZONAS[p],n:'Plaza y viñas'}],...h].map(([k,z])=>`<button data-z="${k}" aria-pressed="${ZONAS[k]===ZR}">${z.n}</button>`).join(''):''}const e=Math.min(100/RZ.at(-1),104/RX.at(-1)),W=RX.at(-1)*e,q=(x,z)=>[(W-x*e+8).toFixed(1),(RZ.at(-1)*e+8-z*e).toFixed(1)],l=(a,b,c,d)=>`M${q(a,b)}L${q(c,d)}`,H_=RZ.at(-1)*e+16,G_=[],g=(cuadrasR((...a)=>G_.push(l(...a))),G_.join('')),pz=PLAZAS.map(([a,b,c,d])=>{const[x,y]=q(RX[b],RZ[d]),[u,v]=q(RX[a],RZ[c]);return`<rect x="${+x+1}" y="${+y+1}" width="${u-x-2}" height="${v-y-2}" fill="#5d9a55"/>`}).join('');
  $('mL').innerHTML=ZR.vueltas.map(k=>{const p=PISTAS[k],c=new THREE.CatmullRomCurve3(p.p.map(p=>new V(p[0],0,p[1])),true,'centripetal');return`<button data-k="${k}" aria-label="${p.n}. ${p.d}"><svg viewBox="0 0 ${(W+16).toFixed(0)} ${H_.toFixed(0)}" aria-hidden="true"><path d="${g}" stroke="${p.zona?'#ffd21f':'#9fb3b0'}" stroke-width="${p.zona?2.2:1.6}" fill="none"/>${pz}${p.zona?'':`<path d="M${p.p.map(e=>q(...e)).join('L')}Z" fill="none" stroke="#0a1719" stroke-width="7" stroke-linejoin="round"/><path d="M${p.p.map(e=>q(...e)).join('L')}Z" fill="none" stroke="#ffd21f" stroke-width="4" stroke-linejoin="round"/>`}<circle cx="${q(...ZR.km)[0]}" cy="${q(...ZR.km)[1]}" r="3.4" fill="#ff4b3a" stroke="#fff" stroke-width="1.2"/></svg><b>${p.n}</b><span>${p.zona?'Sin rivales ni policía':(c.getLength()/1000).toFixed(1).replace('.',',')+' km · '+(p.vueltas===1?'1 vuelta':'5 rivales')}</span></button>`}).join('');verHora()}
$('mL').onclick=e=>{const b=e.target.closest('button');if(!b)return;const k=b.dataset.k;E.cap=null;$('velo').style.opacity=0;ponerPista(k,momento,0,'seco');guardar('pista',k);vuDe='';empezar(PISTAS[k].zona?'fuga':'circuito')};
$('mZ').onclick=$('mS').onclick=e=>{const z=ZONAS[e.target.closest('button')?.dataset.z];if(!z||z===ZR)return;ponerPista(z.vueltas[0],momento,0,'seco');guardar('pista',pistaId);aMenu()};
$('bHora').onclick=()=>{const m=HORAS[(HORAS.indexOf(momento)+1)%3];ponerPista(pistaId,m,0,'seco');guardar('momento',m);aMenu()};$('bAuto').onclick=()=>pantalla('garaje');
function aMenu(p='menu'){$('calle').hidden=true;$('calle').textContent='';if(p==='pistas'||p==='sModo'||p==='menu'){p='menu';verMapas()}""")
r('data-a="pistas" aria-label="Volver"','data-a="menu" aria-label="Volver"')
r("await aplicarCalidad();aMenu();","hayAutos=true;E.modo=pista.zona?'fuga':'circuito';ponerPista(pistaId,momento,0,'seco');await aplicarCalidad();aMenu();")
r("const q=LUG[0],mod=i=>","const q=pistaId==='plazas'||pistaId==='gcgrande'||pistaId==='gcplaza'||pistaId==='maivinas'||pistaId==='lujpuentes'||pistaId==='glacceso'||pistaId==='gldorrego'||pistaId==='lujparque'?null:LUG[0],mod=i=>")
r("window.__juego={","window.__juego={get TAX(){return TAX},calleDe,enReal,hayTramo,get ZR(){return ZR},get RX(){return RX},get RZ(){return RZ},get PLAZAS(){return PLAZAS},aMenu,")
# ── Las Heras: la alta montaña de verdad (relieve real, sin cuadrícula) ──
LECHO="TEX.lecho??=(()=>{const t=lienzo(1024,1024,(c,w)=>{c.fillStyle='#857a6e';c.fillRect(0,0,w,w);for(let k=0;k<9000;k++){const x=rnd()*w,y=rnd()*w,q=rnd(),e=1.2+q**7*22,g=rnd()*3,v=.70+rnd()*.42,p=[[146,136,126],[128,122,118],[156,136,124],[112,108,106],[168,158,146]][Math.floor(rnd()*5)];for(const u of[0,x<40?w:x>w-40?-w:0])for(const s of[0,y<40?w:y>w-40?-w:0]){c.fillStyle='rgba(48,42,38,.38)';c.beginPath();c.ellipse(x+u+e*.22,y+s+e*.28,e,e*.72,g,0,7);c.fill();c.fillStyle=`rgb(${p.map(z=>Math.min(255,z*v)|0)})`;c.beginPath();c.ellipse(x+u,y+s,e,e*.72,g,0,7);c.fill()}}});t.wrapS=t.wrapT=THREE.RepeatWrapping;return t})()"
r("let entorno=null,fzAmb=1,climaA=null;function armarPista(","const texLecho=()=>"+LECHO+";\n"+open(D+'herramientas/sierra.js').read()+open(D+'herramientas/potrerillos_sierra.js').read()+open(D+'herramientas/uco_sierra.js').read()+open(D+'herramientas/sanrafael_sierra.js').read()+open(D+'herramientas/malargue_sierra.js').read()+"\nlet entorno=null,fzAmb=1,climaA=null;function armarPista(")
r("usarZona(ZONAS.centro);\n","""usarZona(ZONAS.centro);
ZONAS.lasheras={id:5,n:'Las Heras',sierra:1,vueltas:['lhruta','lhhorcones','lhtunel','lhpaseo'],ini:[0,0,0],km:[0,0]};
ZONAS.potrerillos={id:7,de:'lujan',n:'Potrerillos',sierra:1,vueltas:['podique','porulos','popueblo','popaseo'],ini:[0,0,0],km:[0,0]};
ZONAS.valledeuco={id:8,n:'Valle de Uco',sierra:1,vueltas:['ucmanzano','uctupungato','uclaguna','ucpaseo'],ini:[0,0,0],km:[0,0]};
ZONAS.sanrafael={id:9,n:'San Rafael',sierra:1,vueltas:['satunel','sacanon','salago','sapaseo'],ini:[0,0,0],km:[0,0]};
ZONAS.malargue={id:10,n:'Malargüe',sierra:1,vueltas:['mapayunia','mapincheira','malenas','mapaseo'],ini:[0,0,0],km:[0,0]};
let ANDES=null,SI=null;{const g={...PISTAS.cornisa,seca:1,pie:'tierra',arbol:'coiron',clima:'seco',mojado:.15,dens:.0013,suelo:0x8d8072,muro:0xa39c92,farol:[9e9,0,0,0],tinte:null,vueltas:1,p:[[0,0],[60,0],[60,60],[0,60]]};
  PISTAS.lhruta={...g,sierra:'ruta',n:'La ruta 7',d:'De Puente del Inca a la laguna del Aconcagua y a Las Cuevas, y vuelta por las vías del Trasandino.'};
  PISTAS.lhtunel={...g,sierra:'cristo',n:'El túnel y el Cristo',d:'Cruza a Chile por el túnel, sube al Cristo Redentor y baja por los caracoles.'};
  PISTAS.lhhorcones={...g,sierra:'horcones',n:'La laguna del Aconcagua',d:'De Puente del Inca a la Laguna de Horcones, con el Aconcagua de frente.'};
  PISTAS.lhpaseo={...PISTAS.lhruta,solo:1,n:'Paseo por la ruta',d:'La ruta 7 tranquilo, sin rivales.'};
  const h={...g,zr:'potrerillos',dens:.00105,suelo:0x9a7f66};PISTAS.podique={...h,sierra:'dique',n:'La vuelta al dique',d:'Perilago, el paredón por arriba, la costa norte de ripio y la ruta 7.'};
  PISTAS.porulos={...h,sierra:'rulos',vueltas:2,n:'Los rulos de Cacheuta',d:'Los rulos de la ruta 82 de subida, el túnel que sale al lago, el paredón y el puente de Cacheuta.'};
  PISTAS.popueblo={...h,sierra:'pueblo',vueltas:2,n:'La villa y la ruta 7',d:'El Gran Hotel, el perilago y la ruta 7 con el Cordón del Plata de frente.'};
  PISTAS.popaseo={...PISTAS.podique,solo:1,n:'Paseo por el dique',d:'La vuelta entera al dique, tranquilo y sin rivales.'};
  const u={...h,zr:'uco'};PISTAS.ucmanzano={...u,sierra:'ucmanz',verde:1.2,arbol:'jarillas',n:'La subida al Manzano',d:'La ruta 94 hasta el Cristo de la esquina, el Retorno a la Patria y la vuelta por la 89.'};
  PISTAS.uctupungato={...u,sierra:'uctup',verde:1.7,mata:.35,arbol:'jarillas',n:'Camino al volcán',d:'La ruta 89, El Peral y las huellas de tierra entre viñas, con el Tupungato al fondo.'};
  PISTAS.uclaguna={...u,sierra:'uclag',saltos:7,patonas:1,vega:1,verde:.10,mata:.8,arbol:'coiron',dens:.0006,suelo:0x8d8072,n:'Laguna del Diamante',d:'Todo ripio a 3.300 metros: saltos, ruedas patonas y el volcán Maipo en el agua.'};
  PISTAS.ucpaseo={...PISTAS.uclaguna,solo:1,n:'Paseo por la laguna',d:'La vuelta a la laguna, tranquilo y sin rivales.'};
  const r_={...h,zr:'sanrafael',arbol:'jarillas',rojo:1,verde:.8,mata:.9,suelo:0xa8674a};PISTAS.satunel={...r_,sierra:'satunel',rojo:.7,n:'El túnel y el murallón',d:'Subida al costado del Atuel, el túnel y la salida al murallón de Valle Grande.'};
  PISTAS.sacanon={...r_,sierra:'sacanon',n:'Cañón del Atuel',d:'Las dos orillas del río, entre paredones colorados y gomones.'};
  PISTAS.salago={...r_,sierra:'salago',rojo:.85,saltos:5,patonas:1,n:'La vuelta al embalse',d:'Tierra, saltos y ruedas patonas alrededor del lago, con El Submarino en el medio.'};
  PISTAS.sapaseo={...PISTAS.satunel,solo:1,n:'Paseo por Valle Grande',d:'El túnel y el murallón, tranquilo y sin rivales.'};
  const m_={...h,zr:'malargue'};PISTAS.mapayunia={...m_,sierra:'mapay',negro:1,saltos:6,patonas:1,ripio:[.17,.19,.245],piedra:0x3e3436,verde:.05,mata:.75,arbol:'coiron',suelo:0x3a3638,n:'La arena negra',d:'La Payunia: arena volcánica, saltos y ruedas patonas alrededor del volcán Morado.'};
  PISTAS.mapincheira={...m_,sierra:'mapin',verde:1.35,mata:1.1,arbol:'jarillas',n:'Castillos de Pincheira',d:'Las dos orillas del río Malargüe, con los castillos de piedra arriba del camino.'};
  PISTAS.malenas={...m_,sierra:'malen',nieva:2300,verde:.05,mata:.16,arbol:'coiron',suelo:0xb9bcc0,n:'Subida a Las Leñas',d:'La ruta 222 con nieve: el Pozo de las Ánimas, el centro de esquí y la bajada por el valle.'};
  PISTAS.mapaseo={...PISTAS.mapayunia,solo:1,n:'Paseo por la Payunia',d:'Entre volcanes, tranquilo y sin rivales.'}}
""")
r("LEER_('mapa-real/plazas.bin?v=3','p_jinete')]));","LEER_('mapa-real/plazas.bin?v=3','p_jinete')]));\nANDES={...leerAndes(await traerBin('mapa-real/andes.bin?v=4','ruta')),...leerAndes(await traerBin('mapa-real/potrerillos.bin?v=3','dique')),...leerAndes(await traerBin('mapa-real/uco.bin?v=1','ucmanz')),...leerAndes(await traerBin('mapa-real/sanrafael.bin?v=1','satunel')),...leerAndes(await traerBin('mapa-real/malargue.bin?v=1','mapay'))};for(const k of[...ZONAS.lasheras.vueltas,...ZONAS.potrerillos.vueltas,...ZONAS.valledeuco.vueltas,...ZONAS.sanrafael.vueltas,...ZONAS.malargue.vueltas])PISTAS[k].p=ANDES[PISTAS[k].sierra].p;")
r("if(pista.real)relF=enReal;hs=P.map(q=>relF(q.x,q.z));","if(pista.real)relF=enReal;SI=pista.sierra?ANDES[pista.sierra]:null;if(SI)relF=alturaS;hs=SI?P.map((_,i)=>hzS(i/N)):P.map(q=>relF(q.x,q.z));")
r("function yDe(x,z,sinSalto){if(pista.real)return enReal(x,z);","function yDe(x,z,sinSalto){if(pista.real)return enReal(x,z);if(SI)return yDeS(x,z);")
r("LX=RX;LZ=RZ}semilla=7;","LX=RX;LZ=RZ}else if(pista.sierra)ZR=ZONAS[pista.zr==='uco'?'valledeuco':pista.zr||'lasheras'];cielo.renderOrder=0;semilla=7;")
r("an=q.tipo==='cornisa'||q.agua?9:28;","an=q.sierra?7:q.tipo==='cornisa'||q.agua?9:28;")
r("suelo.add(new THREE.Mesh(cinta(-ANCHO,0,ANCHO,0,16),matCalle));","if(q.sierra)calleS();else suelo.add(new THREE.Mesh(cinta(-ANCHO,0,ANCHO,0,16),matCalle));")
r("if(q.tipo==='cornisa')cornisa();","if(q.sierra)sierra();else if(q.tipo==='cornisa')cornisa();")
r("const M=E.M={...MODOS[m]};","const M=E.M={...MODOS[m]};if(pista.solo){M.riv=0;M.solo=1;M.poli=0}if(pista.sierra)M.poli=0;")
r("function calleDe(x,z,h){","function calleDe(x,z,h){if(SI)return nomS();if(!pista.real)return'';")
r("""${z.n}</button>`).join(''):''}const e=Math.min(""","""${z.n}</button>`).join(''):''}if(ZR.sierra){mapaS();verHora();return}const e=Math.min(""")
r("pistaId==='lujparque'?null","pistaId==='lujparque'||SI?null")
r(":[mues(fin,[0,1.5,2.7,3.6])];",":SI?[mues(tomaS(),[0,1.6,2.9,3.6]),mues(fin,[0,1.3,2.3,3.2])]:[mues(fin,[0,1.5,2.7,3.6])];")
r("let m=1e12,b=0;const x=x0+i*10+5,z=z0+j*10+5;for(let k=0;k<N;k+=3)","let m=1e12,b=0;const x=x0+i*10+5,z=z0+j*10+5;if(SI&&!SI.tunel&&distG(SI.cerca,x,z)>70)continue;for(let k=0;k<N;k+=3)")
r("for(let f=0;f<nf;f++){const g=cinta(","if(q.sierra)bordeS(l,an);else for(let f=0;f<nf;f++){const g=cinta(")
r("  if(j){const n=Math.ceil(dt/.017);","  if(j){if(E.estado==='corre'||E.estado==='cuenta'||E.estado==='fin')rejas(dt);const n=Math.ceil(dt/.017);")
# en la montaña, guardarraíl de chapa en vez de muro
r("for(const[a,b]of tramos(l*(ANCHO+.05),ANAT+.5))mundo.add(","if(q.sierra)barandaS(l);else for(const[a,b]of tramos(l*(ANCHO+.05),ANAT+.5))mundo.add(")
# el espejo no tapa el Aconcagua mientras se sube por el parque
r("e.classList.toggle('la',c.length>22)}","e.classList.toggle('la',c.length>22);const v=/^(Parque|Laguna)/.test(c);if($('retro').hidden!==v){$('retro').hidden=v;retR=null}}")
r("#osm{color:","#retro[hidden]{display:none}#osm{color:")
# saltos y ruedas patonas en una vuelta de montaña (pista.saltos, pista.patonas)
r("if(enArena()&&!pista.zona){const cand=[];","const SS=SI&&pista.saltos,AL=SS?1.6:ALTO,TI=SS?ripioS():null;if(SS||enArena()&&!pista.zona){const cand=[];")
r("if(s<130||s>L-150||ATS","if(s<130||s>L-150||TI&&!TI.some(([a,b])=>i>a+22&&i<b-34)||ATS")
r("SAL.length<5&&SAL.every(j=>Math.min(Math.abs(i-j),N-Math.abs(i-j))*ds>L/8)","SAL.length<(SS||5)&&SAL.every(j=>Math.min(Math.abs(i-j),N-Math.abs(i-j))*ds>(SS?210:L/8))")
r("hj[(i-10+k+N)%N]=ALTO*Math.pow(k/10,1.5);hj[(i+1)%N]=ALTO*.62;hj[(i+2)%N]=ALTO*.24","hj[(i-10+k+N)%N]=AL*Math.pow(k/10,1.5);hj[(i+1)%N]=AL*.62;hj[(i+2)%N]=AL*.24")
r("if(SI)return yDeS(x,z);","if(SI)return yDeS(x,z,sinSalto);")
r("ar=enArena()&&!(a.mio&&E.tun)","ar=(enArena()||!!pista.patonas)&&!(a.mio&&E.tun)")
r("if(x&&enArena())calzar(yo)","if(x&&(enArena()||pista.patonas))calzar(yo)")
r("window.__juego={","window.__juego={yDe,get REJAS(){return REJAS},pisoDe,mundo,suelo,get hs(){return hs},get SI(){return SI},alturaS,distG,enTunel,get tunel(){return tunel},")
s=s.replace("&&enPan==='menu'&&++quieta%40)return;",")") if 0 else s.replace("E.estado==='menu'&&enPan==='menu'&&++quieta%40","false")
open(D+'mapa-real/index.html','w').write(s);print(len(s))

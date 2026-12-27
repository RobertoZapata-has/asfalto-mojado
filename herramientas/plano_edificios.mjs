// Saca del juego las medidas de cada edificio (OBRAS_, la versión de piezas simples) para que edificios.py las rearme con detalle
import fs from 'fs';
const s=fs.readFileSync(process.argv[2],'utf8'),i=s.indexOf('const OBRAS={'),j=s.indexOf('const LUGAR={'),PI=Math.PI;
const lerp=(a,b,t)=>a+(b-a)*t,clamp=(v,a,b)=>v<a?a:v>b?b:v,NEG={em:[.01,.01,.01]},letrero=()=>({});
let log=[];const VEN=['ven'],O={noc:false,estilo:0,ven:VEN};for(const f of['caja','tubo','cupula','vano','cara'])O[f]=(...a)=>{log.push([f,O.estilo,...a.map(v=>v===undefined?null:v)]);return O};
const modelo=(O,k,q,x,y,z,e,g=0,c)=>{log.push(['modelo',0,k,q??null,x,y,z,e,g,c??null]);return O},tejado=(O,x,y,z,w,h,d,col)=>O.caja(x,y,z,w,h,d,col,{t:[1,.02],tejado:1});
const OBRAS=new Function('PI','lerp','clamp','NEG','letrero','modelo','tejado','pista','THREE',s.slice(i,j).replace('const OBRAS=','return ')) (PI,lerp,clamp,NEG,letrero,modelo,tejado,{m:'dia'},{});
const R={};for(const k in OBRAS){log=[];O.estilo=0;OBRAS[k].h(O);R[k]=log}
fs.writeFileSync(process.argv[3],JSON.stringify(R));for(const k in R)console.log(k,R[k].length,Object.entries(R[k].reduce((a,c)=>(a[c[0]]=(a[c[0]]||0)+1,a),{})).join(' '));

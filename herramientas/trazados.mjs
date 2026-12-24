import * as THREE from '/home/claude/juego/node_modules/three/build/three.module.js';
let s=1;const R=()=>(s=s*16807%2147483647)/2147483647;const V=THREE.Vector3;
function eva(p){const c=new THREE.CatmullRomCurve3(p.map(q=>new V(q[0],0,q[1])),true,'centripetal');c.arcLengthDivisions=1500;const L=c.getLength(),N=Math.round(L/2),P=c.getSpacedPoints(N).slice(0,N),T=[],K=[];for(let i=0;i<N;i++)T.push(new V().subVectors(P[(i+1)%N],P[(i+N-1)%N]).normalize());for(let i=0;i<N;i++){const a=T[(i+N-3)%N],b=T[(i+3)%N];let d=Math.atan2(b.x,b.z)-Math.atan2(a.x,a.z);d=Math.atan2(Math.sin(d),Math.cos(d));K.push(d/12)}
 let sep=1e9;for(let i=0;i<N;i+=5)for(let j=i+5;j<N;j+=5){const g=Math.min(j-i,N-j+i)*2;if(g<150)continue;sep=Math.min(sep,P[i].distanceTo(P[j]))}
 let ini=0;for(let k=-35;k<45;k++)ini+=Math.abs(K[(k+N)%N])*2;return{L,rmin:1/Math.max(...K.map(Math.abs)),sep,ini,giro:K.reduce((a,b)=>a+Math.abs(b)*2,0)}}
const pide=process.argv[2]==='x'?{}:{godoy:[9,300,42,1900,2400,.45,1],platanos:[11,300,36,1900,2400,.5,1],olivos:[8,370,60,2300,2800,.45,1],embalse:[10,400,55,2500,3000,.4,1.3],manzano:[12,330,40,2100,2700,.5,1],volcan:[13,340,38,2200,2800,.5,1.1],diamante:[9,360,55,2200,2700,.45,1.2],monte:[12,340,45,2100,2600,.45,1],atuel:[13,330,36,2200,2800,.55,1.3],llano:[6,420,80,2600,3100,.4,1.5],payunia:[8,380,65,2300,2800,.45,1],final:[7,430,75,2700,3200,.45,1.6]};
const out={};let sd=1;for(const k in pide){const[n,r,co,l0,l1,am,est]=pide[k];let mejor=null;for(let t=0;t<6000;t++){s=sd++*7919%2147483646+1;R();R();const v=[];for(let i=0;i<n;i++){const a=(i+(R()-.5)*.6)/n*6.283,q=r*(1-am/2+am*R()*1.3);v.push([Math.cos(a)*q*est,Math.sin(a)*q])}
 // arrancar en el lado más largo
 const D=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);let b=0;for(let i=0;i<n;i++)if(D(v[i],v[(i+1)%n])>D(v[b],v[(b+1)%n]))b=i;const w=v.slice(b).concat(v.slice(0,b)),p=[];let ok=1;for(let i=0;i<n;i++){const A=w[i],B=w[(i+1)%n],d=D(A,B);if(d<2.1*co){ok=0;break}const f=t=>[A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t],e=co/d;p.push(f(e));if(d>2.6*co)p.push(f(.5));p.push(f(1-e))}if(!ok)continue;
 // que el punto 0 sea poco después del comienzo de la recta
 const A=p[0],B=p[1];const h=Math.atan2(B[0]-A[0],B[1]-A[1]);const o=[A[0]+(B[0]-A[0])*.75,A[1]+(B[1]-A[1])*.75];const q=[o,...p.slice(1),p[0]].map(z=>{const x=z[0]-o[0],y=z[1]-o[1];return[Math.round(x*Math.cos(h)-y*Math.sin(h)),Math.round(x*Math.sin(h)+y*Math.cos(h))]});
 const e=eva(q);if(e.L<l0||e.L>l1||e.rmin<25||e.sep<72||e.ini>.25)continue;const pts=e.giro-(k==='llano'||k==='final'?e.giro*2:0);if(!mejor||pts>mejor.pts)mejor={pts,q,e}}
 if(!mejor){console.error('SIN',k);continue}out[k]=mejor.q;console.error(k,mejor.q.length,Object.values(mejor.e).map(x=>x.toFixed(1)).join(' '))}
console.log(JSON.stringify(out));

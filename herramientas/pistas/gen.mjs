import {PISTAS,trazar,medir,ang} from '/tmp/tz.mjs';import fs from 'fs';
// estilo: c curvas buscadas, r recta mínima, R radio mínimo, forma q (0 suave … 1 esquinas), A amplitud, W largo
const S={centro:[16,260,24,.75,[35,75],[150,330]],godoy:[15,200,23,.8,[30,70],[140,300]],platanos:[16,180,23,.7,[30,65],[130,280]],industria:[14,170,21,.8,[25,55],[110,230]],vinas:[17,300,32,.1,[30,85],[170,380]],olivos:[16,260,30,.3,[35,90],[170,400]],embalse:[17,280,27,.2,[35,90],[160,380]],
cornisa:[18,150,22,.1,[35,85],[130,280]],manzano:[18,140,22,.1,[35,85],[130,280]],volcan:[18,170,24,.1,[35,90],[140,310]],atuel:[19,170,23,.2,[35,85],[130,290]],dunas:[15,190,32,.1,[30,80],[170,340]],diamante:[15,200,30,.1,[35,95],[170,360]],monte:[17,170,27,.15,[30,80],[150,320]],payunia:[15,210,30,.15,[35,95],[170,360]],llano:[13,620,27,.85,[45,120],[200,420]],final:[14,560,28,.5,[45,120],[200,420]]};
let sem=1;const R=()=>{sem=(sem*16807)%2147483647;return sem/2147483647},en=([a,b])=>a+(b-a)*R();
const suav=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
const arena=k=>['dunas','diamante','monte','payunia'].includes(k);
const only=process.argv.slice(2),out=fs.existsSync('/tmp/nuevas.json')?JSON.parse(fs.readFileSync('/tmp/nuevas.json')):{};
for(const k in S){if(only.length&&!only.includes(k))continue;const[tc,tr,rm,qF,Ar,Wr]=S[k],b=trazar(PISTAS[k].p);const C={largo:0,radio:0,sep:0,rm:0,ini:0};let i0=0;for(let i=-Math.round(80/b.ds);i<110/b.ds;i++)i0=Math.max(i0,Math.abs(b.K[(i+b.N)%b.N]));let mej=null,ms=-1e9;const t0=Date.now();
 for(let v=0;Date.now()-t0<+(process.env.MS||38000);v++){sem=1+v*7919+k.length*131;for(let q=0;q<5;q++)R();
  const d=new Float64Array(b.N),pon=(s0,w,A,q)=>{for(let i=Math.ceil(s0/b.ds);i<=(s0+w)/b.ds&&i<b.N;i++){const u=(i*b.ds-s0)/w;const bell=Math.sin(Math.PI*u)**2,tr=suav(u/.28)*suav((1-u)/.28);d[i]+=A*(bell*(1-q)+tr*q)}};
  let ar=0;for(let i=0;i<b.N;i++){const j=(i+1)%b.N;ar+=b.P[i].x*b.P[j].z-b.P[j].x*b.P[i].z}const dentro=ar>0?1:-1;let hondas=0,hq=0;
  let s=150+R()*60,lado=R()<.5?-1:1;const fin=b.L-120,hueco=tr/b.L;let rectaPuesta=R()*.7;let puesta=false;
  while(s<fin-90){if(!puesta&&s>fin*rectaPuesta){s+=tr*.8;puesta=true;continue}const tipo=R();let w=Math.min(en(Wr),fin-s),A=en(Ar)*Math.min(1,w/170),q=Math.min(1,qF*(.6+R()*.6));
   if(hondas<2&&s<fin-330&&R()<.22){const w2=270+R()*110;pon(s,w2,dentro*(100+R()*110),.35+R()*.5);s+=w2+20+R()*40;hondas++;lado=-dentro}else if(tipo<.45){pon(s,w,lado*A,q);s+=w*(.8+R()*.4);lado=-lado}else if(tipo<.8){const h=w*.55;pon(s,h,lado*A*.6,q);pon(s+h,Math.min(h,fin-s-h),-lado*A*.6,q);s+=h*2+R()*40}else{s+=40+R()*90}}
  // corrimiento hacia el costado
  let X=[],Z=[];for(let i=0;i<b.N;i++){X.push(b.P[i].x-b.T[i].z*d[i]);Z.push(b.P[i].z+b.T[i].x*d[i])}
  // emparejar paso y suavizar hasta cumplir radio mínimo
  const rep=(X,Z,h)=>{const n=X.length,ac=[0];for(let i=0;i<n;i++){const j=(i+1)%n;ac.push(ac[i]+Math.hypot(X[j]-X[i],Z[j]-Z[i]))}const L=ac[n],m=Math.round(L/h),x=[],z=[];let i=0;for(let q=0;q<m;q++){const s=q*L/m;while(ac[i+1]<s)i++;const f=(s-ac[i])/(ac[i+1]-ac[i]||1),j=(i+1)%n;x.push(X[i]+(X[j]-X[i])*f);z.push(Z[i]+(Z[j]-Z[i])*f)}return[x,z,L/m]};
  let h=4,ok=false;[X,Z,h]=rep(X,Z,4);
  if(X.length*h>b.L*1.62){C.largo++;continue}
  for(let it=0;it<160;it++){const n=X.length;let mal=0;const pide=new Uint8Array(n);for(let i=0;i<n;i++){const a=(i+n-2)%n,c=(i+2)%n;const h1=Math.atan2(X[i]-X[a],Z[i]-Z[a]),h2=Math.atan2(X[c]-X[i],Z[c]-Z[i]);const kk=Math.abs(ang(h2-h1))/(2*h);if(kk>1/(rm*1.08)){mal++;for(let e=-5;e<=5;e++)pide[(i+e+n)%n]=1}}
   if(!mal){ok=true;break}const x=X.slice(),z=Z.slice();for(let i=0;i<n;i++)if(pide[i]&&i*h>70&&i*h<n*h-60){const a=(i+n-1)%n,c=(i+1)%n;X[i]=x[i]*.4+(x[a]+x[c])*.3;Z[i]=z[i]*.4+(z[a]+z[c])*.3}if(it%6===5)[X,Z,h]=rep(X,Z,4)}
  if(!ok){C.radio++;continue}let[x18,z18]=rep(X,Z,15);const p=x18.map((x,i)=>[+x.toFixed(1),+z18[i].toFixed(1)]);const t=trazar(p),m=medir(t);
  if(m.sep<78){C.sep++;continue}if(m.rmin<rm*.9||m.L>b.L*(b.L<2000?1.55:1.4)){C.rm++;continue}
  let ini=0;for(let i=-Math.round(80/t.ds);i<110/t.ds;i++)ini=Math.max(ini,Math.abs(t.K[(i+t.N)%t.N]));if(ini>i0+.002){C.ini++;C.i=ini;continue}
  // variedad: horquillas, medias y rápidas
  let cer=0,med=0,rap=0,pk=0,sg=0;for(let i=0;i<=t.N;i++){const c=t.K[i%t.N],s=Math.abs(c)>.006?Math.sign(c):0;if(s!==sg){if(sg){const r=1/pk;r<rm*1.45?cer++:r<rm*2.6?med++:rap++}pk=0;sg=s}pk=Math.max(pk,Math.abs(c))}
  let saltos=0;if(arena(k)){let u=0;for(let i=0;i<t.N;i++){if(Math.abs(t.K[i])<.0055){u+=t.ds;if(u>120){saltos++;u=0}}else u=0}}
  const sc=-Math.abs(m.curvas-tc)*1.2+Math.min(cer,5)*.8+Math.min(med,6)*.5+Math.min(rap,5)*.35-Math.max(0,tr-m.recta)*.03-Math.max(0,m.recta-tr*1.5)*.012+(arena(k)?Math.min(saltos,5)*.8:0)+Math.min(m.giro,4.2)*.6;
  const sc2=sc+hondas*2.2-Math.max(0,m.L-3500)*.004;if(sc2>ms){ms=sc2;mej={hondas,p,m,cer,med,rap,saltos,v}}}
 if(!mej){console.log(k,'SIN',JSON.stringify(C));continue}out[k]=mej.p;console.log(k.padEnd(10),JSON.stringify(mej.m),'hondas',mej.hondas,'cerradas',mej.cer,'medias',mej.med,'rápidas',mej.rap,'s',mej.saltos,mej.p.length,JSON.stringify(C));fs.writeFileSync(process.env.O||'/tmp/nuevas.json',JSON.stringify(out))}

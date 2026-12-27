// Guarda el juego en el celu para que abra sin conexión. Subir el número al publicar cambios.
const V='asfalto-33';
const BASE=['./','index.html','manifest.webmanifest','icono-192.png?v=2','icono-512.png?v=2','mod/autos.bin?v=18','mod/taller.bin?v=15','mod/lugares.bin?v=1','vendor/three.module.min.js',
 ...['EffectComposer','RenderPass','UnrealBloomPass','OutputPass','Pass','ShaderPass','MaskPass'].map(f=>`vendor/jsm/postprocessing/${f}.js`),
 ...['asfalto','ruta','asfalto-n','vereda','muro','ladrillo','fachada','neones','carteles','cielo','locales','portada','tierra','pasto','nieve','roca','arena','agua-n','m_ladrillo','m_piedra','m_teja','m_chapa','m_hormigon','m_adobe','m_revoque','m_madera','m_panel','m_ventana',...['centro','industria','vinas','cornisa','dunas','godoy','platanos','olivos','embalse','manzano','volcan','diamante','monte','atuel','llano','payunia','final','zcentro','zvinas','zmonte'].flatMap(k=>['noche','tarde','dia'].map(m=>`v_${k}_${m}`))].map(f=>`tex/${f}.jpg`),
 ...['alamos','coiron','parra','jarillas','arb_platano','arb_olivo','arb_algarrobo','taller_a','taller_b','carta','chapa',...[...'ELZURDOSTANP'].map(c=>'let_'+c),...['taller','nene','turco','pipa','negra','tano','mono','quiroga','zurdo','ledesma','salvatierra','chiva','tractor','bocha','diamante','manzana','gringa','baqueano','capitan','elvira','pocho','chispa'].map(k=>'p_'+k),...['circuito','elim','sprint','derrape','fuga','crono','radar'].map(k=>'m_'+k),...Array.from({length:18},(_,k)=>'c_'+k)].map(f=>`tex/${f}.webp`),
 ...['menu','carrera','fuga','noche','suno','efectos','choques'].map(f=>`son/${f}.mp3`),...['inicio','lona','quiroga','salvatierra','zurdo','premio','final'].map(f=>`cine/${f}.mp4`),
 ...['CopyShader','LuminosityHighPassShader','OutputShader'].map(f=>`vendor/jsm/shaders/${f}.js`)];
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(BASE.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('asfalto-')&&k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  // los videos se piden de a pedazos: se recortan de la copia guardada
  if(e.request.url.endsWith('.mp4')){e.respondWith(caches.open(V).then(c=>c.match(e.request.url)).then(async r=>{const g=e.request.headers.get('range');if(!r||!g)return r||fetch(e.request);const b=await r.blob(),[,x,y]=/bytes=(\d+)-(\d*)/.exec(g)||[0,0,''],a=+x,z=y?Math.min(+y,b.size-1):b.size-1;return new Response(b.slice(a,z+1),{status:206,headers:{'Content-Type':'video/mp4','Content-Range':`bytes ${a}-${z}/${b.size}`,'Content-Length':z-a+1,'Accept-Ranges':'bytes'}})}));return}
  const guardar=r=>{if(r.ok){const k=r.clone();e.waitUntil(caches.open(V).then(c=>c.put(e.request,k)))}return r};
  if(e.request.mode==='navigate')e.respondWith(fetch(e.request).then(guardar).catch(()=>caches.match('index.html'))); // primero la versión nueva
  else e.respondWith(caches.open(V).then(c=>c.match(e.request)).then(r=>r||fetch(e.request).then(guardar)));
});

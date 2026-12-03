const CACHE="practica-v121", AUDIO="practica-audio", PHOTOS="practica-photos";
const CORE=["./","index.html","manifest.webmanifest","icon-192.png","icon-512.png","apple-touch-icon.png"];
self.addEventListener("install",e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener("activate",e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE&&k!==AUDIO&&k!==PHOTOS).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
const withTimeout=(p,ms)=>Promise.race([p,new Promise((_,j)=>setTimeout(()=>j(new Error("timeout")),ms))]);
self.addEventListener("fetch",e=>{
  const req=e.request; if(req.method!=="GET") return;
  const url=new URL(req.url);
  // the app page: try the network briefly for updates, otherwise use the saved copy
  if(req.mode==="navigate"){
    e.respondWith(withTimeout(fetch(req,{cache:"no-store"}),4000).then(res=>{const copy=res.clone();caches.open(CACHE).then(c=>c.put("index.html",copy));return res})
      .catch(()=>caches.match("index.html")));
    return;
  }
  // Scenarios pictures (ours, or from the published site when the app runs elsewhere): kept in their own cache so app updates never throw them away
  const scn=(url.origin===location.origin||url.hostname==="fynhav.github.io")&&url.pathname.includes("/img/scn/");
  // the photo list: always try the network first so new photos show up, then the saved copy
  if(scn&&url.pathname.endsWith("/manifest.json")){
    e.respondWith(withTimeout(fetch(req,{cache:"no-store"}),4000).then(res=>{if(!res.ok) throw new Error("no list"); const copy=res.clone();caches.open(PHOTOS).then(c=>c.put(req.url,copy));return res})
      .catch(()=>caches.open(PHOTOS).then(c=>c.match(req.url,{ignoreVary:true})).then(h=>h||new Response("{}",{headers:{"content-type":"application/json"}}))));
    return;
  }
  if(scn){
    // fetched by address (not as the <img> request) so a picture from another site is stored as a normal, readable copy
    e.respondWith(caches.open(PHOTOS).then(c=>c.match(req.url,{ignoreVary:true}).then(hit=>hit||fetch(req.url).then(res=>{if(res.ok) c.put(req.url,res.clone()); return res}))));
    return;
  }
  // recorded voice clips: kept in their own cache so app updates never throw them away
  if(url.origin===location.origin&&url.pathname.includes("/audio/")){
    e.respondWith(caches.open(AUDIO).then(c=>c.match(req).then(hit=>hit||fetch(req).then(res=>{if(res.ok) c.put(req,res.clone()); return res}))));
    return;
  }
  // everything else (fonts, icons): saved copy first, then fetch and save
  e.respondWith(caches.match(req).then(hit=>hit||fetch(req).then(res=>{
    if(res&&(res.ok||res.type==="opaque")&&(url.origin===location.origin||/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname))){const copy=res.clone();caches.open(CACHE).then(c=>c.put(req,copy))}
    return res;
  })));
});

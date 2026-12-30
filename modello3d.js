// Modello 3D: pannello (proporzioni stimate dalle foto) + scheda (posizioni prese dal file KiCad). Unità: mm.
{
const PARTI=[["R4","3k3",[[29.0,21.0],[39.16,21.0]]],["R20","47k",[[64.0,58.5],[74.16,58.5]]],["R22","1k5 0,6W",[[8.0,58.0],[18.16,58.0]]],["D10","LED rosso 3 mm",[[79.0,68.0],[81.54,68.0]]],["F1","2 A ritardato",[[7.5,20.0],[7.5,42.5]]],["R15","3k3",[[41.3,36.9],[51.46,36.9]]],["K1","Finder 40.52 24 VCC",[[83.5,25.0],[83.5,30.0],[83.5,20.0],[91.0,25.0],[91.0,30.0],[91.0,20.0],[83.5,45.0],[91.0,45.0]]],["R3","ponticello di filo",[[69.0,46.0],[79.16,46.0]]],["R14","3k3",[[41.3,31.6],[51.46,31.6]]],["D7","1N4007",[[83.0,54.0],[93.16,54.0]]],["D8","LED rosso 3 mm",[[65.0,68.0],[67.54,68.0]]],["C4","220uF 16V",[[25.0,46.5],[27.5,46.5]]],["R12","3k3",[[41.3,21.0],[51.46,21.0]]],["J1","Morsettiera 12 poli",[[22.0,83.0],[27.08,83.0],[32.16,83.0],[37.24,83.0],[42.32,83.0],[47.4,83.0],[52.48,83.0],[57.56,83.0],[62.64,83.0],[67.72,83.0],[72.8,83.0],[77.88,83.0]]],["U2","LM339N",[[27.0,67.5],[29.54,67.5],[32.08,67.5],[34.62,67.5],[37.16,67.5],[39.7,67.5],[42.24,67.5],[42.24,59.88],[39.7,59.88],[37.16,59.88],[34.62,59.88],[32.08,59.88],[29.54,59.88],[27.0,59.88]]],["R6","3k3",[[29.0,31.6],[39.16,31.6]]],["C5","220uF 16V",[[36.0,46.5],[38.5,46.5]]],["DZ2","1N4742A",[[18.2,62.0],[8.04,62.0]]],["C7","220uF 16V",[[58.0,46.5],[60.5,46.5]]],["R11","4k7",[[65.0,43.4],[65.0,48.48]]],["J2","Morsettiera 16 poli",[[88.1,7.0],[83.02,7.0],[77.94,7.0],[72.86,7.0],[67.78,7.0],[62.7,7.0],[57.62,7.0],[52.54,7.0],[47.46,7.0],[42.38,7.0],[37.3,7.0],[32.22,7.0],[27.14,7.0],[22.06,7.0],[16.98,7.0],[11.9,7.0]]],["R16","3k3",[[49.0,57.5],[59.16,57.5]]],["R19","3k3",[[49.0,68.9],[59.16,68.9]]],["R18","3k3",[[49.0,65.1],[59.16,65.1]]],["C2","100uF 50V",[[8.0,69.5],[11.5,69.5]]],["C1","100uF 50V",[[11.0,49.5],[14.5,49.5]]],["R8","4k7",[[32.0,43.4],[32.0,48.48]]],["DZ1","1N4742A",[[25.0,38.0],[14.84,38.0]]],["R7","3k3",[[29.0,36.9],[39.16,36.9]]],["R13","3k3",[[41.3,26.3],[51.46,26.3]]],["D11","LED rosso 3 mm",[[86.0,68.0],[88.54,68.0]]],["R21","1k8",[[64.0,62.2],[74.16,62.2]]],["R5","3k3",[[29.0,26.3],[39.16,26.3]]],["R17","3k3",[[49.0,61.3],[59.16,61.3]]],["R10","4k7",[[54.0,43.4],[54.0,48.48]]],["D6","P6KE36A",[[17.0,33.0],[17.0,20.3]]],["R9","4k7",[[43.0,43.4],[43.0,48.48]]],["D9","LED rosso 3 mm",[[72.0,68.0],[74.54,68.0]]],["C6","220uF 16V",[[47.0,46.5],[49.5,46.5]]],["U1","ULN2803A",[[55.0,20.0],[55.0,22.54],[55.0,25.08],[55.0,27.62],[55.0,30.16],[55.0,32.7],[55.0,35.24],[55.0,37.78],[55.0,40.32],[62.62,40.32],[62.62,37.78],[62.62,35.24],[62.62,32.7],[62.62,30.16],[62.62,27.62],[62.62,25.08],[62.62,22.54],[62.62,20.0]]],["R1","820 1W",[[24.0,20.0],[24.0,32.7]]]];
const box=document.getElementById('v3'),info=document.getElementById('i3');
try{
const T=THREE,ren=new T.WebGLRenderer({antialias:true,alpha:true}),sc=new T.Scene(),cam=new T.PerspectiveCamera(35,1,1,2000);
ren.setPixelRatio(Math.min(devicePixelRatio,2));ren.outputEncoding=T.sRGBEncoding;box.append(ren.domElement);
sc.add(new T.HemisphereLight(0xffffff,0x8a8078,.9));
for(const [x,y,z,i] of [[120,200,200,.9],[-140,180,-200,.9]]){const l=new T.DirectionalLight(0xffffff,i);l.position.set(x,y,z);sc.add(l)}
const col=c=>new T.Color(c).convertSRGBToLinear(),mat=(c,o={})=>new T.MeshStandardMaterial({color:col(c),roughness:.5,metalness:0,...o}),met=mat(0xc9ccce,{metalness:.55,roughness:.35}),nero=mat(0x1b1c1f),filo=mat(0xd2d2ce,{metalness:.5,roughness:.3});
const mesh=(g,m,x,y,z,par)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);par.add(o);return o};
const B=(w,h,d,m,x,y,z,p)=>mesh(new T.BoxGeometry(w,h,d),m,x,y,z,p),C=(r,h,m,x,y,z,p,r2=r)=>mesh(new T.CylinderGeometry(r,r2,h,32),m,x,y,z,p);
let redraw=()=>{};
// --- scheda: X=x-50, Z=y-45, componenti verso +Y
const gira=new T.Group(),pcb=new T.Group();gira.rotation.z=Math.PI;pcb.rotation.x=-Math.PI/2;gira.position.z=-46;gira.add(pcb);sc.add(gira);
const tl=new T.TextureLoader(),tex=u=>{const t=tl.load(u,()=>redraw());t.encoding=T.sRGBEncoding;t.anisotropy=8;return t};
const lato=mat(0x0b4a2a),sotto=tex('scheda-sotto.jpg');sotto.wrapT=T.RepeatWrapping;sotto.repeat.y=-1;
const pcbm=B(100,1.6,90,[lato,lato,mat(0xffffff,{map:tex('scheda-sopra.jpg')}),mat(0xffffff,{map:sotto}),lato,lato],0,-.8,0,pcb);pcbm.userData.n='Circuito stampato 100 × 90 mm, doppia faccia';
const pin=(x,z,h,p)=>C(.4,h+4,filo,x,h/2-1.5,z,p);
function assiale(g,a,b,r,len,m,fasce){ // corpo cilindrico tra due piazzole
  const dx=b[0]-a[0],dz=b[1]-a[1],L=Math.hypot(dx,dz),s=new T.Group();s.position.set((a[0]+b[0])/2,r+.3,(a[1]+b[1])/2);s.rotation.y=-Math.atan2(dz,dx);g.add(s);
  const cil=(rr,l,mm,x)=>{const o=C(rr,l,mm,x,0,0,s);o.rotation.z=Math.PI/2;return o};
  cil(.4,L,filo,0);cil(r,len,m,0);for(const [x,w,c] of fasce)cil(r+.05,w,mat(c),x);pin(a[0],a[1],r,g);pin(b[0],b[1],r,g)}
const FASCE={R20:[0xe8c21a,0x7a3aa8,0xf08a1c],R21:[0x7a3b12,0x888888,0xcc2222],R22:[0x7a3b12,0x2f9e4f,0xcc2222],R1:[0x888888,0xcc2222,0x7a3b12],};
for(const [ref,val,P0] of PARTI){
  const P=P0.map(([x,y])=>[x-50,y-45]),g=new T.Group(),[a,b]=P,cx=(a[0]+P[P.length-1][0])/2,cz=(a[1]+P[P.length-1][1])/2;g.userData.n=ref+' · '+val;pcb.add(g);
  if(/^R(8|9|10|11)$/.test(ref)){const Y=4.2,m=mat(0xd9b98a);C(1.25,6.3,m,a[0],Y,a[1],g);[0xe8c21a,0x7a3aa8,0xcc2222].forEach((c,i)=>C(1.3,.55,mat(c),a[0],Y+1.9-i*1.1,a[1],g));C(1.3,.55,mat(0xc9a227),a[0],Y-2,a[1],g);C(.4,3,filo,a[0],Y+3.9,a[1],g);const k=C(.4,5.08,filo,cx,Y+5.4,cz,g);k.rotation.x=Math.PI/2;C(.4,Y+7,filo,b[0],(Y+3.8)/2,b[1],g)}
  else if(ref=='R3'){B(Math.abs(b[0]-a[0]),.7,.7,filo,cx,.9,cz,g);P.forEach(q=>pin(q[0],q[1],1,g))}
  else if(ref[0]=='R'){const gr=ref=='R1',f=FASCE[ref]||[0xf08a1c,0xf08a1c,0xcc2222];assiale(g,a,b,gr?1.6:1.25,gr?9:6.3,mat(0xd9b98a),[...f.map((c,i)=>[-1.9+i*1.1,.55,c]),[2,.55,0xc9a227]])}
  else if(/^D(8|9|10|11)$/.test(ref)){const m=mat(0xc81e1e,{transparent:true,opacity:.85,roughness:.2});C(1.9,.9,m,cx,1.2,cz,g);C(1.5,3.2,m,cx,3,cz,g);mesh(new T.SphereGeometry(1.5,20,12),m,cx,4.6,cz,g);P.forEach(q=>pin(q[0],q[1],.6,g))}
  else if(ref[0]=='D'){const t=ref=='D6';assiale(g,a,b,t?1.8:1.35,t?7.6:5.2,nero,[[t?-2.6:-1.7,.7,0xd8d8d8]])}
  else if(ref[0]=='U'){const xs=P.map(q=>q[0]),zs=P.map(q=>q[1]),mx=(Math.min(...xs)+Math.max(...xs))/2,mz=(Math.min(...zs)+Math.max(...zs))/2,t=ref=='U2',L=P.length*1.27,k=new T.Group();k.position.set(mx,0,mz);if(t)k.rotation.y=Math.PI/2;g.add(k);
   B(10,4,L+.6,mat(0x2a2b2f),0,2,0,k);B(6.4,3.4,L-.3,nero,0,6.2,0,k);C(.9,.1,mat(0x55575c),-1.8,7.95,-L/2+2,k);P.forEach(q=>{const u=q[0]-mx,w=q[1]-mz,x=t?-w:u,z=t?u:w,s=x<0?1:-1;B(1.2,.3,1.1,filo,x+s*.3,6,z,k);B(.3,2.6,.6,filo,x,4.8,z,k);C(.4,3.5,filo,x,-2.2,z,k)})}
  else if(/^C\d$/.test(ref)){const r=ref=='C1'||ref=='C2'?4:3.15,h=11.2,m=mat(0x1f5fa8);C(r,h,m,cx,h/2+.2,cz,g);C(r*.88,.1,met,cx,h+.27,cz,g);B(.5,h*.9,r*.8,mat(0xdfe6ee),cx+r-.2,h/2,cz,g);P.forEach(q=>pin(q[0],q[1],.5,g))}
  else if(ref=='K1'){const xs=P.map(p=>p[0]),zs=P.map(p=>p[1]),mx=(Math.min(...xs)+Math.max(...xs))/2,mz=(Math.min(...zs)+Math.max(...zs))/2;B(12.4,25,29,mat(0x2d6fb5,{transparent:true,opacity:.55,roughness:.15}),mx,12.8,mz,g);B(9,16,13,mat(0xb5642a,{metalness:.3}),mx,10,mz+5,g);B(9,14,6,met,mx,9,mz-7,g);P.forEach(q=>pin(q[0],q[1],.5,g))}
  else if(ref=='F1'){B(8.5,4,25,nero,cx,2.2,cz,g);const v=C(2.5,20,mat(0xeef6fa,{transparent:true,opacity:.45,roughness:.1}),cx,8,cz,g);v.rotation.x=Math.PI/2;const w=C(.15,19,filo,cx,8,cz,g);w.rotation.x=Math.PI/2;for(const s of [-1,1]){const k=C(2.65,5,met,cx,8,cz+s*7.6,g);k.rotation.x=Math.PI/2;B(6.4,6,4,met,cx,6.2,cz+s*7.8,g)}}
  else if(ref[0]=='J'){const n=P.length,L=n*5.08,s=ref=='J1'?1:-1,v=mat(0x2f9e4f);B(L,10,9.4,v,cx,5,cz,g);P.forEach(p=>{C(1.7,.5,met,p[0],10.1,p[1],g);B(2.6,.5,.45,nero,p[0],10.25,p[1],g);B(3.4,4.2,.6,nero,p[0],3.6,p[1]+s*4.6,g);C(.6,3.5,filo,p[0],-2.5,p[1],g)})}
}
// --- pannello
const pan=new T.Group();sc.add(pan);
const cv=document.createElement('canvas');cv.width=1850;cv.height=1100;const x=cv.getContext('2d');
const pt=new T.CanvasTexture(cv);pt.encoding=T.sRGBEncoding;pt.anisotropy=8;
function scritte(){x.fillStyle='#dfe1de';x.fillRect(0,0,1850,1100);x.fillStyle='#171717';x.textAlign='center';x.textBaseline='middle';x.font='700 64px "Barlow Condensed","Arial Narrow",sans-serif';
 const s=(t,X,Y)=>x.fillText(t,925+X*10,550-Y*10);s('CELLA 1',-68,4.5);s('CELLA 2',-68,-49);s('CELLA 3',68,4.5);s('CELLA 4',68,-49);s('C1',-27,-11);s('C2',-27,-37);s('C3',27,-11);s('C4',27,-37);s('ON',0,-11);s('OFF',0,-37);
 x.font='700 46px "Barlow Condensed","Arial Narrow",sans-serif';s('GUASTO CAVO',0,-51.5);s('TEST',-42,-24);s('TEST',42,-24);pt.needsUpdate=true;redraw()}
const al=mat(0xcfd2cf,{metalness:.35});const lam=B(185,110,2,[al,al,al,al,mat(0xd4d6d3,{map:pt}),al],0,0,0,pan);lam.userData.n='Pannello in alluminio (misure stimate: 185 × 110 mm)';
const spie=[[-68,26],[-68,-27],[68,26],[68,-27]].map(([X,Y],i)=>{const g=new T.Group();g.position.set(X,Y,0);g.userData.n='LP'+(i+1)+' · spia rossa cella '+(i+1)+', 24 V';pan.add(g);
 B(33,33,7,mat(0x6e0d14),0,0,4.5,g);const l=B(24,24,5,mat(0x9a141d,{roughness:.25}),0,0,9.5,g);const c=C(12.5,38,mat(0xd9dadc),0,0,-20,g);c.rotation.x=Math.PI/2;const d=mesh(new T.CylinderGeometry(17,17,4,8),met,0,0,-3.5,g);d.rotation.x=Math.PI/2;return l.material});
const lg=new T.Group();lg.position.set(0,-45,0);lg.userData.n='LG · LED giallo GUASTO: cavo interrotto';pan.add(lg);const lgm=mat(0x8a6a12,{roughness:.25});{const a=C(3.6,1.4,met,0,0,1.6,lg);a.rotation.x=Math.PI/2;mesh(new T.SphereGeometry(2.5,24,14),lgm,0,0,2.6,lg)}
const bz=new T.Group();bz.position.set(0,24,0);bz.userData.n='BZ1 · cicalino Sonalert';pan.add(bz);
const hz=(r,h,m,z)=>{const o=C(r,h,m,0,0,z,bz);o.rotation.x=Math.PI/2};hz(21.5,11,nero,6);hz(16,.6,mat(0xa08a3c,{metalness:.5}),11.6);hz(19,20,nero,-11);
for(const r of [5,10,15.5]){mesh(new T.TorusGeometry(r,.9,8,48),nero,0,0,12,bz)}for(let i=0;i<3;i++){const o=B(1.4,16,1.4,nero,Math.sin(i*2.094)*8,Math.cos(i*2.094)*8,12,bz);o.rotation.z=-i*2.094}
const leva=(X,n)=>{const g=new T.Group();g.position.set(X,-24,0);g.userData.n=n;pan.add(g);const a=C(6.5,2.5,met,0,0,2,g);a.rotation.x=Math.PI/2;const f=C(3.6,8,met,0,0,4,g);f.rotation.x=Math.PI/2;B(12,24,15,nero,0,0,-9,g);const p=new T.Group();p.position.z=6;g.add(p);const l=C(2.3,15,met,0,0,7,p,1.4);l.rotation.x=Math.PI/2;return p};
const lv=[leva(-27,'S2 · leva TEST celle 1 e 2'),leva(27,'S3 · leva TEST celle 3 e 4'),leva(0,'S1 · interruttore ON/OFF (mancante sull’originale)')];
for(const X of [-45.5,45.5])for(const Y of [-40.5,40.5]){const o=C(2.8,44,met,X,Y,-22.5,sc);o.rotation.x=Math.PI/2;pan.add(o)}
// --- viste e comandi
const con=new T.OrbitControls(cam,ren.domElement);con.enablePan=false;con.minDistance=90;con.maxDistance=700;
ren.domElement.addEventListener('wheel',e=>{if(!e.ctrlKey)e.stopImmediatePropagation()},{capture:true,passive:true});
const VISTE={fronte:[[72,40,245],[0,0,-15],1],retro:[[-95,66,-245],[0,0,-25],1],scheda:[[-40,62,-205],[0,0,-46],0],piste:[[15,20,155],[0,0,-46],0]};
const kf=()=>Math.max(1,1.45/cam.aspect);let anim=0,vista='fronte';const calmo=matchMedia('(prefers-reduced-motion:reduce)').matches;
redraw=()=>ren.render(sc,cam);con.addEventListener('change',()=>redraw());
function vai(n,secco){vista=n;const [p,t,v]=VISTE[n];pan.visible=!!v;const T1=new T.Vector3(...t),P1=new T.Vector3(...p).sub(T1).multiplyScalar(kf()).add(T1),P2=cam.position.clone(),T2=con.target.clone(),s0=performance.now();cancelAnimationFrame(anim);
 document.querySelectorAll('[data-v]').forEach(e=>e.setAttribute('aria-pressed',e.dataset.v==n));
 const c1=new T.Spherical().setFromVector3(P1.clone().sub(T1)),c2=new T.Spherical().setFromVector3(P2.sub(T2));let dt=c1.theta-c2.theta;dt=Math.atan2(Math.sin(dt),Math.cos(dt));
 const f=w=>{const k=secco||calmo?1:Math.min(1,(w-s0)/700),e=k*k*(3-2*k);con.target.lerpVectors(T2,T1,e);cam.position.setFromSpherical(new T.Spherical(c2.radius+(c1.radius-c2.radius)*e,c2.phi+(c1.phi-c2.phi)*e,c2.theta+dt*e)).add(con.target);con.update();redraw();if(k<1)anim=requestAnimationFrame(f)};f(s0)}
document.querySelectorAll('[data-v]').forEach(e=>e.onclick=()=>vai(e.dataset.v));
const zoom=k=>{cam.position.sub(con.target).multiplyScalar(k).add(con.target);con.update();redraw()};document.getElementById('zp').onclick=()=>zoom(.8);document.getElementById('zm').onclick=()=>zoom(1.25);
// tocco su un componente: nome e valore
const ray=new T.Raycaster();let giu,acceso=[];
ren.domElement.addEventListener('pointerdown',e=>giu=[e.clientX,e.clientY]);
ren.domElement.addEventListener('pointerup',e=>{if(!giu||Math.hypot(e.clientX-giu[0],e.clientY-giu[1])>6)return;const r=ren.domElement.getBoundingClientRect();
 ray.setFromCamera({x:(e.clientX-r.left)/r.width*2-1,y:1-(e.clientY-r.top)/r.height*2},cam);
 let o=ray.intersectObjects([...(pan.visible?pan.children:[]),...pcb.children],true)[0]?.object;while(o&&!o.userData.n)o=o.parent;
 acceso.forEach(q=>sc.remove(q));acceso=[];if(o){info.textContent=o.userData.n;if(o.isGroup){const h=new T.BoxHelper(o,0xffd84a);acceso=[h];sc.add(h)}}else info.textContent='Tocca un componente per sapere che cos’è.';redraw()});
const ro3=new ResizeObserver(()=>{const w=box.clientWidth,h=box.clientHeight;if(!w||!h)return;const k0=kf();ren.setSize(w,h);cam.aspect=w/h;cam.position.sub(con.target).multiplyScalar(kf()/k0).add(con.target);cam.updateProjectionMatrix();redraw()});ro3.observe(box);
window.aggiorna3d=(a,any,pw,test,gu)=>{lgm.color.copy(col(gu?0xffd21a:0x8a6a12));lgm.emissive.copy(col(gu?0xe0a800:0));spie.forEach((m,i)=>{m.color.copy(col(a[i]?0xff3a28:0x9a141d));m.emissive.copy(col(a[i]?0xe01a10:0))});lv[0].rotation.x=(test[1]?1:0)*.4-(test[0]?1:0)*.4;lv[1].rotation.x=(test[3]?1:0)*.4-(test[2]?1:0)*.4;lv[2].rotation.x=pw?-.4:.4;redraw()};
cam.aspect=box.clientWidth/box.clientHeight;cam.updateProjectionMatrix();cam.position.set(72,40,245);scritte();document.fonts?.load('700 64px "Barlow Condensed"').then(scritte,()=>{});vai('fronte',true);window.ridisegna?.();
info.textContent='Trascina per ruotare. Tocca un componente per sapere che cos’è.';
}catch(e){console.error(e);info.textContent='Il modello 3D non è disponibile in questo browser: serve WebGL.'}
}

// Modello 3D: pannello (proporzioni stimate dalle foto) + scheda (posizioni prese dal file KiCad). Unità: mm.
{
const PARTI=[["D3","1N4007",[[51.9,43.5],[51.9,53.66]]],["Q7","2N1711",[[69.76,34.0],[72.3,36.54],[74.84,34.0]]],["DZ1","1N4742A",[[26.0,46.0],[15.84,46.0]]],["R5","4k7",[[46.3,43.5],[46.3,53.66]]],["Q2","2N1711",[[34.96,22.5],[37.5,25.04],[40.04,22.5]]],["C1","100uF 50V",[[14.0,53.0],[17.5,53.0]]],["R3","47",[[83.0,53.0],[93.16,53.0]]],["F1","2 A ritardato",[[7.5,20.5],[7.5,43.0]]],["RV1","5k",[[17.0,66.0],[14.46,66.0],[11.92,66.0]]],["Q6","2N1711",[[58.16,22.5],[60.7,25.04],[63.24,22.5]]],["D4","1N4007",[[63.5,43.5],[63.5,53.66]]],["C3","22uF 63V",[[87.0,58.5],[89.5,58.5]]],["R6","4k7",[[57.9,43.5],[57.9,53.66]]],["J1","Morsettiera 12 poli",[[22.0,83.0],[27.08,83.0],[32.16,83.0],[37.24,83.0],[42.32,83.0],[47.4,83.0],[52.48,83.0],[57.56,83.0],[62.64,83.0],[67.72,83.0],[72.8,83.0],[77.88,83.0]]],["C7","100uF 16V",[[68.9,61.0],[71.4,61.0]]],["R11","10k",[[75.9,58.8],[75.9,63.88]]],["R1","820",[[28.5,19.0],[28.5,31.7]]],["C2","100uF 50V",[[24.0,53.0],[27.5,53.0]]],["R8","10k",[[41.1,58.8],[41.1,63.88]]],["C5","100uF 16V",[[45.7,61.0],[48.2,61.0]]],["R10","10k",[[64.3,58.8],[64.3,63.88]]],["D2","1N4007",[[40.3,43.5],[40.3,53.66]]],["R4","4k7",[[34.7,43.5],[34.7,53.66]]],["Q8","2N1711",[[69.76,22.5],[72.3,25.04],[74.84,22.5]]],["Q9","TIP31C",[[15.5,40.5],[18.04,40.5],[20.58,40.5]]],["D7","1N4007",[[83.0,65.5],[93.16,65.5]]],["Q5","2N1711",[[58.16,34.0],[60.7,36.54],[63.24,34.0]]],["Q3","2N1711",[[46.56,34.0],[49.1,36.54],[51.64,34.0]]],["Q1","2N1711",[[34.96,34.0],[37.5,36.54],[40.04,34.0]]],["D6","P6KE36A",[[17.0,33.0],[17.0,20.3]]],["J2","Morsettiera 14 poli",[[83.0,7.0],[77.92,7.0],[72.84,7.0],[67.76,7.0],[62.68,7.0],[57.6,7.0],[52.52,7.0],[47.44,7.0],[42.36,7.0],[37.28,7.0],[32.2,7.0],[27.12,7.0],[22.04,7.0],[16.96,7.0]]],["C6","100uF 16V",[[57.3,61.0],[59.8,61.0]]],["K1","Finder 40.52 24 VCC",[[83.5,25.5],[83.5,30.5],[83.5,20.5],[91.0,25.5],[91.0,30.5],[91.0,20.5],[83.5,45.5],[91.0,45.5]]],["C4","100uF 16V",[[34.1,61.0],[36.6,61.0]]],["R7","4k7",[[69.5,43.5],[69.5,53.66]]],["R2","220",[[6.0,53.0],[6.0,63.16]]],["Q4","2N1711",[[46.56,22.5],[49.1,25.04],[51.64,22.5]]],["D1","1N4007",[[23.0,20.5],[23.0,30.66]]],["R9","10k",[[52.7,58.8],[52.7,63.88]]],["D5","1N4007",[[75.1,43.5],[75.1,53.66]]]];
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
const FASCE={R1:[0x888888,0xcc2222,0x7a3b12],R2:[0xcc2222,0xcc2222,0x7a3b12],R3:[0xe8c21a,0x7a3aa8,0x111111]};
for(const [ref,val,P0] of PARTI){
  const P=P0.map(([x,y])=>[x-50,y-45]),g=new T.Group(),[a,b]=P,cx=(a[0]+P[P.length-1][0])/2,cz=(a[1]+P[P.length-1][1])/2;g.userData.n=ref+' · '+val;pcb.add(g);
  if(/^R(8|9|10|11)$/.test(ref)){const Y=4.2,m=mat(0xd9b98a);C(1.25,6.3,m,a[0],Y,a[1],g);[0x7a3b12,0x111111,0xf08a1c].forEach((c,i)=>C(1.3,.55,mat(c),a[0],Y+1.9-i*1.1,a[1],g));C(1.3,.55,mat(0xc9a227),a[0],Y-2,a[1],g);C(.4,3,filo,a[0],Y+3.9,a[1],g);const k=C(.4,5.08,filo,cx,Y+5.4,cz,g);k.rotation.x=Math.PI/2;C(.4,Y+7,filo,b[0],(Y+3.8)/2,b[1],g)}
  else if(ref[0]=='R'&&ref!='RV1'){const gr=ref=='R1',f=FASCE[ref]||[0xe8c21a,0x7a3aa8,0xcc2222];assiale(g,a,b,gr?1.6:1.25,gr?9:6.3,mat(0xd9b98a),[...f.map((c,i)=>[-1.9+i*1.1,.55,c]),[2,.55,0xc9a227]])}
  else if(ref[0]=='D'){const t=ref=='D6';assiale(g,a,b,t?1.8:1.35,t?7.6:5.2,nero,[[t?-2.6:-1.7,.7,0xd8d8d8]])}
  else if(ref=='Q9'){B(10,9,4.5,nero,cx,8.5,cz-1,g);B(10,15.5,1.3,met,cx,11.8,cz-3.5,g);P.forEach(p=>B(.9,7,.6,filo,p[0],1,p[1],g))}
  else if(ref[0]=='Q'){C(4,6.3,met,cx,4.4,cz,g);C(4.6,.7,met,cx,1.6,cz,g);const t=B(1.6,.6,.9,met,cx-3.5,1.6,cz-3.5,g);t.rotation.y=-Math.PI/4;P.forEach(p=>pin(p[0],p[1],1.4,g))}
  else if(/^C\d$/.test(ref)){const r=ref=='C3'?2.5:ref<'C3'?4:3.15,h=11.2,m=mat(0x1f5fa8);C(r,h,m,cx,h/2+.2,cz,g);C(r*.88,.1,met,cx,h+.27,cz,g);B(.5,h*.9,r*.8,mat(0xdfe6ee),cx+r-.2,h/2,cz,g);P.forEach(q=>pin(q[0],q[1],.5,g))}
  else if(ref=='RV1'){B(9.5,10,4.8,mat(0x2b5fb0),cx,5.2,cz,g);C(1.1,1.2,mat(0xd6a93a,{metalness:.6}),cx-3.2,10.6,cz,g);P.forEach(q=>pin(q[0],q[1],.5,g))}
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
 x.font='700 46px "Barlow Condensed","Arial Narrow",sans-serif';s('TEST',-42,-24);s('TEST',42,-24);pt.needsUpdate=true;redraw()}
const al=mat(0xcfd2cf,{metalness:.35});const lam=B(185,110,2,[al,al,al,al,mat(0xd4d6d3,{map:pt}),al],0,0,0,pan);lam.userData.n='Pannello in alluminio (misure stimate: 185 × 110 mm)';
const spie=[[-68,26],[-68,-27],[68,26],[68,-27]].map(([X,Y],i)=>{const g=new T.Group();g.position.set(X,Y,0);g.userData.n='LP'+(i+1)+' · spia rossa cella '+(i+1)+', 24 V';pan.add(g);
 B(33,33,7,mat(0x6e0d14),0,0,4.5,g);const l=B(24,24,5,mat(0x9a141d,{roughness:.25}),0,0,9.5,g);const c=C(12.5,38,mat(0xd9dadc),0,0,-20,g);c.rotation.x=Math.PI/2;const d=mesh(new T.CylinderGeometry(17,17,4,8),met,0,0,-3.5,g);d.rotation.x=Math.PI/2;return l.material});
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
window.aggiorna3d=(a,any,pw,test)=>{spie.forEach((m,i)=>{m.color.copy(col(a[i]?0xff3a28:0x9a141d));m.emissive.copy(col(a[i]?0xe01a10:0))});lv[0].rotation.x=(test[1]?1:0)*.4-(test[0]?1:0)*.4;lv[1].rotation.x=(test[3]?1:0)*.4-(test[2]?1:0)*.4;lv[2].rotation.x=pw?-.4:.4;redraw()};
cam.aspect=box.clientWidth/box.clientHeight;cam.updateProjectionMatrix();cam.position.set(72,40,245);scritte();document.fonts?.load('700 64px "Barlow Condensed"').then(scritte,()=>{});vai('fronte',true);window.ridisegna?.();
info.textContent='Trascina per ruotare. Tocca un componente per sapere che cos’è.';
}catch(e){console.error(e);info.textContent='Il modello 3D non è disponibile in questo browser: serve WebGL.'}
}

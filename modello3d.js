// Modello 3D: pannello (proporzioni stimate dalle foto) + scheda (posizioni prese dal file KiCad). Unità: mm, piano del banco a y = 0.
{
const PARTI=[["R4","3k3",[[29.0,21.0],[39.16,21.0]]],["R20","47k",[[64.0,58.5],[74.16,58.5]]],["R22","1k5 0,6W",[[8.0,58.0],[18.16,58.0]]],["D10","LED rosso 3 mm",[[79.0,68.0],[81.54,68.0]]],["F1","2 A ritardato",[[7.5,20.0],[7.5,42.5]]],["R15","3k3",[[41.3,36.9],[51.46,36.9]]],["K1","Finder 40.52 24 VCC",[[83.5,25.0],[83.5,30.0],[83.5,20.0],[91.0,25.0],[91.0,30.0],[91.0,20.0],[83.5,45.0],[91.0,45.0]]],["R3","ponticello di filo",[[69.0,46.0],[79.16,46.0]]],["R14","3k3",[[41.3,31.6],[51.46,31.6]]],["D7","1N4007",[[83.0,54.0],[93.16,54.0]]],["D8","LED rosso 3 mm",[[65.0,68.0],[67.54,68.0]]],["C4","220uF 16V",[[25.0,46.5],[27.5,46.5]]],["R12","3k3",[[41.3,21.0],[51.46,21.0]]],["J1","Morsettiera 12 poli",[[22.0,83.0],[27.08,83.0],[32.16,83.0],[37.24,83.0],[42.32,83.0],[47.4,83.0],[52.48,83.0],[57.56,83.0],[62.64,83.0],[67.72,83.0],[72.8,83.0],[77.88,83.0]]],["U2","LM339N",[[27.0,67.5],[29.54,67.5],[32.08,67.5],[34.62,67.5],[37.16,67.5],[39.7,67.5],[42.24,67.5],[42.24,59.88],[39.7,59.88],[37.16,59.88],[34.62,59.88],[32.08,59.88],[29.54,59.88],[27.0,59.88]]],["R6","3k3",[[29.0,31.6],[39.16,31.6]]],["C5","220uF 16V",[[36.0,46.5],[38.5,46.5]]],["DZ2","1N4742A",[[18.2,62.0],[8.04,62.0]]],["C7","220uF 16V",[[58.0,46.5],[60.5,46.5]]],["R11","4k7",[[65.0,43.4],[65.0,48.48]]],["J2","Morsettiera 16 poli",[[88.1,7.0],[83.02,7.0],[77.94,7.0],[72.86,7.0],[67.78,7.0],[62.7,7.0],[57.62,7.0],[52.54,7.0],[47.46,7.0],[42.38,7.0],[37.3,7.0],[32.22,7.0],[27.14,7.0],[22.06,7.0],[16.98,7.0],[11.9,7.0]]],["R16","3k3",[[49.0,57.5],[59.16,57.5]]],["R19","3k3",[[49.0,68.9],[59.16,68.9]]],["R18","3k3",[[49.0,65.1],[59.16,65.1]]],["C2","100uF 50V",[[8.0,69.5],[11.5,69.5]]],["C1","100uF 50V",[[11.0,49.5],[14.5,49.5]]],["R8","4k7",[[32.0,43.4],[32.0,48.48]]],["DZ1","1N4742A",[[25.0,38.0],[14.84,38.0]]],["R7","3k3",[[29.0,36.9],[39.16,36.9]]],["R13","3k3",[[41.3,26.3],[51.46,26.3]]],["D11","LED rosso 3 mm",[[86.0,68.0],[88.54,68.0]]],["R21","1k8",[[64.0,62.2],[74.16,62.2]]],["R5","3k3",[[29.0,26.3],[39.16,26.3]]],["R17","3k3",[[49.0,61.3],[59.16,61.3]]],["R10","4k7",[[54.0,43.4],[54.0,48.48]]],["D6","P6KE36A",[[17.0,33.0],[17.0,20.3]]],["R9","4k7",[[43.0,43.4],[43.0,48.48]]],["D9","LED rosso 3 mm",[[72.0,68.0],[74.54,68.0]]],["C6","220uF 16V",[[47.0,46.5],[49.5,46.5]]],["U1","ULN2803A",[[55.0,20.0],[55.0,22.54],[55.0,25.08],[55.0,27.62],[55.0,30.16],[55.0,32.7],[55.0,35.24],[55.0,37.78],[55.0,40.32],[62.62,40.32],[62.62,37.78],[62.62,35.24],[62.62,32.7],[62.62,30.16],[62.62,27.62],[62.62,25.08],[62.62,22.54],[62.62,20.0]]],["R1","820 1W",[[24.0,20.0],[24.0,32.7]]]];
const box=document.getElementById('v3'),info=document.getElementById('i3'),misure=document.getElementById('misure');
try{
const T=THREE,V=T.Vector3,ren=new T.WebGLRenderer({antialias:true}),sc=new T.Scene(),cam=new T.PerspectiveCamera(35,1,4,6000);
ren.setPixelRatio(Math.min(devicePixelRatio,2));ren.outputEncoding=T.sRGBEncoding;ren.toneMapping=T.ACESFilmicToneMapping;
ren.shadowMap.enabled=true;ren.shadowMap.type=T.PCFShadowMap;ren.shadowMap.autoUpdate=false;box.append(ren.domElement);
let redraw=()=>{},luce=1;const ombre=()=>{ren.shadowMap.needsUpdate=true};
// ---------- studio fotografico: pannelli luminosi che si riflettono sui metalli
{const st=new T.Scene(),g=new T.SphereGeometry(20,32,24),cc=[];
 for(let i=0;i<g.attributes.position.count;i++){const z=g.attributes.position.getY(i)/20,k=z>0?.16+.34*z:.1;cc.push(k*(z>0?1:1.5),k*1.02,k*(z>0?1.06:.6))}
 g.setAttribute('color',new T.Float32BufferAttribute(cc,3));st.add(new T.Mesh(g,new T.MeshBasicMaterial({vertexColors:true,side:T.BackSide})));
 for(const [x,y,z,w,h,i,c] of [[2,13,3,11,8,7,[1,.97,.92]],[13,5,7,6,11,5,[1,.95,.88]],[-13,5,4,3,13,4.5,[.9,.96,1]],[3,3,-13,14,3,2.4,[1,1,1]],[-4,3,14,7,4,2.4,[1,.98,.95]],[-12,6,-9,5,8,3,[1,.97,.92]]]){
  const p=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(i*c[0],i*c[1],i*c[2]),side:T.DoubleSide}));p.position.set(x,y,z);p.lookAt(0,0,0);st.add(p)}
 const pm=new T.PMREMGenerator(ren);sc.environment=pm.fromScene(st,.025).texture;pm.dispose()}
// ---------- materiali
const col=c=>new T.Color(c).convertSRGBToLinear(),mats=[],
 mat=(c,o={},k=1)=>{const m=new T.MeshPhysicalMaterial({color:col(c),roughness:.5,metalness:0,...o});m.userData.k=k;mats.push(m);return m},
 tavola=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.anisotropy=8;return t};
const ferro=mat(0xc8cacc,{metalness:1,roughness:.3}),filo=mat(0xd4d5d6,{metalness:1,roughness:.34}),stagno=mat(0xcfd1d3,{metalness:1,roughness:.24}),cromo=mat(0xe6e8ea,{metalness:1,roughness:.13},1.15),ottone=mat(0xcda455,{metalness:1,roughness:.34}),rame=mat(0xcd6e3c,{metalness:1,roughness:.34}),
 nero=mat(0x1b1c1e,{roughness:.46}),lucido=mat(0x17181a,{roughness:.2,clearcoat:.6}),chip=mat(0x242528,{roughness:.62}),nylon=mat(0x202123,{roughness:.5}),avorio=mat(0xe2e0d6,{roughness:.5}),
 verde=mat(0x2c9a45,{roughness:.36,clearcoat:.15}),buio=mat(0x0c2413,{roughness:.9}),argento=mat(0xc4c6c8,{metalness:.5,roughness:.4});
const mesh=(g,m,x,y,z,p,ombra=true)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=ombra;o.receiveShadow=true;p.add(o);return o};
const B=(w,h,d,m,x,y,z,p)=>mesh(new T.BoxGeometry(w,h,d),m,x,y,z,p),C=(r,h,m,x,y,z,p,r2=r,n=40)=>mesh(new T.CylinderGeometry(r,r2,h,n),m,x,y,z,p);
function rett(w,h,r,s=new T.Shape()){const a=w/2,b=h/2;s.moveTo(-a+r,-b);s.lineTo(a-r,-b);s.absarc(a-r,-b+r,r,-Math.PI/2,0);s.lineTo(a,b-r);s.absarc(a-r,b-r,r,0,Math.PI/2);s.lineTo(-a+r,b);s.absarc(-a+r,b-r,r,Math.PI/2,Math.PI);s.lineTo(-a,-b+r);s.absarc(-a+r,-b+r,r,Math.PI,Math.PI*1.5);return s}
// parallelepipedo a spigoli smussati, profondità lungo z, centrato
function S(w,h,d,m,x,y,z,p,r=.3,angolo=.01){const g=new T.ExtrudeGeometry(rett(w-2*r,h-2*r,Math.max(angolo,.01)),{depth:d-2*r,bevelEnabled:true,bevelSize:r,bevelThickness:r,bevelSegments:3,curveSegments:8});g.translate(0,0,-(d-2*r)/2);return mesh(g,m,x,y,z,p)}
const giro=(q,m,x,y,z,p,n=48)=>mesh(new T.LatheGeometry(q.map(v=>new T.Vector2(Math.max(v[0],1e-3),v[1])),n),m,x,y,z,p);
function tubo(q,r,m,p,piega=.8){q=q.map(v=>new V(...v));const c=new T.CurvePath();let da=q[0];
 for(let i=1;i<q.length-1;i++){const a=q[i-1],b=q[i],e=q[i+1],d=Math.min(piega,a.distanceTo(b)*.45,b.distanceTo(e)*.45),s=b.clone().add(a.clone().sub(b).setLength(d)),f=b.clone().add(e.clone().sub(b).setLength(d));c.add(new T.LineCurve3(da,s));c.add(new T.QuadraticBezierCurve3(s,b,f));da=f}
 c.add(new T.LineCurve3(da,q[q.length-1]));return mesh(new T.TubeGeometry(c,q.length*12,r,8),m,0,0,0,p)}
// etichetta piana: a destra lungo u, in alto lungo v
function scritta(w,h,u,v,x,y,z,p,f,o={}){const t=tavola(Math.round(w*o.q||w*40),Math.round(h*o.q||h*40),f),m=mat(0xffffff,{map:t,transparent:true,roughness:.6,polygonOffset:true,polygonOffsetFactor:-2},.6),e=mesh(new T.PlaneGeometry(w,h),m,x,y,z,p,false);e.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(new V(...u),new V(...v),new V(...u).cross(new V(...v))));return e}
const TESTO='"Barlow Semi Condensed","Arial Narrow",sans-serif';
// ---------- banco, sfondo, sole, moneta
function legno(x,W,H){                     // assi di faggio: venature allungate, ripetibili
  const caso=new Float32Array(65536);let q=7;for(let i=0;i<65536;i++){q=(q*16807)%2147483647;caso[i]=q/2147483647}
  const rum=(u,v,pu,s)=>{const a=Math.floor(u),b=Math.floor(v),f=u-a,g=v-b,h=f*f*(3-2*f),k=g*g*(3-2*g),c=(i,j)=>caso[((i%pu+pu)%pu*131+(j&255)*257+s*911)&65535];
    return(c(a,b)*(1-h)+c(a+1,b)*h)*(1-k)+(c(a,b+1)*(1-h)+c(a+1,b+1)*h)*k};
  const im=x.createImageData(W,H),d=im.data,assi=5;
  for(let j=0;j<H;j++){const v=j/H*assi,n=Math.floor(v),f=v-n,giunto=Math.min(f,1-f)*H/assi,tono=.9+.16*caso[n*37+5];
    for(let i=0;i<W;i++){const u=i/W,o=rum(u*4,v*3,4,n+1),vena=rum(u*6+n,v*(26+8*n%5)+o*5,6,n+2),fine=rum(u*48,v*150,48,n+9),poro=rum(u*90,v*190,90,n+20)>.86?.1:0;
      const k=tono*(.72+.2*vena+.14*fine-poro)*(giunto<.8?.6:giunto<2?.9:1),p=4*(j*W+i);d[p]=232*k;d[p+1]=(178+10*o)*k;d[p+2]=(118+14*o)*k;d[p+3]=255}}
  x.putImageData(im,0,0);
}
const tLegno=tavola(1024,1024,legno);tLegno.wrapS=tLegno.wrapT=T.RepeatWrapping;tLegno.repeat.setScalar(3.6);tLegno.rotation=.12;
const mBanco=new T.MeshStandardMaterial({color:0xd8d4ce,map:tLegno,roughness:.56,transparent:true});
mBanco.onBeforeCompile=q=>{q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vQ;').replace('#include <begin_vertex>','#include <begin_vertex>\nvQ=position.xy;');
 q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vQ;').replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.a*=1.-smoothstep(300.,860.,length(vQ));')};
const banco=new T.Mesh(new T.PlaneGeometry(1800,1800),mBanco);banco.rotation.x=-Math.PI/2;banco.receiveShadow=true;banco.renderOrder=-2;
const contatto=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({transparent:true,depthWrite:false,map:tavola(128,128,(x,W)=>{const g=x.createRadialGradient(64,64,6,64,64,64);g.addColorStop(0,'rgba(0,0,0,.6)');g.addColorStop(.55,'rgba(0,0,0,.28)');g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,W,W)})}));contatto.rotation.x=-Math.PI/2;contatto.renderOrder=-1;
const uSfondo={luce:{value:1}},sfondo=new T.Mesh(new T.SphereGeometry(3000,32,20),new T.ShaderMaterial({uniforms:uSfondo,side:T.BackSide,depthWrite:false,
 vertexShader:'varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'varying vec3 vD;uniform float luce;void main(){float z=normalize(vD).y;vec3 g=mix(vec3(.60,.62,.63),vec3(.80,.82,.83),smoothstep(-.25,.5,z)),b=mix(vec3(.035,.038,.045),vec3(.075,.082,.095),smoothstep(-.3,.6,z));gl_FragColor=vec4(mix(b,g,luce),1.);}'}));sfondo.renderOrder=-3;
const sole=new T.DirectionalLight(0xfff1de,2);sole.castShadow=true;sole.shadow.mapSize.set(2048,2048);sole.shadow.radius=3.2;sole.shadow.normalBias=.25;sole.shadow.bias=-.0006;
Object.assign(sole.shadow.camera,{left:-170,right:170,top:170,bottom:-170,near:50,far:900});sole.target.position.set(0,30,-20);
const mMoneta=[mat(0xd9bd6a,{metalness:1,roughness:.36}),mat(0xffffff,{metalness:1,roughness:.34,map:tavola(512,512,(x,W)=>{const c=W/2;x.fillStyle='#d9bd6a';x.fillRect(0,0,W,W);x.fillStyle='#c9cbcb';x.beginPath();x.arc(c,c,W*.36,0,7);x.fill();x.strokeStyle='#8d7a3c';x.lineWidth=5;x.stroke();x.beginPath();x.arc(c,c,W*.485,0,7);x.stroke();
 x.fillStyle='#7f8484';x.font='600 250px Barlow,sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText('1',c-84,c+12);x.font='600 92px Barlow,sans-serif';x.fillText('EURO',c+54,c+20);x.fillStyle='#9a8545';for(let i=0;i<12;i++){x.beginPath();x.arc(c+W*.425*Math.cos(i*Math.PI/6),c+W*.425*Math.sin(i*Math.PI/6),9,0,7);x.fill()}})})];
const moneta=mesh(new T.CylinderGeometry(11.625,11.625,2.33,72),[mMoneta[0],mMoneta[1],mMoneta[1]],0,1.17,0,sc);moneta.userData.n='Moneta da 1 euro, per la scala: 23 mm';
sc.add(sfondo,banco,contatto,sole,sole.target);
// ---------- scheda: X = x-50, Z = y-45, componenti verso +Y
const pcb=new T.Group();sc.add(pcb);
const tl=new T.TextureLoader(),tex=u=>{const t=tl.load(u,()=>redraw());t.encoding=T.sRGBEncoding;t.anisotropy=8;return t};
const lato=mat(0xa9a866,{roughness:.6}),sotto=tex('scheda-sotto.jpg');sotto.wrapT=T.RepeatWrapping;sotto.repeat.y=-1;
const pelle=(m,k=.62)=>mat(0xb4b4b4,{map:m,roughness:.55,clearcoat:.35,clearcoatRoughness:.2},k);
B(100,1.6,90,[lato,lato,pelle(tex('scheda-sopra.jpg')),pelle(sotto,.3),lato,lato],0,-.8,0,pcb).userData.n='Circuito stampato 100 × 90 mm, doppia faccia';
// saldature: un cono di stagno per ogni piazzola
{const P=PARTI.flatMap(p=>p[2]),g=new T.LatheGeometry([[.01,2.1],[.32,2.05],[.36,1.3],[.5,.85],[.78,.32],[.95,0]].reverse().map(v=>new T.Vector2(...v)),20),s=new T.InstancedMesh(g,stagno,P.length),s2=new T.InstancedMesh(g,stagno,P.length),m=new T.Matrix4();
 P.forEach(([x,y],i)=>{s.setMatrixAt(i,m.makeScale(1,-1,-1).setPosition(x-50,-1.58,y-45));s2.setMatrixAt(i,m.makeScale(.8,.12,.8).setPosition(x-50,0,y-45))});s.receiveShadow=s.castShadow=true;s.userData.n='Saldature: '+P.length+' piazzole';pcb.add(s,s2)}
const COL={n:'#151414',m:'#6b3617',r:'#b81f1c',a:'#e8721b',g:'#e6c62a',v:'#2b8040',V:'#5f3486',G:'#7c7e82',o:'#b58a3a'},beige=0xdcbd8e,blu=0x6fa3c8;
function corpoR(L,r,cod,base){ // corpo di resistenza con le fasce, asse lungo y
 const R=e=>e<.6?r*(.62+.38*Math.sqrt(Math.max(0,e)/.6)):e<1.4?r:e<1.9?r-(e-1.4)*.26*r:r*.87,q=[];for(let i=0;i<=48;i++){const y=-L/2+L*i/48;q.push([i%48?R(Math.min(y+L/2,L/2-y)):.4,y])}
 const n=cod.length,pos=n>4?[.13,.3,.43,.56,.84]:[.13,.35,.52,.82],t=tavola(8,256,(x,w,h)=>{x.fillStyle='#'+new T.Color(base).getHexString();x.fillRect(0,0,w,h);pos.forEach((p,i)=>{x.fillStyle=COL[cod[i]];x.fillRect(0,h*(1-p)-h*.046,w,h*.092)})});
 return[q,mat(0xffffff,{map:t,roughness:.34,clearcoat:.4})]}
const FASCE={R1:'Grmo',R20:'gVnrm',R21:'mGnmm',R22:'mvnmm'};let cas=4;const caso=()=>(cas=(cas*16807)%2147483647)/2147483647;
function assiale(g,a,b,r,len,rf){ // gruppo con l'asse x lungo le due piazzole, e i reofori piegati
 const s=new T.Group(),y=r+.15+caso()*.12;s.position.set((a[0]+b[0])/2,y,(a[1]+b[1])/2);s.rotation.y=-Math.atan2(b[1]-a[1],b[0]-a[0])+(caso()-.5)*.02;g.add(s);
 tubo([[a[0],-1,a[1]],[a[0],y,a[1]],[b[0],y,b[1]],[b[0],-1,b[1]]],rf,filo,g,1);return s}
const sdraia=o=>{o.rotation.z=-Math.PI/2;return o},led=[];
const vLed=()=>mat(0xd01a14,{transparent:true,opacity:.86,roughness:.12,clearcoat:1});
for(const [ref,val,P0] of PARTI){
 const P=P0.map(([x,y])=>[x-50,y-45]),g=new T.Group(),[a,b]=P,cx=(a[0]+P[P.length-1][0])/2,cz=(a[1]+P[P.length-1][1])/2,xs=P.map(q=>q[0]),zs=P.map(q=>q[1]),mx=(Math.min(...xs)+Math.max(...xs))/2,mz=(Math.min(...zs)+Math.max(...zs))/2;g.userData.n=ref+' · '+val;pcb.add(g);
 if(/^R(8|9|10|11)$/.test(ref)){const [q,m]=corpoR(6.3,1.25,'gVro',beige);const c=giro(q,m,a[0],3.75,a[1],g);c.rotation.x=Math.PI;tubo([[a[0],-1,a[1]],[a[0],8.6,a[1]],[b[0],8.6,b[1]],[b[0],-1,b[1]]],.3,filo,g,1.6)}
 else if(ref=='R3')tubo([[a[0],-1,a[1]],[a[0],.8,a[1]],[b[0],.8,b[1]],[b[0],-1,b[1]]],.4,filo,g,.7);
 else if(ref[0]=='R'){const gr=ref=='R1',[q,m]=corpoR(gr?9:6.3,gr?1.6:1.25,FASCE[ref]||'aaro',/R2\d/.test(ref)?blu:beige);sdraia(giro(q,m,0,0,0,assiale(g,a,b,gr?1.6:1.25,0,gr?.38:.3)))}
 else if(/^D(8|9|10|11)$/.test(ref)){const m=vLed();led[+ref.slice(1)-8]=m;giro([[1.9,0],[1.9,.9],[1.5,1],[1.5,3.6],...[1,2,3,4,5,6,7,8].map(k=>[1.5*Math.cos(k*Math.PI/18),3.6+1.5*Math.sin(k*Math.PI/18)]),[0,5.1]],m,cx,1.6,cz,g);
  for(const q of P)tubo([[q[0],-1,q[1]],[q[0],1.8,q[1]]],.25,filo,g);giro([[.3,1.4],[.75,2.2],[.7,2.3],[0,2]],ferro,cx-.5,2,cz,g,16)}
 else if(ref[0]=='D'){const z=ref[1]=='Z',t=ref=='D6',L=z?4.6:t?7.6:5.2,r=t?1.8:z?1.3:1.35,s=assiale(g,a,b,r,0,t?.5:.4),m=z?mat(0xd9652c,{transparent:true,opacity:.72,roughness:.08,clearcoat:1}):nero;
  if(z)for(const k of [-1,1])sdraia(C(.75,1.9,rame,k*1.25,0,0,s));
  sdraia(giro([[.4,-L/2],[r*.86,-L/2+.03],[r,-L/2+.3],[r,L/2-.3],[r*.86,L/2-.03],[.4,L/2]],m,0,0,0,s));const f=C(r+.03,.85,z?nero:argento,-L/2+1.15,0,0,s);sdraia(f)}
 else if(ref[0]=='U'){const n=P.length/2,L=n*2.54,k=new T.Group();k.position.set(mx,0,mz);if(ref=='U2')k.rotation.y=Math.PI/2;g.add(k);
  for(const s of [-1,1])S(2.9,3.9,L-.1,nero,s*3.62,2.45,0,k,.12);for(const s of [-1,1])S(5,2.4,2.4,nero,0,1.8,s*(L/2-1.4),k,.1);
  S(6.35,3.3,L-.45,chip,0,6.6,0,k,.14);C(1.1,.04,nero,0,8.26,-L/2+.9,k);C(.55,.04,nero,-2.1,8.26,-L/2+1.9,k);
  for(let i=0;i<n;i++)for(const s of [-1,1]){const z=(i-(n-1)/2)*2.54;S(1,.26,1.45,ferro,s*3.5,6.55,z,k,.06);S(.26,1.9,1.45,ferro,s*3.95,5.75,z,k,.06);B(.26,1.6,.55,ferro,s*3.95,4.4,z,k)}
  scritta(L-5,5.4,[0,0,1],[1,0,0],0,8.265,.9,k,(x,w,h)=>{x.fillStyle='#aaaba8';x.textAlign='center';x.textBaseline='middle';x.font='600 '+h*.36+'px Barlow,Arial,sans-serif';x.fillText(val,w/2,h*.36);x.font='600 '+h*.24+'px Barlow,Arial,sans-serif';x.fillText(ref=='U1'?'DIP-18':'DIP-14',w/2,h*.74)},{q:30})}
 else if(/^C\d$/.test(ref)){const big=ref=='C1'||ref=='C2',r=big?4:3.15,h=big?11.5:11.2;
  const t=tavola(1024,512,(x,w,H)=>{x.fillStyle='#1d2742';x.fillRect(0,0,w,H);x.fillStyle='#c9ced6';x.fillRect(w*.2,0,w*.1,H);x.fillStyle='#1d2742';for(let i=0;i<4;i++)x.fillRect(w*.235,H*(.12+i*.23),w*.03,H*.1);
   x.fillStyle='#dfe4ea';x.textAlign='center';for(const u of [.5,.86]){x.font='600 78px Barlow,Arial,sans-serif';x.fillText(big?'100µF':'220µF',w*u,H*.36);x.fillText(big?'50V':'16V',w*u,H*.6);x.font='600 60px Barlow,Arial,sans-serif';x.fillText('105°C',w*u,H*.8)}});
  const q=[];for(let i=0;i<=40;i++){const y=h*i/40;q.push([y<.4?r-.35+y*.85:y>h-.5?r-Math.pow((y-h+.5)/.5,2)*.55:y>1&&y<2?r-.24*Math.sin((y-1)*Math.PI):r,y])}
  giro(q,mat(0xffffff,{map:t,roughness:.3,clearcoat:.5}),cx,.25,cz,g,64);giro([[r-.5,h-.15],[r-.75,h+.02],[r-.95,h-.06],[0,h-.06]],ferro,cx,.25,cz,g,64);
  for(const u of [0,1]){const c=B(r*1.2,.05,.2,nero,cx,h+.2,cz,g);c.rotation.y=.4+u*Math.PI/2}for(const p of P)C(.28,2,filo,p[0],0,p[1],g)}
 else if(ref=='K1'){const z0=Math.max(...zs),gz=z0-12;
  S(11,2.2,27.4,mat(0x1c3c60,{roughness:.5}),mx,1.6,gz,g,.15);
  for(const y of [3.5,20.5])S(10,1,11.5,avorio,mx,y,z0-4.6,g,.15);{const q=[];for(let i=0;i<=100;i++)q.push([4.3+.1*Math.abs(Math.sin(i*Math.PI/2)),4+.16*i]);giro(q,rame,mx,0,z0-4.6,g)}
  S(9,1.3,11,ferro,mx,21.7,z0-4.6,g,.15);S(9,19.6,1.3,ferro,mx,12.5,z0-11.2,g,.15);S(9.2,15,.8,avorio,mx,11.5,z0-12.6,g,.1);
  for(const s of [-3.75,3.75]){for(const [d,h,m] of [[15,17,rame],[20,19,ottone],[25,17,rame]])S(3.2,h,.45,m,mx+s,2.7+h/2,z0-d,g,.08);for(const d of [16,19,21,24]){const c=C(1.1,.9,argento,mx+s,17,z0-d,g);c.rotation.x=Math.PI/2}}
  const gu=S(12.4,24.9,29,mat(0x0a50b8,{transparent:true,opacity:.4,roughness:.05,clearcoat:1,clearcoatRoughness:.04},1.3),mx,12.8,gz,g,.5);gu.renderOrder=3;
  scritta(26,10,[0,0,1],[1,0,0],mx,25.27,gz,g,(x,w,h)=>{x.fillStyle='#eef4fa';x.textAlign='center';x.textBaseline='middle';x.font='600 '+h*.25+'px Barlow,Arial,sans-serif';x.fillText('40.52.9.024.0000',w/2,h*.36);x.font='600 '+h*.17+'px Barlow,Arial,sans-serif';x.fillText('24V DC   8A 250V~',w/2,h*.68)},{q:30}).renderOrder=4}
 else if(ref=='F1'){S(9.4,3.2,22.6,nero,cx,1.7,cz,g,.3);for(const s of [-1,1])S(9.2,3.5,3,nero,cx,4.6,cz+s*9.6,g,.3);
  const corpo=new T.Group();corpo.position.set(cx,7.2,cz);corpo.rotation.x=Math.PI/2;g.add(corpo);C(.1,18,filo,.1,0,0,corpo);
  for(const s of [-1,1]){giro([[2.3,-2.7],[2.6,-2.55],[2.6,2.5],[2.3,2.7],[0,2.7]].map(v=>[v[0],v[1]*s]),ferro,0,s*7.4,0,corpo);for(const q of [-1,1]){const k=S(.4,5.6,3.6,ferro,cx+q*2.9,5.9,cz+s*7.4,g,.1);k.rotation.z=q*.05}S(5.6,.5,3.6,ferro,cx,3.5,cz+s*7.4,g,.1)}
  const v=C(2.5,11,mat(0xf4fafc,{transparent:true,opacity:.24,roughness:.02,clearcoat:1},1.5),0,0,0,corpo);v.castShadow=false}
 else if(ref[0]=='J'){const n=P.length,L=n*5.08,s=ref=='J1'?1:-1,k=new T.Group();k.position.set(cx,0,cz);if(s<0)k.rotation.y=Math.PI;g.add(k);
  const X=i=>(i-(n-1)/2)*5.08,est=(f,d)=>new T.ExtrudeGeometry(f,{depth:d,bevelEnabled:false,curveSegments:20});
  // corpo posteriore, testa con i pozzetti delle viti, frontale con le finestre per i fili: fori veri
  const pf=new T.Shape([[5.3,0],[-2.6,0],[-2.6,6.6],[3.9,6.6],[3.9,8.1],[5.3,8]].map(v=>new T.Vector2(...v))),dietro=est(pf,L);dietro.translate(0,0,-L/2);mesh(dietro,verde,0,.05,0,k).rotation.y=Math.PI/2;
  const testa=rett(L,6.4,.05),fronte=rett(L,6.55,.05);for(let i=0;i<n;i++){const c=new T.Path();c.absarc(X(i),0,1.95,0,Math.PI*2,true);testa.holes.push(c);const q=new T.Path(),u=X(i),w=1.9;q.moveTo(u-w,-1.9);q.lineTo(u-w,2.2);q.lineTo(u+w,2.2);q.lineTo(u+w,-1.9);q.closePath();fronte.holes.push(q)}
  const t=mesh(est(testa,3.95),verde,0,6.6,0,k);t.rotation.x=-Math.PI/2;mesh(est(fronte,2),verde,0,3.33,2.6,k);
  for(let i=0;i<n;i++){const v=giro([[1.75,6.6],[1.75,8.4],[1.55,8.75],[0,8.8]],ferro,X(i),0,0,k,32);const t=B(3.1,.1,.5,nero,X(i),8.8,0,k);t.rotation.y=caso()*3;B(3.7,4,.1,buio,X(i),3.5,2.66,k);S(3.3,2.6,.5,ferro,X(i),3.1,3,k,.1);if(i)B(.28,6.5,.08,buio,X(i)-2.54,3.33,4.6,k)}}
}
// viti M3 e distanziali
const croce=(x,y,z,p,R)=>{const g=new T.Group();g.position.set(x,y,z);if(R)g.rotation.set(...R);p.add(g);giro([[2.75,0],[2.75,1],[2.4,1.7],[1.5,2.05],[0,2.1]],ferro,0,0,0,g,32);const a=caso()*3;for(const k of [0,Math.PI/2])B(2.6,.12,.5,nero,0,2.05,0,g).rotation.y=a+k;return g};
const viti=new T.Group(),piedi=new T.Group();viti.userData.n=piedi.userData.n='Viti e distanziali M3, interassi 91 × 81 mm';pcb.add(viti,piedi);
for(const x of [-45.5,45.5])for(const z of [-40.5,40.5]){croce(x,.02,z,viti);C(3.1,10,nylon,x,-6.6,z,piedi,3.1,6)}
// cacciavite, accanto alla scheda
const attrezzo=new T.Group();attrezzo.position.set(-46,9,-92);attrezzo.rotation.set(0,.24,0);attrezzo.userData.n='Cacciavite: solo per la scena';sc.add(attrezzo);
{const r=mat(0xa81e18,{roughness:.22,clearcoat:.7});const m=sdraia(giro([[0,-50],[3,-50],[7,-49],[9,-45],[9,-20],[7.2,-8],[7.2,-4],[9,2],[8.5,8],[6,10],[0,10.5]],r,0,0,0,attrezzo));for(let k=0;k<8;k++){const a=k*Math.PI/4+.2,c=C(1.1,27,lucido,-32,8.6*Math.cos(a),8.6*Math.sin(a),attrezzo);c.rotation.z=Math.PI/2}
 sdraia(giro([[0,10],[2.5,10],[2.5,92],[2.4,93],[2.4,104],[.6,110],[0,110]],cromo,0,0,0,attrezzo))}
// ---------- pannello: origine al centro, fronte verso +Z
const pan=new T.Group();pan.position.y=55;sc.add(pan);
const LX=1850,LY=1100,base=document.createElement('canvas');base.width=LX;base.height=LY;{const x=base.getContext('2d');x.fillStyle='#d6d8d7';x.fillRect(0,0,LX,LY);for(let y=0;y<LY;y++){x.fillStyle=`rgba(${caso()>.5?'255,255,255':'70,74,76'},${caso()*.13})`;x.fillRect(0,y,LX,1)}for(let i=0;i<9000;i++){x.fillStyle=`rgba(${caso()>.5?'255,255,255':'60,64,66'},${caso()*.16})`;x.fillRect(caso()*LX-200,caso()*LY,80+caso()*500,1)}}
const cv=document.createElement('canvas');cv.width=LX;cv.height=LY;const x=cv.getContext('2d'),pt=new T.CanvasTexture(cv);pt.encoding=T.sRGBEncoding;pt.anisotropy=16;
function scritte(){x.drawImage(base,0,0);x.fillStyle='#15171a';x.textAlign='center';x.textBaseline='middle';x.font='600 62px '+TESTO;
 const s=(t,X,Y)=>x.fillText(t,925+X*10,550-Y*10);s('CELLA 1',-68,4.3);s('CELLA 2',-68,-49);s('CELLA 3',68,4.3);s('CELLA 4',68,-49);s('C1',-27,-11);s('C2',-27,-37);s('C3',27,-11);s('C4',27,-37);s('ON',0,-11);s('OFF',0,-37);
 x.font='600 44px '+TESTO;s('GUASTO CAVO',0,-51.5);s('TEST',-42,-24);s('TEST',42,-24);pt.needsUpdate=true;redraw()}
const allum=mat(0xd3d5d6,{metalness:.9,roughness:.4}),faccia=mat(0xffffff,{map:pt,metalness:.72,roughness:.42});
const lam=new T.Group();lam.userData.n='Pannello in alluminio (misure stimate: 185 × 110 mm)';pan.add(lam);S(185,110,2,allum,0,0,0,lam,.25,1.2);
{const f=mesh(new T.ShapeGeometry(rett(184.4,109.4,1.1),8),faccia,0,0,1.01,lam,false),p=f.geometry.attributes.position,u=f.geometry.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,p.getX(i)/185+.5,p.getY(i)/110+.5)}
const alone=(c,q)=>tavola(128,128,(x,W)=>{const g=x.createRadialGradient(64,64,2,64,64,64);q.forEach(([t,a])=>g.addColorStop(t,`rgba(${c},${a})`));x.fillStyle=g;x.fillRect(0,0,W,W)}),
 tRosso=alone('255,26,10',[[0,1],[.3,.62],[.6,.2],[1,0]]),tGiallo=alone('255,186,20',[[0,1],[.3,.55],[.6,.16],[1,0]]),
 bagliore=(t,w,z,p)=>{const m=new T.MeshBasicMaterial({map:t,transparent:true,opacity:0,blending:T.AdditiveBlending,depthWrite:false}),o=new T.Mesh(new T.PlaneGeometry(w,w),m);o.position.z=z;o.visible=false;o.renderOrder=2;p.add(o);return o};
const acceso=tavola(256,256,(x,W)=>{const g=x.createRadialGradient(128,128,6,128,128,175);g.addColorStop(0,'#fff');g.addColorStop(.3,'#e6e6e6');g.addColorStop(1,'#6a6a6a');x.fillStyle=g;x.fillRect(0,0,W,W);x.strokeStyle='rgba(0,0,0,.2)';x.lineWidth=2;for(let i=0;i<W;i+=16){x.beginPath();x.moveTo(i,0);x.lineTo(i,W);x.moveTo(0,i);x.lineTo(W,i);x.stroke()}});
const prisma=tavola(256,256,(x,W)=>{const im=x.createImageData(W,W);for(let j=0;j<W;j++)for(let i=0;i<W;i++){const k=255*(1-Math.max(Math.abs(i%16-7.5),Math.abs(j%16-7.5))/8),p=4*(j*W+i);im.data[p]=im.data[p+1]=im.data[p+2]=k;im.data[p+3]=255}x.putImageData(im,0,0)});prisma.encoding=T.LinearEncoding;
const spie=[[-68,26],[-68,-27],[68,26],[68,-27]].map(([X,Y],i)=>{const g=new T.Group();g.position.set(X,Y,0);g.userData.n='LP'+(i+1)+' · spia rossa cella '+(i+1)+', 24 V';pan.add(g);
 S(33,33,7,mat(0x6a0c12,{roughness:.26,clearcoat:.7}),0,0,4.5,g,1.1,2);
 S(25.6,25.6,1,nero,0,0,7.9,g,.2,1.4);const m=mat(0xa3121a,{roughness:.16,clearcoat:1,clearcoatRoughness:.06,emissiveMap:acceso}),mv=mat(0xa3121a,{roughness:.2,clearcoat:1,clearcoatRoughness:.06,emissiveMap:acceso,bumpMap:prisma,bumpScale:.5});
 S(24,24,5,m,0,0,9.7,g,1,1.4);mesh(new T.PlaneGeometry(21.4,21.4),mv,0,0,12.215,g,false);
 const c=C(12.5,38,avorio,0,0,-20,g);c.rotation.x=Math.PI/2;const d=C(17,4,ferro,0,0,-3.2,g,17,8);d.rotation.x=Math.PI/2;for(const k of [-5,5])S(.8,6.3,8,ottone,k,0,-42,g,.1);
 return{m:[m,mv],a:bagliore(tRosso,92,1.3,g),b:bagliore(tRosso,76,14,g)}});
const lg=new T.Group();lg.position.set(0,-45,0);lg.userData.n='LG · LED giallo GUASTO: cavo interrotto';pan.add(lg);const mg=mat(0xc79410,{roughness:.1,clearcoat:1,transparent:true,opacity:.94});
{const a=giro([[4,0],[4,.7],[3.4,1.5],[2.9,1.7],[2.6,1.2]],cromo,0,0,1,lg);a.rotation.x=Math.PI/2;mesh(new T.SphereGeometry(2.5,28,16),mg,0,0,2.2,lg);const d=C(3,9,nero,0,0,-5,lg);d.rotation.x=Math.PI/2}
const lgA=bagliore(tGiallo,38,1.25,lg),lgB=bagliore(tGiallo,26,5.4,lg);
const bz=new T.Group();bz.position.set(0,24,0);bz.userData.n='BZ1 · cicalino Sonalert';pan.add(bz);
{const r=(q,m,z)=>{const o=giro(q,m,0,0,z,bz,72);o.rotation.x=Math.PI/2;return o};r([[21.5,0],[21.5,8.6],[20.9,10],[19.6,11],[18.2,11.2],[17.4,10.6],[17.2,8.2],[0,8.2]],lucido,1);r([[16.8,0],[16.8,.5],[0,.5]],ottone,9.1);
 for(const k of [5,10,15.5]){const t=mesh(new T.TorusGeometry(k,.95,12,72),lucido,0,0,11.4,bz)}C(2.2,2,lucido,0,0,11.3,bz).rotation.x=Math.PI/2;
 for(let i=0;i<3;i++){const o=S(1.5,16,1.5,lucido,Math.sin(i*2.094)*8,Math.cos(i*2.094)*8,11.4,bz,.3);o.rotation.z=-i*2.094}
 r([[0,0],[19,0],[19,-20],[18,-21],[0,-21]].map(v=>[v[0],v[1]]).reverse(),lucido,-1);for(const k of [-9,9]){const c=C(2.2,5,ottone,k,0,-23.5,bz);c.rotation.x=Math.PI/2}}
const leva=(X,n,quale)=>{const g=new T.Group();g.position.set(X,-24,0);g.userData.n=n;g.userData.leva=quale;pan.add(g);
 const a=C(6.6,2.3,cromo,0,0,2.9,g,6.6,6);a.rotation.x=Math.PI/2;const r=C(7.4,.7,ferro,0,0,1.35,g);r.rotation.x=Math.PI/2;const q=[];for(let i=0;i<=24;i++)q.push([3.55+.2*(i%2),i*.28]);const f=giro([...q,[3.2,6.9],[2,6.9],[1.9,5.6]],cromo,0,0,1.4,g);f.rotation.x=Math.PI/2;
 S(13,24,15,nero,0,0,-9,g,.5);for(const y of [-8,0,8])S(4.6,.8,7,ottone,0,y,-19.5,g,.1);
 const p=new T.Group();p.position.z=6.4;g.add(p);const l=giro([[1.25,-1],[1.35,4],[1.9,9],[2.45,13],[2.5,14.6],[2.1,16.1],[1.2,16.9],[0,17.1]],cromo,0,0,0,p);l.rotation.x=Math.PI/2;return p};
const lv=[leva(-27,'S2 · leva TEST celle 1 e 2',[0,1]),leva(27,'S3 · leva TEST celle 3 e 4',[2,3]),leva(0,'S1 · interruttore ON/OFF (mancante sull’originale)','on')];
const dist=new T.Group();dist.userData.n='Viti e distanziali M3, interassi 91 × 81 mm';pan.add(dist);
for(const X of [-45.5,45.5])for(const Y of [-40.5,40.5]){const o=C(3.1,43.4,nylon,X,Y,-22.7,dist,3.1,6);o.rotation.x=Math.PI/2;croce(X,Y,1,dist,[Math.PI/2,0,0])}
const reggi=new T.Group();reggi.userData.n='Appoggio da banco: serve solo per questa vista';pan.add(reggi);
for(const X of [-30,30]){S(13,8,52,nylon,X,-51,-27.2,reggi,.5);S(13,5,11,nylon,X,-52.5,6.7,reggi,.5)}
// ---------- quote
const gQ=new T.Group(),mQ=new T.LineBasicMaterial({color:0}),mF=new T.MeshBasicMaterial({color:0}),vQuote=document.getElementById('quote');if(innerWidth<600)vQuote.checked=false;sc.add(gQ);let quote=[],larg=1,alt=1;
function metti(lista){for(const o of [...gQ.children]){gQ.remove(o);o.geometry.dispose()}misure.replaceChildren();quote=lista.map(([p,q,v,testo])=>{p=new V(...p);q=new V(...q);v=new V(...v);const P=p.clone().add(v),Q=q.clone().add(v),d=Q.clone().sub(P).normalize(),o=v.clone().multiplyScalar(1.18);
 gQ.add(new T.LineSegments(new T.BufferGeometry().setFromPoints([p.clone().addScaledVector(v,.15),p.clone().add(o),q.clone().addScaledVector(v,.15),q.clone().add(o),P,Q]),mQ));
 for(const [x,n] of [[P,-1],[Q,1]]){const c=new T.Mesh(new T.ConeGeometry(.9,3.8,10),mF);c.quaternion.setFromUnitVectors(new V(0,1,0),d.clone().multiplyScalar(n));c.position.copy(x).addScaledVector(d,-1.9*n);gQ.add(c)}
 const e=document.createElement('span');e.textContent=testo;misure.append(e);return{m:P.add(Q).multiplyScalar(.5),e}})}
function scriviQuote(){const si=vQuote.checked&&!muove;gQ.visible=si;misure.hidden=!si;if(si)for(const k of quote){const v=k.m.clone().project(cam);k.e.hidden=v.z>1;const m=k.e.offsetWidth/2+4;k.e.style.transform=`translate(${Math.min(larg-m,Math.max(m,(v.x+1)/2*larg)).toFixed(1)}px,${((1-v.y)/2*alt).toFixed(1)}px) translate(-50%,-50%)`}}
// ---------- viste e comandi
const con=new T.OrbitControls(cam,ren.domElement);con.enablePan=false;con.minDistance=90;con.maxDistance=900;con.maxPolarAngle=1.53;ren.domElement.style.touchAction='pan-y';
ren.domElement.addEventListener('wheel',e=>{if(!e.ctrlKey)e.stopImmediatePropagation()},{capture:true,passive:true});
const giraQ=(x,y,z)=>new T.Quaternion().setFromEuler(new T.Euler(x,y,z)),DIETRO={p:new V(0,55,-46),q:giraQ(0,0,Math.PI).multiply(giraQ(-Math.PI/2,0,0))},STIMA=[[[-92.5,0,1],[92.5,0,1],[0,0,26],'circa 185 mm'],[[92.5,0,1],[92.5,110,1],[13,0,0],'circa 110 mm']];
// camera, punto guardato, scheda (posizione e giro), ombra di contatto, moneta, quote, sole
const VISTE={
 fronte:{c:[84,108,282],t:[5,47,-10],s:DIETRO,pan:1,o:[230,120,-20],m:[-62,46],q:STIMA,l:[150,330,300]},
 retro:{c:[-132,138,-296],t:[-9,42,-26],s:DIETRO,pan:1,o:[230,120,-20],m:[52,-112],q:[[[-92.5,0,1],[92.5,0,1],[0,0,-92],'circa 185 mm'],[[-92.5,0,1],[-92.5,110,1],[-13,0,0],'circa 110 mm']],l:[-170,330,-300]},
 scheda:{c:[-92,142,178],t:[2,2,-2],s:{p:new V(0,11.6,0),q:giraQ(0,0,0)},o:[170,160,0],m:[-76,34],q:[[[-50,11,45],[50,11,45],[0,0,15],'100 mm'],[[50,11,-45],[50,11,45],[15,0,0],'90 mm']],l:[-230,330,-60]},
 piste:{c:[-34,190,128],t:[0,10,0],s:{p:new V(0,18.3,0),q:giraQ(0,0,Math.atan(.1579)).multiply(giraQ(Math.PI,0,0))},giu:1,o:[165,150,0],m:[-76,34],q:[],l:[-230,330,-60]}};
const kf=()=>Math.max(1,(vQuote.checked?1.3:1.16)/cam.aspect);let anim=0,muove=false;const calmo=matchMedia('(prefers-reduced-motion:reduce)').matches;
redraw=()=>{cam.updateMatrixWorld();scriviQuote();ren.render(sc,cam)};con.addEventListener('change',()=>redraw());
function vai(n,secco){const v=VISTE[n],T1=new V(...v.t),P1=new V(...v.c).sub(T1).multiplyScalar(kf()).add(T1),T2=con.target.clone(),s0=performance.now(),p0=pcb.position.clone(),q0=pcb.quaternion.clone(),l0=sole.position.clone(),l1=new V(...v.l);cancelAnimationFrame(anim);
 document.querySelectorAll('[data-v]').forEach(e=>e.setAttribute('aria-pressed',e.dataset.v==n));evidenzia();if(!v.pan)pan.visible=false;attrezzo.visible=!v.pan&&!v.giu;piedi.visible=!v.pan&&!v.giu;viti.visible=!v.giu;moneta.position.set(v.m[0],1.17,v.m[1]);moneta.rotation.y=Math.atan2(v.c[0]-v.m[0],v.c[2]-v.m[1])+Math.PI/2;contatto.scale.set(v.o[0],v.o[1],1);contatto.position.set(0,.25,v.o[2]);metti(v.q);
 const c1=new T.Spherical().setFromVector3(P1.clone().sub(T1)),c2=new T.Spherical().setFromVector3(cam.position.clone().sub(T2));let dt=c1.theta-c2.theta;dt=Math.atan2(Math.sin(dt),Math.cos(dt));
 const f=w=>{const k=secco||calmo?1:Math.min(1,Math.max(0,w-s0)/800),e=k*k*(3-2*k);muove=k<1;con.target.lerpVectors(T2,T1,e);cam.position.setFromSpherical(new T.Spherical(c2.radius+(c1.radius-c2.radius)*e,c2.phi+(c1.phi-c2.phi)*e,c2.theta+dt*e)).add(con.target);
  pcb.position.lerpVectors(p0,v.s.p,e);pcb.position.y+=Math.sin(e*Math.PI)*26*Math.min(1,p0.distanceTo(v.s.p)/20);pcb.quaternion.slerpQuaternions(q0,v.s.q,e);sole.position.lerpVectors(l0,l1,e);if(v.pan)pan.visible=k>=.75||pan.visible;ombre();con.update();redraw();if(k<1)anim=requestAnimationFrame(f)};f(s0)}
document.querySelectorAll('[data-v]').forEach(e=>e.onclick=()=>vai(e.dataset.v));
const zoom=k=>{const d=cam.position.clone().sub(con.target);d.setLength(Math.min(con.maxDistance,Math.max(con.minDistance,d.length()*k)));cam.position.copy(con.target).add(d);con.update();redraw()};document.getElementById('zp').onclick=()=>zoom(.8);document.getElementById('zm').onclick=()=>zoom(1.25);vQuote.onchange=()=>redraw();
// luce del locale: al buio si vedono bene le spie
let stato=[[0,0,0,0],0,1,[0,0,0,0],0,[0,0,0,0]];
function illumina(){const k=luce,e=.07+.93*k;uSfondo.luce.value=k;sole.intensity=2.1*k*(.35+.65*k);for(const m of mats)m.envMapIntensity=m.userData.k*e;mBanco.envMapIntensity=.02+.66*k*k;const c=k>.45?.03:.8;mQ.color.setScalar(c);mF.color.setScalar(c);contatto.material.opacity=.25+.75*k;
 const [a,,pw,,gu,g]=stato,sera=1-k;
 spie.forEach((s,i)=>{for(const m of s.m){m.color.copy(col(a[i]?0x8c0c08:0x5e070d));m.emissive.setRGB(...(a[i]?[1.9,.035,.02]:[0,0,0]))}s.a.visible=s.b.visible=!!a[i];s.a.material.opacity=.5+.4*sera;s.b.material.opacity=.12+.3*sera});
 mg.color.copy(col(gu?0xffc21a:0xa87c12));mg.emissive.setRGB(...(gu?[1.7,.95,.04]:[0,0,0]));lgA.visible=lgB.visible=!!gu;lgA.material.opacity=.5+.4*sera;lgB.material.opacity=.4+.4*sera;
 led.forEach((m,i)=>{m.emissive.setRGB(...(g[i]?[1.7,.03,.015]:[0,0,0]))})}
const vLuce=document.getElementById('luce');vLuce.oninput=()=>{luce=+vLuce.value;illumina();redraw()};
// tocco: nome del componente; le levette si azionano davvero
const ray=new T.Raycaster();let giu,riquadro=null,tenuta=null;
function evidenzia(o){if(riquadro)sc.remove(riquadro);riquadro=null;if(o){riquadro=new T.BoxHelper(o,0xff8a3c);sc.add(riquadro)}}
function sotto_(e){const r=ren.domElement.getBoundingClientRect();ray.setFromCamera({x:(e.clientX-r.left)/r.width*2-1,y:1-(e.clientY-r.top)/r.height*2},cam);
 const h=ray.intersectObjects([...(pan.visible?pan.children:[]),...pcb.children,moneta,...(attrezzo.visible?[attrezzo]:[])],true).find(h=>{for(let o=h.object;o;o=o.parent)if(!o.visible)return false;return h.object.material.blending!=T.AdditiveBlending});
 let o=h?.object;while(o&&!o.userData.n)o=o.parent;return[o,h?.point]}
ren.domElement.addEventListener('pointerdown',e=>{giu=[e.clientX,e.clientY];const [o,p]=sotto_(e);if(!o?.userData.leva||!window.comandi||e.button)return;con.enabled=false;info.textContent=o.userData.n;evidenzia();
 if(o.userData.leva=='on')window.comandi.interruttore();else{tenuta=o.userData.leva[p.y<31?1:0];window.comandi.prova(tenuta,1)}giu=null},{capture:true});
const lascia=()=>{if(tenuta!==null){window.comandi.prova(tenuta,0);tenuta=null}con.enabled=true};addEventListener('pointerup',lascia);addEventListener('pointercancel',lascia);addEventListener('blur',lascia);
ren.domElement.addEventListener('pointermove',e=>{if(e.pointerType=='mouse'&&!e.buttons)ren.domElement.style.cursor=sotto_(e)[0]?.userData.leva?'pointer':'grab'});
ren.domElement.addEventListener('pointerup',e=>{if(!giu||Math.hypot(e.clientX-giu[0],e.clientY-giu[1])>6)return;const [o]=sotto_(e);evidenzia(o?.isGroup?o:null);info.textContent=o?o.userData.n:'Tocca un componente per sapere che cos’è.';redraw()});
new ResizeObserver(()=>{const w=box.clientWidth,h=box.clientHeight;if(!w||!h)return;const k0=kf();larg=w;alt=h;ren.setSize(w,h);cam.aspect=w/h;cam.position.sub(con.target).multiplyScalar(kf()/k0).add(con.target);cam.updateProjectionMatrix();redraw()}).observe(box);
window.aggiorna3d=(...s)=>{stato=s;const [,,pw,test]=s;lv[0].rotation.x=(test[1]?1:0)*.4-(test[0]?1:0)*.4;lv[1].rotation.x=(test[3]?1:0)*.4-(test[2]?1:0)*.4;lv[2].rotation.x=pw?-.4:.4;illumina();ombre();redraw()};
larg=box.clientWidth;alt=box.clientHeight;cam.aspect=larg/alt;cam.updateProjectionMatrix();cam.position.set(88,104,262);scritte();document.fonts?.load('600 62px "Barlow Semi Condensed"').then(scritte,()=>{});vai('fronte',true);window.ridisegna?.();
info.textContent='Trascina per ruotare. Aziona le levette o tocca un componente.';
}catch(e){console.error(e);info.textContent='Il modello 3D non è disponibile in questo browser: serve WebGL. I comandi qui accanto funzionano lo stesso.'}
}

// Visualizzatore del modello fibra-tv.glb (1 unita' = 1 cm, y verso l'alto)
(()=>{const box=document.getElementById('v'),st=document.getElementById('st');
if(!window.THREE||!THREE.GLTFLoader){st.textContent='Il modello 3D richiede una connessione a internet.';return}
let R;try{R=new THREE.WebGLRenderer({antialias:true,alpha:true})}catch(e){st.textContent='Questo browser non può mostrare il modello 3D.';return}
R.setPixelRatio(Math.min(devicePixelRatio,2));R.outputEncoding=THREE.sRGBEncoding;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=.5;box.appendChild(R.domElement);
const S=new THREE.Scene(),C=new THREE.PerspectiveCamera(32,1,.1,300),pm=new THREE.PMREMGenerator(R);S.environment=pm.fromScene(new THREE.RoomEnvironment(),.04).texture;
const L=new THREE.DirectionalLight(0xffffff,.9);L.position.set(-6,20,8);S.add(L);
const O=new THREE.OrbitControls(C,R.domElement);O.enableDamping=true;O.minDistance=3;O.maxDistance=90;
const V={tutto:[[14,34,34],[14,0,6]],tx:[[1.5,11,16],[4.7,0,2.6]],rx:[[26.5,11,16],[23.3,0,2.6]],laser:[[2.2,4.6,6.6],[6,.1,1.7]],sotto:[[6,-20,12],[9,0,3]]};
let da,a,k=1;const ease=t=>1-Math.pow(1-t,3),fermo=matchMedia('(prefers-reduced-motion:reduce)').matches;
function vai(n,subito){const q=V[n],T=new THREE.Vector3(...q[1]),P=new THREE.Vector3(...q[0]);P.sub(T).multiplyScalar(Math.max(1,1.45/C.aspect)).add(T);da=[C.position.clone(),O.target.clone()];a=[P,T];k=subito||fermo?1:0;if(k){C.position.copy(P);O.target.copy(T)}
document.querySelectorAll('#bt button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v==n))}
let ora='tutto';document.getElementById('bt').onclick=e=>{const n=e.target.dataset.v;if(n)vai(ora=n)};
function dim(){const w=box.clientWidth,h=box.clientHeight;R.setSize(w,h);C.aspect=w/h;C.updateProjectionMatrix()}
new ResizeObserver(()=>{dim();vai(ora,true)}).observe(box);dim();vai('tutto',true);O.addEventListener('start',()=>k=1);
new THREE.GLTFLoader().load('3d/fibra-tv.glb',g=>{S.add(g.scene);st.remove();window.pronto=true},undefined,()=>{st.textContent=location.protocol=='file:'?'Per vedere il modello apri la pagina da un server web (python3 -m http.server).':'Modello 3D non caricato. Ricarica la pagina.'});
let vis=true;new IntersectionObserver(e=>vis=e[0].isIntersecting).observe(box);
(function f(){requestAnimationFrame(f);if(!vis)return;if(k<1){k=Math.min(1,k+.025);const t=ease(k);C.position.lerpVectors(da[0],a[0],t);O.target.lerpVectors(da[1],a[1],t)}O.update();R.render(S,C)})()})();

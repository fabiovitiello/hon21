# Immagine realistica del frontale montato nel cruscotto. Il modello arriva dal progetto 3D (pulsantiera.stl, esportato in mm)
# uso: LAVORO=... python3 frontale.py LARGHEZZA CAMPIONI USCITA.png   (pulsantiera.stl e asset/ stanno in $LAVORO)
import os,sys,math
Q=os.path.dirname(os.path.abspath(__file__));SRC=open(Q+'/../../foto/scena.py').read()
a=sys.argv[1:];sys.argv=['x','front',a[0],a[1],a[2]]
os.makedirs(os.environ['LAVORO']+'/ren',exist_ok=True)
exec(SRC[:SRC.index('# ---------- scheda')])
pi=math.pi
ALNERO=rugoso(mat('alnero',(26,27,29),.42,.55),9,.12);GOMMA=rugoso(mat('gomma',(17,17,18),.62),5,.35);PLAST=rugoso(mat('plast',(20,20,22),.4),4,.15);INOX=mat('inox',(196,197,199),.3,1);SCR=mat('scritte',(232,232,228),.55);EPDM=mat('epdm',(28,28,30),.8)
VON=mat('von',(70,255,110),.25,0,Emission_Color=(.02,1,.07,1),Emission_Strength=1.6);VOFF=mat('voff',(18,84,38),.18,0,Coat_Weight=.6)
bpy.ops.wm.stl_import(filepath=S+'pulsantiera.stl');o=bpy.context.selected_objects[0]
me=o.data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.002);bm.faces.ensure_lookup_table()
vis=set();gr=[]
for f in bm.faces:  # parti separate
    if f.index in vis: continue
    pila=[f];vis.add(f.index);g=[]
    while pila:
        q=pila.pop();g.append(q)
        for e in q.edges:
            for k in e.link_faces:
                if k.index not in vis: vis.add(k.index);pila.append(k)
    gr.append(g)
MS=[ALNERO,SCR,GOMMA,PLAST,INOX,VON,VOFF,EPDM];X=[-70,-42,-14,14,42,70];cont={}
for g in gr:
    vs=[v.co for f in g for v in f.verts];lo_=[min(v[i] for v in vs) for i in range(3)];hi=[max(v[i] for v in vs) for i in range(3)];c=[(p+q)/2 for p,q in zip(lo_,hi)];L=[q-p for p,q in zip(lo_,hi)]
    ch=min(range(6),key=lambda i:abs(X[i]-c[0]));t='plast'
    if L[0]>150: t='gasket' if lo_[1]>-.5 else 'plate'
    elif abs(c[0])>80: t='vite'
    elif c[2]>25: t='led'
    elif c[2]<-28: t='fuse'
    elif hi[1]<-2.5: t='gomma'
    cont[t]=cont.get(t,0)+1
    for f in g:
        m=f.calc_center_median()
        if t=='plate': k=1 if -2.95<m.y<-2.55 and abs(f.normal.y)>.9 else 0
        elif t=='led': k=(5 if ch in(0,3) else 6) if max(math.hypot(v.co.x-X[ch],v.co.z-33) for v in f.verts)<3.45 and m.y<-3.4 else 4
        else: k=dict(gasket=7,vite=4,fuse=3,gomma=2,plast=3)[t]
        f.material_index=k
me.materials.clear();[me.materials.append(m) for m in MS];bm.to_mesh(me);bm.free();print(cont)
me.shade_smooth();e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=math.radians(28)
GRP=rugoso(mat('vetroresina',(226,225,219),.3,0,Coat_Weight=.5),.12,.5)
d=box(0,0,0,900,600,8,GRP,0);d.matrix_local=Matrix.Translation((0,1.5,0))@Euler((pi/2,0,0)).to_matrix().to_4x4()@Matrix.Translation((0,0,-8))
t=box(0,0,-12,164,100,30,NERO,0);t.hide_render=True;t.matrix_local=d.matrix_basis.copy();sottrai(d,t)
exec(SRC[SRC.index("w=bpy.data.worlds"):SRC.index("#        posizione camera")].replace("area((-330,260,420),(0,0,0),95,9e6,(1,.93,.83))",""))
t_=sc.world.node_tree;[setattr(n.inputs['Rotation'],'default_value',(0,0,math.radians(195))) for n in t_.nodes if n.type=='MAPPING'];t_.nodes['Background'].inputs[1].default_value=1.7
area((-300,-300,330),(0,0,0),220,6.5e6,(1,.95,.88));area((330,-330,160),(0,0,0),260,2.2e6,(.86,.93,1))
VISTE=dict(front=((-150,-395,85),(2,-4,-2),66,16))
exec(SRC[SRC.index('p,q,mm,fs=VISTE'):])

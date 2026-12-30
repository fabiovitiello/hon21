# Immagini fotorealistiche della scheda (Blender/Cycles). Istruzioni in LEGGIMI.md
# uso: python scena.py VISTA LARGHEZZA CAMPIONI USCITA.png   viste: tre alto chip mors destra retro
import bpy,bmesh,json,sys,math
from mathutils import Vector as V, Matrix, Euler
import os;S=os.path.join(os.environ['LAVORO'],'');P=json.load(open(S+'ren/pads.json'))
arg=sys.argv[1:]; VISTA=arg[0]; W=int(arg[1]); SPP=int(arg[2]); OUT=arg[3]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
root=bpy.data.objects.new('root',None); col.objects.link(root)
lin=lambda c:tuple(((x/255+.055)/1.055)**2.4 if x>10 else x/255/12.92 for x in c)+(1,)
def mat(n,c,r=.5,m=0,**k):
    if n in bpy.data.materials: return bpy.data.materials[n]
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(c); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return M
def rugoso(M,scala,forza):
    t=M.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scala;n.inputs['Detail'].default_value=6
    c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],n.inputs['Vector'])
    b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=forza;b.inputs['Distance'].default_value=.05;t.links.new(n.outputs[0],b.inputs['Height']);t.links.new(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal']);return M
def vetro(n,c,r,ior=1.49):
    M=mat(n,c,r,Transmission_Weight=1.0,IOR=ior);t=M.node_tree;o=t.nodes['Material Output'];b=t.nodes['Principled BSDF']
    lp=t.nodes.new('ShaderNodeLightPath');tr=t.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=tuple(.35+.65*x for x in lin(c)[:3])+(1,);mx=t.nodes.new('ShaderNodeMixShader')
    t.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]);t.links.new(b.outputs[0],mx.inputs[1]);t.links.new(tr.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs['Surface']);return M
STAGNO=rugoso(mat('stagno',(205,206,208),.22,1),1.5,.25); FILO=mat('filo',(200,200,202),.28,1); PIN=mat('pin',(188,189,190),.46,1); FERRO=mat('ferro',(190,190,192),.33,1); OTTONE=mat('ottone',(205,170,95),.3,1); RAME=mat('rame',(205,110,60),.32,1)
NERO=rugoso(mat('nero',(20,20,21),.42),3,.25); CHIP=rugoso(mat('chip',(30,31,33),.55),7,.5); VERDE=rugoso(mat('verde',(38,142,62),.38,0,Subsurface_Weight=.06),2,.1); BEIGE=mat('beige',(214,184,138),.36,0,Coat_Weight=.35); BLU=mat('blur',(92,150,190),.36,0,Coat_Weight=.35)
BIANCO=mat('serig',(205,206,205),.6)
def ob(n,me,m=None,par=root):
    o=bpy.data.objects.new(n,me); col.objects.link(o); o.parent=par
    if m: me.materials.append(m)
    return o
def liscio(me): me.shade_smooth()
def smussa(o,w,seg=3):
    b=o.modifiers.new('b','BEVEL');b.width=w;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(40);b.harden_normals=True;liscio(o.data);return o
def box(x,y,z,a,b,c,m,sm=.15,par=root):  # centro x,y; base z
    me=bpy.data.meshes.new('box');bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(a,b,c),verts=bm.verts);bmesh.ops.translate(bm,vec=(x,y,z+c/2),verts=bm.verts);bm.to_mesh(me);bm.free()
    o=ob('box',me,m,par); return smussa(o,sm) if sm else o
def giro(prof,m,T,seg=48,mats=None,uv=False):  # solido di rotazione: prof=[(r,z,[indice mat])]
    me=bpy.data.meshes.new('giro');vs=[];fs=[];mi=[]
    for q in prof:
        for i in range(seg): a=2*math.pi*i/seg; vs.append((q[0]*math.cos(a),q[0]*math.sin(a),q[1]))
    for j in range(len(prof)-1):
        for i in range(seg): k=(i+1)%seg; fs.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i)); mi.append(prof[j][2] if len(prof[j])>2 else 0)
    fs.append(tuple(range(seg-1,-1,-1)));mi.append(0);n=(len(prof)-1)*seg;fs.append(tuple(range(n,n+seg)));mi.append(0)
    me.from_pydata(vs,[],fs);me.update();o=ob('giro',me)
    for k in (mats or [m]): me.materials.append(k)
    for f,k in zip(me.polygons,mi): f.material_index=k
    if uv:
        l=me.uv_layers.new();zs=[q[1] for q in prof];z0,z1=min(zs),max(zs)
        for f in me.polygons:
            i=f.index%seg if f.index<n else 0
            for q in f.loop_indices:
                v=me.vertices[me.loops[q].vertex_index];k=v.index%seg; u=(1 if (k==0 and i==seg-1) else k/seg); l.data[q].uv=(u,(v.co.z-z0)/(z1-z0))
    liscio(me); e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=math.radians(38); o.matrix_local=T; return o
def tr(x,y,z,rx=0,ry=0,rz=0): return Matrix.Translation((x,y,z))@Euler((rx,ry,rz)).to_matrix().to_4x4()
def tubo(pts,r,m,piega=.8):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=5;cu.use_fill_caps=True
    pts=[V(p) for p in pts];Q=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        d=min(piega,(b-a).length*.45,(c-b).length*.45);s=b+(a-b).normalized()*d;e=b+(c-b).normalized()*d
        Q+=[(s*(1-t)**2+b*2*t*(1-t)+e*t*t) for t in (0,.2,.4,.6,.8,1)]
    Q.append(pts[-1]);sp=cu.splines.new('POLY');sp.points.add(len(Q)-1)
    for s,q in zip(sp.points,Q): s.co=(*q,1)
    o=ob('t',cu,m);sp.use_smooth=True;return o
FONT=bpy.data.fonts.load('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf')
def testo(s,T,h,m=BIANCO):
    c=bpy.data.curves.new('x','FONT');c.body=s;c.font=FONT;c.size=h;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.004;o=ob('x',c,m);o.matrix_local=T
def img(n,colore=True):
    i=bpy.data.images.load(n); i.colorspace_settings.name='sRGB' if colore else 'Non-Color'; return i
def texmat(n,cfile,mr=None,h=None,dist=.05,nor=None,rough=None,scala=None):
    M=bpy.data.materials.new(n);M.use_nodes=True;t=M.node_tree;b=t.nodes['Principled BSDF'];L=t.links.new;uv=t.nodes.new('ShaderNodeTexCoord').outputs['UV']
    if scala: mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(*scala,1);mp.inputs['Rotation'].default_value=(0,0,math.radians(0));L(uv,mp.inputs[0]);uv=mp.outputs[0]
    def T(f,c): q=t.nodes.new('ShaderNodeTexImage');q.image=img(f,c);L(uv,q.inputs[0]);return q.outputs[0]
    L(T(cfile,True),b.inputs['Base Color'])
    if mr: s=t.nodes.new('ShaderNodeSeparateColor');L(T(mr,False),s.inputs[0]);L(s.outputs[0],b.inputs['Metallic']);L(s.outputs[1],b.inputs['Roughness'])
    if rough: L(T(rough,False),b.inputs['Roughness'])
    if h: q=t.nodes.new('ShaderNodeBump');q.inputs['Distance'].default_value=dist;L(T(h,False),q.inputs['Height']);L(q.outputs[0],b.inputs['Normal'])
    if nor: q=t.nodes.new('ShaderNodeNormalMap');L(T(nor,False),q.inputs['Color']);L(q.outputs[0],b.inputs['Normal'])
    return M
def sottrai(o,cut,esatto=True):
    m=o.modifiers.new('x','BOOLEAN');m.operation='DIFFERENCE';m.object=cut;m.solver='EXACT';cut.hide_render=True;cut.hide_viewport=False;cut.display_type='WIRE'
def unisci(obs):
    me=bpy.data.meshes.new('u');bm=bmesh.new()
    for o in obs: bm.from_mesh(o.data); bpy.data.objects.remove(o)
    bm.to_mesh(me);bm.free();return ob('u',me)
# ---------- scheda
FR4=rugoso(mat('fr4',(150,158,92),.6),2,.3)
me=bpy.data.meshes.new('pcb');bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(100,90,1.6),verts=bm.verts);bmesh.ops.translate(bm,vec=(0,0,-.8),verts=bm.verts)
uv=bm.loops.layers.uv.new()
for f in bm.faces:
    f.material_index=1 if f.normal.z>.5 else 2 if f.normal.z<-.5 else 0
    for l in f.loops: l[uv].uv=((l.vert.co.x+50)/100,(l.vert.co.y+45)/90)
bm.to_mesh(me);bm.free();pcb=ob('pcb',me,FR4);R=S+'ren/'
for s in 'FB': me.materials.append(texmat('lato'+s,R+s+'_col.png',R+s+'_mr.png',R+s+'_h.png',.045))
fori=[]
for x in(-45.5,45.5):
    for y in(-40.5,40.5): fori.append(giro([(1.6,-3),(1.6,1)],FR4,tr(x,y,0),32))
for o in fori: o.data.transform(o.matrix_local);o.matrix_local=Matrix()
sottrai(pcb,unisci(fori))
# saldature
for r,ps in P.items():
    if r[0]=='H': continue
    for n,x,y,sz,dr in ps:
        if not n or sz==0: continue
        if sz<=dr+.05: continue
        a=sz/2*.93;h=min(1.25,.5+a*.45);pr=.32 if dr<1 else .5
        giro([(a,0),(a*.93,.1),(a*.62,h*.42),(a*.42,h*.75),(pr*1.15,h),(pr,h+.05),(pr,h+.55),(pr*.7,h+.62)],STAGNO,tr(x,y,-1.6,math.pi),28)
        giro([(a*.86,0),(a*.7,.07),(a*.5,.17),(pr*.9,.3)],STAGNO,tr(x,y,0),24)
# ---------- componenti
COL=dict(n=(18,17,17),m=(98,52,24),r=(178,28,26),a=(226,104,22),g=(228,196,40),v=(40,120,60),V=(92,50,128),G=(120,122,126),o=(178,138,58))
def bande(cod): return [mat('b'+c,COL[c],.35 if c!='o' else .3,.7 if c=='o' else 0,Coat_Weight=.3) for c in cod]
def corpoR(L,rd,cod,base):
    ms=[base]+bande(cod);n=len(cod);p=[(.42,-L/2),(rd*.7,-L/2+.08),(rd*.95,-L/2+.35),(rd,-L/2+.65),(rd,-L/2+1.25),(rd*.87,-L/2+1.6)]
    pos=[-L/2+.62]+[-L*.22+i*(L*.44/(max(1,n-3))) for i in range(n-2)]+[L/2-1.25] if n>4 else [-L/2+.62,-L*.17,L*.02,L/2-1.25]
    prof=[];w=.62
    def R(z): e=min(z+L/2,L/2-z); return rd if .6<=e<=1.35 else rd*.87 if e>1.65 else rd*.93 if e>1.35 else rd*(.7+.3*max(0,e)/.6)
    zs=sorted(set([-L/2,-L/2+.06,-L/2+.2,-L/2+.4,-L/2+.6,-L/2+1.35,-L/2+1.65,L/2-1.65,L/2-1.35,L/2-.6,L/2-.4,L/2-.2,L/2-.06,L/2]+[q for b in pos for q in(b,b+w)]))
    for z in zs:
        k=0
        for i,b in enumerate(pos):
            if b-1e-6<=z<b+w-1e-6: k=i+1
        prof.append((R(z) if abs(z)<L/2-.01 else .45,z,k))
    return prof,ms
import random; random.seed(4)
def assR(ref,cod,L=6.3,rd=1.25,base=BEIGE,gira=False):
    (_,x0,y0,*_),(_,x1,y1,*_)=P[ref];A,B=V((x0,y0,0)),V((x1,y1,0))
    if gira:A,B=B,A
    c=(A+B)/2;d=(B-A).normalized();z=rd+.12+random.random()*.15;an=math.atan2(d.y,d.x)+random.uniform(-.012,.012)
    pr,ms=corpoR(L,rd,cod,base);giro(pr,None,tr(c.x,c.y,z)@Euler((0,0,an)).to_matrix().to_4x4()@Euler((0,math.pi/2,0)).to_matrix().to_4x4(),40,ms)
    r=.3 if L<8 else .38
    tubo([(A.x,A.y,-2.2),(A.x,A.y,z),c+V((0,0,z)),(B.x,B.y,z),(B.x,B.y,-2.2)],r,FILO,1.0)
for i in(4,5,6,7,12,13,14,15,16,17,18,19): assR(f'R{i}','aaro')
assR('R1','Grmo',9,1.6); assR('R20','gVnrm',base=BLU); assR('R21','mGnmm',base=BLU); assR('R22','mvnmm',base=BLU)
(_,x0,y0,*_),(_,x1,y1,*_)=P['R3']; tubo([(x0,y0,-2.2),(x0,y0,.75),(x1,y1,.75),(x1,y1,-2.2)],.4,FILO,.9)
for i in(8,9,10,11):
    (_,x0,y0,*_),(_,x1,y1,*_)=P[f'R{i}'];pr,ms=corpoR(6.3,1.25,'gVro',BEIGE);giro(pr,None,tr(x0,y0,3.75,math.pi),40,ms)
    tubo([(x0,y0,-2.2),(x0,y0,8.6),(x1,y1,8.6),(x1,y1,-2.2)],.3,FILO,1.6)
def diodo(ref,L,rd,m,banda,lr):
    (_,xk,yk,*_),(_,xa,ya,*_)=P[ref];K,A=V((xk,yk,0)),V((xa,ya,0));c=(K+A)/2;d=(A-K).normalized();z=rd+.1
    pr=[(lr,-L/2,0),(rd*.86,-L/2+.02,0),(rd,-L/2+.25,0),(rd,-L/2+.8,1),(rd,-L/2+1.7,0),(rd,L/2-.25,0),(rd*.86,L/2-.02,0),(lr,L/2,0)]
    giro(pr,None,tr(c.x,c.y,z)@Euler((0,0,math.atan2(d.y,d.x))).to_matrix().to_4x4()@Euler((0,math.pi/2,0)).to_matrix().to_4x4(),40,[m,banda])
    tubo([(xk,yk,-2.2),(xk,yk,z),c+V((0,0,z))-d*(L/2-.1),],lr,FILO,1.);tubo([(xa,ya,-2.2),(xa,ya,z),c+V((0,0,z))+d*(L/2-.1)],lr,FILO,1.)
    if m.name=='vetroz':
        for s in(-1,1): q=c+d*s*1.35; giro([(.75,-1.1),(.75,1.1)],RAME,tr(q.x,q.y,z)@Euler((0,0,math.atan2(d.y,d.x))).to_matrix().to_4x4()@Euler((0,math.pi/2,0)).to_matrix().to_4x4(),24)
ARG=mat('argento',(196,198,200),.4); VZ=vetro('vetroz',(226,112,58),.06,1.5)
diodo('D7',5.2,1.35,NERO,ARG,.4); diodo('D6',7.6,1.8,NERO,ARG,.5); diodo('DZ1',4.6,1.3,VZ,NERO,.4); diodo('DZ2',4.6,1.3,VZ,NERO,.4)
# LED
LR=vetro('ledr',(222,22,18),.16,1.5)
for i in range(8,12):
    (_,x0,y0,*_),(_,x1,y1,*_)=P[f'D{i}'];cx=(x0+x1)/2;z=1.6
    giro([(1.9,0),(1.9,.9),(1.5,1.0),(1.5,3.6)]+[(1.5*math.cos(a),3.6+1.5*math.sin(a)) for a in [k*math.pi/2/9 for k in range(1,9)]]+[(.02,5.1)],LR,tr(cx,y0,z),40)
    for s,x in((-1,x0),(1,x1)): tubo([(x,y0,-2.2),(x,y0,z+(2.6 if s<0 else 2.2))],.25,FILO)
    giro([(.3,2.1),(.75,2.9),(.7,2.95)],FERRO,tr(x0+.45,y0,z),20)
# elettrolitici
ALL=rugoso(mat('allum',(198,199,202),.34,1),3,.15)
def cond(ref,rd,h,tex):
    (_,x0,y0,*_),(_,x1,y1,*_)=P[ref];cx,cy=(x0+x1)/2,(y0+y1)/2;m=texmat('g'+ref,S+f'ren/{tex}.png');b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.3;b.inputs['Coat Weight'].default_value=.3
    o=giro([(rd-.35,0),(rd-.05,.15),(rd,.4),(rd,1.0),(rd-.22,1.35),(rd-.22,1.6),(rd,1.95),(rd,h-.5),(rd-.08,h-.2),(rd-.35,h),(rd-.75,h+.02)],m,tr(cx,cy,.25,0,0,math.atan2(y1-y0,x1-x0)-.55),64,uv=True)
    t=giro([(rd-.7,h-.8),(rd-.7,h-.1),(rd-.95,h-.02),(.02,h-.02)],ALL,tr(cx,cy,.25,0,0,.4),64)
    cut=unisci([box(0,0,h-.2,rd*1.25,.28,1,ALL,0),box(0,0,h-.2,.28,rd*1.25,1,ALL,0)]);cut.matrix_local=t.matrix_basis.copy();sottrai(t,cut)
    for x,y in((x0,y0),(x1,y1)): tubo([(x,y,-2.2),(x,y,.6)],.28,FILO)
for r in('C1','C2'): cond(r,4,11.5,'cap100')
for r in('C4','C5','C6','C7'): cond(r,3.15,11.2,'cap220')
# integrati su zoccolo
def ic(ref,nome,sotto,rz):
    ps=P[ref];n=len(ps);xs=[q[1] for q in ps];ys=[q[2] for q in ps];G=bpy.data.objects.new(ref,None);col.objects.link(G);G.parent=root
    G.matrix_local=tr((min(xs)+max(xs))/2,(min(ys)+max(ys))/2,0,0,0,rz);L=n/2*2.54
    z=box(0,0,.5,10.1,L-.1,3.9,NERO,.12,G);c=box(0,0,1.2,4.6,L-5.5,6,NERO,0,G);sottrai(z,c)
    cav=[box(s*3.81,(L-2.54)/2-i*2.54,3.2,1.5,1.7,3,NERO,0,G) for s in(-1,1) for i in range(n//2)];sottrai(z,unisci_par(cav,G))
    k=box(0,0,4.95,6.35,L-.45,3.3,CHIP,.12,G);nt=giro([(1.25,-.55),(1.25,2)],CHIP,tr(0,(L-.45)/2,8.25-.02),32);nt.parent=G;sottrai(k,nt)
    dt=giro([(.55,-.12),(.55,1)],CHIP,tr(-2.1,(L-.45)/2-1.7,8.25),24);dt.parent=G;sottrai(k,dt)
    for q in(z,k):
        q.data.shade_flat()
        for m in q.modifiers:
            if m.type=='BEVEL': m.harden_normals=False
    for i in range(n//2):
        y=(L-2.54)/2-i*2.54
        for s in(-1,1):
            box(s*3.55,y,6.45,1.0,1.45,.26,PIN,.08,G);box(s*3.95,y,4.9,.26,1.45,1.8,PIN,.08,G);box(s*3.95,y,2.6,.26,.5,2.5,PIN,.05,G);box(s*3.81,y,-2.2,.3,.5,3,STAGNO,0,G)
    for t,x,h in((nome,-.55,1.75),(sotto,1.5,1.15)):
        co=bpy.data.curves.new('x','FONT');co.body=t;co.font=FONT;co.size=h;co.align_x='CENTER';co.align_y='CENTER';co.extrude=.004;o=ob('x',co,mat('laser',(150,150,148),.7),G);o.matrix_local=tr(x,-.6,8.262,0,0,math.pi/2 if ref=='U1' else math.pi/2)
def unisci_par(obs,G): o=unisci(obs);o.parent=G;return o
ic('U1','ULN2803A','DIP-18',0); ic('U2','LM339N','DIP-14',math.pi/2)
# rele'
xs=[q[1] for q in P['K1']];ys=[q[2] for q in P['K1']];kx=(min(xs)+max(xs))/2;ya=min(ys)
BLK=vetro('guscio',(96,168,232),.05,1.49);cy=ya-2.5+14.5
g=box(kx,cy,.35,12.4,29,24.9,BLK,.5);so=g.modifiers.new('s','SOLIDIFY');so.thickness=.8;so.offset=-1
box(kx,cy,.5,11,27.4,2.2,mat('basek',(28,60,96),.5),.1);AV=mat('bobina',(226,224,214),.5)
for z in(3,20): box(kx,ya+4.6,z,10,11.5,1,AV,.2)
c=giro([(4.3,4)]+[(4.3+.16*(j%2),4+.32*j) for j in range(1,50)]+[(4.3,20)],RAME,tr(kx,ya+4.6,0),48)
box(kx,ya+4.6,21,9,11,1.3,FERRO,.2);box(kx,ya+11.2,2.7,9,1.3,19.6,FERRO,.2);box(kx,ya+12.6,4,9.2,.8,15,AV,.1)
for sx in(-3.75,3.75):
    for dy,h,mm in((15,17,RAME),(20,19,OTTONE),(25,17,RAME)): box(kx+sx,ya+dy,2.7,3.2,.45,h,mm,.08)
    for dy in(16,19,21,24): giro([(.02,-.5),(1.1,-.45),(1.1,.4),(.8,.5)],ARG,tr(kx+sx,ya+dy,17,math.pi/2),20)
testo('40.52.9.024.0000',tr(kx+1.6,cy,25.27,0,0,math.pi/2),1.9);testo('24V DC   8A 250V~',tr(kx+4.1,cy,25.27,0,0,math.pi/2),1.4)
# portafusibile
f=[q for q in P['F1'] if q[4]<q[3]-.1];fx=f[0][1];fy=[q[2] for q in f];my=sum(fy)/2
box(fx,my,0,9.4,22.6,3.2,NERO,.3)
for s in(-1,1): box(fx,my+s*9.6,3,9.2,3,3.5,NERO,.3)
VF=vetro('vetrof',(246,250,250),.02,1.5)
giro([(2.45,-9),(2.45,9),(2.15,9),(2.15,-9),(2.45,-9)],VF,tr(fx,my,7.2,math.pi/2),48)
tubo([(fx,my-9,7.0),(fx+.3,my,7.4),(fx,my+9,7.2)],.09,FILO)
for s in(-1,1):
    giro([(2.3,-2.7),(2.6,-2.6),(2.6,2.5),(2.4,2.7)],FERRO,tr(fx,my+s*7.4,7.2,math.pi/2),48)
    for q in(-1,1): tubo([(fx+q*1.2,my+s*7.4,4.0),(fx+q*2.75,my+s*7.4,5.6),(fx+q*2.85,my+s*7.4,7.4),(fx+q*2.3,my+s*7.4,9.0),(fx+q*3.2,my+s*7.4,10.0)],.28,FERRO,.9);box(fx+q*2.85,my+s*7.4,5.6,.4,3.6,2.4,FERRO,.1)
    box(fx,my+s*7.4,3.2,4,3.6,.9,FERRO,.1)
# morsettiere
def mors(ref,s):
    ps=P[ref];n=len(ps);xs=[q[1] for q in ps];cx=(min(xs)+max(xs))/2;y0=ps[0][2];L=n*5.08;pf=[(-5.3,0),(4.6,0),(4.6,5.9),(3.6,6.6),(3.0,10.5),(-3.3,10.5),(-3.9,8.2),(-5.3,8.0)]
    me=bpy.data.meshes.new('m');v=[(x,s*-a,z) for x in(-L/2,L/2) for a,z in pf];k=len(pf);fs=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)]
    me.from_pydata(v,[],fs);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=ob('m',me,VERDE);o.matrix_local=tr(cx,y0,.05)
    cut=[]
    for q in ps:
        x=q[1]-cx;c=giro([(1.95,5.5),(1.95,12)],VERDE,Matrix(),32);c.data.transform(Matrix.Translation((x,0,0)));cut.append(c);cut.append(box(x,s*-4.6,1.3,3.9,5,4.0,VERDE,0))
        cut.append(box(x+2.54,s*-4.75,-1,.35,.6,14,VERDE,0))
    cut=unisci(cut);cut.matrix_local=o.matrix_basis.copy();sottrai(o,cut);smussa(o,.12,2)
    for q in ps:
        an=random.uniform(0,math.pi);h=giro([(1.75,6),(1.75,8.5),(1.6,8.75),(.02,8.8)],FERRO,tr(q[1],y0,0,0,0,an),40);sl=box(0,0,8.1,3.6,.5,2,FERRO,0);sl.matrix_local=h.matrix_basis.copy();sottrai(h,sl)
        box(q[1],y0-s*1.2,1.4,3.6,3.2,.5,FERRO,.05);box(q[1],y0-s*1.0,4.6,3.6,3,.6,FERRO,.05);box(q[1],y0,-2.2,.95,.95,4,STAGNO,.1)
mors('J1',1); mors('J2',-1)
# distanziali e viti
if VISTA!='retro':
    NY=mat('nylon',(24,24,26),.45)
    for x in(-45.5,45.5):
        for y in(-40.5,40.5):
            d=giro([(3.1,-11.6),(3.1,-1.6)],NY,tr(x,y,0,0,0,.3),6);giro([(2.75,.02),(2.75,1.0),(2.4,1.7),(1.5,2.05),(.02,2.1)],FERRO,tr(x,y,0,0,0,random.random()*3),40)
            a=random.random()*3
            for k in(0,math.pi/2): b=box(0,0,1.95,2.6,.45,.18,NERO,0);b.matrix_local=tr(x,y,0,0,0,a+k)
# ---------- mobile, luce, camera
if VISTA=='retro': root.rotation_euler=(math.pi,0,0);root.rotation_euler=Euler((math.pi,math.radians(-9.8),0))
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def tavolo():
    A=S+'asset/';m=texmat('legno',A+'wood_table_001_Diffuse.jpg',nor=A+'wood_table_001_nor_gl.jpg',rough=A+'wood_table_001_Rough.jpg',scala=(2.2,2.2))
    b=m.node_tree.nodes['Principled BSDF'];b.inputs['Coat Weight'].default_value=.07;b.inputs['Coat Roughness'].default_value=.22
    lo=min((o.matrix_world@V(c)).z for o in col.objects if o.type in('MESH','CURVE') and not o.hide_render for c in o.bound_box) if VISTA=='retro' else -11.6
    me=bpy.data.meshes.new('tav');bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(1300,760,32),verts=bm.verts);u=bm.loops.layers.uv.new()
    for f in bm.faces:
        for l in f.loops:
            c=l.vert.co;l[u].uv=((c.x+650)/1300,(c.y+(c.z if abs(f.normal.z)<.5 else 0)+380)/1300)
    bm.to_mesh(me);bm.free();o=ob('tav',me,m,None);o.location=(90,150,lo-16);o.rotation_euler=(0,0,math.radians(7));smussa(o,3,5);return lo
lo=tavolo()
def cacciavite(x,y,a):
    G=bpy.data.objects.new('cv',None);col.objects.link(G);G.location=(x,y,lo+9);G.rotation_euler=(0,math.radians(5.2),a)
    R=Euler((0,math.pi/2,0)).to_matrix().to_4x4();rosso=mat('manico',(168,30,24),.25,0,Coat_Weight=.5)
    h=giro([(3,-50),(7,-49),(9,-45),(9,-20),(7.2,-8),(7.2,-4),(9,2),(8.5,8),(6,10),(3.4,10.5)],rosso,R,48);h.parent=G
    for k in range(8):
        a=k*math.pi/4;c=giro([(1.6,-60),(1.6,-12)],NERO,R@Matrix.Translation((9.9*math.cos(a),9.9*math.sin(a),0)),16);c.parent=G;m=h.modifiers.new('x','BOOLEAN');m.object=c;m.solver='EXACT';c.hide_render=True
    s=giro([(2.5,10),(2.5,92),(2.4,93),(2.4,104),(.6,110),(.4,110)],FERRO,R,32);s.parent=G
if VISTA!='retro': cacciavite(-20,105,math.radians(-14))

w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;e=t.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(S+'asset/artist_workshop.hdr');mp=t.nodes.new('ShaderNodeMapping');tc=t.nodes.new('ShaderNodeTexCoord')
t.links.new(tc.outputs['Generated'],mp.inputs[0]);t.links.new(mp.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=1.5;mp.inputs['Rotation'].default_value=(0,0,math.radians(40))
def area(p,q,s,en,c):
    l=bpy.data.lights.new('a','AREA');l.size=s;l.energy=en;l.color=c;o=bpy.data.objects.new('a',l);col.objects.link(o);o.location=p;o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
area((-330,260,420),(0,0,0),95,9e6,(1,.93,.83))
#        posizione camera            mira           mm   f(reale)
VISTE=dict(tre=((-95,-215,150),(3,0,1),60,12),alto=((0,-22,330),(0,-1,0),66,14),chip=((-48,-62,88),(3,3,3),50,14),mors=((88,-140,58),(14,-14,5),50,14),destra=((190,-120,95),(3,2,3),58,12),retro=((-60,-200,200),(4,-13,0),52,14))
p,q,mm,fs=VISTE[VISTA];cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);col.objects.link(cam);cam.location=p;cam.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler();cd.lens=mm;cd.clip_start=1;cd.clip_end=6000;cd.dof.use_dof=True;cd.dof.focus_distance=(V(q)-V(p)).length*.97;cd.dof.aperture_fstop=fs/1000;sc.camera=cam
sc.render.engine='CYCLES';c=sc.cycles;c.device='CPU';c.samples=SPP;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=14;c.transmission_bounces=12;c.transparent_max_bounces=16;c.caustics_refractive=False;c.sample_clamp_indirect=8
sc.render.resolution_x=W;sc.render.resolution_y=W*2//3;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(arg[4]) if len(arg)>4 else 0
sc.render.image_settings.file_format='PNG';sc.render.filepath=OUT;bpy.ops.render.render(write_still=True);print('fatto',VISTA)

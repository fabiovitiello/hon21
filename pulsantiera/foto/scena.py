# Immagini realistiche della scheda della pulsantiera (Blender/Cycles). Forme di base prese da ../../foto/scena.py
# uso: LAVORO=... python3 scena.py VISTA LARGHEZZA CAMPIONI USCITA.png    viste: tre alto cavi vicino retro
import os,sys
Q=os.path.dirname(os.path.abspath(__file__));SRC=open(Q+'/../../foto/scena.py').read()
pezzo=lambda a,b:SRC[SRC.index(a):SRC.index(b)]
exec(SRC[:SRC.index('# ---------- scheda')]); exec(pezzo('COL=dict(','for i in(4,5,6,7')); exec(pezzo('def diodo(',"VZ=vetro('vetroz'"))
W0,H0=160,94; CAVI=VISTA in('cavi','vicino'); pi=math.pi
FR4=rugoso(mat('fr4',(150,158,92),.6),2,.3)
me=bpy.data.meshes.new('pcb');bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(W0,H0,1.6),verts=bm.verts);bmesh.ops.translate(bm,vec=(0,0,-.8),verts=bm.verts);uv=bm.loops.layers.uv.new()
for f in bm.faces:
    f.material_index=1 if f.normal.z>.5 else 2 if f.normal.z<-.5 else 0
    for l in f.loops: l[uv].uv=((l.vert.co.x+W0/2)/W0,(l.vert.co.y+H0/2)/H0)
bm.to_mesh(me);bm.free();pcb=ob('pcb',me,FR4);R=S+'ren/'
for s in 'FB': me.materials.append(texmat('lato'+s,R+s+'_col.png',R+s+'_mr.png',R+s+'_h.png',.045))
VITI=[(q[1],q[2]) for r,v in P.items() if r[0]=='H' for q in v]
fori=[giro([(1.6,-3),(1.6,1)],FR4,tr(x,y,0),32) for x,y in VITI]
for o in fori: o.data.transform(o.matrix_basis);o.matrix_basis=Matrix()
sottrai(pcb,unisci(fori))
for r,ps in P.items():  # saldature
    if r[0] in 'HJ': continue
    for n,x,y,sz,dr in ps:
        if not n: continue
        a=sz/2*.93;h=min(1.5,.5+a*.45);pr=.32 if dr<1 else .5
        giro([(a,0),(a*.93,.1),(a*.62,h*.42),(a*.42,h*.75),(pr*1.15,h),(pr,h+.05),(pr,h+.5),(pr*.7,h+.57)],STAGNO,tr(x,y,-1.6,pi),28)
        giro([(a*.86,0),(a*.7,.07),(a*.5,.17),(pr*.9,.3)],STAGNO,tr(x,y,0),24)
ROSSO=mat('pvcr',(176,22,20),.38,0,Coat_Weight=.15);NEROF=mat('pvcn',(24,24,25),.4,0,Coat_Weight=.15);BLUF=mat('pvcb',(28,74,150),.35,0,Coat_Weight=.2);VERDEF=mat('pvcv',(30,120,62),.4)
GUAINA=rugoso(mat('guaina',(16,16,17),.5),4,.2)
def cavo(pts,r,m):  # cavo morbido: curva di Bezier automatica
    cu=bpy.data.curves.new('c','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=6;cu.use_fill_caps=True;cu.resolution_u=24;s=cu.splines.new('BEZIER');s.bezier_points.add(len(pts)-1)
    for b,q in zip(s.bezier_points,pts): b.co=q;b.handle_left_type=b.handle_right_type='AUTO'
    return ob('c',cu,m)
# linguette faston
def faston(ref,m):
    ps=P[ref];x=(ps[0][1]+ps[1][1])/2;y=ps[0][2]
    t=box(x,y,2.2,6.35,.8,8.2,FERRO,0);box(x,y,1.3,7.4,.8,1.1,FERRO,.1);t.modifiers.clear();t.data.shade_flat()
    for q in ps: box(q[1],q[2],-2.3,1.15,.8,3.8,FERRO,.08)
    c=giro([(.9,-2),(.9,2)],FERRO,Matrix(),24);c.data.transform(tr(x,y,7.9,pi/2));sottrai(t,c)
    if CAVI:
        o=box(x,y,4.2,8.2,4.0,12.5,m,1.2);o2=box(x,y,15.5,5.2,3.9,6.5,m,1.6);return V((x,y,21))
for i in range(1,7):
    n=str(i);a=faston('F'+n,BLUF);b=faston('S'+n,BLUF)
    if CAVI:
        j=random.uniform(-2,2);cavo([a,a+V((0,1,6)),a+V((j,14,15)),a+V((j*2,60,-8+i)),a+V((j*3,170,-24))],1.75,ROSSO)
        j=random.uniform(-2,2);cavo([b,b+V((0,1,5)),b+V((j,18,17)),b+V((j*2,76,-3+i)),b+V((j*3,190,-24))],1.75,ROSSO)
    assR('R'+n,'mnnmm',base=BLU)
    diodo('D'+n,9.2,2.6,NERO,ARG,.62)
def vite(x,y,z,r,taglio=True):
    h=giro([(r,z-3),(r,z-.25),(r-.2,z),(.02,z+.03)],FERRO,tr(x,y,0,0,0,random.uniform(0,pi)),40);s=box(0,0,z-.75,r*2.3,r*.3,2,FERRO,0);s.matrix_local=h.matrix_basis.copy();sottrai(h,s)
def morsetto(ref,L,pf,fx,rv,zv,av,luce,zl,dire,m=VERDE):  # profilo (a,z), a verso l'ingresso del cavo
    ps=[q for q in P[ref] if q[0]];xs=[q[1] for q in ps];cx=sum(xs)/2;y0=ps[0][2];me=bpy.data.meshes.new('m');k=len(pf)
    v=[(x,dire*a,z) for x in(-L/2,L/2) for a,z in pf];me.from_pydata(v,[],[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)])
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=ob('m',me,m);o.matrix_local=tr(cx,y0,.05);amax=max(a for a,_ in pf);zt=max(z for _,z in pf);cut=[]
    for x in xs:
        c=giro([(rv+.25,zv-.9),(rv+.25,zt+3)],m,Matrix(),40);c.data.transform(Matrix.Translation((x-cx,dire*av,0)));cut.append(c);cut.append(box(x-cx,dire*(amax-1.5),zl,luce,7,luce*1.08,m,0))
    cut=unisci(cut);cut.matrix_local=o.matrix_basis.copy();sottrai(o,cut);smussa(o,min(.25,L*.03),2)
    for x in xs:
        vite(x,y0+dire*av,zv,rv);box(x,y0+dire*(amax-4.6),zl+.05,luce*.96,1.6,luce,mat('scuro',(44,46,48),.4,.8),.1)
    return [V((x,y0+dire*(amax-1),zl+luce/2+.05)) for x in xs]
for i in range(1,7):
    n=str(i);w=morsetto('M'+n,19,[(-4.4,0),(8,0),(8,9.6),(6.4,10.4),(5,15.6),(-3.4,15.6),(-4.4,13)],0,2.15,14.3,.8,4.6,2.2,-1)
    if CAVI:
        for k,(q,m) in enumerate(zip(w,(ROSSO,NEROF))):
            j=random.uniform(-2,2);cavo([q+V((0,1.5,0)),q+V((0,-4,0)),q+V((j,-22,-4)),q+V((j*2-4,-70,-14.5)),q+V((j*3-14,-210,-15))],1.8,m);giro([(1.35,-3),(1.35,3)],RAME,tr(q.x,q.y+2,q.z,pi/2),20)
    w=morsetto('L'+n,5.54,[(-3.1,0),(3.1,0),(3.1,5.2),(2.3,5.6),(1.8,8.5),(-2.4,8.5),(-3.1,7)],0,.95,7.9,-.2,1.75,1.5,1)
    if CAVI:
        for q,m in zip(w,(NEROF if w[0].x>w[1].x else VERDEF,VERDEF if w[0].x>w[1].x else NEROF)):
            s=1 if m is NEROF else -1;cavo([q+V((0,-1,0)),q+V((0,3,0)),q+V((s*.3,11,3)),q+V((s*.8+3,30,18)),q+V((s*.8,92,-2)),q+V((s*.8,200,-11))],.75,m)
# perni M5
def perno(ref,m,verso):
    _,x,y,*_=P[ref][0];g=random.uniform(0,1);z=0
    giro([(4.6,-5.6),(4.6,-2.1)],FERRO,tr(x,y,0,0,0,g),6);giro([(5,-2.1),(5,-1.62)],FERRO,tr(x,y,0),48)
    def ros(r,h):
        nonlocal z;giro([(2.7,z+.02),(r-.1,z+.02),(r,z+.12),(r,z+h-.1),(r-.1,z+h),(2.7,z+h)],FERRO,tr(x,y,0),48);z+=h
    if CAVI:
        a=math.atan2(verso[1],verso[0]);M=tr(x,y,z,0,0,a);lug=giro([(2.7,0),(5.2,0),(5.2,1.1),(2.7,1.1)],STAGNO,M,48);z0=z;z+=1.1
        t=box(7.0,0,0,6,6.5,1.1,STAGNO,.2);t.matrix_local=M
        giro([(1.95,9),(2.5,9.2),(2.5,15)],STAGNO,M@tr(0,0,1.9,0,pi/2),32);giro([(2.55,11.5),(2.95,12),(2.95,25),(2.5,25.6)],GUAINA,M@tr(0,0,1.9,0,pi/2),32)
        d=V((math.cos(a),math.sin(a),0));c=V((x,y,z0+1.9));cavo([c+d*14,c+d*30,c+d*52+V((0,0,-3)),c+d*110+V((0,14,-10)),c+d*260+V((0,30,-10.5))],2.35,m)
    ros(5,1);ros(4.2,.9)
    n=giro([(3.6,z),(4.6,z+.45),(4.6,z+3.5),(3.6,z+4)],FERRO,tr(x,y,0,0,0,g+.4),6)
    pr=[]
    for k in range(int((z+8+6)/.4)):
        q=-6+k*.4;pr+=[(2.5,q),(2.2,q+.2)]
    giro(pr+[(2.1,z+8.2),(.02,z+8.3)],FERRO,tr(x,y,0),32)
perno('J1',ROSSO,(-1,-.12)); perno('J2',NEROF,(1,-.1))
NY=mat('nylon',(24,24,26),.45)
for x,y in VITI:
    if VISTA!='retro': giro([(3.1,-11.6),(3.1,-1.6)],NY,tr(x,y,0,0,0,.3),6)
    giro([(2.75,.02),(2.75,1.0),(2.4,1.7),(1.5,2.05),(.02,2.1)],NY,tr(x,y,0),40)
    a=random.random()*3
    for k in(0,pi/2): b=box(0,0,1.95,2.6,.45,.18,NERO,0);b.matrix_local=tr(x,y,0,0,0,a+k)
exec(pezzo('# ---------- mobile','if VISTA!='+"'retro': cacciavite"))
if VISTA in('tre','alto'): cacciavite(-30,88,math.radians(-9))
exec(pezzo("w=bpy.data.worlds","#        posizione camera"))
VISTE=dict(tre=((-150,-300,205),(0,-2,0),70,16),alto=((0,-30,455),(0,-1,0),62,16),cavi=((-165,-285,235),(0,2,4),54,16),vicino=((-118,-128,72),(-46,-4,5),48,16),retro=((-85,-270,270),(4,-12,0),52,16))
exec(SRC[SRC.index('p,q,mm,fs=VISTE'):])

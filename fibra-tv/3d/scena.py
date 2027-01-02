"""Modello 3D delle due schede montate. Uso:
 python3 scena.py CARTELLA_LAVORO glb USCITA.glb          modello per la pagina
 python3 scena.py CARTELLA_LAVORO VISTA LARGHEZZA CAMPIONI USCITA.png   immagine (insieme, tx, rx, laser, tv, retro)
Servono bpy (Blender 5.3) e, in CARTELLA_LAVORO/../asset, legno e luce di Poly Haven (CC0). Unita': 1 = 1 cm."""
import bpy, sys, json, math, random
from mathutils import Vector, Matrix
D,VISTA=sys.argv[1],sys.argv[2]; GLB=VISTA=='glb'; A=D+'/../asset/'; random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; U=.1
def mat(n,col,ro=.5,me=0,coat=0,tr=0,em=None,sss=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; I=b.inputs
    I['Base Color'].default_value=(*col,1); I['Roughness'].default_value=ro; I['Metallic'].default_value=me; I['Coat Weight'].default_value=coat; I['Transmission Weight'].default_value=tr
    if em: I['Emission Color'].default_value=(*em[0],1); I['Emission Strength'].default_value=em[1]
    return m
M=dict(nero=mat('resina nera',(.012,.012,.013),.42),plast=mat('plastica nera',(.01,.01,.011),.33),cer=mat('ceramica',(.75,.74,.7),.5),resn=mat('vetro nero',(.01,.01,.012),.25),
 cap=mat('condensatore',(.36,.22,.12),.45),stag=mat('stagno',(.72,.72,.7),.24,1),nich=mat('nichel',(.62,.6,.56),.27,1),oro=mat('oro',(.83,.55,.2),.25,1),acc=mat('acciaio',(.55,.56,.57),.3,1),
 ott=mat('ottone',(.72,.5,.2),.3,1),blu=mat('trimmer blu',(.01,.07,.42),.35),bia=mat('scritta bianca',(.7,.7,.68),.6),fr4=mat('FR4',(.16,.17,.07),.6),verde=mat('SC APC verde',(.01,.3,.09),.35),
 gom=mat('gomma nera',(.014,.014,.015),.6),fib=mat('fibra bianca',(.78,.76,.7),.4),gia=mat('fibra gialla',(.85,.55,.02),.42),cavo=mat('coassiale bianco',(.72,.71,.68),.45),
 isol=mat('isolante',(.8,.79,.74),.4),ledb=mat('corpo LED',(.8,.78,.7),.4),lv=mat('LED verde',(.05,.8,.2),.3,em=((.05,1,.2),6)),lr=mat('LED rosso',(.35,.03,.02),.3),ind=mat('induttore',(.06,.055,.05),.5),rame=mat('rame',(.75,.3,.14),.3,1),scr=mat('marcatura',(.42,.42,.41),.6))
def img(f,nc=False):
    i=bpy.data.images.load(f); i.colorspace_settings.name='Non-Color' if nc else 'sRGB'; return i
def figlio(o,par): o.parent=par; return o
def smusso(o,r,seg=2):
    if r: b=o.modifiers.new('s','BEVEL'); b.width=r*U; b.segments=seg; b.limit_method='ANGLE'
def liscio(o):
    for f in o.data.polygons: f.use_smooth=True
    return o
def scat(par,x,y,z,dx,dy,dz,m,r=.05,rot=0):
    """parallelepipedo in mm: centro x,y; base a quota z"""
    v=[(sx*dx/2*U,sy*dy/2*U,sz*dz*U) for sz in(0,1) for sy in(-1,1) for sx in(-1,1)]; me=bpy.data.meshes.new('b'); me.from_pydata(v,[],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
    o=bpy.data.objects.new('b',me); sc.collection.objects.link(o); o.data.materials.append(M[m]); o.location=(x*U,y*U,z*U); o.rotation_euler.z=math.radians(rot); smusso(o,r); return figlio(liscio(o) if False else o,par)
def giro(par,prof,pos,asse,m,n=40,piano=False):
    """solido di rotazione: prof = [(raggio, quota)] in mm lungo asse"""
    v=[];f=[];k=len(prof)
    for i in range(n):
        a=2*math.pi*i/n; v+=[(r*U*math.cos(a),r*U*math.sin(a),z*U) for r,z in prof]
    for i in range(n):
        for j in range(k-1): f.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1))
    me=bpy.data.meshes.new('g'); me.from_pydata(v,[],f); me.validate(); o=bpy.data.objects.new('g',me); sc.collection.objects.link(o); me.materials.append(M[m])
    if not piano:
        liscio(o); e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=math.radians(32)
    o.location=[c*U for c in pos]; o.rotation_euler=Vector(asse).to_track_quat('Z','Y').to_euler(); return figlio(o,par)
def cil(par,r,h,pos,asse,m,sm=.08,n=40): return giro(par,[(0,0),(r-sm,0),(r,sm),(r,h-sm),(r-sm,h),(0,h)],pos,asse,m,n)
def filo(par,pts,r,m,n=3):
    c=bpy.data.curves.new('f','CURVE'); c.dimensions='3D'; c.bevel_depth=r*U; c.bevel_resolution=n; c.resolution_u=10; c.use_fill_caps=True; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b,q in zip(s.bezier_points,pts): b.co=[v*U for v in q]; b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new('f',c); sc.collection.objects.link(o); c.materials.append(M[m]); return figlio(o,par)
def filo2(par,pts,r,m):
    o=filo(par,pts,r,m)
    for b in o.data.splines[0].bezier_points: b.handle_left_type=b.handle_right_type='VECTOR'
    return o
def testo(par,t,x,y,z,h,m='scr',rot=0):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=h*1.38*U; c.align_x='CENTER'; c.align_y='CENTER'; c.resolution_u=2; o=bpy.data.objects.new('t',c); sc.collection.objects.link(o); c.materials.append(M[m]); o.location=(x*U,y*U,(z+.006)*U); o.rotation_euler.z=math.radians(rot); return figlio(o,par)
def sald(par,x,y,z,dx,dy,dz):
    """raccordo di stagno"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8); o=bpy.context.object; o.scale=(dx*U/2,dy*U/2,dz*U); o.location=(x*U,y*U,z*U); o.data.materials.append(M['stag']); return figlio(liscio(o),par)
# ------------------------------------------------ componenti; coordinate locali KiCad con y verso l'alto
def chip(g,L,W_,H_,corpo,t=.32,codice=None):
    scat(g,0,0,.03,L-2*t+.06,W_*.97,H_,corpo,.04)
    for s in(-1,1): scat(g,s*(L/2-t/2),0,.02,t,W_,H_+.03,'stag',.07); sald(g,s*(L/2+.02),0,0,.75,W_*.95,H_*.6)
    if corpo=='cer': scat(g,0,0,H_+.02,L-2*t-.06,W_*.9,.03,'resn',.01)
    if codice: testo(g,codice,0,0,H_+.055,W_*.5,'bia')
def piedi(g,pp,w,corpo_x,h=.9,t=.18):
    for x,y in pp:
        s=1 if x>0 else -1; e=abs(x)+.35; a=s*corpo_x; scat(g,s*(e-.35),y,.02,.75,w,t,'stag',.04); scat(g,s*(e-.75),y,.02,t,w,h,'stag',.04); scat(g,(s*(e-.75)+a)/2,y,h-t,abs(s*(e-.75)-a)+t,w,t,'stag',.04); sald(g,s*(e+.0),y,0,.7,w*1.1,.22)
def monta(g,c,tx):
    fp,ref,val=c['fp'],c['ref'],c['val']
    cod={'120':'121','750':'751','3k3':'332','10k':'103','1k':'102','22k':'223','47k':'473','4k7':'472','1M':'105','1k5':'152','20':'200','68':'680','330k':'334','0':'0'}.get(val.split()[0])
    if val=='aperto' or fp.startswith(('Mounting','TestPoint')): return
    if fp.startswith('R_0603'): chip(g,1.6,.8,.45,'cer',.28,cod or '151')
    elif fp.startswith('R_0805'): chip(g,2,1.25,.5,'cer',.35,cod)
    elif fp.startswith('C_0603'): chip(g,1.6,.8,.78,'cap',.3)
    elif fp.startswith('C_0805'): chip(g,2,1.25,.95,'cap',.4)
    elif fp.startswith('C_1206'): chip(g,3.2,1.6,1.45,'cap',.5)
    elif fp.startswith('L_0603'):
        chip(g,1.6,.85,.35,'ind',.3); [scat(g,-.42+.12*i,0,.33,.085,.8,.5,'rame',.03) for i in range(8)]; scat(g,0,0,.8,1.5,.82,.1,'ind',.03)
    elif fp.startswith('LED'):
        chip(g,2,1.25,.35,'ledb',.35); acceso=not(ref=='LED2' and tx); scat(g,0,0,.38,1.25,1.15,.55,'lv' if acceso else 'lr',.12)
    elif fp=='SOT-89-3':
        scat(g,.25,0,.05,2.5,4.5,1.5,'nero',.12); [scat(g,-1.75,y,.02,1.5,.45 if y else .5,.38,'stag',.04) for y in(-1.5,0,1.5)]; [sald(g,-2.35,y,0,.6,.7,.3) for y in(-1.5,0,1.5)]; scat(g,1.75,0,.02,.9,1.7,.38,'stag',.05); testo(g,'P122' if val.startswith('PGA') else '78L05',.25,0,1.56,.8,rot=90)
    elif fp=='TO-252-2':
        scat(g,.55,0,.05,6.1,6.6,2.3,'nero',.15); scat(g,4.1,0,.02,1.3,5.4,.5,'stag',.1); sald(g,4.7,0,0,.8,5,.4); [(scat(g,-5,y,.02,1.6,.8,.5,'stag',.06),scat(g,-4,y,.02,.5,.8,1.2,'stag',.06),scat(g,-3.2,y,.75,1.6,.8,.5,'stag',.06),sald(g,-5.7,y,0,.8,1,.4)) for y in(-2.28,2.28)]; testo(g,'17-AJG',.6,.9,2.36,1,rot=90); testo(g,'ONN 6K',1.9,.6,2.36,.7,rot=90)
    elif fp=='SOT-23': scat(g,0,0,.1,1.3,2.9,.95,'nero',.08); piedi(g,[(-1,.95),(-1,-.95),(1,0)],.42,.6,.55,.13); testo(g,'6C',0,0,1.06,.8,rot=90)
    elif fp=='SOT-23-5': scat(g,0,0,.1,1.6,2.9,1.05,'nero',.08); piedi(g,[(s*1.2,y) for s,ys in((-1,(-.95,0,.95)),(1,(-.95,.95))) for y in ys],.4,.75,.6,.14); testo(g,'LM321',0,0,1.16,.5,rot=90)
    elif fp.startswith('SOIC'): scat(g,0,0,.15,3.9,4.9,1.5,'nero',.12); piedi(g,[(s*2.6,(i-1.5)*1.27) for s in(-1,1) for i in range(4)],.42,1.9,.95,.2); testo(g,'MCP6002',.15,0,1.66,.62,rot=-90); testo(g,'I/SN  2638',-.8,0,1.66,.45,rot=-90); cil(g,.3,.03,(-1.3,1.8,1.64),(0,0,1),'plast',.01,20)
    elif fp=='D_SMA': scat(g,0,0,.15,4.3,2.6,2.1,'nero',.18); [(scat(g,s*2.3,0,.02,.9,1.5,1.2,'stag',.08),sald(g,s*2.8,0,0,.8,1.6,.5)) for s in(-1,1)]; scat(g,-1.5,0,2.245,.5,2.5,.02,'scr',0); testo(g,'SS14',.4,0,2.26,.8)
    elif fp=='D_SOD-882': scat(g,0,0,.02,1,.6,.45,'nero',.04)
    elif fp.startswith('BarrelJack'):
        scat(g,-5.6,0,0,10.6,9,6,'plast',.25); scat(g,-5.6,0,5.9,10.6,9,5,'plast',.35); scat(g,-12.3,0,0,2.8,9,11,'plast',.3)
        giro(g,[(3.1,0),(3.1,.06),(4.1,.06),(4.1,0)],(-13.72,0,6.4),(-1,0,0),'plast'); cil(g,3.1,.04,(-13.72,0,6.4),(-1,0,0),'gom',.01); giro(g,[(2.85,0),(2.85,.08),(3.15,.08),(3.15,0)],(-13.72,0,6.4),(-1,0,0),'nich'); cil(g,1.05,.3,(-13.72,0,6.4),(-1,0,0),'nich',.1); scat(g,-3,-4.4,.02,2.2,.3,3,'stag',.05); scat(g,.05,0,.02,.35,2.2,4,'stag',.05)
    elif fp.startswith('Potentiometer'): scat(g,-2.6,0,.4,9.53,4.83,9.6,'blu',.25); cil(g,1.1,.9,(1.0,1.1,9.9),(0,0,1),'ott',.1); scat(g,1.0,1.1,10.72,2,.45,.1,'gom',.01); testo(g,'3296W',-3.8,.7,10.0,1.0,'bia'); testo(g,'103',-3.8,-.9,10.0,1.0,'bia')
    elif fp=='F_BordoScheda': conn_f(g,1 if tx else -1)
    elif fp=='Modulo_Ottico_Flangia': ottico(g,c,1 if tx else -1)
def conn_f(g,s):
    """corpo nichelato a cavallo del bordo scheda, canotto filettato 3/8-32"""
    scat(g,-s*1.3,0,-5.2,2.6,11.5,10.6,'nich',.35); [(scat(g,s*2.2,y,.02,4.4,2.6,1.3,'nich',.15),sald(g,s*3.0,y-.0,0,3.6,3.4,.9),scat(g,s*2.2,y,-2.95,4.4,2.6,1.3,'nich',.15)) for y in(-4.6,4.6)]
    p=.79; prof=[(4.0,0)]; 
    for i in range(13): prof+=[(4.25,.6+i*p),(4.74,.6+(i+.35)*p),(4.74,.6+(i+.5)*p),(4.25,.6+(i+.9)*p)]
    prof+=[(4.25,11.2),(3.95,11.5),(3.3,11.5),(3.3,10.9)]; giro(g,prof,(-s*2.5,0,0),(-s,0,0),'nich',56); cil(g,3.35,.3,(-s*13.4,0,0),(-s,0,0),'isol',.03); cil(g,.75,.05,(-s*13.68,0,0),(-s,0,0),'gom',.01)
    scat(g,s*1.9,0,.05,4,.9,.35,'stag',.08); sald(g,s*2.3,0,0,3.6,1.5,.55)
def ottico(g,c,s):
    n=len(c['pads'])-2; cy=0; z0=3.7+.0
    scat(g,s*6,0,0,4,17,2,'acc',.2); scat(g,s*6,0,0,4,7.4,8.2,'acc',.5); cil(g,3.1,4.2,(s*3.9,0,z0),(s,0,0),'oro',.15); cil(g,3.15,9.8,(s*8,0,z0),(s,0,0),'acc',.25); giro(g,[(0,0),(3.0,0),(3.0,1),(2.6,1.6),(1.45,8.9),(.5,9)],(s*17.6,0,z0),(s,0,0),'gom')
    for sy in(-1,1): cil(g,1.9,1.3,(s*6,sy*6.35,2),(0,0,1),'acc',.25); giro(g,[(0,-.0),(.95,0),(.95,.02),(0,.02)],(s*6,sy*6.35,3.3),(0,0,1),'gom',6,True); cil(g,2.2,1.6,(s*6,sy*6.35,-1.6),(0,0,-1),'acc',.15,6)
    fori=[-(3.81-2.54*i)*-1 for i in range(4)] if n==4 else [2.54,0,-2.54]
    fori=[3.81,1.27,-1.27,-3.81] if n==4 else fori; reof=[(1,0),(0,1),(0,-1),(-1,0)] if n==4 else [(.9,-.3),(0,1),(-.8,-.5)]
    for y,(ry,rz) in zip(fori,reof):
        filo2(g,[(s*4,ry,z0+rz),(s*2.6,ry,z0+rz),(s*.5,y,z0+rz*.9-.3),(0,y,z0+rz*.9-1),(0,y,-2.3)],.225,'oro'); giro(g,[(.72,0),(.5,.25),(.25,.75),(0,.8)],(0,y,0),(0,0,1),'stag',20); giro(g,[(.72,0),(.5,.3),(.25,1),(0,1.1)],(0,y,-1.6),(0,0,-1),'stag',20)
def sc_apc(par,pos,ang):
    """spina SC/APC verde; pos = ingresso fibra"""
    e=bpy.data.objects.new('sc',None); sc.collection.objects.link(e); e.location=[v*U for v in pos]; e.rotation_euler.z=math.radians(ang); figlio(e,par)
    giro(e,[(0,0),(.9,0),(1.1,.5),(2.1,11),(2.6,12)],(0,0,0),(1,0,0),'gom'); [giro(e,[(1.0+.09*i,0),(1.5+.09*i,.1),(1.5+.09*i,.7),(1.0+.09*i,.8)],(1.5+i*1.5,0,0),(1,0,0),'gom',28) for i in range(7)]
    scat(e,20,0,-3.7,16,9,7.4,'verde',.5); scat(e,31,0,-3.3,7,7.2,6.6,'verde',.4); [scat(e,15+i*1.6,s*4.5,-2.5,.7,.5,5,'verde',.15) for i in range(6) for s in(-1,1)]; return e
def adattatore(par,pos,ang):
    e=bpy.data.objects.new('ad',None); sc.collection.objects.link(e); e.location=[v*U for v in pos]; e.rotation_euler.z=math.radians(ang); figlio(e,par)
    scat(e,0,0,-4.7,27,12.8,9.4,'verde',.5); scat(e,0,0,-4.7,1.6,22,9.4,'verde',.3); scat(e,0,0,-4.9,6,13,9.9,'acc',.1); return e
def scheda(n,pos):
    tx=n=='tx'; R=bpy.data.objects.new(n.upper(),None); sc.collection.objects.link(R); R.location=[v*U for v in pos]
    b=scat(R,45,-25,-1.58,90,50,1.56,'fr4',.0)
    for l,z in(('F',0),('B',-1.6)):
        me=bpy.data.meshes.new('faccia'); me.from_pydata([(0,0,0),(9,0,0),(9,-5,0),(0,-5,0)],[],[(0,3,2,1) if l=='F' else (0,1,2,3)]); uv=me.uv_layers.new(); 
        for lo in me.loops: v=me.vertices[lo.vertex_index].co; uv.data[lo.index].uv=(v.x/9,1+v.y/5)
        m=mat(f'{n} {l}',(1,1,1),.3); nt=m.node_tree; P=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(f'{D}/{n}-{l}.jpg'); q=nt.nodes.new('ShaderNodeTexImage'); q.image=img(f'{D}/{n}-{l}-mr.png',True); s=nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(t.outputs[0],P.inputs['Base Color']); nt.links.new(q.outputs[0],s.inputs[0]); nt.links.new(s.outputs[1],P.inputs['Roughness']); nt.links.new(s.outputs[2],P.inputs['Metallic'])
        o=bpy.data.objects.new('faccia',me); sc.collection.objects.link(o); me.materials.append(m); o.location.z=z*U; figlio(o,R)
    for c in json.load(open(f'{D}/{n}.json')):
        g=bpy.data.objects.new(c['ref'],None); sc.collection.objects.link(g); g.location=(c['x']*U,-c['y']*U,0); g.rotation_euler.z=math.radians(c['rot']); figlio(g,R); monta(g,c,tx)
        for q in c['pads']:
            if q[3] and not c['fp'].startswith(('Mount','Modulo')): cil(R,min(q[3]/2+.35,1.5),.5,(q[1],-q[2],-1.6),(0,0,-1),'stag',.3,20)
    for x,y in((4,4),(86,4),(4,46),(86,46)):
        cil(R,2.5,8.4,(x,-y,-1.6),(0,0,-1),'ott',.2,6); cil(R,2.75,1.9,(x,-y,0),(0,0,1),'acc',.5); giro(R,[(0,0),(1.25,0),(1.25,.02),(0,.02)],(x,-y,1.9),(0,0,1),'gom',6,True)
    return R
DX=190; T=scheda('tx',(0,0,0)); Rr=scheda('rx',(DX,0,0)); ZP=-10
def cavi():
    """pigtail, connettori SC/APC e bretella gialla; cavi coassiali con spina F"""
    z=-5.3; y=-15.73; xf=81.9
    xm=DX/2+45; yc=-112
    def lato(x0,y0,s):
        """s=1 trasmettitore, -1 ricevitore (speculare)"""
        q=lambda d:x0+s*d
        filo(None,[(x0,y0,3.7),(q(11),y0,2.4),(q(24),y0-5,z+1),(q(31),y0-24,ZP+1),(q(16),-58,ZP+.6),(q(-24),-64,ZP+.6),(q(-72),-72,ZP+.6),(q(-82),-92,ZP+.6),(q(-66),yc+2,ZP+1.2),(q(-50),yc,z)],.45,'fib')
        sc_apc(None,(q(-50),yc,z),0 if s>0 else 180); adattatore(None,(q(-50+44),yc,z),0); sc_apc(None,(q(-50+88),yc,z),180 if s>0 else 0); return q(38)
    a=lato(xf,y,1); b=lato(DX+35-26.9,-14.46,-1); R0=24; pt=[(a,yc,z),(a+10,yc-1,ZP+2.5)]; giri=4; n=8
    for i in range(giri*n+1): t=-math.pi/2+2*math.pi*i/n; r=R0+1.1*math.sin(i*1.7); pt.append((xm+r*math.cos(t),yc+6+r*math.sin(t),ZP+1.6+i*1.1/n*1.6))
    pt+=[(b-10,yc-1,ZP+2.5),(b,yc,z)]; filo(None,pt,1.0,'gia',4)
    for s,x0,yy in((-1,-13.8,-17),(1,DX+90+13.8,-17)):
        x=x0-s*9; cil(None,5.6,8,(x,yy,0),(s,0,0),'nich',.4,6); cil(None,4.3,11,(x+s*8,yy,0),(s,0,0),'nich',.3); filo(None,[(x+s*18,yy,0),(x+s*34,yy,-2.5),(x+s*60,yy+10,ZP+3.4),(x+s*120,yy+40,ZP+3.4)],3.4,'cavo',6)
cavi()
if GLB:
    for o in sc.objects:
        if o.type=='MESH' and len(o.modifiers)==1 and o.modifiers[0].type=='BEVEL': o.modifiers[0].segments=1
        if o.type=='CURVE': o.data.resolution_u=5; o.data.bevel_resolution=1
    bpy.ops.export_scene.gltf(filepath=sys.argv[3],export_format='GLB',export_apply=True,export_image_format='JPEG',export_jpeg_quality=85,export_draco_mesh_compression_enable=False,export_normals=True); sys.exit()
# ------------------------------------------------ piano, luce, camera
me=bpy.data.meshes.new('tavolo'); k=90; me.from_pydata([(-k,-k,ZP*U),(k,-k,ZP*U),(k,k,ZP*U),(-k,k,ZP*U)],[],[(0,1,2,3)]); uv=me.uv_layers.new()
for lo in me.loops: v=me.vertices[lo.vertex_index].co; uv.data[lo.index].uv=(v.x/42+.1,v.y/42+.3)
m=mat('legno',(1,1,1)); nt=m.node_tree; P=nt.nodes['Principled BSDF']
for f,i,nc in(('diff','Base Color',False),('rough','Roughness',True)): t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(A+f'wood_table_001_{f}_2k.jpg',nc); h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=1 if nc else 2.2; h.inputs['Saturation'].default_value=.6; nt.links.new(t.outputs[0],h.inputs['Color']); nt.links.new(h.outputs[0],P.inputs[i])
t=nt.nodes.new('ShaderNodeTexImage'); t.image=img(A+'wood_table_001_nor_gl_2k.jpg',True); nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=.6; nt.links.new(t.outputs[0],nm.inputs[1]); nt.links.new(nm.outputs[0],P.inputs['Normal'])
o=bpy.data.objects.new('tavolo',me); sc.collection.objects.link(o); me.materials.append(m)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=img(A+'artist_workshop_2k.hdr',True); nt.links.new(e.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=.75
def luce(p,t,en,s):
    l=bpy.data.lights.new('l','AREA'); l.energy=en; l.size=s; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
luce((-6,10,24),(12,-4,0),3200,9); luce((36,-16,16),(16,-4,0),900,7)
if VISTA=='retro': Rr.rotation_euler.y=math.pi; T.rotation_euler.y=math.pi; T.location.x=9
if VISTA=='retro':
    via=[o for o in sc.objects if o.parent is None and o.name not in('TX','RX','tavolo') and o.type!='LIGHT']
    for o in [q for p in via for q in p.children_recursive]+via: bpy.data.objects.remove(o)
    T.location.z=Rr.location.z=ZP*U+1.25; Rr.location.x=22
V={'insieme':((14,-29,27),(14,-6.6,-.6),44,11),'tx':((1.2,-13.5,10),(4.1,-2.9,0),44,8),'rx':((26.6,-13.5,10),(23.9,-2.9,0),44,8),'laser':((2.9,-5.6,3.6),(5.9,-1.75,.15),50,16),
 'tv':((DX*U+13.6,-7.4,4.6),(DX*U+8.6,-1.9,0),50,13),'retro':((11,-12,21.5),(11,-2.7,0),33,13)}[VISTA]
c=bpy.data.cameras.new('c'); c.lens=V[2]; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); co.location=V[0]; co.rotation_euler=(Vector(V[1])-Vector(V[0])).to_track_quat('-Z','Y').to_euler(); sc.camera=co
c.dof.use_dof=True; c.dof.focus_distance=(Vector(V[1])-Vector(V[0])).length; c.dof.aperture_fstop=V[3]*.03 if False else V[3]/4
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; L,N=int(sys.argv[3]),int(sys.argv[4]); cy.samples=N; cy.use_denoising=True; cy.adaptive_threshold=.03; cy.max_bounces=7; cy.sample_clamp_indirect=6
sc.render.resolution_x=L; sc.render.resolution_y=int(L*.625); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.55
sc.render.filepath=sys.argv[5]; sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)

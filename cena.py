# Cena do Zeca no Blender 4.5 (Cycles CPU). uso: blender -b -P cena.py -- plano saida
import bpy,sys,os,math,time,json
import numpy as np
from mathutils import Vector,Matrix,Euler
A=sys.argv[sys.argv.index('--')+1:]; PLANO,OUT=A[0],A[1]; TESTE=PLANO.startswith('teste'); SEG=int(PLANO[5:]) if TESTE else 0; PLANO='close' if TESTE else 'chegou' if PLANO=='rabo' else PLANO; E=lambda k,d:type(d)(os.environ.get(k,d))
CFG=dict(
 noite=dict(ABRE='2',PITCH='6',YAW='-14',ROLL='-6',ZYAW='-10',PISCA='.20',OREL='.14',SOB='.05',SOL='0',REC='5',ENCH='.55',EXPO='.35'),
 chuva=dict(ABRE='2',PITCH='9',YAW='8',ROLL='4',ZYAW='6',PISCA='.12',OREL='.20',SOB='.06',SOL='0',REC='20',ENCH='.30',EXPO='.25'),
 manha=dict(ABRE='62',ABRE2='66',PITCH='-1',YAW='14',ROLL='-3',ZYAW='0',PISCA='.1',OREL='.05',SOL='3.2',REC='0',ENCH='.0',AZ='158',EL='13'),
 chegou=dict(ABRE='68',PITCH='2',YAW='23',ROLL='-5',ZYAW='-36',OREL='-.38',SOB='.07'),
 abraco=dict(ABRE='68',PITCH='-3',YAW='-14',ROLL='-9',ZYAW='-4',PISCA='1',SOB='.045',AZ='20',EL='17',ENCH='1.2',REC='52'),
 fim=dict(ABRE='70',ABRE2='72',SOL='1.2',EL='7',ENCH='.45',REC='0',EXPO='.35')).get(PLANO,{})
os.environ.update({k:v for k,v in CFG.items() if k not in os.environ}); QUENTE=PLANO in('close','portao','chegou','abraco') or PLANO.startswith('teste')
PH=os.path.expanduser('~/ph'); D=np.load('/tmp/z.npz'); S=.1; rng=np.random.default_rng(3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def liga(o,pai=None): col.objects.link(o); o.parent=pai; return o
def vazio(n,loc=(0,0,0),pai=None,rot=(0,0,0)): o=bpy.data.objects.new(n,None); o.location=loc; o.rotation_euler=rot; return liga(o,pai)
# ---------------- materiais ----------------
def mat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; return m,t,t.nodes['Principled BSDF'] if 'Principled BSDF' in t.nodes else None
def no(t,tipo,**k):
    n=t.nodes.new(tipo)
    for a,b in k.items():
        if a[0]=='_': n.inputs[a[1:].replace('_',' ')].default_value=b
        else: setattr(n,a,b)
    return n
def simples(n,c,rug=.6,coat=0,metal=0,**k):
    m,t,b=mat(n); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rug; b.inputs['Coat Weight'].default_value=coat; b.inputs['Metallic'].default_value=metal
    return m
def ph(n,esc,tinta=None,f=.0,bump=1.,rug=0,uv=False):
    m,t,b=mat(n); L=t.links.new; tc=no(t,'ShaderNodeTexCoord'); mp=no(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(esc,)*3
    if uv: L(tc.outputs['UV'],mp.inputs[0])
    else: L(no(t,'ShaderNodeNewGeometry').outputs['Position'],mp.inputs[0])
    def im(k,cs):
        p=f'{PH}/{n}_{k}.jpg'
        if not os.path.exists(p): print('FALTA',p); return None
        i=no(t,'ShaderNodeTexImage'); i.image=bpy.data.images.load(p,check_existing=True); i.image.colorspace_settings.name=cs
        if not uv: i.projection='BOX'; i.projection_blend=.25
        L(mp.outputs[0],i.inputs[0]); return i
    c=im('cor','sRGB')
    if c:
        x=no(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY' if f>=0 else 'MIX'); x.inputs[0].default_value=abs(f); x.inputs[7].default_value=(*(tinta or (1,1,1)),1); L(c.outputs[0],x.inputs[6]); L(x.outputs[2],b.inputs['Base Color'])
    a=im('alt','Non-Color')
    if a: u=no(t,'ShaderNodeBump',_Strength=.6*bump,_Distance=.012); L(a.outputs[0],u.inputs['Height']); L(u.outputs[0],b.inputs['Normal'])
    g=im('rug','Non-Color')
    if g: L(g.outputs[0],b.inputs['Roughness'])
    return m
def vcor(t,n): return no(t,'ShaderNodeAttribute',attribute_name=n)
# pelo
def mat_pelo(n,rug=.32,rad=.42,coat=.0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=no(t,'ShaderNodeOutputMaterial'); h=no(t,'ShaderNodeBsdfHairPrincipled'); h.model='CHIANG'; h.parametrization='COLOR'
    for k,v in (('Roughness',rug),('Radial Roughness',rad),('Coat',coat),('IOR',1.5),('Random Roughness',.2)):
        if k in h.inputs: h.inputs[k].default_value=v
    t.links.new(vcor(t,'cor').outputs['Color'],h.inputs['Color']); t.links.new(h.outputs[0],o.inputs[0]); return m
PELO=mat_pelo('pelo') if PLANO!='chuva' else mat_pelo('pelo',.20,.32,.35)
def malha(n,v,f,m,pai=None,liso=True,uv=None,cor=None,s=S):
    me=bpy.data.meshes.new(n); f=np.asarray(f,np.int32); k=f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co',(np.asarray(v,np.float32)*s).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32)); me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),liso))
    if uv is not None: l=me.uv_layers.new(name='uv'); l.data.foreach_set('uv',np.asarray(uv,np.float32)[f.ravel()].ravel())
    if cor is not None: a=me.attributes.new('cor','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[cor,np.ones(len(cor))].astype(np.float32).ravel())
    me.materials.append(m); return liga(bpy.data.objects.new(n,me),pai)
def curvas(n,X,C,R,m,pai=None,ponta=.12,s=S):
    N,K,_=X.shape; cu=bpy.data.hair_curves.new(n); cu.add_curves([K]*N); cu.attributes['position'].data.foreach_set('vector',(X*s).astype(np.float32).ravel())
    t=np.linspace(0,1,K); r=(np.asarray(R)[:,None]*s*(1-(1-ponta)*t**2.2)[None]).astype(np.float32)
    a=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',r.ravel())
    a=cu.attributes.new('cor','FLOAT_COLOR','CURVE'); a.data.foreach_set('color',np.c_[C,np.ones(N)].astype(np.float32).ravel()); cu.materials.append(m); return liga(bpy.data.objects.new(n,cu),pai)
# ================= ZECA =================
ZX=.30; RZ=math.radians(E('ZYAW',2.0))
raiz=vazio('zeca',(ZX,0,0),rot=(0,0,RZ)); CB=np.array([0,-.62,5.15])
mp,t,b=mat('pele'); L=t.links.new; L(vcor(t,'cor').outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.42; b.inputs['Coat Weight'].default_value=.25; b.inputs['Coat Roughness'].default_value=.25; b.inputs['Subsurface Weight'].default_value=.08; b.inputs['Subsurface Scale'].default_value=.004
nz=no(t,'ShaderNodeTexNoise',_Scale=900.,_Detail=3.); bu=no(t,'ShaderNodeBump',_Strength=.25,_Distance=.0006); L(no(t,'ShaderNodeTexCoord').outputs['Object'],nz.inputs[0]); L(nz.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
mn,t,b=mat('nariz'); L=t.links.new; b.inputs['Base Color'].default_value=(.016,.011,.010,1); b.inputs['Roughness'].default_value=.38; b.inputs['Coat Weight'].default_value=.55; b.inputs['Coat Roughness'].default_value=.17
vo=no(t,'ShaderNodeTexVoronoi',_Scale=620.,feature='SMOOTH_F1'); nz=no(t,'ShaderNodeTexNoise',_Scale=120.,_Detail=4.); bu=no(t,'ShaderNodeBump',_Strength=.55,_Distance=.0009,invert=True); b2=no(t,'ShaderNodeBump',_Strength=.3,_Distance=.0015); tc=no(t,'ShaderNodeTexCoord')
L(tc.outputs['Object'],vo.inputs[0]); L(tc.outputs['Object'],nz.inputs[0]); L(vo.outputs[0],bu.inputs['Height']); L(nz.outputs[0],b2.inputs['Height']); L(b2.outputs[0],bu.inputs['Normal']); L(bu.outputs[0],b.inputs['Normal'])
cab=vazio('cabeca',CB*S,raiz,(math.radians(E('PITCH',2.5)),math.radians(E('ROLL',9.)),math.radians(E('YAW',10.))))
CX=np.array(D['hX']); oc=malha('cab',D['cv'],D['ct'],mp,cab,cor=D['cc']); malha('nar',D['nv'],D['nt'],mn,cab); oh=curvas('pcab',CX,D['hC'],D['hR'],PELO,cab)
W=D['wX']; curvas('big',W,np.full((len(W),3),(.75,.70,.62)),np.full(len(W),.0033),PELO,cab,.1)
malha('corpo',D['bv'],D['bt'],simples('pc',(.16,.075,.03),.8),raiz); curvas('pcorpo',D['bX'],D['bC'],D['bR'],PELO,raiz)
# olhos
mi,t,b=mat('iris'); L=t.links.new; tc=no(t,'ShaderNodeTexCoord'); sx=no(t,'ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sx.inputs[0]); cx=no(t,'ShaderNodeCombineXYZ'); L(sx.outputs[0],cx.inputs[0]); L(sx.outputs[1],cx.inputs[1])
ln=no(t,'ShaderNodeVectorMath',operation='LENGTH'); L(cx.outputs[0],ln.inputs[0]); nm=no(t,'ShaderNodeVectorMath',operation='NORMALIZE'); L(cx.outputs[0],nm.inputs[0])
n1=no(t,'ShaderNodeTexNoise',_Scale=9.,_Detail=5.,_Roughness=.7); L(nm.outputs[0],n1.inputs[0]); n2=no(t,'ShaderNodeTexNoise',_Scale=5.,_Detail=3.); L(tc.outputs['Object'],n2.inputs[0])
ad=no(t,'ShaderNodeMath',operation='MULTIPLY_ADD'); L(n1.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.10; L(ln.outputs['Value'],ad.inputs[2]); sb=no(t,'ShaderNodeMath',operation='SUBTRACT'); L(ad.outputs[0],sb.inputs[0]); sb.inputs[1].default_value=.05
rp=no(t,'ShaderNodeValToRGB'); cr=rp.color_ramp; L(sb.outputs[0],rp.inputs[0])
pts=[(.0,(.002,.002,.002)),(.385,(.002,.002,.002)),(.42,(.10,.035,.010)),(.52,(.42,.17,.040)),(.64,(.30,.105,.022)),(.735,(.09,.03,.010)),(.785,(.012,.006,.005)),(.82,(.03,.018,.014)),(.86,(.50,.38,.31)),(1.,(.60,.44,.37))]
while len(cr.elements)<len(pts): cr.elements.new(.5)
for e,(p,c) in zip(cr.elements,pts): e.position=p; e.color=(*c,1)
mx=no(t,'ShaderNodeMix',data_type='RGBA',blend_type='OVERLAY'); mx.inputs[0].default_value=.75; L(rp.outputs[0],mx.inputs[6]); L(n1.outputs[0],mx.inputs[7]); L(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.6; b.inputs['Specular IOR Level'].default_value=0.
mc=bpy.data.materials.new('cornea'); mc.use_nodes=True; t=mc.node_tree; t.nodes.clear(); L=t.links.new; o=no(t,'ShaderNodeOutputMaterial'); s_=no(t,'ShaderNodeMixShader'); f=no(t,'ShaderNodeFresnel',_IOR=1.42); g=no(t,'ShaderNodeBsdfGlossy',_Roughness=.012); g.inputs[0].default_value=(.55,.55,.58,1); L(f.outputs[0],s_.inputs[0]); L(no(t,'ShaderNodeBsdfTransparent').outputs[0],s_.inputs[1]); L(g.outputs[0],s_.inputs[2]); L(s_.outputs[0],o.inputs[0])
# ---------------- camera ----------------
cam=bpy.data.cameras.new('cam'); co=liga(bpy.data.objects.new('cam',cam)); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.clip_start=.02
def mira(o,p,a): o.location=p; o.rotation_euler=(Vector(a)-Vector(p)).to_track_quat('-Z','Y').to_euler()
bpy.context.view_layer.update(); hc=cab.matrix_world.translation
if PLANO=='close': cp=hc+Vector((E('CX',.42),-E('CY',1.02),.10)); mira(co,cp,hc+Vector((.015,-.05,-.022))); cam.lens=E('LENTE',70.); fs=2.0
elif PLANO in ('noite','chuva','manha','chegou','abraco','fim'):
    cp,al,le,fs=dict(noite=((-.95,-2.0,.62),(.30,0,.50),44.,1.8),chuva=((.98,-1.9,.34),(.20,0,.42),44.,2.),manha=((.10,2.35,.86),(.27,-.2,.50),41.,2.2),chegou=((-.03,-2.35,.15),(.13,0,.35),42.,3.0),abraco=((ZX+.24,-1.32,.61),(ZX-.065,-.05,.55),62.,4.0),fim=((.30,-2.7,.72),(.32,.6,.80),38.,1.6))[PLANO]
    cp=Vector(cp); mira(co,cp,al); cam.lens=E('LENTEX',le)
else: cp=Vector((.92,-2.0,.56)); mira(co,cp,(.17,0,.475)); cam.lens=E('LENTEP',46.); fs=1.6
alvo=cp+Vector((-.02,0,.16)) if PLANO=='close' else {'noite':Vector((-1.2,-2.2,.2)),'chuva':Vector((-.9,-2.6,.5)),'manha':Vector((0,-4,.6)),'chegou':Vector((-.12,-1.5,1.1))}.get(PLANO,cp+Vector((-.1,0,.25)))
for s in (1,-1):
    ec=D['EC']*[s,1,1]*S; g=(cab.matrix_world.inverted()@alvo-Vector(ec)).normalized(); ea=Vector(D['EA']*[s,1,1]); frente=Vector((0,-1,.03)); a=g.angle(frente); g=frente.lerp(g,min(1,math.radians(24)/max(a,1e-4))).normalized() if a>math.radians(24) else g
    R=g.to_track_quat('Z','Y').to_matrix().to_4x4()
    for n,vv,m in (('globo',D['ov'],mi),('cornea',D['ko'],mc)):
        o=malha(n,vv,D['oq'],m,cab,s=1.); o.matrix_local=Matrix.Translation(ec)@R@Matrix.Scale(float(D['ER'])*S,4)
        if n=='cornea': o.visible_shadow=False
    malha('lagr',D['tv']*[s,1,1],D['tq'] if s==1 else D['tq'][:,::-1],mc,cab).visible_shadow=False
f_=co.matrix_world if False else None
bpy.context.view_layer.update(); olho=cab.matrix_world@Vector(D['EC']*[1,1,1]*S+D['EA']*S*.26); eix=co.matrix_world.to_quaternion()@Vector((0,0,-1)); cam.dof.use_dof=True; cam.dof.focus_distance=((olho if PLANO!='fim' else Vector((.3,.6,.6)))-cp).dot(eix); cam.dof.aperture_fstop=fs; cam.dof.aperture_blades=0
# lenco
ml,t,b=mat('lenco'); L=t.links.new; tc=no(t,'ShaderNodeTexCoord'); ob=tc.outputs['Object']; nz=no(t,'ShaderNodeTexNoise',_Scale=22.,_Detail=6.,_Roughness=.65); L(ob,nz.inputs[0]); rp=no(t,'ShaderNodeValToRGB'); L(nz.outputs[0],rp.inputs[0]); rp.color_ramp.elements[0].position=.32; rp.color_ramp.elements[0].color=(.018,.062,.15,1); rp.color_ramp.elements[1].position=.66; rp.color_ramp.elements[1].color=(.20,.31,.42,1); L(rp.outputs[0],b.inputs['Base Color'])
b.inputs['Roughness'].default_value=.9; b.inputs['Sheen Weight'].default_value=.5; b.inputs['Sheen Roughness'].default_value=.4
if PLANO=='chuva':
    for e_ in rp.color_ramp.elements: e_.color=[v*.38 for v in e_.color[:3]]+[1]
    b.inputs['Roughness'].default_value=.42; b.inputs['Coat Weight'].default_value=.25; b.inputs['Sheen Weight'].default_value=0
h=[]
for dr in ('X','Y'):
    w=no(t,'ShaderNodeTexWave',bands_direction=dr,_Scale=22.,_Distortion=1.2,_Detail=1.); L(tc.outputs['UV'],w.inputs[0]); h.append(w)
s_=no(t,'ShaderNodeMath',operation='ADD'); L(h[0].outputs[1],s_.inputs[0]); L(h[1].outputs[1],s_.inputs[1]); bu=no(t,'ShaderNodeBump',_Strength=.7,_Distance=.0011); L(s_.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
malha('rolo',D['lv'],D['lq'],ml,raiz,uv=D['lu']); bi=malha('bico',D['kv'],D['kq'],ml,raiz,uv=D['ku']); so=bi.modifiers.new('s','SOLIDIFY'); so.thickness=.003; so.offset=0
def felpa(v,n,L_):
    i=rng.integers(0,len(v),n); p=v[i]+rng.normal(size=(n,3))*.008; d=rng.normal(size=(n,3)); c=v.mean(0); d=d+(p-c)*[1,1,.2]*.9; d/=np.linalg.norm(d,axis=1)[:,None]; t=np.linspace(0,1,4)[None,:,None]; return p[:,None]+d[:,None]*t*L_*rng.uniform(.3,1,(n,1,1))+rng.normal(size=(n,4,3))*.01*t
kv=D['kv'].reshape(150,130,3); bo=np.concatenate([kv[0],kv[-1],kv[1],kv[-2]])
for v,n,l in ((D['lv'],26000,.05),(D['kv'],22000,.045),(bo,1500,.13)): X=felpa(v,n,l); curvas('felpa',X,np.tile((.10,.19,.32) if PLANO!='chuva' else (.035,.07,.12),(n,1))*rng.uniform(.6,1.5,(n,1)),np.full(n,.0011),PELO,raiz,.5)
# ================= CENARIO =================
Q=lambda n,v,f,m,**k: malha(n,np.array(v,float),np.array(f),m,s=1.,**k)
def caixa(n,a,b,m,bev=.01):
    x0,y0,z0=a;x1,y1,z1=b; o=Q(n,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,liso=False)
    if bev: w=o.modifiers.new('b','BEVEL'); w.width=bev; w.segments=3
    return o
def tubo(P,r,n=8,fecha=False):
    P=np.array(P,float); T=np.gradient(P,axis=0) if not fecha else np.roll(P,-1,0)-np.roll(P,1,0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; up=np.where(np.abs(T[:,2:3])>.9,[[1,0,0]],[[0,0,1]]); N=np.cross(T,up); N/=np.linalg.norm(N,axis=1)[:,None]; B=np.cross(T,N); a=np.linspace(0,2*np.pi,n,endpoint=False)
    V=(P[:,None]+(N[:,None]*np.cos(a)[None,:,None]+B[:,None]*np.sin(a)[None,:,None])*r).reshape(-1,3); I=np.arange(len(V)).reshape(-1,n); J=np.roll(I,-1,0) if fecha else I[1:]; I0=I if fecha else I[:-1]
    return V,np.stack([I0,J,np.roll(J,-1,1),np.roll(I0,-1,1)],-1).reshape(-1,4)
def junta(L):
    V=[];F=[];n=0
    for v,f in L: V.append(v);F.append(np.asarray(f)+n);n+=len(v)
    return np.concatenate(V),np.concatenate(F)
def img(p):
    i=bpy.data.images.load(p,check_existing=True); a=np.empty(len(i.pixels),np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1],i.size[0],-1)[...,0]
# rua de pedra com relevo real
PED=ph('pedra',.55,(1.,.86,.72),.55,.5); x=np.linspace(-3.2,3.2,900 if PLANO=='portao' else 300); y=np.linspace(-2.6,.62,560 if PLANO=='portao' else 160); XX,YY=np.meshgrid(x,y,indexing='ij'); ZZ=np.zeros_like(XX)
try:
    h=img(PH+'/pedra_alt.jpg'); n=h.shape[0]; ZZ=(h[(YY*.55%1*n).astype(int)%n,(XX*.55%1*n).astype(int)%n]-.62)*.045
except Exception as e: print('AVISO alt',e)
ZZ=np.where(((XX-ZX)**2+(YY-.0)**2)<.0,0,ZZ); I=np.arange(XX.size).reshape(XX.shape); Q('rua',np.stack([XX,YY,ZZ],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4),PED); Q('rua2',[(-40,-40,-.03),(40,-40,-.03),(40,-2.5,-.03),(-40,-2.5,-.03)],[(0,1,2,3)],PED)
TERRA=ph('terra',.5,(.9,.75,.5),.5); Q('quintal',[(-40,.6,-.012),(40,.6,-.012),(40,60,-.012),(-40,60,-.012)],[(0,1,2,3)],TERRA)
CAL=ph('cal',.45,(.93,.88,.80),-.55,1.6); TEL=ph('telha',1.3,(.62,.24,.12),-.55,1.); GX0,GX1=-.22,.86; H=1.02
# barrado gasto na base do muro
t=CAL.node_tree; b=t.nodes['Principled BSDF']; lk=b.inputs['Base Color'].links[0].from_socket; g=no(t,'ShaderNodeNewGeometry'); sx=no(t,'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'],sx.inputs[0]); nz=no(t,'ShaderNodeTexNoise',_Scale=7.,_Detail=8.,_Roughness=.7); t.links.new(g.outputs['Position'],nz.inputs[0]); m1=no(t,'ShaderNodeMath',operation='MULTIPLY_ADD'); t.links.new(nz.outputs[0],m1.inputs[0]); m1.inputs[1].default_value=-.9; t.links.new(sx.outputs[2],m1.inputs[2]); mr=no(t,'ShaderNodeMapRange'); t.links.new(m1.outputs[0],mr.inputs[0]); mr.inputs[1].default_value=-.40; mr.inputs[2].default_value=.02; mr.inputs[3].default_value=.75; mr.inputs[4].default_value=0; mm=no(t,'ShaderNodeMix',data_type='RGBA'); t.links.new(mr.outputs[0],mm.inputs[0]); t.links.new(lk,mm.inputs[6]); mm.inputs[7].default_value=(.30,.20,.13,1); t.links.new(mm.outputs[2],b.inputs['Base Color'])
caixa('muroE',(-9,.60,-.1),(GX0-.24,.78,H),CAL,.015); caixa('muroD',(GX1+.24,.60,-.1),(9,.78,H),CAL,.015)
for a in (GX0-.25,GX1): caixa('pilar',(a,.56,-.1),(a+.25,.82,H+.18),CAL,.018); caixa('capa',(a-.03,.53,H+.18),(a+.28,.85,H+.23),CAL,.015)
def telhado(x0,x1,y0,z0,prof,inc,lt=.17,ct=.40):
    L=[]; nx=int((x1-x0)/lt); ny=max(1,int(prof/(ct*.82)))
    a=np.linspace(0,np.pi,9); u=np.linspace(0,1,3)
    for i in range(nx):
        for j in range(ny):
            for cap in (0,1):
                cx=x0+(i+.5*cap+.25)*lt+rng.normal()*.004; s0=j*ct*.82+rng.normal()*.006; r=lt*.34
                rr=r*(1.08-.16*u); X=cx+np.cos(a)[None]*rr[:,None]; Zl=np.sin(a)[None]*rr[:,None]*(1 if cap else -.75)+(.035 if cap else .03); s_=s0+u*ct; lift=(1-u)*.02
                Y=y0+s_[:,None]*math.cos(inc)-Zl*math.sin(inc); Z=z0+s_[:,None]*math.sin(inc)+Zl*math.cos(inc)+lift[:,None]; V=np.stack([X,np.broadcast_to(Y,X.shape),Z],-1).reshape(-1,3); I=np.arange(27).reshape(3,9); L.append((V,np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)))
    return junta(L)
def cap_muro(a,b): 
    for s in (0,1):
        v,f=telhado(a,b,0,0,.17,math.radians(24),.15,.20)
        v[:,1]=(.555+v[:,1]) if s==0 else (.825-v[:,1]); v[:,2]+=H-.005; o=Q('capt',v,f,TEL); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.012
cap_muro(-3.2,GX0-.26); cap_muro(GX1+.27,2.6)
# portao de ferro
FER,t,b=mat('ferro'); L=t.links.new; g=no(t,'ShaderNodeNewGeometry'); nz=no(t,'ShaderNodeTexNoise',_Scale=26.,_Detail=9.,_Roughness=.72); L(g.outputs['Position'],nz.inputs[0]); rp=no(t,'ShaderNodeValToRGB'); L(nz.outputs[0],rp.inputs[0]); e=rp.color_ramp.elements; e[0].position=.40; e[0].color=(.13,.045,.016,1); e[1].position=.455; e[1].color=(.022,.135,.070,1); e=rp.color_ramp.elements.new(.72); e.color=(.045,.20,.11,1); L(rp.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.42; bu=no(t,'ShaderNodeBump',_Strength=.5,_Distance=.002); L(nz.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
def folha(w,h=1.0):
    L=[]; lin=lambda a,b,r,n=8:L.append(tubo([a,b],r,n))
    for z in (.10,.42,h-.10): lin((0,0,z),(w,0,z),.011)
    for x in (.0,w): lin((x,0,.05),(x,0,h),.015)
    nb=5
    for i in range(1,nb):
        x=w*i/nb; tz=h+.05+.07*math.sin(math.pi*i/nb*.5+.4); lin((x,0,.08),(x,0,tz),.008)
        L.append(tubo([(x,0,tz-.01),(x,0,tz+.02),(x,0,tz+.05),(x,0,tz+.085)],.013,8)); v=L[-1][0]; v[-8:]=v[-8:].mean(0); v[8:16]+= (v[8:16]-v[8:16].mean(0))*.5
    a=np.linspace(0,2*np.pi,28,endpoint=False)
    for i in range(nb): x=w*(i+.5)/nb; r=w/nb*.40; L.append(tubo(np.stack([x+r*np.cos(a),0*a,.42+.012+r+r*np.sin(a)],-1),.005,6,True)); L.append(tubo(np.stack([x+r*np.cos(a),0*a,h-.10-.012-r+r*np.sin(a)],-1),.005,6,True))
    return junta(L)
wf=(GX1-GX0)/2-.01
for x0,s,ang in ((GX0+.01,1,E('ABRE',68.)),(GX1-.01,-1,E('ABRE2',4.))):
    v,f=folha(wf); v[:,0]*=s; a=math.radians(ang)*s; c_,s2=math.cos(a),math.sin(a); v=np.stack([v[:,0]*c_-v[:,1]*s2+x0,v[:,0]*s2+v[:,1]*c_+.69,v[:,2]],-1); Q('port',v,f if s==1 else f[:,::-1],FER)
caixa('soleira',(GX0+.005,.54,-.1),(GX1-.005,.84,.022),CAL,.012)
# casa no fundo
HX0,HX1,HY=E('HX0',-.75),4.2,4.6; caixa('casa',(HX0,HY,-.1),(HX1,HY+4,2.45),CAL,.02)
v,f=telhado(HX0-.35,HX1+.3,HY-.45,2.38,3.0,math.radians(27),.21,.45); Q('telh',v,f,TEL)
if PLANO in('noite','fim'): pass
MAD=simples('azul',(.035,.13,.24),.55); MOL=simples('mold',(.75,.72,.66),.7); BRI=simples('luz',(0,0,0)); b=BRI.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.55,.2,1); b.inputs['Emission Strength'].default_value={'noite':1.5,'fim':1.35,'chuva':2.}.get(PLANO,2.2)
for x0,x1,z0,z1,por in ((-.1,.72,0,2.05,1),(1.35,2.3,.95,2.0,0)):
    caixa('mol',(x0-.09,HY-.04,z0),(x1+.09,HY+.02,z1+.09),MOL); 
    if por: caixa('porta',(x0,HY-.06,z0),(x1,HY,z1),MAD); [caixa('almo',(x0+.08+k*.36,HY-.08,z),(x0+.38+k*.36,HY-.05,z+.8),MAD,.02) for k in (0,1) for z in (.15,1.1)]
    else: caixa('jan',(x0,HY-.05,z0),(x1,HY,z1),BRI); [caixa('esq',(x0+k*.46,HY-.06,z0),(x0+.03+k*.46,HY-.03,z1),MAD,0) for k in range(3)]; caixa('esqh',(x0,HY-.06,1.45),(x1,HY-.03,1.49),MAD,0); [caixa('ven',(a,HY-.10,z0),(a+.46,HY-.05,z1),MAD) for a in (x0-.55,x1+.09)]
# folhagem
def mat_folha(n,c,c2,tr=.55):
    m,t,b=mat(n); L=t.links.new; o=t.nodes['Material Output']; oi=vcor(t,'cor'); T=no(t,'ShaderNodeBsdfTranslucent'); L(oi.outputs[0],b.inputs['Base Color']); g=no(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); g.inputs[0].default_value=1; L(oi.outputs[0],g.inputs[6]); g.inputs[7].default_value=(1.,.90,.36,1) if tr<.7 else (1,.8,.8,1); L(g.outputs[2],T.inputs[0]); b.inputs['Roughness'].default_value=.45; s=no(t,'ShaderNodeMixShader'); s.inputs[0].default_value=tr; L(b.outputs[0],s.inputs[1]); L(T.outputs[0],s.inputs[2]); L(s.outputs[0],o.inputs[0]); return m
MF=mat_folha('folha',0,0); MB=mat_folha('flor',0,0,.75)
def folhas(n,P,tam,c,m,sombra=True):
    N=len(P); a=rng.normal(size=(N,3)); a/=np.linalg.norm(a,axis=1)[:,None]; b_=np.cross(a,rng.normal(size=(N,3))); b_/=np.linalg.norm(b_,axis=1)[:,None]; n_=np.cross(a,b_); l=(tam*rng.uniform(.6,1.3,N))[:,None]
    V=np.stack([P,P+a*l*.45+b_*l*.32+n_*l*.08,P+a*l,P+a*l*.45-b_*l*.32+n_*l*.08],1).reshape(-1,3); C=np.repeat(np.array(c)*rng.uniform(.5,1.6,(N,1))*rng.uniform(.8,1.2,(N,3)),4,0); o=Q(n,V,np.arange(4*N).reshape(N,4),m,cor=C); o.visible_shadow=sombra; return o
def copa(c,r,N,k=44):
    q=rng.normal(size=(k,3)); q/=np.linalg.norm(q,axis=1)[:,None]; q=np.array(c)+q*np.array(r)*rng.uniform(.35,.95,(k,1)); i=rng.integers(0,k,N); d=rng.normal(size=(N,3)); d/=np.linalg.norm(d,axis=1)[:,None]; return q[i]+d*np.mean(r)*.36*rng.uniform(.25,1.45,(N,1))
CAS=simples('tronco',(.10,.055,.03),.9)
for c,r,N in (((-5.2,9,3.1),(2.0,1.8,1.7),26000),((-1.9,12.5,3.6),(1.7,1.5,1.5),22000),((-8,14,4.2),(3,2.5,2.4),24000),((5.5,10,4.4),(2.6,2.4,1.8),22000),((-1.0,8.6,1.2),(1.3,.8,1.1),16000),((-3.4,7.5,1.0),(1.4,.8,1.0),16000)):
    folhas('arv',copa(c,r,N),.15,(.115,.135,.024),MF,False); v,f=tubo([(c[0],c[1],-.1),(c[0]+.1,c[1],c[2]*.5),(c[0],c[1],c[2])],.14); Q('tr',v,f,CAS)
for c,r,N in (((-2.6,3.6,.42),(1.0,.5,.55),12000),((-1.35,2.1,.25),(.45,.35,.36),6000),((1.75,2.6,.35),(.75,.45,.5),9000)): folhas('arb',copa(c,r,N),.055,(.085,.115,.025),MF)
# primavera sobre o muro
pc=[((-1.15,.80,1.18),(.50,.20,.20)),((-1.75,.75,1.15),(.5,.22,.25)),((-.95,.60,.98),(.20,.09,.16)),((1.75,.8,1.25),(.45,.2,.22))]
for c,r in pc: folhas('prf',copa(c,r,1500,14),.045,(.06,.13,.03),MF); folhas('prb',copa(c,np.array(r)*1.08,2100,16),.036,(.62,.045,.20),MB)
# capim no pe do muro e entre as pedras
def capim(N,fx,L_):
    p=np.c_[fx(N),np.zeros(N)]; d=np.c_[rng.normal(size=(N,2))*.35,np.ones(N)]; t=np.linspace(0,1,5)[None,:,None]; l=L_*rng.uniform(.3,1,(N,1,1)); X=p[:,None]+d[:,None]*t*l+np.c_[rng.normal(size=(N,2)),-.6*np.ones(N)][:,None]*l*.35*t*t; return curvas('cap',X,np.array((.20,.27,.06))*rng.uniform(.5,1.5,(N,1)),np.full(N,.0011),PELO,None,.1,1.)
def pe(N): x=rng.uniform(-2.5,2.4,N); q=np.sin(x*9)+np.sin(x*23+1)+rng.normal(size=N)*.5; k=(q>.5)&((x<GX0-.02)|(x>GX1+.02)); x=x[k]; return np.c_[x,.585-np.abs(rng.normal(size=len(x)))*.025]
P0=pe(9000); capim(len(P0),lambda n:P0,.11)
folhas('caidas',np.c_[-1.5+2.6*rng.random(110)**1.7,.56-1.3*rng.random(110)**1.8,rng.uniform(.004,.012,110)],.022,(.55,.06,.18),MB); folhas('caidas2',np.c_[rng.uniform(-1.6,1.6,130),rng.uniform(-1.6,.55,130),rng.uniform(.004,.012,130)],.026,(.20,.11,.03),MF)
# vaso de barro
def torno(pr,n=48):
    pr=np.array(pr); a=np.linspace(0,2*np.pi,n,endpoint=False); V=np.stack([np.outer(pr[:,0],np.cos(a)),np.outer(pr[:,0],np.sin(a)),np.repeat(pr[:,1:],n,1)],-1).reshape(-1,3); I=np.arange(len(V)).reshape(-1,n); return V,np.stack([I[:-1],np.roll(I,-1,1)[:-1],np.roll(I,-1,1)[1:],I[1:]],-1).reshape(-1,4)
BAR=ph('telha',2.2,(.50,.19,.085),-.7,.8); VX,VY=E('VX',-.42),.36
v,f=torno([(0,0),(.095,0),(.10,.01),(.125,.10),(.142,.19),(.146,.20),(.158,.205),(.160,.245),(.150,.252),(.138,.245),(.132,.20),(0,.20)]); Q('vaso',v+[VX,VY,0],f,BAR)
folhas('vf',copa((VX,VY,.36),(.17,.17,.14),1500,16),.055,(.07,.16,.04),MF); folhas('vfl',copa((VX,VY,.40),(.17,.17,.12),260,16),.036,(.75,.12,.03),MB)
# bicicleta encostada
AR,PN,CR=simples('qdro',(.26,.035,.022),.35,.4),simples('pneu',(.018,.016,.015),.8),simples('cromo',(.55,.53,.50),.3,0,1)
a=np.linspace(0,2*np.pi,72,endpoint=False); R=.33; bk=vazio('bike',(E('BX',-1.02),.44,0),rot=(math.radians(-9),0,0)); ro=lambda c,r:np.stack([c+r*np.cos(a),0*a,R+r*np.sin(a)],-1); LP=[];LC=[];LQ=[]
for c in (-.52,.52):
    LP.append(tubo(ro(c,R-.02),.019,10,True)); LC.append(tubo(ro(c,R-.045),.009,8,True)); LC.append(tubo([(c,-.03,R),(c,.03,R)],.02,10)); LC+= [tubo([(c+.02*math.cos(k*2.1),(-1)**k*.02,R),(c+(R-.045)*math.cos(k*math.pi/16),0,R+(R-.045)*math.sin(k*math.pi/16))],.0012,4) for k in range(32)]; g=np.linspace(.35,2.7,24); LQ.append(tubo(np.stack([c+(R+.03)*np.cos(g),0*g,R+(R+.03)*np.sin(g)],-1),.018,8))
sel,mov,gui=(-.22,0,.80),(-.08,0,.30),(.36,0,.86); LQ+=[tubo(p,.015,10) for p in ([(-.17,0,.68),mov],[(-.16,0,.70),(.37,0,.76)],[mov,(.40,0,.66)],[(-.17,0,.68),(-.52,0,R)],[mov,(-.52,0,R)],[(.36,0,.80),(.42,0,.60),(.52,0,R)])]
LC+=[tubo(p,.011,10) for p in ([(-.17,0,.68),sel],[(.36,0,.80),(.34,0,.92)],[(.22,-.27,.93),(.31,-.22,.95),(.34,-.08,.93),(.34,.08,.93),(.31,.22,.95),(.22,.27,.93)])]; a2=np.linspace(0,2*np.pi,40,endpoint=False); LC.append(tubo(np.stack([mov[0]+.09*np.cos(a2),0*a2-.03,.30+.09*np.sin(a2)],-1),.006,6,True))
LP+=[tubo([(-.36,0,.825),(-.28,0,.835),(-.18,0,.83),(-.08,0,.82)],.035,10),tubo([(.24,-.27,.93),(.12,-.29,.92)],.017,8),tubo([(.24,.27,.93),(.12,.29,.92)],.017,8)]
for L_,m in ((LP,PN),(LC,CR),(LQ,AR)): v,f=junta(L_); Q('bk',v,f,m,pai=bk)
# lampiao no pilar
if PLANO in('noite','chuva','fim'):
    LX,LY,LZ=GX1+.125,.69,H+.23; LAT=simples('latao',(.03,.028,.026),.4,0,1); v,f=torno([(0,0),(.05,0),(.05,.012),(.014,.03),(.014,.09),(.05,.10),(.05,.11),(0,.11)]); Q('lb',v+[LX,LY,LZ],f,LAT); v,f=torno([(.075,.27),(.085,.265),(.05,.31),(.012,.34),(0,.36)]); Q('lt',v+[LX,LY,LZ],f,LAT)
    v,f=torno([(0,.112),(.045,.112),(.066,.19),(.070,.265),(0,.265)],24); GL=simples('gl',(0,0,0)); gb=GL.node_tree.nodes['Principled BSDF']; gb.inputs['Emission Color'].default_value=(1,.56,.22,1); gb.inputs['Emission Strength'].default_value=9.; Q('lg',v+[LX,LY,LZ],f,GL).visible_shadow=False
    l=bpy.data.lights.new('lamp','POINT'); l.energy={'noite':24.,'chuva':13.,'fim':16.}[PLANO]; l.color=(1,.60,.27); l.shadow_soft_size=.06; liga(bpy.data.objects.new('lamp',l)).location=(LX-.02,LY-.16,LZ+.2)
    if PLANO=='noite': l=bpy.data.lights.new('poste','SPOT'); l.energy=88.; l.spot_size=1.1; l.spot_blend=.8; l.color=(1,.66,.34); l.shadow_soft_size=.12; o=liga(bpy.data.objects.new('poste',l)); mira(o,(-1.5,-.9,2.9),(ZX,0,.2))
    l=bpy.data.lights.new('casa','AREA'); l.size=1.; l.energy=95. if PLANO=='fim' else 35.; l.color=(1,.6,.28); o=liga(bpy.data.objects.new('cs',l)); mira(o,(.31,HY-.2,1.5),(.31,1,0))
if PLANO=='fim':
    caixa('vao',(-.08,HY-.10,.02),(.70,HY-.085,2.03),BRI,0); a=math.radians(80); caixa('pta',(-.13,HY-.85,.02),(-.09,HY-.10,2.03),MAD)
if PLANO=='chuva':
    AG=bpy.data.materials.new('agua'); AG.use_nodes=True; t=AG.node_tree; t.nodes.clear(); s_=no(t,'ShaderNodeMixShader'); fr=no(t,'ShaderNodeFresnel',_IOR=1.45); gl=no(t,'ShaderNodeBsdfGlossy',_Roughness=.03); nz=no(t,'ShaderNodeTexNoise',_Scale=38.); bu=no(t,'ShaderNodeBump',_Strength=.12,_Distance=.004); t.links.new(no(t,'ShaderNodeNewGeometry').outputs['Position'],nz.inputs[0]); t.links.new(nz.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],gl.inputs['Normal']); t.links.new(fr.outputs[0],s_.inputs[0]); t.links.new(no(t,'ShaderNodeBsdfTransparent',_Color=(.55,.5,.45,1)).outputs[0],s_.inputs[1]); t.links.new(gl.outputs[0],s_.inputs[2]); t.links.new(s_.outputs[0],no(t,'ShaderNodeOutputMaterial').inputs[0])
    Q('agua',[(-8,-6,-.0085),(8,-6,-.0085),(8,.6,-.0085),(-8,.6,-.0085)],[(0,1,2,3)],AG)
    for M_,rg,es in ((PED,.16,.42),(CAL,.45,.72),(TEL,.25,.6),(TERRA,.3,.5)):
        b=M_.node_tree.nodes['Principled BSDF']; [M_.node_tree.links.remove(k) for k in list(b.inputs['Roughness'].links)]; b.inputs['Roughness'].default_value=rg; lk=b.inputs['Base Color'].links[0].from_socket; x=no(M_.node_tree,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); x.inputs[0].default_value=1; x.inputs[7].default_value=(es,es,es,1); M_.node_tree.links.new(lk,x.inputs[6]); M_.node_tree.links.new(x.outputs[2],b.inputs['Base Color'])
if PLANO=='manha':
    AZL=ph('cal',.45,(.55,.70,.80),.8,1.6); AZL.name='azl'; caixa('mfr',(-9,-6.2,-.1),(-1.1,-6.0,1.5),CAL,.02); caixa('cf',(-.9,-9.5,-.1),(3.6,-6.0,2.6),AZL,.02); v,f=telhado(-1.2,3.9,0,2.5,2.4,math.radians(27),.21,.45); v[:,1]=-5.6-v[:,1]; Q('tf',v,f[:,::-1],TEL); caixa('pf',(1.1,-6.03,0),(1.95,-5.97,2.0),MAD); caixa('jf',(-.4,-6.03,1.),(.45,-5.97,1.95),MOL); [caixa('almf',(1.18+k*.36,-5.965,z),(1.50+k*.36,-5.93,z+.78),MAD,.02) for k in(0,1) for z in(.15,1.08)]; caixa('jf2',(-.34,-5.98,1.05),(.02,-5.94,1.90),MAD); caixa('jf3',(.04,-5.98,1.05),(.40,-5.94,1.90),MAD); caixa('cf2',(4.2,-9.5,-.1),(9,-6.0,2.5),CAL)
    for cc,r_,N in (((-3.6,-8.5,3.2),(2.2,1.6,1.7),26000),((2.2,-12,4.4),(3,1.6,1.8),20000),((-.7,-7.6,3.),(.9,.8,1.1),9000)): folhas('arv',copa(cc,r_,N),.13,(.10,.105,.03),MF,False)
    n=420; folhas('outono',np.c_[ZX+rng.normal(size=n)*1.6,-1.4+rng.normal(size=n)*1.7,rng.uniform(.006,.02,n)],.05,(.34,.13,.03),MF); n=160; folhas('outono',np.c_[ZX+rng.normal(size=n)*.7,1.1+rng.normal(size=n)*.35,rng.uniform(.002,.015,n)],.05,(.36,.15,.035),MF)
PELEH,t,b=mat('peleh'); L=t.links.new; L(vcor(t,'cor').outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.48; b.inputs['Subsurface Weight'].default_value=.22; b.inputs['Subsurface Scale'].default_value=.006; b.inputs['Subsurface Radius'].default_value=(1,.35,.2); nz=no(t,'ShaderNodeTexNoise',_Scale=340.,_Detail=6.,_Roughness=.7); v2=no(t,'ShaderNodeTexVoronoi',_Scale=230.,feature='DISTANCE_TO_EDGE'); tc=no(t,'ShaderNodeTexCoord'); L(tc.outputs['Object'],nz.inputs[0]); L(tc.outputs['Object'],v2.inputs[0]); b1=no(t,'ShaderNodeBump',_Strength=.30,_Distance=.0012); b2=no(t,'ShaderNodeBump',_Strength=.35,_Distance=.0007); L(nz.outputs[0],b1.inputs['Height']); L(v2.outputs[0],b2.inputs['Height']); L(b1.outputs[0],b2.inputs['Normal']); L(b2.outputs[0],b.inputs['Normal'])
def tecido(n,arq):
    m,t,b=mat(n); i=no(t,'ShaderNodeTexImage'); i.image=bpy.data.images.load(arq); t.links.new(i.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.85; b.inputs['Sheen Weight'].default_value=.3; w1=no(t,'ShaderNodeTexNoise',_Scale=1500.); t.links.new(no(t,'ShaderNodeTexCoord').outputs['Object'],w1.inputs[0]); bu=no(t,'ShaderNodeBump',_Strength=.3,_Distance=.0006); t.links.new(w1.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal']); return m
def pano(cx,cy,rx,ry,z0,z1,m,nd,am,esc,a0=0,a1=2*np.pi,n=360,k=60,abre=.0,fase=0.):
    a=np.linspace(a0,a1,n); zz=np.linspace(0,1,k); A_,Z_=np.meshgrid(a,zz,indexing='ij'); f=1+abre*(1-Z_)+am*(np.sin(A_*nd+fase+.8*np.sin(A_*3))+.45*np.sin(A_*nd*1.9+2+Z_*2))*(1-.75*Z_)
    P=np.stack([cx+np.cos(A_)*rx*f,cy+np.sin(A_)*ry*f,z0+(z1-z0)*Z_+.006*np.sin(A_*nd*.5)*(1-Z_)],-1).reshape(-1,3); I=np.arange(n*k).reshape(n,k); return Q('pano',P,np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4),m,uv=np.stack([A_*(rx+ry)/2/esc,(z0+(z1-z0)*Z_)/esc],-1).reshape(-1,2))
if PLANO=='chegou':
    VES=tecido('vestido','/tmp/vestido.jpg'); CH=simples('chin',(.30,.05,.045),.5,.2); SO=simples('sola',(.42,.30,.20),.7)
    d_=np.load('/tmp/pe.npz')
    for fx,rz,dy in ((-.045,-.80,0.),(-.185,-.55,.13)):
        g=vazio('pe',(fx,-1.42+dy,.004),rot=(0,0,rz)); malha('pe',d_['pv'],d_['pt'],PELEH,g,cor=d_['pc']); malha('sola',d_['sv'],d_['st'],SO,g); malha('tira',d_['tv'],d_['tt'],CH,g)
    pano(-.125,-1.36,.155,.125,.262,.70,VES,11,.055,.17,abre=.10)
if PLANO=='abraco':
    AV=tecido('avental','/tmp/avental.jpg'); VES=tecido('vestido','/tmp/vestido.jpg'); ax,ay=ZX-.345,.27
    pano(ax,ay,.195,.145,.10,1.3,VES,9,.020,.17); pano(ax,ay,.236,.186,.10,.78,AV,8,.040,.17,-1.42,-.66,fase=1.); pano(ax,ay,.214,.164,.755,.79,AV,8,.012,.17,-2.55,.35)  # avental ate a cintura, vestido azul em volta
    for p_ in (D['mv'],): malha('mao',p_,D['mt'],PELEH,cab,cor=D['mc'])
    malha('unha',D['uv'],D['uq'],simples('unha',(.52,.27,.19),.28,.3),cab); LA=simples('la',(.50,.40,.27),.95); LA.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.5; malha('manga',D['sv'],D['sq'],LA,cab)
    pv=D['sv']; i=rng.integers(0,len(pv),16000); X=pv[i][:,None]+rng.normal(size=(16000,1,3))*np.linspace(0,1,4)[None,:,None]*.05+rng.normal(size=(16000,4,3))*.008; curvas('fla',X,np.tile((.55,.45,.31),(16000,1)),np.full(16000,.0011),PELO,cab,.5)
    # chave de casa pendurada no bolso, com fita
    LT=simples('chave',(.62,.42,.16),.26,0,1); kx,ky,kz=ax+.112,ay-.196,.485; g=vazio('chv',(kx,ky,kz),rot=(math.radians(-4),math.radians(7),math.radians(12))); g.scale=(1.5,1.5,1.5); aa=np.linspace(0,2*np.pi,40,endpoint=False)
    PC=[tubo(np.stack([.0155*np.cos(aa)*(1+.18*np.cos(3*aa)),0*aa,-.022+.0155*np.sin(aa)*(1+.18*np.cos(3*aa))],-1),.0034,10,True),tubo([(0,0,-.038),(0,0,-.10)],.0034,12),tubo([(0,0,-.040),(0,0,-.045)],.0055,12),tubo([(0,0,-.094),(.017,0,-.094)],.0030,8),tubo([(0,0,-.082),(.013,0,-.082)],.0030,8),tubo([(.015,0,-.098),(.015,0,-.090)],.0030,8)]; v,f=junta(PC); Q('chv',v,f,LT,pai=g)
    FT=simples('fita',(.55,.03,.035),.6); z_=np.linspace(0,1,14)
    for sx_ in (-1,1): Q('ft',np.concatenate([np.stack([sx_*(.003+.003*np.sin(z_*3))+o_,-.003*np.sin(z_*5)*sx_+0*z_,-.010+.060*z_],-1) for o_ in(-.0045,.0045)]),[(i,i+1,i+15,i+14) for i in range(13)],FT,pai=g)
    # bolso
    bx,bz=ax+.075,.345; 
# ================= LUZ =================
AZ,EL=math.radians(E('AZ',-25.)),math.radians(E('EL',15.)); ds=Vector((math.sin(AZ)*math.cos(EL),math.cos(AZ)*math.cos(EL),math.sin(EL)))
s=bpy.data.lights.new('sol','SUN'); s.energy=E('SOL',24.); s.color=(1.,.60,.30); s.angle=math.radians(1.8); o=liga(bpy.data.objects.new('sol',s)); o.rotation_euler=ds.to_track_quat('Z','Y').to_euler()
def area(p,alvo,tam,en,c,spec=1.): l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=tam; l.energy=en; l.color=c; l.specular_factor=spec; o=liga(bpy.data.objects.new('a',l)); mira(o,p,alvo); return o
K=E('ENCH',1.); alv=(ZX,0,.45)
area((-1.1,-2.2,1.7),alv,(1.5,1.5),31*K,(1.,.80,.57)); area((2.6,-1.8,1.4),alv,(1.6,1.6),5*K,(.95,.88,.85))
REC=bpy.data.collections.new('molhado'); [REC.objects.link(o) for o in bpy.data.objects if o.name.split('.')[0] in ('cornea','lagr','nar')]
area((ZX-.75,1.0,1.15),(ZX,-.05,.5),(.5,.7),E('REC',34.),(1.,.62,.30)); area((ZX+.95,.75,.95),(ZX,-.05,.45),(.4,.6),E('REC',34.)*.55,(1.,.66,.36))
bm=bpy.data.materials.new('br'); bm.use_nodes=True; t=bm.node_tree; t.nodes.clear(); e=no(t,'ShaderNodeEmission',_Strength=E('BRILHO',190.)); e.inputs[0].default_value=(1,.90,.76,1); t.links.new(e.outputs[0],no(t,'ShaderNodeOutputMaterial').inputs[0])
q_=co.matrix_world.to_quaternion(); 
for dx,dy,r in ((-.30,.42,.14),(.27,.02,.035)):
    a=np.linspace(0,2*np.pi,24,endpoint=False); ctr=cp+q_@Vector((dx,dy,.05)); o=Q('br',np.stack([r*np.cos(a),r*np.sin(a),0*a],-1),[list(range(24))],bm); o.location=ctr; o.rotation_euler=(ctr-hc).to_track_quat('Z','Y').to_euler(); o.visible_camera=False; o.visible_diffuse=False; o.visible_shadow=False; o.visible_transmission=False; o.light_linking.receiver_collection=REC
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; e=no(t,'ShaderNodeTexEnvironment'); hs=E('CEU',.55); bg.inputs[1].default_value=hs
if os.path.exists(PH+'/ceu.hdr'):
    e.image=bpy.data.images.load(PH+'/ceu.hdr'); W_,H_=e.image.size; px=np.empty(W_*H_*4,np.float32); e.image.pixels.foreach_get(px); lu=px.reshape(H_,W_,4)[...,:3].sum(-1); iy,ix=np.unravel_index(np.argmax(lu),lu.shape); print('SOL do ceu elev',90-180*(1-(iy+.5)/H_),'max',lu.max(),'med',lu.mean())
    # no Blender u=.5 aponta para -Y... direcao: phi=(u)*2pi -> (-cos? ) resolvido abaixo
    u_=(ix+.5)/W_; ph_=math.pi-2*math.pi*u_  # direction_to_equirect: u=-atan2(y,x)/(2pi)+.5
    alvoph=math.atan2(ds.y,ds.x); mp_=no(t,'ShaderNodeMapping'); mp_.inputs['Rotation'].default_value=(0,0,ph_-alvoph); tc=no(t,'ShaderNodeTexCoord'); t.links.new(tc.outputs['Generated'],mp_.inputs[0]); t.links.new(mp_.outputs[0],e.inputs[0])
    qt=no(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); qt.inputs[0].default_value=1; qt.inputs[7].default_value=(1.12,.92,.72,1); cl=no(t,'ShaderNodeMix',data_type='RGBA',blend_type='DARKEN'); cl.inputs[0].default_value=1; cl.inputs[7].default_value=(30,30,30,1); t.links.new(e.outputs[0],cl.inputs[6]); t.links.new(cl.outputs[2],qt.inputs[6]); t.links.new(qt.outputs[2],bg.inputs[0]); b2=no(t,'ShaderNodeBackground',_Strength=E('CEUCAM',.30)); q2=no(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); q2.inputs[0].default_value=1; q2.inputs[7].default_value=(1.35,.86,.50,1); t.links.new(cl.outputs[2],q2.inputs[6]); t.links.new(q2.outputs[2],b2.inputs[0]); lp=no(t,'ShaderNodeLightPath'); ms=no(t,'ShaderNodeMixShader'); t.links.new(lp.outputs[0],ms.inputs[0]); t.links.new(bg.outputs[0],ms.inputs[1]); t.links.new(b2.outputs[0],ms.inputs[2]); t.links.new(ms.outputs[0],t.nodes['World Output'].inputs[0])
else: bg.inputs[0].default_value=(1,.6,.35,1)
# ================= RENDER =================
if PLANO in('noite','chuva','manha','fim'):
    lz,cm=dict(noite=((.055,.115,.32),(.012,.030,.095)),chuva=((.42,.50,.60),(.30,.36,.42)),manha=((.62,.70,.80),(.80,.80,.78)),fim=((.20,.17,.24),(.46,.24,.17)))[PLANO]
    t=sc.world.node_tree
    for b_,c_ in ((bg,lz),(b2,cm)): [t.links.remove(k) for k in list(b_.inputs[0].links)]; b_.inputs[0].default_value=(*c_,1); b_.inputs[1].default_value=1.
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.name[0]=='a':
            o.data.color=dict(noite=(.35,.52,1.),chuva=(.72,.86,1.),manha=(.9,.93,1.),fim=(1,.7,.45))[PLANO]
    if PLANO=='manha': s.color=(1.,.86,.68); s.angle=math.radians(12)
    if PLANO=='fim': s.color=(1.,.50,.25)
if PLANO=='fim':
    def some(o): o.hide_render=True; [some(k) for k in o.children]
    some(raiz)
if not TESTE and (E('PISCA',0.) or E('OREL',0.) or E('SOB',0.)):
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from mov import Mov
    p=dict(pisca=E('PISCA',0.),oe=E('OREL',0.),od=E('OREL',0.)*.7,sob=E('SOB',0.)); oc.data.vertices.foreach_set('co',(Mov(D,D['cv'],'cv')(D['cv'],**p)*S).astype(np.float32).ravel()); oc.data.update(); oh.data.attributes['position'].data.foreach_set('vector',(Mov(D,CX[:,0],'hX')(CX,**p)*S).astype(np.float32).ravel()); oh.data.update_tag()
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=E('AMOSTRAS',64); c.use_adaptive_sampling=True; c.adaptive_threshold=E('RUIDO',.03); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=10; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=8; c.transparent_max_bounces=16; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False
sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2; sc.render.use_persistent_data=True
sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.resolution_percentage=E('ESCALA',50)
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=E('EXPO',.0)
w.mist_settings.start,w.mist_settings.depth=(1.5,16) if PLANO in('close','portao') else (0,16); w.mist_settings.falloff='LINEAR'; bpy.context.view_layer.use_pass_mist=True
sc.use_nodes=True; t=sc.node_tree; t.nodes.clear(); rl=no(t,'CompositorNodeRLayers'); cp_=no(t,'CompositorNodeComposite'); t.links.new(rl.outputs['Image'],cp_.inputs[0]); fo=no(t,'CompositorNodeOutputFile',base_path=OUT); fo.format.file_format='PNG'; fo.format.color_mode='BW'; fo.format.color_depth='16'; fo.format.view_settings.view_transform='Raw' if False else fo.format.view_settings.view_transform; fo.file_slots[0].path=PLANO+'_nevoa_'; t.links.new(rl.outputs['Mist'],fo.inputs[0])
sc.render.image_settings.file_format='PNG'; sc.render.filepath=f'{OUT}/{PLANO}_cru.png'; t0=time.time()
if TESTE:
    from mathutils import Euler
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from mov import Mov,pose
    M1,M2=Mov(D,D['cv'],'cv'),Mov(D,CX[:,0],'hX'); T0=time.time(); n=0
    sc.render.resolution_percentage=100; sc.render.resolution_x,sc.render.resolution_y=720,1280
    for q in range(SEG,72,E('SEGS',4)):
        if time.time()-T0>E('LIMITE',1980): print('PAROU em',q); break
        p=pose(q); r=p.pop('rot'); cab.rotation_euler=[math.radians(x) for x in r]
        oc.data.vertices.foreach_set('co',(M1(D['cv'],**p)*S).astype(np.float32).ravel()); oc.data.update(); oh.data.attributes['position'].data.foreach_set('vector',(M2(CX,**p)*S).astype(np.float32).ravel()); oh.data.update_tag()
        sc.frame_set(q); sc.render.filepath=f'{OUT}/q{q:03d}_cru.png'; fo.file_slots[0].path='nev_'; bpy.ops.render.render(write_still=True); n+=1
    print('TEMPO POR QUADRO',round((time.time()-T0)/max(n,1),1),'s',n); sys.exit(0)

if E('RABO_N',0):
    RP=np.array([(0,3.35,3.35),(0,3.85,3.95),(0,3.95,4.65),(0,3.65,5.25),(0,3.30,5.55)])
    def abana(X,root,a): # giro lateral crescente ao longo do rabo, em torno da base
        w=np.clip((root[:,2]-3.1)/2.2,0,1)*((root[:,1]>2.9)&(root[:,2]>3.0)); q=X-RP[0]; al=(a*w**.8)[(...,)+(None,)*(X.ndim-2)]*np.ones(X.shape[:-1]); Y=X.copy(); Y[...,0]=q[...,0]*np.cos(al)+(q[...,2]*.8-q[...,1]*.6)*np.sin(al)*1.0; k=(q[...,2]*.8-q[...,1]*.6)*(np.cos(al)-1)-q[...,0]*np.sin(al); Y[...,2]+=k*.8; Y[...,1]-=k*.6; return Y
    ob_=bpy.data.objects['corpo']; oh_=bpy.data.objects['pcorpo']; BV,BX=D['bv'].astype(float),D['bX'].astype(float); N_=E('RABO_N',0)
    for q in range(N_):
        a=math.radians(34)*math.sin(2*math.pi*q/N_); ob_.data.vertices.foreach_set('co',(abana(BV,BV,a)*S).astype(np.float32).ravel()); ob_.data.update(); oh_.data.attributes['position'].data.foreach_set('vector',(abana(BX,BX[:,0],a)*S).astype(np.float32).ravel()); oh_.data.update_tag()
        sc.frame_set(q); fo.file_slots[0].path='nev_'; sc.render.filepath=f'{OUT}/r{q:02d}_cru.png'; bpy.ops.render.render(write_still=True)
    print('TEMPO rabo',time.time()-t0); sys.exit(0)
bpy.ops.render.render(write_still=True); print('TEMPO',PLANO,round(time.time()-t0,1),'s')

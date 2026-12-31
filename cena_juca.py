# Cena do Louro Juca no Blender 4.5 (Cycles CPU). uso: blender -b -P cena_juca.py -- close|boteco saida
import bpy,sys,os,math,time
import numpy as np
from mathutils import Vector
PLANO,POSE,MODO,OUT=sys.argv[sys.argv.index('--')+1:][:4]; E=lambda k,d:type(d)(os.environ.get(k,d))
D=np.load('/tmp/j.npz'); S=.1; rng=np.random.default_rng(3)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def liga(o): col.objects.link(o); return o
def no(t,tipo,**k):
    n=t.nodes.new(tipo)
    for a,b in k.items():
        if a[0]=='_': n.inputs[a[1:].replace('_',' ')].default_value=b
        else: setattr(n,a,b)
    return n
def mix(t,a,b,f=1.,modo='MIX'):
    x=no(t,'ShaderNodeMix',data_type='RGBA',blend_type=modo)
    for i,v in ((0,f),(6,a),(7,b)):
        if hasattr(v,'is_output'): t.links.new(v,x.inputs[i])
        else: x.inputs[i].default_value=v if i==0 else (*v,1)
    return x.outputs[2]
def rampa(t,entra,pts):
    r=no(t,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(pts): e.new(.5)
    for el,(p,c) in zip(e,pts): el.position=p; el.color=(*c,1)
    t.links.new(entra,r.inputs[0]); return r.outputs[0]
def ruido(t,esc,det=4.,vetor=None,mult=None):
    if vetor is None: vetor=no(t,'ShaderNodeNewGeometry').outputs['Position']
    if mult: m=no(t,'ShaderNodeMapping'); m.inputs['Scale'].default_value=mult; t.links.new(vetor,m.inputs[0]); vetor=m.outputs[0]
    n=no(t,'ShaderNodeTexNoise',_Scale=esc,_Detail=det,_Roughness=.65); t.links.new(vetor,n.inputs[0]); return n.outputs[0]
def mat(n,c=(.5,.5,.5),rug=.6,metal=0,coat=0,sheen=0,spec=.5):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']
    for k,v in (('Base Color',(*c,1)),('Roughness',rug),('Metallic',metal),('Coat Weight',coat),('Sheen Weight',sheen),('Specular IOR Level',spec)): b.inputs[k].default_value=v
    return m,t,b
def bump(t,b,h,forca,dist): u=no(t,'ShaderNodeBump',_Strength=forca,_Distance=dist); t.links.new(h,u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal'])
def vcor(t): return no(t,'ShaderNodeAttribute',attribute_name='cor').outputs['Color']
def emis(n,c,f):
    m,t,b=mat(n,(0,0,0)); b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=f; return m
def vidro(n,cor,gloss,ior,f0=0.):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); L=t.links.new; s=no(t,'ShaderNodeMixShader'); f=no(t,'ShaderNodeFresnel',_IOR=ior); g=no(t,'ShaderNodeBsdfGlossy',_Roughness=.015); g.inputs[0].default_value=(*gloss,1); tr=no(t,'ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*cor,1)
    L(f.outputs[0],s.inputs[0]); L(tr.outputs[0],s.inputs[1]); L(g.outputs[0],s.inputs[2]); L(s.outputs[0],no(t,'ShaderNodeOutputMaterial').inputs[0]); return m
MT={}
# penas: barbas obliquas e raque clara, pelo uv do cartao
m,t,b=mat('pena',rug=.52,sheen=.35,spec=.3); uv=no(t,'ShaderNodeUVMap').outputs[0]
barba=ruido(t,1.,2.,uv,(85.,2.5,1.)); sx=no(t,'ShaderNodeSeparateXYZ'); t.links.new(uv,sx.inputs[0]); ab=no(t,'ShaderNodeMath',operation='ABSOLUTE'); t.links.new(sx.outputs[1],ab.inputs[0])
c=mix(t,vcor(t),rampa(t,barba,[(.32,(.62,.62,.62)),(.68,(1.3,1.3,1.3))]),1.,'MULTIPLY')
raq=no(t,'ShaderNodeMapRange'); t.links.new(ab.outputs[0],raq.inputs[0]); raq.inputs[1].default_value=.03; raq.inputs[2].default_value=.12; raq.inputs[3].default_value=.45; raq.inputs[4].default_value=0
t.links.new(mix(t,c,mix(t,vcor(t),(1.7,1.7,1.4),1.,'MULTIPLY'),raq.outputs[0]),b.inputs['Base Color']); bump(t,b,barba,.45,.001); MT['pena']=m
m,t,b=mat('pele',rug=.75,spec=.2); t.links.new(vcor(t),b.inputs['Base Color']); MT['pele']=m
def pelada(n,rug,esc,forca,dist,coat=0,vor=True):
    m,t,b=mat(n,rug=rug,coat=coat); P=no(t,'ShaderNodeNewGeometry').outputs['Position']
    if vor: v=no(t,'ShaderNodeTexVoronoi',_Scale=esc,feature='DISTANCE_TO_EDGE'); t.links.new(P,v.inputs[0]); h=rampa(t,v.outputs[0],[(0,(0,0,0)),(.18,(1,1,1))])
    else: h=ruido(t,esc,6.)
    t.links.new(mix(t,vcor(t),rampa(t,ruido(t,90.,6.),[(.35,(.6,.6,.6)),(.65,(1.35,1.3,1.25))]),1.,'MULTIPLY'),b.inputs['Base Color']); bump(t,b,h,forca,dist); MT[n]=m
    return m,t,b
pelada('palpebra',.6,420.,.55,.0012); pelada('anel',.55,300.,.9,.0022); pelada('pe',.45,170.,1.,.003,.15); pelada('borda',.4,500.,.3,.001)
m,t,b=pelada('bico',.34,700.,.18,.0006,.3,False)
bump(t,b,ruido(t,1.,5.,no(t,'ShaderNodeUVMap').outputs[0],(9.,140.,1.)),.3,.0012)   # estrias de bico velho
pelada('unha',.25,500.,.2,.0005,.5,False); pelada('cera',.5,400.,.6,.001); pelada('lingua',.35,600.,.4,.001,.3,False); pelada('narina',.8,100.,.1,.0005,0,False)
m,t,b=mat('olho',rug=.55,spec=0.); t.links.new(vcor(t),b.inputs['Base Color']); t.links.new(vcor(t),b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.05; MT['olho']=m
MT['cornea']=vidro('cornea',(1,1,1),(.55,.55,.58),1.42); MT['vidro']=vidro('vd',(.93,.97,.95),(.5,.5,.5),1.45)
def madeira(n,c1,c2,mult,rug=.42,coat=.15,usa=False):
    m,t,b=mat(n,rug=rug,coat=coat); h=ruido(t,1.,8.,None,mult); c=rampa(t,h,[(.36,c1),(.5,c2),(.58,c1),(.68,c2)])
    c=mix(t,c,rampa(t,ruido(t,14.,8.),[(.38,(.55,.5,.45)),(.6,(1.15,1.12,1.1))]),1.,'MULTIPLY')
    if usa: c=mix(t,c,vcor(t),1.,'MULTIPLY')
    t.links.new(c,b.inputs['Base Color']); bump(t,b,h,.35,.002); return m
MT['poleiro']=madeira('pol',(.19,.085,.028),(.42,.23,.09),(6.,90.,90.),.5,0.)
MT['madeira']=madeira('mad',(.075,.028,.010),(.19,.080,.028),(45.,45.,4.),.4,.2,True)
m,t,b=mat('formica',rug=.22,coat=.3); c=rampa(t,ruido(t,260.,2.),[(.40,(.30,.14,.07)),(.48,(.55,.40,.22)),(.68,(.62,.48,.28))]); c=mix(t,c,rampa(t,ruido(t,4.,9.),[(.4,(.68,.6,.5)),(.62,(1.05,1.04,1.02))]),1.,'MULTIPLY'); t.links.new(c,b.inputs['Base Color']); bump(t,b,ruido(t,30.,6.),.08,.002); MT['formica']=m
MT['cromo']=mat('cromo',(.55,.53,.50),.28,1)[0]; MT['inox']=mat('inox',(.50,.49,.47),.34,1)[0]; MT['latao']=mat('latao',(.55,.35,.10),.3,1)[0]
MT['piso']=mat('piso',(.08,.045,.03),.6)[0]; MT['cafe']=mat('cafe',(.016,.006,.002),.08)[0]; MT['fio']=mat('fio',(.008,.007,.006),.6)[0]
MT['assento']=mat('assento',(.32,.018,.012),.35,coat=.2)[0]
MT['copo']=vidro('copo',(.90,.96,.94),(.9,.9,.9),1.5)
m,t,b=mat('salgado',rug=.5,coat=.15); t.links.new(vcor(t),b.inputs['Base Color']); bump(t,b,ruido(t,160.,5.),.9,.004); MT['salgado']=m
m,t,b=mat('garrafa',rug=.08,coat=.5); t.links.new(vcor(t),b.inputs['Base Color']); b.inputs['Transmission Weight'].default_value=.55; MT['garrafa']=m
MT['bulbo']=emis('bulbo',(1,.55,.18),14.); MT['lampada']=emis('lampada',(1,.62,.25),7.)
# azulejo antigo pintado em azul, gerado aqui (4x4 pecas)
def azulejos(n=1024):
    k=n//4; y,x=np.mgrid[0:k,0:k]/k*2-1; r=np.hypot(x,y); a=np.arctan2(y,x); cx,cy=1-np.abs(x),1-np.abs(y); rc=np.hypot(cx,cy); ac=np.arctan2(cy,cx)
    azul=((r<.55*(.55+.45*np.abs(np.cos(2*a))))&(r>.17))|(r<.10)|((np.abs(r-.66)<.025))|(rc<.42*(.6+.4*np.abs(np.cos(3*ac))))&(rc>.14)|(np.abs(rc-.52)<.022)
    im=np.zeros((n,n,3))
    for i in range(4):
        for j in range(4):
            c=np.where(azul[...,None],[.09,.19,.40],[.80,.76,.63])*rng.uniform(.82,1.08); c=np.where((r<.10)[...,None],[.70,.48,.12],c)
            c[(np.maximum(np.abs(x),np.abs(y))>.965)]=(.36,.30,.22); im[i*k:(i+1)*k,j*k:(j+1)*k]=c
    g=rng.random((64,64)); g=np.kron(g,np.ones((16,16))); im*=(.88+.2*g)[...,None]
    I=bpy.data.images.new('azul',n,n,alpha=True); I.pixels.foreach_set(np.dstack([np.clip(im,0,1),np.ones((n,n))]).astype(np.float32).ravel()); I.pack(); return I
m,t,b=mat('azulejo',rug=.18,coat=.25); i=no(t,'ShaderNodeTexImage'); i.image=azulejos(); mp=no(t,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/6,)*3; t.links.new(no(t,'ShaderNodeUVMap').outputs[0],mp.inputs[0]); t.links.new(mp.outputs[0],i.inputs[0]); t.links.new(i.outputs[0],b.inputs['Base Color']); bump(t,b,ruido(t,6.,3.),.3,.01); MT['azulejo']=m
m,t,b=mat('folha',rug=.42,spec=.4); t.links.new(vcor(t),b.inputs['Base Color']); bump(t,b,ruido(t,1.,2.,no(t,'ShaderNodeUVMap').outputs[0],(9.,3.,1.)),.5,.004); b.inputs['Emission Strength'].default_value=.04; t.links.new(vcor(t),b.inputs['Emission Color']); MT['folha']=m
m,t,b=mat('camisa',rug=.85,sheen=.3); t.links.new(vcor(t),b.inputs['Base Color']); bump(t,b,ruido(t,500.,2.),.4,.001); MT['camisa']=m
m,t,b=mat('botao',rug=.3); t.links.new(vcor(t),b.inputs['Base Color']); MT['botao']=m
m,t,b=mat('vaso',rug=.7); t.links.new(vcor(t),b.inputs['Base Color']); bump(t,b,ruido(t,60.,6.),.5,.003); MT['vaso']=m
m,t,b=mat('pelemao',rug=.48,spec=.4); t.links.new(vcor(t),b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value=.25; b.inputs['Subsurface Scale'].default_value=.01; bump(t,b,ruido(t,140.,6.),.45,.0015); MT['pelemao']=m
m,t,b=mat('esmalte',rug=.12,coat=.6); t.links.new(vcor(t),b.inputs['Base Color']); MT['esmalte']=m
# ---------------- pecas ----------------
for k in D.files:
    if not k.startswith('v:'): continue
    n=k[2:]; v=D[k].astype(np.float32); c=D['c:'+n]; u=D['u:'+n]
    loops=[D[f'f{i}:{n}'] for i in (3,4) if f'f{i}:{n}' in D.files]
    idx=np.concatenate([f.ravel() for f in loops]).astype(np.int32); tot=np.concatenate([np.full(len(f),f.shape[1]) for f in loops])
    me=bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co',(v*S).ravel()); me.loops.add(len(idx)); me.loops.foreach_set('vertex_index',idx); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(tot)[:-1]].astype(np.int32)); me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),n.split('.')[1] not in ('vidro','copo','cromo')))
    me.attributes.new('cor','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[c,np.ones(len(c))].astype(np.float32).ravel())
    me.uv_layers.new(name='uv').data.foreach_set('uv',u[idx].astype(np.float32).ravel()); me.materials.append(MT[n.split('.')[1]]); o=liga(bpy.data.objects.new(n,me))
    if n.split('.')[1] in ('cornea','vidro'): o.visible_shadow=False
# penugem em fios
m=bpy.data.materials.new('pelo'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); h=no(t,'ShaderNodeBsdfHairPrincipled'); h.model='CHIANG'; h.parametrization='COLOR'; h.inputs['Roughness'].default_value=.35; h.inputs['Radial Roughness'].default_value=.45; t.links.new(vcor(t),h.inputs['Color']); t.links.new(h.outputs[0],no(t,'ShaderNodeOutputMaterial').inputs[0])
X=D['X:ave.penugem']; N,K,_=X.shape; cu=bpy.data.hair_curves.new('pen'); cu.add_curves([K]*N); cu.attributes['position'].data.foreach_set('vector',(X*S).astype(np.float32).ravel())
r=(D['R:ave.penugem'][:,None]*S*(1-.85*np.linspace(0,1,K)**2)[None]).astype(np.float32); (cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT')).data.foreach_set('value',r.ravel())
cu.attributes.new('cor','FLOAT_COLOR','CURVE').data.foreach_set('color',np.c_[D['C:ave.penugem'],np.ones(N)].astype(np.float32).ravel()); cu.materials.append(m); liga(bpy.data.objects.new('ave.pen',cu))
# ---------------- camera ----------------
H=Vector(D['H']); camd=Vector(D['camd']); al=Vector(D['al']); el,dist,lens,fs=map(float,D['cam'])
e=math.radians(el); cp=(al+dist*(camd*math.cos(e)+Vector((0,0,math.sin(e)))))*S; al=al*S
cam=bpy.data.cameras.new('cam'); co=liga(bpy.data.objects.new('cam',cam)); sc.camera=co; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.clip_start=.02; cam.lens=lens
def mira(o,p,a): o.location=p; o.rotation_euler=(Vector(a)-Vector(p)).to_track_quat('-Z','Y').to_euler()
mira(co,cp,al); fw=(al-cp).normalized(); direita=fw.cross(Vector((0,0,1))).normalized(); cima=direita.cross(fw)
olho=al if PLANO=='vazio' else Vector(D['olhos'][0])*S+camd*.02; cam.dof.use_dof=True; cam.dof.focus_distance=(olho-cp).dot(fw); cam.dof.aperture_fstop=fs; cam.dof.aperture_blades=0
# ---------------- luz (posicoes no referencial da camera: direita, cima, frente) ----------------
def pos(r,u,f): return (direita*r+Vector((0,0,1))*u+Vector((fw.x,fw.y,0)).normalized()*f)*S
alvo=H*S+Vector((0,0,-.1))
def area(p,a,tam,en,c,spec=1.):
    l=bpy.data.lights.new('a','AREA'); l.size=tam*S; l.energy=en; l.color=c; l.specular_factor=spec; o=liga(bpy.data.objects.new('a',l)); mira(o,p,a); return o
K=E('LUZ',1.)
area(pos(9,8,-10),alvo,7,12.*K,(1.,.80,.56))              # principal quente
area(pos(-12,2,-8),alvo,10,2.2*K,(.80,.85,1.))           # enchimento frio
area(pos(-6,7,6),alvo,3,17.*K,(1.,.56,.22))               # contraluz
area(pos(7,4,6),alvo,3,10.*K,(1.,.66,.34))
area(pos(0,14,11),pos(0,-2,16),10,14.*K,(1.,.66,.36))    # parede do fundo
area(pos(-10,6,2),pos(-4,-2,5),5,5.*K,(1.,.72,.45))      # balcao e estufa
def ponto(p,en,c,r=.03):
    l=bpy.data.lights.new('p','POINT'); l.energy=en; l.color=c; l.shadow_soft_size=r; liga(bpy.data.objects.new('p',l)).location=p
a32=math.radians(32)
def B(x,y,z): return Vector((x*math.cos(a32)-y*math.sin(a32),x*math.sin(a32)+y*math.cos(a32),z))*S
ponto(B(-4.2,4.3,-.1),16.*K,(1,.62,.26))                 # dentro da estufa
for x,y,z in ((-6.5,11,4.5),(-1.2,12.5,5.6),(4.8,10,3.9)): ponto(B(x,y,z),5*K,(1,.55,.2))
# pontos de brilho nos olhos (so a cornea ve)
REC=bpy.data.collections.new('brilho'); [REC.objects.link(bpy.data.objects['ave.cornea'])]
bm=bpy.data.materials.new('br'); bm.use_nodes=True; t=bm.node_tree; t.nodes.clear(); em=no(t,'ShaderNodeEmission',_Strength=E('BRILHO',260.)); em.inputs[0].default_value=(1,.90,.76,1); t.links.new(em.outputs[0],no(t,'ShaderNodeOutputMaterial').inputs[0])
for dx,dy,r in ((-.20,.22,.17),(.22,.0,.06)):
    ctr=cp+direita*dx+cima*dy+fw*.05; a=np.linspace(0,2*np.pi,24,endpoint=False); me=bpy.data.meshes.new('br'); me.from_pydata([(r*math.cos(x),r*math.sin(x),0) for x in a],[],[list(range(24))]); me.materials.append(bm); o=liga(bpy.data.objects.new('br',me)); o.location=ctr; o.rotation_euler=(ctr-H*S).to_track_quat('Z','Y').to_euler(); o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_transmission=False; o.light_linking.receiver_collection=REC
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.16,.095,.052,1); bg.inputs[1].default_value=1.
# ---------------- render ----------------
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=E('AMOSTRAS',64); c.use_adaptive_sampling=True; c.adaptive_threshold=E('RUIDO',.03); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=10; c.diffuse_bounces=3; c.glossy_bounces=3; c.transmission_bounces=8; c.transparent_max_bounces=16; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False
sc.cycles_curves.shape='RIBBONS'; sc.cycles_curves.subdivisions=2
sc.render.resolution_x,sc.render.resolution_y=1080,1920; sc.render.resolution_percentage=E('ESCALA',50)
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=E('EXPO',.0)
w.mist_settings.start,w.mist_settings.depth=dist*S+.35,3; w.mist_settings.falloff='LINEAR'; bpy.context.view_layer.use_pass_mist=True
esconde=dict(mao=['mao'],vazio=['ave','pol']).get(PLANO,[])
if MODO=='layer':
    g={'mao':'mao','vazio':'pol'}[PLANO]; sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'
    for o in bpy.data.objects:
        if o.type in ('MESH','CURVES') and not o.name.startswith(g+'.'): o.visible_camera=False
else:
    for o in bpy.data.objects:
        if o.name.split('.')[0] in esconde: o.hide_render=True
    sc.render.image_settings.color_mode='RGB'
if MODO in ('boca','olhos'):     # so o retangulo que muda; o resto vem da pose base
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); q=np.array([world_to_camera_view(sc,co,Vector(p)*S) for p in D['bx_'+MODO]])[:,:2]; x0,y0=np.clip(q.min(0),0,1); x1,y1=np.clip(q.max(0),0,1)
    sc.render.use_border=True; sc.render.use_crop_to_border=False; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=x0,x1,y0,y1
    open(f'{OUT}/{PLANO}_{POSE}.box','w').write(f'{x0} {1-y1} {x1} {1-y0}')
sc.use_nodes=MODO not in ('boca','olhos','layer'); sc.use_nodes=True; t=sc.node_tree; t.nodes.clear(); sc.use_nodes=MODO not in ('boca','olhos','layer'); rl=no(t,'CompositorNodeRLayers'); t.links.new(rl.outputs['Image'],no(t,'CompositorNodeComposite').inputs[0]); fo=no(t,'CompositorNodeOutputFile',base_path=OUT); fo.format.file_format='PNG'; fo.format.color_mode='BW'; fo.format.color_depth='16'; fo.file_slots[0].path=PLANO+'_nevoa_'; t.links.new(rl.outputs['Mist'],fo.inputs[0])
sc.render.image_settings.file_format='PNG'; sc.render.filepath=f'{OUT}/{PLANO}_{POSE}_cru.png'; t0=time.time()
bpy.ops.render.render(write_still=True); print('TEMPO',PLANO,POSE,round(time.time()-t0,1),'s')

# Objetos e estados de cada plano do ep2 (executado dentro de cena.py, antes do render)
import json
from mathutils import Matrix as Mx
from bpy_extras.object_utils import world_to_camera_view as wcv
G=np.load('/tmp/g.npz'); VES=tecido('vestido','/tmp/vestido.jpg')
def vmat(n,rug=.8,coat=0.,sheen=.2):
    m,t,b=mat(n); t.links.new(vcor(t,'cor').outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rug; b.inputs['Coat Weight'].default_value=coat; b.inputs['Sheen Weight'].default_value=sheen
    w=no(t,'ShaderNodeTexNoise',_Scale=700.,_Detail=4.); t.links.new(no(t,'ShaderNodeTexCoord').outputs['Object'],w.inputs[0]); u=no(t,'ShaderNodeBump',_Strength=.25,_Distance=.0008); t.links.new(w.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal']); return m
PAN=vmat('pano_cor',.85); COURO=vmat('couro',.42,.25,0.); NOVOS=[]
def ob(n,v,f,m,pai=None,cor=None,liso=True,s=1.):
    o=malha(n,v,f,m,pai,liso=liso,cor=cor,s=s); NOVOS.append(o); return o
def manga(P,r0,r1,pijama=True,nome='manga'):
    P=np.array(P,float); t=np.linspace(0,1,len(P)); u=np.linspace(0,1,40); Q_=np.stack([np.interp(u,t,P[:,i]) for i in range(3)],-1)
    for _ in range(12): Q_[1:-1]=(Q_[:-2]+Q_[1:-1]*2+Q_[2:])/4
    V,Fq=tubo(Q_,1.,48); V=V.reshape(40,48,3); C_=Q_[:,None]; rr=(r0+(r1-r0)*u)*(1+.07*np.sin(u*55)*np.exp(-((u-.5)/.3)**2)); rr[:3]*=1.14; V=C_+(V-C_)*rr[:,None,None]
    j=np.arange(40*48)%48; cor=np.where(((j//4)%2==0)[:,None],(.045,.11,.28),(.66,.64,.56)) if pijama else np.tile((.34,.10,.09),(len(j),1))
    return ob(nome,V.reshape(-1,3),Fq,PAN,cor=cor)
PUN=np.array((-.98,.62,1.28)); DIRE=np.array((.74,-.62,-.10)); DIRE/=np.linalg.norm(DIRE); UNHA=simples('unha2',(.50,.25,.18),.3,.3)
def mao_em(pulso,d,up,esp=1,esc=1.,pai=None):
    """pousa a mao (mao.py) com o pulso em 'pulso', dedos para d, costas para up"""
    d=np.array(d,float); d/=np.linalg.norm(d); up=np.array(up,float); up-=d*(up@d); up/=np.linalg.norm(up); l=np.cross(up,d)
    u0=np.array((0,0,1.))-DIRE*DIRE[2]; u0/=np.linalg.norm(u0); l0=np.cross(u0,DIRE); g=vazio('mao',tuple(pulso),pai)
    for k,(vn,tn,m,cn) in enumerate((('mv','mt',PELEH,'mc'),('uv','uq',UNHA,None))):
        p=G[vn]-PUN; p=((p@DIRE)[:,None]*d+(p@l0)[:,None]*l*esp+(p@u0)[:,None]*up)*S*esc; f=G[tn] if esp==1 else G[tn][:,::-1]
        ob('mao',p,f,m,g,cor=G[cn] if cn else None)
    return g
def sapatos(n,pos,rz,alto=.86,inteira=False,pe_=0.):
    g=vazio(n,pos,rot=(0,0,rz)); gs=[]
    for k,sx in enumerate((-1,1)):
        e=vazio('p',(sx*.062,pe_*sx,0),g,(0,0,-sx*.10)); gs.append(e)
        ob('sap',G['sv'],G['st'],COURO,e,cor=G['sc'],s=S); ob('sola',G['lv'],G['lt'],COURO,e,cor=G['lc'],s=S); ob('perna',G['pv'],G['pt'],PELEH,e,cor=G['pc'],s=S)
    o=pano(0,-.045,.112,.080,.36,alto,VES,11,.06,.17,abre=.12); o.parent=g; NOVOS.append(o)
    if inteira:   # vista de costas: casaco, bracos e coque grisalho, sem rosto
        casaco=np.tile((.30,.07,.07),(len(G['tv']),1)); ob('tr',G['tv']*(.78,.78,.80)+(0,-.4,14.6),G['tt'],PAN,g,cor=casaco,s=S)
        cab_=np.where(((G['cv'][:,2]>-.55))[:,None],(.36,.34,.33),(.40,.20,.12)); ob('cb',G['cv']*(.95,.95,.95)+(0,-.4,14.7),G['ct'],PAN,g,cor=cab_,s=S)
        ob('coque',G['cv']*.42+(0,-1.25,14.85),G['ct'],PAN,g,cor=np.tile((.33,.31,.30),(len(G['cv']),1)),s=S)
        for sx in(-1,1): manga([(sx*.12,-.04,1.14),(sx*.165,-.05,.98),(sx*.17,-.03,.78),(sx*.155,.0,.66)],.042,.026,False,'braco').parent=g
    return g,gs
# ---------- luz que o interruptor liga ----------
def emis(n,v):
    b=bpy.data.materials[n].node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value=v
def luz(nome,en):
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.name.startswith(nome): o.data.energy=en
NOITE=PLANO in('p1','p2','p5','p6','p7','p8','p9')
if NOITE:
    def spot(n,p,al,ang,c):
        l=bpy.data.lights.new(n,'SPOT'); l.spot_size=ang; l.spot_blend=.85; l.color=c; l.shadow_soft_size=.14; o=liga(bpy.data.objects.new(n,l)); mira(o,p,al)
    spot('rua',*dict(p1=((1.1,-1.0,2.2),(-.1,.45,.3)),p2=((-.6,-.7,2.6),(-1.3,.15,0)),p5=((-1.2,-1.7,2.4),(-1.25,-.35,0)),p6=((1.0,-1.2,2.3),(.2,.45,.3)),p9=((.9,-1.2,2.6),(-.2,.3,.1))).get(PLANO,((-.2,-1.6,2.4),(.3,.7,.7))),1.15,(1,.66,.34))
    base_a={o.name:o.data.energy for o in bpy.data.objects if o.type=='LIGHT' and o.data.name[0]=='a'}
def acende(on):
    luz('lamp',26. if on else 0.); luz('poste',80. if on else 0.); luz('casa',(14. if on else 4.) if PLANO!='p7' else 20.)
    luz('rua',dict(p1=45.,p2=170.,p5=120.,p6=40.,p9=80.).get(PLANO,30.) if on else 0.)
    for n,e in base_a.items(): bpy.data.objects[n].data.energy=e*(1. if on else .75)
    emis('gl',9. if on else .0); emis('luz',.12)
    if 'piloto' in bpy.data.materials: emis('piloto',7. if on else .0)
    sc.view_settings.exposure=E('EXPO',.35)+(0. if on else -.15)
    if ALAV: ALAV.rotation_euler=(0,math.radians(0 if on else 76),0)
ALAV=None
# ---------- interruptor velho e enorme, na face do pilar que da para o portao ----------
SX,SY,SZ=GX0,.565,.55
if PLANO in('p1','p6','p9'):
    PORC=ph('cal',3.,(.62,.50,.30),.45,.5); PORC.name='porc'; BAQ=simples('baquelite',(.028,.012,.006),.28,.5); LAT2=simples('latao2',(.55,.36,.12),.34,0,1); MARF=simples('marfim',(.72,.60,.36),.35,.4); PRET=simples('sujo',(.05,.035,.02),.9)
    caixa('placa',(SX-.01,SY-.11,SZ-.155),(SX+.028,SY+.11,SZ+.155),PORC,.012); caixa('miolo',(SX+.02,SY-.072,SZ-.105),(SX+.046,SY+.072,SZ+.105),LAT2,.016); caixa('fenda',(SX+.04,SY-.02,SZ-.066),(SX+.048,SY+.02,SZ+.066),PRET,.004)
    for dy in(-.084,.084):
        for dz in(-.128,.128): v,f=tubo([(SX+.025,SY+dy,SZ+dz),(SX+.036,SY+dy,SZ+dz)],.010,16); Q('paraf',v,f,LAT2); caixa('rasgo',(SX+.035,SY+dy-.009,SZ+dz-.0018),(SX+.0372,SY+dy+.009,SZ+dz+.0018),PRET,0)
    ALAV=vazio('alavanca',(SX+.04,SY,SZ)); d=np.array((.78,0,.62))
    PORC.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.3
    def bola(c,r,m,pai):
        a=np.linspace(0,np.pi,14); b=np.linspace(0,2*np.pi,24,endpoint=False); V=np.stack([np.outer(np.sin(a),np.cos(b)),np.outer(np.sin(a),np.sin(b)),np.outer(np.cos(a),np.ones(24))],-1).reshape(-1,3)*r+c; I=np.arange(14*24).reshape(14,24); Q('bola',V,np.stack([I[:-1],I[1:],np.roll(I,-1,1)[1:],np.roll(I,-1,1)[:-1]],-1).reshape(-1,4),m,pai=pai)
    v,f=tubo([(0,0,0),tuple(d*.11)],.021,16); Q('haste',v,f,LAT2,pai=ALAV); bola(d*.12,.037,simples('botao',(.55,.02,.012),.3,.5),ALAV)
    PIL_=simples('piloto',(.25,.10,.02),.2,.5); b_=PIL_.node_tree.nodes['Principled BSDF']; b_.inputs['Emission Color'].default_value=(1,.45,.05,1); bola(np.array((SX+.03,SY-.082,SZ+.085)),.017,PIL_,None)
    v,f=tubo([(SX+.012,SY+.03,SZ+.13),(SX+.012,SY+.035,SZ+.4),(SX+.008,SY+.03,H+.19)],.011,10); Q('fio',v,f,BAQ)
if PLANO=='p9':
    FITA=simples('crepe',(.72,.58,.30),.55)
    def tira(pts,w):
        P=np.array(pts,float); t=np.linspace(0,1,len(P)); u=np.linspace(0,1,30); P=np.stack([np.interp(u,t,P[:,i]) for i in range(3)],-1); lat=np.cross(np.gradient(P,axis=0),(1,0,0)); lat/=np.linalg.norm(lat,axis=1)[:,None]
        V=np.concatenate([P-lat*w/2,P+lat*w/2]); V[:,0]+=np.tile(.0015*np.sin(u*40),2); Q('fita',V,[(i,i+1,i+31,i+30) for i in range(29)],FITA)
    for dz in(1,-1): tira([(SX+.030,SY-.15,SZ+.08-.14*dz),(SX+.055,SY-.075,SZ+.08-.06*dz),(SX+.175,SY,SZ+.09),(SX+.055,SY+.075,SZ+.08+.06*dz),(SX+.030,SY+.15,SZ+.08+.14*dz)],.036)
# ---------- cena por plano ----------
ESTADOS=[('',None)]; GRUPOS=[]
def some(o): o.hide_render=True; [some(k) for k in o.children]
if PLANO in('p3','p7','p8'): some(raiz)
def pote(pos,aberto):
    PL=simples('plastico',(.18,.46,.58),.35,.35); TP=simples('tampa',(.80,.78,.70),.3,.4); BOLO=simples('bolo',(.90,.64,.08),.85); CROS=simples('crosta',(.42,.16,.015),.7)
    for m_,es in((BOLO,130.),(CROS,90.)):
        t=m_.node_tree; nz=no(t,'ShaderNodeTexNoise',_Scale=es,_Detail=6.,_Roughness=.75); t.links.new(no(t,'ShaderNodeNewGeometry').outputs['Position'],nz.inputs[0]); u=no(t,'ShaderNodeBump',_Strength=1.,_Distance=.006); t.links.new(nz.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],t.nodes['Principled BSDF'].inputs['Normal'])
    for m_,c1,c2 in((BOLO,(.98,.76,.16),(.90,.62,.07)),(CROS,(.80,.45,.04),(.58,.27,.02))):
        t=m_.node_tree; nz=no(t,'ShaderNodeTexNoise',_Scale=38.,_Detail=5.); t.links.new(no(t,'ShaderNodeNewGeometry').outputs['Position'],nz.inputs[0]); rp=no(t,'ShaderNodeValToRGB'); e_=rp.color_ramp.elements; e_[0].position=.4; e_[0].color=(*c2,1); e_[1].position=.62; e_[1].color=(*c1,1); t.links.new(nz.outputs[0],rp.inputs[0]); t.links.new(rp.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
    g=vazio('pote',pos); W_,D_,H_=.15,.10,.115
    for a,b in (((-W_,-D_,0),(W_,D_,.012)),((-W_,-D_,0),(-W_+.012,D_,H_)),((W_-.012,-D_,0),(W_,D_,H_)),((-W_,-D_,0),(W_,-D_+.012,H_)),((-W_,D_-.012,0),(W_,D_,H_))):
        caixa('pt',a,b,PL,.006).parent=g
    for a,b in (((-W_-.008,-D_-.008,H_-.012),(W_+.008,-D_+.008,H_+.004)),((-W_-.008,D_-.008,H_-.012),(W_+.008,D_+.008,H_+.004)),((-W_-.008,-D_,H_-.012),(-W_+.008,D_,H_+.004)),((W_-.008,-D_,H_-.012),(W_+.008,D_,H_+.004))):
        caixa('borda',a,b,TP,.004).parent=g
    if aberto:
        for i,x in enumerate((-.092,0,.092)):
            for j,y in enumerate((-.042,.042)):
                z=.090+rng.normal()*.012; r=rng.normal()*.22
                for a,b,m in (((-.038,-.034,-.06),(.038,.034,.006),BOLO),((-.039,-.035,.006),(.039,.035,.015),CROS)):
                    o=caixa('fatia',a,b,m,.012); o.parent=g; o.location=(x,y,z); o.rotation_euler=(0,r*.4,r)
    else: caixa('tampao',(-W_-.012,-D_-.012,H_),(W_+.012,D_+.012,H_+.022),TP,.01).parent=g
    for dx in(-W_,W_): v,f=tubo([(dx,0,H_-.02),(dx*.55,0,H_+.14),(0,0,H_+.215),(0,0,H_+.245)],.004,8); Q('cordao',v,f,simples('barb',(.45,.30,.14),.9),pai=g)
    return g
if PLANO=='p3':
    s.color=(1.,.82,.58)
    Z0=.655; PT=(.30,.80,Z0)
    fech=pote(PT,False); n0=len(NOVOS)
    maos=[mao_em((PT[0]+.215,PT[1]+.15,Z0+.07),(-.70,-.70,.0),(.5,-.1,.85),-1,1.15), mao_em((PT[0]-.215,PT[1]+.15,Z0+.09),(.70,-.70,-.05),(-.5,-.1,.85),1,1.15)]
    for g,sx in zip(maos,(1,-1)): p=np.array(g.location); manga([p+(sx*-.01,.01,0),p+(sx*.04,.12,-.05),p+(sx*.06,.27,-.15),p+(sx*.08,.55,-.34)],.043,.080)
    def apaga(o,v): o.hide_render=v; [apaga(k,v) for k in o.children]
    ab=pote(PT,True)
    TP=bpy.data.materials['tampa']; tampa=caixa('tampafora',(-.165,-.115,-.011),(.165,.115,.011),TP,.01); tampa.location=(PT[0]+.235,PT[1]+.02,Z0+.22); tampa.rotation_euler=(math.radians(14),math.radians(58),0)
    def estado(e):
        apaga(fech,e=='abre'); apaga(ab,e!='abre'); apaga(tampa,e!='abre'); maos[0].location.z=Z0+(.19 if e=='abre' else .07)
        for o in bpy.data.objects:
            if o.name.startswith('manga') and o.location.length==0: pass
    ESTADOS=[('fecha',lambda:estado('fecha')),('abre',lambda:estado('abre'))]
if PLANO in('p7','p8'):
    PT=(.17,.615,.62); pote(PT,False)
    g=mao_em((PT[0]-.135,PT[1]-.06,PT[2]+.385),(.90,.28,-.33),(-.1,-.55,.85),1,1.15); p=np.array(g.location); manga([p+(.008,0,0),p+(-.13,-.05,.0),p+(-.30,-.11,-.12),p+(-.55,-.20,-.55)],.045,.095,False)
    MOL2=MOL; x0,x1,z0,z1=-.02,.98,1.12,2.06
    caixa('mol7',(x0-.09,HY-.05,z0-.09),(x1+.09,HY+.02,z1+.09),MOL2)
    def tex(k):
        m=bpy.data.materials.new('cort%d'%k); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=no(t,'ShaderNodeEmission',_Strength=1.25); i=no(t,'ShaderNodeTexImage'); i.image=bpy.data.images.load(f'/tmp/sil{k}.png'); t.links.new(i.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],no(t,'ShaderNodeOutputMaterial').inputs[0]); return m
    TX=[tex(k) for k in range(20)]
    jan=Q('cortina',[(x0,HY-.07,z0),(x1,HY-.07,z0),(x1,HY-.07,z1),(x0,HY-.07,z1)],[(0,1,2,3)],TX[0],uv=[(0,0),(1,0),(1,1),(0,1)],liso=False)
    for a,b in (((x0-.02,z0-.05),(x1+.02,z0)),((x0-.02,z1),(x1+.02,z1+.04)),((x0-.04,z0),(x0,z1)),((x1,z0),(x1+.04,z1))): caixa('esq7',(a[0],HY-.11,a[1]),(b[0],HY-.06,b[1]),MAD,.006)
    for a in (x0-.56,x1+.08): caixa('ven7',(a,HY-.11,z0),(a+.46,HY-.05,z1),MAD)
    if PLANO=='p8': GRUPOS=[('s',20,lambda k:jan.data.materials.__setitem__(0,TX[k]),[jan])]
if PLANO=='p4':
    for o in list(bpy.data.objects):
        if o.type in('MESH','CURVES','LIGHT'): o.hide_render=True
    pass
    for l in list(w.node_tree.links):
        if l.to_node.type=='OUTPUT_WORLD': w.node_tree.links.remove(l)
    bw=no(w.node_tree,'ShaderNodeBackground',_Strength=1.); bw.inputs[0].default_value=(.16,.12,.09,1); w.node_tree.links.new(bw.outputs[0],w.node_tree.nodes['World Output'].inputs[0])
    O=np.array((20.,0,1.5)); AZ1=simples('azulejo',(.20,.42,.40),.22,.4); REJ=simples('rejunte',(.55,.52,.45),.9)
    caixa('par',tuple(O+(-2,.50,-1.6)),tuple(O+(2,.6,1.5)),REJ,0)
    for i in range(-9,9):
        for j in range(-11,10): c=O+(i*.15,.48,j*.15); o=caixa('az',tuple(c+(.004,0,.004)),tuple(c+(.146,.03,.146)),AZ1,.005)
    m,t,b=mat('espelho'); im=no(t,'ShaderNodeTexImage'); im.image=bpy.data.images.load('/tmp/espelho.png'); b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Roughness'].default_value=.12; t.links.new(im.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.62
    a=np.linspace(0,2*np.pi,96,endpoint=False); C=O+(0,.44,.035); R_=(.235,.30)
    V=np.stack([C[0]+R_[0]*np.cos(a),0*a+C[1],C[2]+R_[1]*np.sin(a)],-1); Q('esp',V,[list(range(96))],m,uv=np.stack([.5+.5*np.cos(a),.5+.5*np.sin(a)],-1),liso=False)
    mold=simples('moldura',(.16,.07,.025),.35,.5); v,f=tubo(np.stack([C[0]+(R_[0]+.022)*np.cos(a),0*a+C[1]-.012,C[2]+(R_[1]+.022)*np.sin(a)],-1),.032,16,True); Q('mold',v,f,mold)
    pia=simples('louca',(.82,.80,.76),.12,.6); caixa('prat',tuple(O+(-.62,.36,-.34)),tuple(O+(-.22,.50,-.31)),pia,.008)
    v,f=torno([(0,0),(.04,0),(.048,.11),(.042,.11),(.036,.012),(0,.012)]); Q('copo',v+O+(-.48,.42,-.31),f,simples('caneca',(.55,.12,.08),.3,.5))
    v,f=torno([(0,0),(.035,0),(.038,.12),(.015,.15),(.015,.18),(0,.18)]); Q('frasco',v+O+(-.33,.43,-.31),f,simples('vidro_v',(.10,.30,.14),.2,.6))
    cb=vazio('arlindo',tuple(O+(0,-.02,.0)),rot=(0,0,math.radians(-6)))
    PELE4=PELEH; ob('cabA',G['cv'],G['ct'],PELE4,cb,cor=G['cc'],s=S); ob('tronco',G['tv'],G['tt'],PAN,cb,cor=G['tc'],s=S)
    cv=G['cv']; k=(cv[:,2]<.12)&(cv[:,2]>-.62)&(cv[:,1]<.22)&(np.abs(cv[:,0])<.85); i=rng.choice(np.where(k)[0],9000)
    n=cv[i]*(1,1,0); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; t_=np.linspace(0,1,6)[None,:,None]; X=cv[i][:,None]+(n*.10+(0,0,-.30))[:,None]*t_*rng.uniform(.5,1.2,(9000,1,1))+rng.normal(size=(9000,6,3))*.012
    curvas('franja',X,np.array((.42,.40,.38))*rng.uniform(.6,1.4,(9000,1)),np.full(9000,.0045),PELO,cb,.3)
    pente=simples('pente',(.02,.015,.02),.25,.6); g=vazio('pente',(0,0,0),cb)
    caixa('dorso',(-.075,-.008,.012),(.075,.008,.034),pente,.005).parent=g
    for j in range(17): caixa('dente',(-.070+j*.0085,-.005,-.022),(-.066+j*.0085,.005,.014),pente,.001).parent=g
    mg=mao_em((0,0,0),(-.90,.35,.05),(.15,-.55,.82),1,1.05,pai=cb); braco=manga([(0,0,0),(0,0,1)],.042,.08); braco.parent=cb
    ch=curvas('tres',np.zeros((3,12,3))+.1,np.tile((.035,.022,.015),(3,1)),np.full(3,.0085),PELO,cb,.35)
    def pose4(k):
        x=(.035,-.01,-.055,-.01)[k]; g.location=(x,-.01,.108); g.rotation_euler=(0,math.radians(-x*140),0)
        mg.location=(x+.115,-.02,.135)
        p=np.array(mg.location); P=np.array([p+(.012,0,-.004),p+(.12,-.035,-.05),(.33,-.07,-.12),(.30,-.06,-.30),(.21,-.04,-.36)]); t=np.linspace(0,1,5); u=np.linspace(0,1,40); Qb=np.stack([np.interp(u,t,P[:,i]) for i in range(3)],-1)
        for _ in range(10): Qb[1:-1]=(Qb[:-2]+Qb[1:-1]*2+Qb[2:])/4
        V,_f=tubo(Qb,1.,48); V=V.reshape(40,48,3); rr=.036+.045*u; rr[:3]*=1.15; V=Qb[:,None]+(V-Qb[:,None])*rr[:,None,None]; braco.data.vertices.foreach_set('co',V.astype(np.float32).ravel()); braco.data.update()
        tt=np.linspace(0,1,12)[:,None]; X=[]
        for j,(x0_,sw) in enumerate(((-.035,-.05),(.0,.008),(.035,.055))):
            raiz_=np.array((x0_,-.008*j,.094)); deita=(x-x0_)*-1.2 if abs(x-x0_)<.05 else 0.
            X.append(raiz_+np.array((sw+deita,-.012,.13-.55*abs(deita)))*tt+np.array((sw*.7+deita,0,-.035))*tt**2)
        ch.data.attributes['position'].data.foreach_set('vector',np.array(X,np.float32).ravel()); ch.data.update_tag()
    pose4(0)
    def al4(p,alvo,tam,en,c): l=bpy.data.lights.new('b','AREA'); l.size=tam; l.energy=en; l.color=c; o=liga(bpy.data.objects.new('b',l)); mira(o,O+p,O+alvo)
    al4((-.7,-.35,.7),(0,0,0),.6,11.,(1,.78,.52)); al4((.9,-.7,.15),(0,0,0),.9,4.,(.65,.78,1.)); al4((0,.20,.55),(0,-.05,.0),.25,4.5,(1,.85,.6)); al4((.45,.10,.30),(0,0,0),.2,3.,(1,.7,.4))
    cp=Vector(O+(.30,-1.20,.20)); mira(co,cp,O+(-.005,.12,-.01)); cam.lens=62.; cam.dof.focus_distance=1.2; cam.dof.aperture_fstop=2.4; sc.view_settings.exposure=0.
    GRUPOS=[('c',4,pose4,[g,braco,mg,ch])]
if PLANO=='p5':
    sap,pes=sapatos('neide',(-1.57,-.27,.004),math.radians(-60),1.35)
    def onde(e):
        b=e=='b'; sap.location=(-1.34,-.02,.004) if b else (-1.57,-.27,.004); sap.rotation_euler=(0,0,math.radians(-28 if b else -60)); pes[1].location.z=.035 if b else 0; pes[0].location.y=.06 if b else 0; pes[1].location.y=-.07 if b else 0
    def est(e,on): onde(e); acende(on)
    ESTADOS=[(f'{e}_{n}',(lambda e=e,on=on:est(e,on))) for e in 'ab' for n,on in(('off',False),('on',True))]
    FUNDO=simples('breu',(.004,.003,.002),1.); TER=ph('terra',2.5,(.55,.36,.22),.6,1.6); TER.name='terrah'
    a=np.linspace(0,2*np.pi,90,endpoint=False); Rr=HOLE_R(a)
    aneis=[np.stack([HOLE[0]+np.cos(a)*Rr*k,HOLE[1]+np.sin(a)*Rr*k*HOLE[2],0*a+z],-1) for k,z in ((1.10,.012),(1.0,.016),(.95,-.06),(.86,-.28),(.80,-.75))]
    V=np.concatenate(aneis); I=np.arange(len(V)).reshape(5,90); Q('cova',V,np.stack([I[:-1],I[1:],np.roll(I,-1,1)[1:],np.roll(I,-1,1)[:-1]],-1).reshape(-1,4),TER,liso=False)
    Q('cfundo',aneis[-1],[list(range(90))],FUNDO)
    for i in range(70):
        t=rng.uniform(0,6.28); rr=HOLE_R(np.array(t))*rng.uniform(1.02,1.28); r=rng.uniform(.012,.045)*(1 if i%4 else 1.7)
        o=caixa('lasca',(-r,-r*.8,-r*.45),(r,r*.8,r*.45),PED,r*.25); o.location=(HOLE[0]+np.cos(t)*rr,HOLE[1]+np.sin(t)*rr*HOLE[2],r*.35); o.rotation_euler=tuple(rng.normal(size=3)*.45)
if PLANO=='p6':
    sap,pes=sapatos('neide',(.60,.38,.004),math.radians(80))
    hw=cab.matrix_world.inverted()
    esp=np.array((-1,1,1)); g=vazio('mao6',(0,0,0),cab)
    ob('mao6',D['mv']*esp*S,D['mt'][:,::-1],PELEH,g,cor=D['mc']); ob('unha6',D['uv']*esp*S,D['uq'][:,::-1],UNHA,g)
    bpy.context.view_layer.update()
    pu=cab.matrix_world@Vector(((PUN-DIRE*.15)*esp*S).tolist()); c1=cab.matrix_world@Vector(((PUN-DIRE*1.0)*esp*S).tolist())
    br=manga([tuple(pu),tuple(c1),tuple(c1.lerp(Vector((.60,.43,.93)),.55)+Vector((0,0,.07))),(.64,.42,.92)],.030,.052,False)
    o=pano(.66,.41,.135,.105,.80,1.45,VES,9,.04,.17); NOVOS.append(o)
    def coca(k): g.location=(0,(-.014,0,.014,0)[k],(0,.006,0,-.002)[k])
    ESTADOS=[('off',lambda:acende(False)),('on',lambda:acende(True))]
    GRUPOS=[('m',4,coca,[g])]
if PLANO=='p9':
    sap,pes=sapatos('neide',(-.40,.0,.004),math.radians(90),.95,True)
    def anda(k):
        sap.location.x=-.40-k*.028
        for j,p in enumerate(pes):
            f=(k/4+j)%2; p.location.y=(.075-.15*f) if f<1 else (-.075+.15*(f-1)); p.location.z=.025*math.sin(math.pi*(f-1)) if f>=1 else 0
    anda(0)
    pt=pote((.02,.645,.62),True); pt.scale=(.85,.85,.85)
    BOLO=bpy.data.materials['bolo']; CROS=bpy.data.materials['crosta']
    pc=vazio('pedaco'); 
    for a,b,m in (((-.050,-.042,0),(.050,.042,.062),BOLO),((-.051,-.043,.062),(.051,.043,.080),CROS)): caixa('naco',a,b,m,.012).parent=pc
    mg=mao_em((0,0,0),(-.55,-.80,-.18),(.35,-.25,.90),-1,.95); br=manga([(0,0,0),(0,0,1)],.036,.070)
    def serve(k):  # 0 tira do pote, 1 no caminho, 2 pousa no chao, 3 recolhe
        P_=((.14,.56,.66),(.30,.43,.34),(.40,.27,.004),(.40,.27,.004))[k]; pc.location=P_; pc.rotation_euler=(0,0,.5)
        mp=((.215,.66,.735),(.375,.53,.415),(.475,.37,.082),(.62,.62,.30))[k]; mg.location=mp
        p=np.array(mp); P=np.array([p+(.006,.008,.002),p+(.09,.16,.015),(.78,.80,max(.24,p[2]-.05)),(1.15,1.05,.40)]); t=np.linspace(0,1,4); u=np.linspace(0,1,40); Qb=np.stack([np.interp(u,t,P[:,i]) for i in range(3)],-1)
        for _ in range(10): Qb[1:-1]=(Qb[:-2]+Qb[1:-1]*2+Qb[2:])/4
        V,_f=tubo(Qb,1.,48); V=V.reshape(40,48,3); rr=.033+.045*u; rr[:3]*=1.15; V=Qb[:,None]+(V-Qb[:,None])*rr[:,None,None]; br.data.vertices.foreach_set('co',V.astype(np.float32).ravel()); br.data.update()
    serve(0)
    if NOME=='p9x': some(pt); some(mg); some(br); some(pc); some(sap)
    GRUPOS=[('m',4,serve,[mg,br,pc]),('w',32,anda,[sap])]
if PLANO in('p1','p2','p7','p8','p9'):
    ESTADOS=[('off',lambda:acende(False)),('on',lambda:acende(True))] if PLANO in('p1','p2') else [('',lambda:acende(True))]
if PLANO=='p1':   # chinelo que passa longe
    VM=simples('chinelo',(.33,.04,.035),.45,.3); ch_=vazio('chinelo',(0,0,-3))
    ob('csola',G['lv'],G['lt'],simples('sola_ch',(.55,.34,.18),.6),ch_,cor=None,s=S)
    for sx in(-1,1): v,f=tubo([(0,.070,.022),(sx*.022,.035,.044),(sx*.043,-.015,.022)],.0075,10); Q('tira_ch',v,f,VM,pai=ch_)
    def voa(k):
        if k==0: ch_.location=(0,0,-3); return
        u=(k-1)/6; ch_.location=(.50-.95*u,.44-.10*u,.77+.10*math.sin(math.pi*u)); ch_.rotation_euler=(.5+4.5*u,.4,1.0+2.5*u); ch_.scale=(.8,.8,.8)
    voa(0); GRUPOS=[('f',8,voa,[ch_])]
# ---------- rabo batendo ----------
if PLANO in('p1','p6','p9'):
    RP=np.array((0,3.35,3.35)); BV,BX=D['bv'].astype(float),D['bX'].astype(float); corpo,pc_=bpy.data.objects['corpo'],bpy.data.objects['pcorpo']
    peso=lambda r:np.clip((r[:,2]-3.1)/1.6,0,1)*((r[:,1]>2.9)&(r[:,2]>3.0))
    def abana(X,root,a):
        w_=peso(root); al=(a*w_**.8)[(...,)+(None,)*(X.ndim-2)]*np.ones(X.shape[:-1]); q=X-RP; Y=X.copy(); Y[...,0]=q[...,0]*np.cos(al)+(q[...,2]*.8-q[...,1]*.6)*np.sin(al); k_=(q[...,2]*.8-q[...,1]*.6)*(np.cos(al)-1)-q[...,0]*np.sin(al); Y[...,2]+=k_*.8; Y[...,1]-=k_*.6; return Y
    def rabo(k,n=8):
        a=math.radians(36)*(-1+2*k/(n-1)); corpo.data.vertices.foreach_set('co',(abana(BV,BV,a)*S).astype(np.float32).ravel()); corpo.data.update(); pc_.data.attributes['position'].data.foreach_set('vector',(abana(BX,BX[:,0],a)*S).astype(np.float32).ravel()); pc_.data.update_tag()
    bpy.context.view_layer.update(); mw=raiz.matrix_world; pts=[]
    for k in (0,2,5,7):
        a=math.radians(36)*(-1+2*k/7); sel=peso(BX[:,0])>.15; P_=abana(BX[sel],BX[sel,0],a)[:,::3].reshape(-1,3)*S; pts+= [mw@Vector(p) for p in P_[::37].tolist()]
    GRUPOS=[('r',8,rabo,pts)]+GRUPOS
if NOME=='p9x': GRUPOS=GRUPOS[:1]
if os.environ.get('SOG'): GRUPOS=[g_ for g_ in GRUPOS if g_[0]==os.environ['SOG']]
def caixa_tela(objs,passo,n):
    xs=[];ys=[]
    for k in range(n):
        passo(k); bpy.context.view_layer.update()
        for o in objs:
            if isinstance(o,Vector): L_=[o]
            else:
                L_=[]; pil=[o]
                while pil:
                    q=pil.pop(); pil+=list(q.children)
                    if q.type=='MESH': co_=np.empty(len(q.data.vertices)*3,np.float32); q.data.vertices.foreach_get('co',co_); L_+=[q.matrix_world@Vector(p) for p in co_.reshape(-1,3)[::max(1,len(q.data.vertices)//600)].tolist()]
                    elif q.type=='CURVES': a_=q.data.attributes['position']; co_=np.empty(len(a_.data)*3,np.float32); a_.data.foreach_get('vector',co_); L_+=[q.matrix_world@Vector(p) for p in co_.reshape(-1,3)[::3].tolist()]
            for p in L_: u=wcv(sc,co,p); xs.append(u.x); ys.append(u.y)
        if objs and isinstance(objs[0],Vector): break
    m=.035; return [max(0,min(xs)-m),max(0,min(ys)-m*.6),min(1,max(xs)+m),min(1,max(ys)+m*.6)]
def renderiza(nome):
    sc.render.filepath=f'{OUT}/{nome}_cru.png'; bpy.ops.render.render(write_still=True); print('FEITO',nome,round(time.time()-t0),'s',flush=True)
t0=time.time(); SO=os.environ.get('SO','')
for en,fe in ESTADOS:
    if SO and en!=SO: continue
    nome=NOME+('_'+en if en else ''); fo.file_slots[0].path=nome+'_nevoa_'
    for g_ in GRUPOS: g_[2](0)
    if fe: fe()
    sc.render.use_border=False; renderiza(nome)
    for gn,n,passo,objs in GRUPOS:
        if gn=='f' and en!='on': continue
        cx=caixa_tela(objs,passo,n); sc.render.use_border=True; sc.render.use_crop_to_border=False
        sc.render.border_min_x,sc.render.border_min_y,sc.render.border_max_x,sc.render.border_max_y=cx
        json.dump(cx,open(f'{OUT}/{nome}_{gn}.json','w')); fo.file_slots[0].path='lixo_'
        ks=range(n) if not E('PREVIA',0) else sorted({0,n//2,n-1})
        for k in ks: passo(k); renderiza(f'{nome}_{gn}{k:02d}')
        passo(0)
    pass
print('TEMPO',NOME,round(time.time()-t0),'s')

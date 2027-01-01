# Gente realista: corpo MPFB + pele, roupa e cabelo do pacote CC0 do MakeHuman + captura de movimento da CMU
import sys, os, json, glob, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import importlib, traceback
from mathutils import Quaternion
SAI = sys.argv[sys.argv.index('--')+1]; HDR = '/tmp/ph/noite.hdr'; D = os.path.expanduser('~/mh/data/'); MC = os.path.expanduser('~/mh/mocap/')
def mp(mod, n):
    for a in list(sys.modules):
        if a.endswith(mod): return getattr(importlib.import_module(a), n)
    raise RuntimeError('sem ' + mod)
HS, TS = mp('mpfb.services.humanservice', 'HumanService'), mp('mpfb.services.targetservice', 'TargetService')
def img(p, tam, dados=False):
    k = f'{os.path.basename(p)}_{tam}'; i = bpy.data.images.get(k)
    if not i:
        i = bpy.data.images.load(p); i.name = k
        if max(i.size) > tam: f = tam/max(i.size); i.scale(max(4, int(i.size[0]*f)), max(4, int(i.size[1]*f)))
        i.use_fake_user = True; i.pack()
    if dados: i.colorspace_settings.name = 'Non-Color'
    return i
def le(mhmat):
    d = {}
    for l in open(mhmat, errors='ignore'):
        q = l.split()
        if len(q) > 1: d[q[0]] = ' '.join(q[1:])
    return d
def mate(nome, mhmat, tam, alfa=False, rug=.8, troca=None):
    m = bpy.data.materials.get(nome)
    if m: return m
    d = le(mhmat); pa = os.path.dirname(mhmat); m = bpy.data.materials.new(nome); m.use_fake_user = True; m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = .35
    a = d.get('diffuseTexture'); a = troca if troca and os.path.exists(troca) else f'{pa}/{a}' if a else None
    if a and os.path.exists(a):
        n = t.nodes.new('ShaderNodeTexImage'); n.image = img(a, tam); t.links.new(n.outputs[0], b.inputs['Base Color'])
        if alfa: t.links.new(n.outputs[1], b.inputs['Alpha']); m.blend_method = 'CLIP'
    a = d.get('normalmapTexture')
    if a and os.path.exists(f'{pa}/{a}'):
        n = t.nodes.new('ShaderNodeTexImage'); n.image = img(f'{pa}/{a}', min(tam, 1024), True); q = t.nodes.new('ShaderNodeNormalMap'); t.links.new(n.outputs[0], q.inputs[1]); t.links.new(q.outputs[0], b.inputs['Normal'])
    m.use_backface_culling = False; return m
# ---- captura de movimento ----
FONTES = {} ; EIXO = {'Hips','LHipJoint','RHipJoint'}
def fonte(arq):
    if arq in FONTES: return FONTES[arq]
    a0 = set(bpy.data.objects); bpy.ops.import_anim.bvh(filepath=MC+arq+'.bvh', global_scale=.056, frame_start=1, use_fps_scale=False, rotate_mode='QUATERNION', axis_forward='-Z', axis_up='Y'); s = (set(bpy.data.objects)-a0).pop()
    f0, f1 = map(int, s.animation_data.action.frame_range); rest = {b.name: b.matrix_local.to_quaternion() for b in s.data.bones}; dire = {b.name: (b.tail_local-b.head_local).normalized() for b in s.data.bones}; h0 = s.data.bones['Hips'].head_local.z; Q = []
    pe = min(b.head_local.z for b in s.data.bones)
    for f in range(f0+8, f1+1, 4):
        bpy.context.scene.frame_set(f); fr = {}
        for p in s.pose.bones: fr[p.name] = p.matrix.to_quaternion() @ rest[p.name].inverted()
        Q.append((fr, s.pose.bones['Hips'].head.copy()))
    FONTES[arq] = (Q, dire, h0-pe, {b.name: (b.parent.name if b.parent else None) for b in s.data.bones}); bpy.data.objects.remove(s); print('MOCAP', arq, len(Q), 'quadros', flush=True); return FONTES[arq]
CHAVES = ['LeftUpLeg','RightUpLeg','LeftLeg','RightLeg','LeftArm','RightArm','LeftForeArm','RightForeArm','Spine','Hips']
def recorta(arq, mi, ma, de=0, ate=1e9): # acha o trecho que fecha em laço
    Q = fonte(arq)[0]; n = min(len(Q), int(ate*30)); i0 = int(de*30); m = (9e9, i0, n-1)
    yaw = lambda q: q.to_euler('ZXY').z
    F = [[(Quaternion((0,0,1), -yaw(q[0]['Hips'])) @ q[0][k]) for k in CHAVES if k in q[0]] for q in Q]; P_ = max(1, (n-i0)//140)
    for a in range(i0, n-int(mi*30), P_):
        for b in range(a+int(mi*30), min(n-1, a+int(ma*30)), 1 if ma < 2 else 3):
            d = sum(1-abs(x.dot(y)) for x, y in zip(F[a], F[b]))+sum(1-abs(x.dot(y)) for x, y in zip(F[a+1], F[b+1 if b+1 < len(F) else b]))
            if d < m[0]: m = (d, a, b)
    print('LACO', arq, m, flush=True); return m[1:]
def anima(r, nome, arq, mi, ma, de=0, ate=1e9, laco=True):
    Q, dire, hs, _ = fonte(arq); a, b = recorta(arq, mi, ma, de, ate); nq = b-a; bs = r.data.bones; rest = {x.name: x.matrix_local.to_quaternion() for x in bs}; td = {x.name: (x.tail_local-x.head_local).normalized() for x in bs}
    esc = (bs['Hips'].head_local.z)/hs; A = {}
    for x in bs: A[x.name] = Quaternion() if x.name not in dire or any(k in x.name for k in ('Foot','Toe','Hand','Finger','Thumb','Hips','HipJoint','Head','Neck','Shoulder')) else td[x.name].rotation_difference(dire[x.name])
    for l in ('Left','Right'):
        for k in ('Hand','FingerBase','HandFinger1','HandIndex1','Thumb','HandThumb'): A[l+k] = A.get(l+'ForeArm', Quaternion())
    yaws = [q[0]['Hips'].to_euler('ZXY').z for q in Q[a:b]]; sx, sy = sum(math.cos(y) for y in yaws), sum(math.sin(y) for y in yaws); H = Quaternion((0,0,1), -math.atan2(sy, sx)); ac = bpy.data.actions.new(nome); r.animation_data_create(); r.animation_data.action = ac
    ordem = []; fila = [x for x in bs if not x.parent]
    while fila: x = fila.pop(0); ordem.append(x); fila += list(x.children)
    p0, p1 = Q[a][1], Q[b][1]; ult = {}; nb = min(8, nq//4) if laco else 0
    for i in range(nq+1):
        q = Q[a+i]; G = {}
        for x in ordem:
            n = x.name; pr = x.parent.name if x.parent else None; rel = (rest[pr].inverted() @ rest[n]) if pr else rest[n]; gp = G.get(pr)
            if n in q[0]:
                dq = q[0][n]
                if laco and i > nq-nb: dq = dq.slerp(Q[a][0][n] if nome in ('anda','corre') or True else dq, ((i-(nq-nb))/nb)) # costura o fim no começo
                g = H @ dq @ A[n] @ rest[n]
            else: g = (gp @ rel) if pr else rest[n]
            G[n] = g; lq = ((gp @ rel) if pr else rel).inverted() @ g
            if n in ult and ult[n].dot(lq) < 0: lq.negate()
            ult[n] = lq; p = r.pose.bones[n]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = lq; p.keyframe_insert('rotation_quaternion', frame=i)
        t = i/max(1, nq); v = H @ Vector((q[1].x-lerp(p0.x, p1.x, t), q[1].y-lerp(p0.y, p1.y, t), 0))*esc if nome not in ('anda','corre') else Vector((0,0,0)); v.z = (q[1].z-hs)*esc*1.0+(0 if not laco else 0); h = r.pose.bones['Hips']; h.location = rest['Hips'].inverted() @ v; h.keyframe_insert('location', frame=i)
    d = (p1-p0); tr = r.animation_data.nla_tracks.new(); tr.name = nome; st = tr.strips.new(nome, 0, ac); st.name = nome; r.animation_data.action = None; tr.mute = True
    return {'dur': nq/30, 'vel': round(math.hypot(d.x, d.y)*esc/(nq/30), 3)}
lerp = lambda a, b, t: a+(b-a)*t
CLIPES = json.load(open(MC+'clipes.json'))
def pessoa(nome, fem, raca, idade, roupa, sapato, cabelo, sobr, pele, olho='brown', peso=.5, musc=.55, alt=.5, chapeu=None, tri=14000, clipes=None, tam=1024, seed=1):
    limpa_cena(); random.seed(seed); d = TS.get_default_macro_info_dict(); d.update(gender=1.-fem, age=idade, muscle=musc, weight=peso, height=alt, proportions=.55); d['race'] = dict(asian=raca[0], caucasian=raca[1], african=raca[2])
    o = HS.create_human(macro_detail_dict=d); ativa(o); TS.bake_targets(o); r = HS.add_builtin_rig(o, 'cmu_mb'); partes = []
    def veste(cam, tipo, mat):
        a0 = set(bpy.data.objects); ativa(o); HS.add_mhclo_asset(cam, o, asset_type=tipo, subdiv_levels=0, material_type='MAKESKIN'); q = [x for x in set(bpy.data.objects)-a0 if x.type == 'MESH'][0]; q.data.materials.clear(); q.data.materials.append(mat); partes.append(q); return q
    g = lambda c: glob.glob(D+c)[0]
    veste(g(f'clothes/{roupa}/*.mhclo'), 'Clothes', mate('roupa_'+nome, g(f'clothes/{roupa}/*.mhmat'), tam, True, .85, os.path.expanduser(f'~/mh/var/{nome}.png')))
    veste(g(f'clothes/{sapato}/*.mhclo'), 'Clothes', mate('sapato_'+sapato, g(f'clothes/{sapato}/*.mhmat'), 512, False, .6))
    if cabelo: veste(g(f'hair/{cabelo}/*.mhclo'), 'Hair', mate('cabelo_'+cabelo, g(f'hair/{cabelo}/*.mhmat'), 1024, True, .6))
    if chapeu: veste(g(f'clothes/{chapeu}/*.mhclo'), 'Clothes', mate('chapeu_'+chapeu, g(f'clothes/{chapeu}/*.mhmat'), 512, False, .8))
    veste(g(f'eyebrows/{sobr}/*.mhclo'), 'Eyebrows', mate('cabelo_'+sobr, g(f'eyebrows/{sobr}/*.mhmat'), 256, True, .7)); veste(g('eyelashes/eyelashes02/*.mhclo'), 'Eyelashes', mate('cabelo_cilio', g('eyelashes/eyelashes02/*.mhmat'), 256, True, .7))
    veste(g('eyes/low-poly/*.mhclo'), 'Eyes', mate('olho_'+olho, g(f'eyes/materials/{olho}.mhmat'), 256, True, .08))
    o.data.materials.clear(); o.data.materials.append(mate('pele_'+pele, g(f'skins/{pele}/*.mhmat'), tam, False, .55))
    for p in o.data.polygons: p.material_index = 0
    for q in [o]+partes:
        ativa(q)
        for m in list(q.modifiers):
            if m.type == 'MASK': bpy.ops.object.modifier_apply(modifier=m.name)
            elif m.type == 'SUBSURF': q.modifiers.remove(m)
    tot = sum(len(p.vertices)-2 for q in [o]+partes for p in q.data.polygons)
    if tot > tri:
        for q in [o]+partes:
            t = sum(len(p.vertices)-2 for p in q.data.polygons)
            if t > 600: m = q.modifiers.new('d', 'DECIMATE'); m.ratio = tri/tot; ativa(q); bpy.ops.object.modifier_move_to_index(modifier='d', index=0); bpy.ops.object.modifier_apply(modifier='d')
    for q in [o]+partes: suaviza(q, 75); q.data.name = q.name
    ossos = [b.name for b in r.data.bones]
    if nome == PESSOAS[0]['nome']: print('OSSOS', ossos, flush=True)
    for q in [o]+partes:
        for k in [v for v in q.vertex_groups if v.name not in ossos]: q.vertex_groups.remove(k)
        for c in list(q.data.color_attributes): q.data.color_attributes.remove(c)
    ativa(o, *partes); bpy.ops.object.join(); o.name = nome; o.data.name = nome; r.name = 'esqueleto'; info = {}
    for c in clipes or CLIPES: info[c] = anima(r, c, *CLIPES[c])
    json.dump(info, open(f'{SAI}/{nome}.json', 'w')); ativa(o, r)
    for t in r.animation_data.nla_tracks: t.mute = False
    bpy.ops.export_scene.gltf(filepath=f'{SAI}/{nome}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_animations=True, export_animation_mode='NLA_TRACKS', export_image_format='AUTO', export_jpeg_quality=88, export_vertex_color='NONE', export_optimize_animation_size=True, export_frame_range=False)
    print('PESSOA', nome, sum(len(p.vertices)-2 for p in o.data.polygons), round(os.path.getsize(f'{SAI}/{nome}.glb')/1e6, 2), 'MB', info, flush=True)
    for t in r.animation_data.nla_tracks: t.mute = True
    return o, r
def limpa_cena():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
def retrato(o, r, arq, clip, quadro, olho, alvo, lente, res):
    t = r.animation_data.nla_tracks[clip]; t.mute = False; bpy.context.scene.frame_set(quadro); foto(arq, olho, alvo, lente, 32, hdr=HDR if os.path.exists(HDR) else None, res=res); t.mute = True
N_, B_, M_, A_ = (.05,.1,.85), (.05,.9,.05), (.2,.5,.3), (.9,.05,.05)
# nome, sexo, etnia, idade (0..1), roupa, sapato, cabelo...
P0 = lambda nome, fem, raca, idade, roupa, sapato, cabelo, sobr, pele, **k: dict(nome=nome, fem=fem, raca=raca, idade=idade, roupa=roupa, sapato=sapato, cabelo=cabelo, sobr=sobr, pele=pele, **k)
PESSOAS = [
  P0('p_eu_h', 0., M_, .5, 'male_casualsuit04', 'shoes05', 'short02', 'eyebrow002', 'young_caucasian_male', tam=2048, tri=18000),
  P0('p_eu_m', 1., M_, .5, 'female_casualsuit01', 'shoes02', 'ponytail01', 'eyebrow005', 'young_caucasian_female', tam=2048, tri=18000),
  P0('p_eu_n', 0., N_, .5, 'male_casualsuit06', 'shoes04', 'afro01', 'eyebrow001', 'young_african_male', tam=2048, tri=18000),
  P0('p_tiao', 0., M_, .72, 'male_worksuit01', 'shoes01', 'short04', 'eyebrow009', 'middleage_caucasian_male', peso=.75, tri=15000),
  P0('p_coronel', 0., B_, .85, 'male_elegantsuit01', 'shoes03', 'short01', 'eyebrow008', 'old_caucasian_male', peso=.7, alt=.65, chapeu='fedora01', tri=15000),
  P0('p_viuva', 1., B_, .6, 'female_elegantsuit01', 'shoes03', 'bob01', 'eyebrow006', 'middleage_caucasian_female', tri=15000),
  P0('p_baiana', 1., N_, .5, 'female_casualsuit02', 'shoes02', 'braid01', 'eyebrow005', 'young_african_female', musc=.6, tri=15000),
  P0('p_doutor', 0., N_, .7, 'male_casualsuit05', 'shoes03', 'short01', 'eyebrow003', 'middleage_african_male', alt=.7, tri=15000),
  P0('p_magrao', 0., M_, .55, 'male_casualsuit01', 'shoes04', 'short03', 'eyebrow004', 'young_caucasian_male2', peso=.25, alt=.75, tri=15000),
  P0('p_turbina', 1., A_, .6, 'female_sportsuit01', 'shoes05', 'bob02', 'eyebrow007', 'middleage_asian_female', tri=15000),
  P0('p_caipira', 0., B_, .65, 'male_casualsuit02', 'shoes01', 'short04', 'eyebrow010', 'middleage_caucasian_male', peso=.8, chapeu='fedora_cocked', tri=15000),
  P0('p_pardal', 0., N_, .5, 'male_casualsuit03', 'shoes05', 'short02', 'eyebrow011', 'young_african_male', alt=.35, peso=.4, tri=15000),
  P0('p_neide', 1., M_, .75, 'female_casualsuit01', 'shoes01', 'bob01', 'eyebrow006', 'old_caucasian_female', peso=.8, alt=.35, tri=15000),
  P0('p_fumaca', 0., M_, .6, 'male_casualsuit04', 'shoes01', 'short03', 'eyebrow009', 'middleage_caucasian_male', peso=.65, tri=15000),
  P0('p_faisca', 0., M_, .45, 'male_casualsuit04', 'shoes04', 'short02', 'eyebrow011', 'young_caucasian_male2', musc=.7, tri=15000),
  *[P0(n, f, e, i, ro, sa, ca, so_, pe, tri=4200, tam=512, clipes=['parado','espera','fala','torce','ri'], **k) for n, f, e, i, ro, sa, ca, so_, pe, k in (
    ('g1', 0., M_, .5, 'male_casualsuit04', 'shoes04', 'short03', 'eyebrow004', 'young_caucasian_male2', {}), ('g2', 1., N_, .5, 'female_casualsuit01', 'shoes02', 'ponytail01', 'eyebrow005', 'young_african_female', {}),
    ('g3', 0., B_, .65, 'male_casualsuit02', 'shoes01', 'short01', 'eyebrow008', 'middleage_caucasian_male', dict(peso=.75)), ('g4', 0., N_, .6, 'male_casualsuit05', 'shoes04', 'short04', 'eyebrow003', 'middleage_african_male', {}),
    ('g5', 1., B_, .5, 'female_casualsuit02', 'shoes05', 'long01', 'eyebrow006', 'young_caucasian_female', {}), ('g6', 0., M_, .5, 'male_casualsuit04', 'shoes05', 'afro01', 'eyebrow001', 'young_african_male', dict(alt=.65)),
    ('g7', 0., M_, .7, 'male_casualsuit06', 'shoes01', 'short04', 'eyebrow009', 'middleage_caucasian_male', dict(peso=.8, chapeu='fedora_cocked')), ('g8', 0., A_, .5, 'male_casualsuit04', 'shoes04', 'short02', 'eyebrow011', 'young_asian_male', {}))],
  P0('p_cida', 1., M_, .5, 'female_sportsuit01', 'shoes02', 'long01', 'eyebrow005', 'young_caucasian_female2', tri=15000)]
if __name__ == '__main__':
    so = os.environ.get('SO', '').split(',') if os.environ.get('SO') else None
    for i, a in enumerate(PESSOAS):
        if so and a['nome'] not in so: continue
        try:
            o, r = pessoa(**a, seed=i); z = (o.bound_box[1][2]); retrato(o, r, f"{SAI}/r_{a['nome']}.png", 'fala', 20, (.35,z-.05,1.5), (0,z-.27,0), 50, (420,420)); a['nome'][0] == 'p' and retrato(o, r, f"{SAI}/c_{a['nome']}.png", ['anda','parado','torce','corre'][i%4], 10, (1.4,1.3,4.4), (0,.95,0), 48, (420,640))
        except Exception: traceback.print_exc()

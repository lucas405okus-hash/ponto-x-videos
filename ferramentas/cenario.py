# Peças do cenário e gente: blender -b -P cenario.py -- cenario <saida> [hdr]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
arg = sys.argv[sys.argv.index('--')+1:]; SAI = arg[1]; todos = []; rnd = random.Random(7)
def peca(nome, f, ang=35, ao=0):
    m = Malha(); f(m); o = m.objeto(nome, ang, False); todos.append(o)
    if ao: oclusao([o], ao, 24)
    return o
def mureta(m):
    q = [(.28,0),(.28,.08),(.16,.30),(.10,.80),(.085,.82),(-.085,.82),(-.10,.80),(-.16,.30),(-.28,.08),(-.28,0)]; n = 9; vs = []; fs = []
    for i in range(n):
        z = -1.5+3*i/(n-1); k = .97 if i in (0, n-1) else 1; vs += [(x*k, y*k, z) for x, y in q]
    for i in range(n-1): fs += [(i*10+j, i*10+j+1, i*10+11+j, i*10+10+j) for j in range(9)]
    m.soma(vs, fs+[tuple(range(10)), tuple(range((n-1)*10, n*10))[::-1]], 'concreto')
    for z in (-.9, .9): m.caixa((0,.05,z), (.285,.05,.16), 'preto', .01)
    for s in (-1, 1): m.caixa((s*.125, .62, 0), (.012,.05,.09), 'laranja', .005)
peca('mureta', mureta, 30, .6)
def poste(m):
    m.torno((0,0,0), [(0,.19),(.05,.19),(.06,.12),(.5,.11),(4,.085),(8.2,.06)], 'poste', 14, 'y'); m.tubo([(0,8.1,0),(-.15,8.5,0),(-.6,8.75,0),(-1.5,8.85,0)], .04, 'poste', 10); m.caixa((-1.75,8.84,0), (.36,.05,.14), 'poste', .04, rot=(0,0,-.04), seg=3); m.caixa((-1.78,8.785,0), (.27,.012,.105), 'lampada', .008, rot=(0,0,-.04))
    m.caixa((0,1.2,.1), (.07,.14,.04), 'poste', .01)
peca('poste', poste)
def fiacao(m): # vão de 34 m
    m.torno((0,0,0), [(0,.16),(9.6,.11),(9.6,.001)], 'concreto', 10, 'y'); m.caixa((0,9.1,0), (1.1,.055,.06), 'madeira', .01); m.caixa((0,8.2,0), (.7,.045,.05), 'madeira', .01); m.torno((.34,7.2,0), [(-.45,.001),(-.45,.24),(.45,.24),(.5,.1),(.5,.001)], 'poste', 16, 'y')
    for i in range(5): m.caixa((.34, 6.85+i*.17, 0), (.27,.02,.27), 'poste', .01)
    for o, h, f in ((-1,9.25,1.1),(-.4,9.25,1.15),(.4,9.25,1.05),(1,9.25,1.2),(-.5,8.3,1.5),(.1,8.3,1.7),(.5,8.3,1.55),(.0,7.6,2.0)):
        if h > 8: m.torno((o,h-.05,0), [(-.08,.03),(0,.045),(.05,.02),(.06,.001)], 'branco', 8, 'y')
        m.tubo([(o, h-4*f*t*(1-t), 34*t) for t in [i/10 for i in range(11)]], .014 if h > 8 else .022, 'preto', 4)
peca('fiacao', fiacao)
def cone(m): m.caixa((0,.02,0), (.2,.02,.2), 'preto', .012); m.torno((0,0,0), [(.04,.15),(.24,.105)], 'laranja', 20, 'y'); m.torno((0,0,0), [(.24,.105),(.40,.075)], 'branco', 20, 'y'); m.torno((0,0,0), [(.40,.075),(.70,.022),(.71,.001)], 'laranja', 20, 'y')
peca('cone', cone)
def container(m):
    L, H, W = 6.05, 1.3, 1.22
    for s in (-1, 1): # lateral corrugada de verdade
        vs, fs, k = [], [], 0
        for i in range(44):
            z0 = -L+.12+i*(2*L-.24)/44; d = (2*L-.24)/44
            for a, x in ((0,0),(.3,0),(.45,-.035),(.85,-.035)): vs += [(s*(W-.02+x), .14, z0+a*d), (s*(W-.02+x), 2*H-.1, z0+a*d)]
        n = len(vs)//2; fs = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n-1)]; m.soma(vs, fs, 'container')
        for y in (.07, 2*H-.05): m.caixa((s*(W-.04), y, 0), (.06,.07,L), 'container', .01)
        for z in (-L+.06, L-.06): m.caixa((s*(W-.06), H, z), (.07,H,.07), 'container', .012)
    m.caixa((0,2*H-.06,0), (W-.05,.02,L-.05), 'container', .005); m.caixa((0,H,-L+.07), (W-.1,H-.1,.02), 'container', .005)
    for x in (-.6, .6): m.caixa((x,H,L-.06), (.56,H-.14,.025), 'container', .01); m.tubo([(x+.2,.15,L), (x+.2,2*H-.15,L)], .018, 'aluminio', 6); m.tubo([(x-.2,.15,L), (x-.2,2*H-.15,L)], .018, 'aluminio', 6); m.caixa((x,1.05,L+.01), (.2,.018,.015), 'aluminio')
peca('container', container, 30)
def guindaste(m):
    for z in (-7, 7):
        for x in (20, 31): m.caixa((x,16,z), (.55,16,.55), 'guindaste', .06); m.caixa((x,.8,z), (.9,.8,1.6), 'guindaste', .1)
        m.caixa((25.5,31,z), (6,.8,.5), 'guindaste', .06); m.caixa((25.5,11,z), (5.6,.5,.4), 'guindaste', .05); m.tubo([(20,12,z),(31,30,z)], .22, 'guindaste')
    for x in (20, 31): m.caixa((x,31,0), (.5,.7,7), 'guindaste', .05); m.caixa((x,11,0), (.4,.5,7), 'guindaste', .05)
    for z in (-1.6, 1.6): m.caixa((6,33,z), (27,.55,.28), 'guindaste', .04); m.tubo([(-20,33.5,z),(20,44,0),(33,33.5,z)], .14, 'guindaste')
    for i in range(-12, 20): m.tubo([(i*1.66,33.3,-1.6),(i*1.66+.83,33.3,1.6)], .06, 'guindaste', 5)
    m.caixa((20,38.5,0), (.5,5.5,.5), 'guindaste', .05); m.caixa((9,31.6,0), (1.4,1.1,1.3), 'branco', .1); m.caixa((9,31.5,0), (1.42,.5,1.1), 'vidro', .05)
    for i in range(-18, 30, 6): m.caixa((i,32.3,0), (.5,.1,.35), 'lampada', .03)
peca('guindaste', guindaste)
def viaduto(m):
    m.caixa((0,9.6,0), (75,.55,6.6), 'concreto', .05); m.caixa((0,8.6,-4), (75,.75,.45), 'concreto', .05); m.caixa((0,8.6,4), (75,.75,.45), 'concreto', .05); m.caixa((0,8.6,0), (75,.75,.45), 'concreto', .05)
    for s in (-1, 1):
        m.caixa((0,10.5,s*6.45), (75,.5,.12), 'concreto', .03)
        for i in range(-37, 38): m.tubo([(i*2,10.9,s*6.45),(i*2,11.5,s*6.45)], .025, 'poste', 5)
        m.tubo([(-75,11.5,s*6.45),(75,11.5,s*6.45)], .03, 'poste', 5)
    for x in (-34,-13,13,34): m.caixa((x,7.5,0), (1.3,.45,5.6), 'concreto', .1); m.torno((x,0,-3.2), [(0,.75),(7.2,.75)], 'concreto', 20, 'y'); m.torno((x,0,3.2), [(0,.75),(7.2,.75)], 'concreto', 20, 'y')
    m.caixa((0,9.7,-6.75), (6.2,1.5,.06), 'placaverde', .03)
CORES['placaverde'] = (.01,.16,.06,0,.5); peca('viaduto', viaduto)
def refletor(m):
    m.caixa((0,.55,0), (.5,.45,.9), 'laranja', .05); m.torno((.5,.3,-.5), [(-.1,.001),(-.1,.28),(.1,.28),(.1,.001)], 'borracha', 20); m.torno((-.5,.3,-.5), [(-.1,.001),(-.1,.28),(.1,.28),(.1,.001)], 'borracha', 20); m.tubo([(0,1,0),(0,5.4,0)], .05, 'poste')
    for x in (-.45, .45):
        for y in (5.1, 5.6): m.caixa((x,y,.12), (.32,.2,.07), 'poste', .03); m.caixa((x,y,.2), (.28,.16,.01), 'lampada', .006)
peca('refletor', refletor)
def pneus(m):
    for i in range(5): dx, dz = rnd.uniform(-.03,.03), rnd.uniform(-.03,.03); m.torno((dx, .11+i*.215, dz), [(-.1,.19),(-.105,.28),(-.085,.335),(-.04,.345),(.04,.345),(.085,.335),(.105,.28),(.1,.19),(.06,.2),(-.06,.2),(-.1,.19)], 'borracha', 26, 'y')
peca('pneus', pneus, 40, .3)
# --- prédios com janelas embutidas: frente em x=0 olhando para -x, comprimento em z ---
def predio(nome, w, nz, and_, prof, tipo):
    def f(m):
        pe, h0, cz = 3.1, 3.9, w/nz; H = h0+and_*pe
        m.caixa((prof/2+.28, H/2, 0), (prof/2, H/2, w/2-.02), 'parede', .01)
        def face(org, ax, n, c): # vidro recuado + pilares + faixas
            q = lambda u, y, d: tuple(org[k]+ax[k]*u+(0,1,0)[k]*y+nor[k]*d for k in range(3)); nor = (-1,0,0) if ax[2] else (0,0,-1 if org[2] < 0 else 1)
            m.soma([q(0,h0,-.0), q(n*c,h0,0), q(n*c,H,0), q(0,H,0)], [(0,1,2,3)], 'janela', [(0,0),(n,0),(n,and_),(0,and_)])
            def bx(u0, u1, y0, y1, d, mt, r=.02):
                a, b_ = q(u0,y0,0), q(u1,y1,d); m.caixa([(a[k]+b_[k])/2 for k in range(3)], [max(.01, abs(a[k]-b_[k])/2) for k in range(3)], mt, r, seg=1)
            pil = .55 if tipo != 'vidro' else .12
            for i in range(n+1): bx(max(0, i*c-pil/2), min(n*c, i*c+pil/2), h0, H, .28, 'parede')
            for k in range(and_): y = h0+k*pe; bx(0, n*c, y, y+(.95 if tipo != 'vidro' else .3), .28, 'parede'); bx(0, n*c, y+2.65, y+pe, .28, 'parede'); tipo != 'vidro' and bx(0, n*c, y+.93, y+1.0, .36, 'moldura')
            if tipo != 'vidro':
                for k in range(and_):
                    for i in range(n): u = i*c+c/2; y = h0+k*pe; bx(u-.025, u+.025, y+1, y+2.65, .05, 'moldura', 0); bx(i*c+pil/2, (i+1)*c-pil/2, y+1.95, y+1.99, .05, 'moldura', 0); rnd.random() < .16 and (bx(u-.42, u+.42, y+.28, y+.86, .62, 'branco', .03))
        face((.02,0,-w/2), (0,0,1), nz, cz); nx = max(2, round(prof/cz)); face((.3,0,-w/2+.27), (1,0,0), nx, prof/nx); face((.3,0,w/2-.27), (1,0,0), nx, prof/nx)
        # térreo
        np = max(1, round(w/5)); lp = w/np
        for i in range(np):
            z = -w/2+lp*(i+.5); k = rnd.random(); m.caixa((.12,3.55,z), (.14,.35,lp/2), 'moldura', .02)
            for s in (-1, 1): m.caixa((.1,1.75,z+s*lp/2*.96), (.18,1.75,lp*.05), 'parede', .02)
            if k < .72:
                vs = []; nr = 26; u = lp*.44
                for j in range(nr): y = .05+j*3.1/nr; vs += [(.12,y,z-u),(.12,y,z+u),(.05,y+.06,z-u),(.05,y+.06,z+u)]
                m.soma(vs, [(2*j,2*j+1,2*j+3,2*j+2) for j in range(2*nr-1)], 'portao', [((v[2]+w/2)/3, v[1]/3) for v in vs]); m.caixa((.06,.05,z), (.05,.05,u), 'aluminio')
            else: m.soma([(.14,.5,z-lp*.43),(.14,.5,z+lp*.43),(.14,3.2,z+lp*.43),(.14,3.2,z-lp*.43)], [(0,1,2,3)], 'vitrine', [(0,0),(1,0),(1,1),(0,1)]); m.caixa((.12,.25,z), (.12,.27,lp*.44), 'parede', .01)
            if rnd.random() < .45: m.caixa((-.45,3.2,z), (.62,.02,lp*.42), 'toldo', .01, rot=(0,0,.28)); m.caixa((-1.05,2.94,z), (.01,.12,lp*.42), 'toldo', .005)
        m.caixa((prof/2+.28, H+.35, 0), (prof/2+.1,.08,w/2+.1), 'moldura', .03)
        for s in (-1, 1): m.caixa((prof/2+.28, H+.17, s*(w/2-.08)), (prof/2,.2,.08), 'parede', .01)
        m.caixa((.3,H+.17,0), (.08,.2,w/2), 'parede', .01)
        for i in range(2): z = rnd.uniform(-w*.35,w*.35); m.torno((prof*.35+i*2.2,H+.2,z), [(0,.001),(0,.62),(.95,.78),(.97,.82),(1.0,.82),(1.12,.3),(1.13,.001)], 'caixadagua', 20, 'y')
        m.caixa((prof*.6,H+1.3,w*.2), (1.6,1.3,1.8), 'parede', .03); x, z = prof*.25, -w*.3; m.tubo([(x,H,z),(x,H+4.2,z)], .03, 'poste', 5)
        for i in range(5): m.tubo([(x-.5+i*.05,H+3+i*.25,z),(x+.5-i*.05,H+3+i*.25,z)], .012, 'poste', 4)
    return peca(nome, f)
CORES['vitrine'] = (.9,.7,.4,0,.3)
predio('predio1', 14, 5, 2, 12, 'alv'); predio('predio2', 18, 6, 4, 14, 'alv'); predio('predio3', 12, 4, 7, 13, 'alv'); predio('predio4', 20, 7, 1, 15, 'alv'); predio('predio5', 16, 6, 9, 15, 'vidro'); predio('predio6', 15, 5, 5, 12, 'alv')
# --- objetos Poly Haven ---
for n in ('tambor', 'ferramentas', 'caixas'):
    a = f'/tmp/ph/obj/{n}/m.gltf'
    if os.path.exists(a):
        antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=a); ob = [o for o in set(bpy.data.objects)-antes if o.type == 'MESH']; ob = ob[:1] if n == 'tambor' else ob
        ativa(*ob); len(ob) > 1 and bpy.ops.object.join(); o = bpy.context.object; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.name = n; t = sum(len(p.vertices)-2 for p in o.data.polygons)
        if t > 4000: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = 4000/t; aplica(o)
        todos.append(o)
for im in bpy.data.images:
    if im.size[0] > 512: im.scale(512, 512)
# --- gente: esqueleto -> Skin -> remalha -> malha leve. Cor: R camisa, G calça, B pele, preto cabelo/sapato ---
def gente(nome, pose, fem=False, cab=0, larg=1.0, manga=True):
    J = {'quadril': (0,.95,0), 'cint': (0,1.12,.0), 'peito': (0,1.32,-.01), 'pesc': (0,1.475,-.01), 'cab0': (0,1.56,.01), 'cab1': (0,1.68,.01)}
    for s, l in ((1,'e'), (-1,'d')):
        J['co'+l] = (s*.095,.90,0); J['jo'+l] = (s*(.11 if not fem else .09),.49,.03); J['to'+l] = (s*.12,.085,-.02); J['pe'+l] = (s*.14,.035,.15); J['om'+l] = (s*(.185 if not fem else .16)*larg,1.415,-.01)
        c, m = {'baixo': ((.27,1.14,-.03),(.27,.88,.06)), 'alto': ((.33,1.60,.03),(.26,1.86,.10)), 'celular': ((.23,1.17,.10),(.07,1.43,.31)), 'cruz': ((.25,1.15,.07),(-.02,1.20,.20)), 'bolso': ((.29,1.16,-.07),(.2,.95,.08)), 'boca': ((.27,1.25,.16),(.07,1.56,.16)), 'aponta': ((.28,1.44,.18),(.24,1.47,.46))}[pose[0 if s > 0 else 1]]
        J['cot'+l] = (s*c[0]*larg,c[1],c[2]); J['ma'+l] = (s*m[0],m[1],m[2]); J['dedo'+l] = tuple(J['ma'+l][k]+(J['ma'+l][k]-J['cot'+l][k])*.28 for k in range(3))
    R = {'quadril': .135 if not fem else .15, 'cint': .115*larg if not fem else .095, 'peito': .145*larg if not fem else .125, 'pesc': .052, 'cab0': .066, 'cab1': .086}
    for l in 'ed': R.update({'co'+l: .092, 'jo'+l: .060, 'to'+l: .045, 'pe'+l: .042, 'om'+l: .062*larg, 'cot'+l: .044, 'ma'+l: .034, 'dedo'+l: .032})
    O = [('quadril','cint','G'),('cint','peito','R'),('peito','pesc','R'),('pesc','cab0','B'),('cab0','cab1','B')]
    for l in 'ed': O += [('quadril','co'+l,'G'),('co'+l,'jo'+l,'G'),('jo'+l,'to'+l,'G'),('to'+l,'pe'+l,'K'),('peito','om'+l,'R'),('om'+l,'cot'+l,'R'),('cot'+l,'ma'+l,'R' if manga else 'B'),('ma'+l,'dedo'+l,'B')]
    ns = list(J); me = bpy.data.meshes.new(nome); me.from_pydata([P(J[n]) for n in ns], [(ns.index(a), ns.index(b)) for a, b, _ in O], []); o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o)
    sk = o.modifiers.new('s', 'SKIN'); sk.branch_smoothing = .6
    for i, n in enumerate(ns): d = me.skin_vertices[0].data[i]; d.radius = (R[n], R[n]*(.78 if n in ('quadril','cint','peito') else 1)); d.use_root = n == 'quadril'
    o.modifiers.new('ss', 'SUBSURF').levels = 2; r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .014; r.use_smooth_shade = True; q = o.modifiers.new('m', 'SMOOTH'); q.iterations = 3; q.factor = .5; aplica(o)
    x = Malha(); hy = 1.655 # rosto, cabelo e acessórios
    x.torno((0,hy,.018), [(-.135,.001),(-.125,.035),(-.10,.062),(-.05,.080),(.0,.088),(.06,.086),(.10,.066),(.122,.03),(.126,.001)], 'gente', 20, 'y'); x.caixa((0,hy-.022,.112), (.013,.024,.016), 'gente', .011); x.caixa((0,hy-.066,.098), (.026,.008,.008), 'gente', .006)
    for s in (-1, 1): x.caixa((s*.09,hy-.01,.01), (.01,.028,.018), 'gente', .009)
    nr = len(x.v); x.torno((0,hy+.012,-.004), [(-.07 if cab != 2 else -.20,.086 if cab != 2 else .07),(-.02,.099),(.05,.099),(.10,.078),(.13,.04),(.14,.001)], 'gente', 20, 'y', Matrix.Rotation(-.28, 3, 'X'))
    if cab == 1: x.caixa((0,hy+.055,.12), (.075,.006,.06), 'gente', .005, rot=(0,.1,0))
    if cab == 2: x.tubo([(0,hy+.02,-.07),(0,hy-.1,-.105),(0,hy-.28,-.10)], [.075,.08,.045], 'gente')
    nc = len(x.v)
    if 'celular' in pose: s = 1 if pose[0] == 'celular' else -1; x.caixa((s*.06,1.49,.335), (.038,.076,.005), 'preto', .004); x.caixa((s*.06,1.49,.328), (.033,.07,.002), 'tela', 0)
    e = x.objeto('x', 50, False); me = o.data; me.materials.clear(); me.materials.append(material('gente'))
    alvo = 1700; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, alvo/max(1, sum(len(p.vertices)-2 for p in me.polygons))); aplica(o); me = o.data
    COR = {'R': (1,0,0), 'G': (0,1,0), 'B': (0,0,1), 'K': (0,0,0)}; seg = [(P(J[a]), P(J[b]), (R[a]+R[b])/2, k) for a, b, k in O]
    def reg(v):
        m = (9, 'K')
        for a, b, r_, k in seg: t = max(0, min(1, (v-a).dot(b-a)/(b-a).length_squared)); m = min(m, ((v-(a+(b-a)*t)).length-r_*.9, k))
        return m[1]
    c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for i, v in enumerate(me.vertices): c.data[i].color = (*COR[reg(v.co)], 1)
    c2 = e.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for i in range(len(e.data.vertices)): c2.data[i].color = (0,0,1,1) if i < nr else (0,0,0,1)
    me.color_attributes.active_color = c; e.data.color_attributes.active_color = c2; ativa(o, e); bpy.ops.object.join(); suaviza(o, 60); o.name = nome; todos.append(o); return o
CORES['tela'] = (.6,.8,1,0,.3)
import traceback
for a in [('gente1',('baixo','bolso')),('gente2',('celular','celular'),True,2,.95,False),('gente3',('alto','alto'),False,1),('gente4',('cruz','cruz'),False,1,1.15),('gente5',('alto','baixo'),True,2,.95,False),('gente6',('bolso','celular'),False,0,1.05,False),('gente7',('boca','boca'),True,0,.95),('gente8',('aponta','bolso'),False,1,1.1,False),('lanterneiro',('alto','alto'),True,2,1,False)]:
    try: gente(*a)
    except Exception: traceback.print_exc()
exporta(f'{SAI}/cenario.glb', todos)
# foto de conferência
def por(n, x, z, yaw=0):
    o = bpy.data.objects.get(n)
    if o: d = o.copy(); d.hide_render = False; bpy.context.collection.objects.link(d); d.location = P((x,0,z)); d.rotation_euler = (0,0,yaw)
for i, a in enumerate(['gente1','gente2','gente3','gente4','gente5','gente6','gente7','gente8','lanterneiro']): por(a, -3.6+i*.9, 0)
for o in todos: o.hide_render = True
bpy.ops.mesh.primitive_plane_add(size=300); bpy.context.object.data.materials.append(material('concreto')); HDR = arg[2] if len(arg) > 2 and os.path.exists(arg[2]) else None
foto(f'{SAI}/c_gente.png', (0,1.3,7.5), (0,1.0,0), 42, 40)
for i in range(1, 7): por(f'predio{i}', 9, 40+i*17, 0)
por('poste', -2, 42); por('container', -9, 50); por('mureta', 3, 42); por('fiacao', 6, 44); por('refletor', 0, 44); por('cone', 1, 40); por('pneus', 2, 40); por('tambor', 0, 41.5); por('ferramentas', -1, 41); por('viaduto', 0, 165); por('guindaste', -36, 90)
foto(f'{SAI}/c_rua.png', (-6,3.5,30), (4,5,70), 24, 40)

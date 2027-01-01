# Carros do jogo: blender -b -P carros.py -- <nome> <saida> [hdr]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
arg = sys.argv[sys.argv.index('--')+1:]; NOME, SAI = arg[:2]; HDR = arg[2] if len(arg) > 2 and os.path.exists(arg[2]) else None
C = {
 'trovao': dict(L=4.9, top=[(0,.88),(.05,.93),(.25,.95),(.42,.92),(.66,.91),(.8,.9),(.94,.83),(1,.76)], w=[(0,.86),(.05,.92),(.24,.98),(.46,.92),(.8,.965),(.95,.92),(1,.86)], bot=[(0,.44),(.1,.32),(.2,.24),(.85,.22),(.95,.25),(1,.32)], gh=(.17,.33,.5,.655), roof=1.33, gw=(.80,.60), zf=.815, zr=.235, luz='quad', capo='blower', asa='bico'),
 'bravo': dict(L=4.7, top=[(0,.92),(.06,.97),(.25,.96),(.42,.9),(.64,.9),(.8,.89),(.95,.8),(1,.72)], w=[(0,.80),(.06,.88),(.22,.97),(.45,.88),(.8,.93),(.95,.87),(1,.78)], bot=[(0,.46),(.1,.34),(.2,.24),(.85,.22),(1,.34)], gh=(.045,.37,.48,.625), roof=1.30, gw=(.76,.56), zf=.82, zr=.225, luz='redondo', capo='cowl', asa='bico'),
 'caixote': dict(L=3.95, top=[(0,.92),(.04,.95),(.3,.94),(.62,.92),(.7,.92),(.95,.84),(1,.8)], w=[(0,.80),(.04,.83),(.25,.87),(.5,.84),(.8,.87),(.96,.83),(1,.8)], bot=[(0,.42),(.08,.3),(.2,.22),(.88,.2),(1,.28)], gh=(.03,.13,.5,.655), roof=1.39, gw=(.77,.62), zf=.82, zr=.21, luz='ret', capo='ressalto', asa='teto'),
 'carcara': dict(L=5.1, top=[(0,.98),(.04,1.0),(.38,1.0),(.45,1.0),(.68,.98),(.8,.97),(.95,.92),(1,.86)], w=[(0,.90),(.04,.94),(.22,.98),(.42,.94),(.8,.965),(.96,.93),(1,.88)], bot=[(0,.46),(.1,.36),(.2,.28),(.86,.26),(1,.36)], gh=(.40,.43,.545,.67), roof=1.55, gw=(.82,.66), zf=.82, zr=.21, luz='redondo', capo='blower', asa='', cacamba=True),
 'ronin': dict(L=4.45, top=[(0,.86),(.05,.94),(.22,.95),(.4,.88),(.66,.86),(.8,.82),(.94,.68),(1,.58)], w=[(0,.78),(.06,.89),(.22,.96),(.46,.87),(.8,.935),(.94,.86),(1,.72)], bot=[(0,.42),(.1,.28),(.2,.2),(.85,.18),(.95,.18),(1,.22)], gh=(.10,.35,.47,.68), roof=1.23, gw=(.76,.54), zf=.815, zr=.205, luz='fenda', capo='vent', asa='gt'),
}[NOME]
def curva(k, t):
    i = 0
    while i < len(k)-2 and t > k[i+1][0]: i += 1
    a, b = k[i], k[i+1]; w = b[0]-a[0]; s = min(1, max(0, (t-a[0])/w)); d = lambda p, q: (q[1]-p[1])/(q[0]-p[0])
    m0 = ((d(k[i-1], a)+d(a, b))/2 if i else d(a, b))*w; m1 = ((d(a, b)+d(b, k[i+2]))/2 if i+2 < len(k) else d(a, b))*w
    return (2*s**3-3*s*s+1)*a[1] + (s**3-2*s*s+s)*m0 + (3*s*s-2*s**3)*b[1] + (s**3-s*s)*m1
L = C['L']; Z = lambda t: (t-.5)*L; lerp = lambda a, b, t: a+(b-a)*t; W = lambda t: curva(C['w'], t); TOP = lambda t: curva(C['top'], t); BOT = lambda t: curva(C['bot'], t)
zf, zr, RF, RR, AF, AR = Z(C['zf']), Z(C['zr']), .315, .36, .375, .425; yr = RR + (0 if C.get('cacamba') else .01); yf = RF + .01
t0, t1, t2, t3 = C['gh']; F, B = Z(1), Z(0); wF, wB, yF, yB, bF, bB = W(1), W(0), TOP(1), TOP(0), BOT(1), BOT(0)
def reamostra(p, n): # pontos ao longo da seção, suave
    k = [(i/(len(p)-1), v) for i, v in enumerate(p)]; X = [(a, v[0]) for a, v in k]; Y = [(a, v[1]) for a, v in k]; return [(curva(X, i/n), curva(Y, i/n)) for i in range(n+1)]
N = 18
def secao(t):
    w, y1, y0, z = W(t), TOP(t), BOT(t), Z(t); h = y1-y0
    w += max(0, 1-abs((z-zr)/.60)**2)*.045 + max(0, 1-abs((z-zf)/.54)**2)*.03
    return reamostra([(w*.93,y0),(w*.975,y0+h*.12),(w*.99,y0+h*.35),(w,y0+h*.58),(w*.99,y0+h*.74),(w*.965,y0+h*.87),(w*.90,y1-.014),(w*.79,y1+.002),(w*.5,y1+.02),(w*.22,y1+.03),(0,y1+.032)], N)
inteira = lambda s: s + [(-x, y) for x, y in s[:-1][::-1]]
# --- lataria fechada ---
m = Malha(); NS = 110; n = 2*N+1; vs = []; fs = []
for i in range(NS+1):
    t = i/NS; z = Z(t); q = inteira(secao(t)); w = W(t)
    for x, y in q: vs.append((x, y, z + (.09*(1-(x/w)**2) if i == NS else -.06*(1-(x/w)**2) if i == 0 else .09*(1-(x/w)**2)*max(0, 1-(1-t)*9) - .06*(1-(x/w)**2)*max(0, 1-t*9))))
for i in range(NS):
    for j in range(n-1): a = i*n+j; fs.append((a, a+1, a+n+1, a+n))
    fs.append((i*n+n-1, i*n, (i+1)*n, (i+1)*n+n-1))
for i, s in ((0, 1), (NS, -1)): # tampas em leque por colunas
    for j in range(N): a = i*n; f = (a+j, a+j+1, a+n-2-j, a+n-1-j); fs.append(f if len(set(f)) == 4 else (a+j, a+j+1, a+n-1-j))
m.soma(vs, fs, 'pintura'); corpo = m.objeto('corpo', 32)
def cortador(f): c = Malha(); f(c); return c.objeto('c', 30)
for z, y, r in ((zf, yf, AF), (zr, yr, AR)):
    for s in (-1, 1): corta(corpo, cortador(lambda c: c.torno((s*.86, y, z), [(-.42,.001),(-.42,r),(.42,r),(.42,.001)], 'preto', 48)))
alt = lambda k: lerp(bF, yF, k); altB = lambda k: lerp(bB, yB, k); arco = lambda x: F + .09*(1-(x/wF)**2); arcoB = lambda x: B - .06*(1-(x/wB)**2)
if C['luz'] == 'fenda': corta(corpo, cortador(lambda c: c.caixa((0, alt(.2), F+.02), (wF*.72, (yF-bF)*.17, .13), 'preto', .03)))
else: corta(corpo, cortador(lambda c: c.caixa((0, alt(.56), F+.05), (wF*.92, (yF-bF)*.27, .11), 'preto', .03)))
corta(corpo, cortador(lambda c: c.caixa((0, altB(.62), B-.05), (wB*.9, (yB-bB)*.2, .07), 'preto', .02)))
if C.get('cacamba'): corta(corpo, cortador(lambda c: c.caixa((0, 1.0, Z(.2)), (.76, .36, L*.175), 'preto', .02)))
me = corpo.data # materiais das superfícies cortadas
ip = me.materials.find('preto')
if ip < 0: me.materials.append(material('preto')); ip = len(me.materials)-1
for p in me.polygons:
    c = p.center; x, y, z = c.x, c.z, -c.y; d1, d2 = math.hypot(z-zf, y-yf), math.hypot(z-zr, y-yr)
    if (d1 < AF+.004 or d2 < AR+.004) and abs(x) < 1.02 and y < .95: p.material_index = ip
    if abs(p.normal.z) > .9 and y < .5: p.material_index = ip
b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); b.to_mesh(me); b.free(); suaviza(corpo, 32)
# --- cabine com vidros embutidos ---
def perfil(t):
    if t < t1: return math.sin(max(0, (t-t0)/(t1-t0))*math.pi/2)**(1.05 if t1-t0 > .2 else 1.15)
    return math.sin(max(0, (t3-t)/(t3-t2))*math.pi/2)**1.2 if t > t2 else 1
ja, jb = t1-(t1-t0)*.25, t3-(t3-t2)*.2; jm = lerp(ja, jb, .36); tf = .012
marcas = sorted({t0, t0+.02, ja, jm-.006, jm+.006, t1-.005, t1, t2, t2+.006, jb, t3-.015, t3}); ts = []
for a, c in zip(marcas, marcas[1:]): k = max(1, round((c-a)*90)); ts += [lerp(a, c, i/k) for i in range(k)]
ts.append(t3); K = 20; cab = Malha(); vs, fs, tipo = [], [], []
for t in ts:
    h, base = perfil(t), TOP(t)-.03; y1 = lerp(base+.02, C['roof'], h); mid = 1-.09*abs((t-(t1+t2)/2)/(t3-t0))*2; wb = C['gw'][0]*mid; wt = lerp(wb*.96, C['gw'][1]*mid, h); H = y1-base
    vs += [(x, y, Z(t)) for x, y in inteira(reamostra([(wb,base),(lerp(wb,wt,.14),base+H*.12),(lerp(wb,wt,.42),base+H*.4),(lerp(wb,wt,.72),base+H*.68),(lerp(wb,wt,.92),base+H*.86),(wt*.985,base+H*.945),(wt*.9,base+H*.985),(wt*.7,y1),(wt*.45,y1+.012*h),(wt*.2,y1+.018*h),(0,y1+.02*h)], K))]
n = 2*K+1
for i in range(len(ts)-1):
    for j in range(n-1):
        a = i*n+j; fs.append((a, a+1, a+n+1, a+n)); s = 1-abs(j+.5-K)/K; t = (ts[i]+ts[i+1])/2
        tipo.append(1 if t2+.006 < t < t3-.015 and s > .5 else 2 if t0+.02 < t < t1-.005 and s > .5 else (3 if t < jm else 4)+(2 if j > K else 0) if .1 < s < .4 and ja < t < jb and abs(t-jm) > .006 else 0)
cab.soma(vs, fs, 'pintura'); cabine = cab.objeto('cabine', 40, False); me = cabine.data
for nmat in ('vidro', 'borracha'): me.materials.append(material(nmat))
b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); grupos = {}
for i, k in enumerate(tipo):
    if k: grupos.setdefault(k, []).append(b.faces[i])
for g in grupos.values():
    for f in g: f.material_index = 1
    r = bmesh.ops.inset_region(b, faces=g, thickness=.014, depth=-.007, use_even_offset=True)
    for f in r['faces']: f.material_index = 2
b.to_mesh(me); b.free(); suaviza(cabine, 40)
# --- peças ---
p = Malha()
def farol(x, y, r, z=None):
    z = z or arco(x)-.045; p.torno((x, y, z), [(-.05,r*1.22),(.045,r*1.22),(.055,r*1.12),(.04,r*1.0),(-.01,r*.95)], 'cromo', 28, 'z'); p.torno((x, y, z), [(.018,r),(.034,r*.75),(.044,r*.4),(.047,.001)], 'farol', 24, 'z')
yg, hg = alt(.56), (yF-bF)*.27
if C['luz'] != 'fenda':
    for i in range(-4, 5): p.caixa((0, yg+i*hg*.2, F-.005+.035), (wF*.90, .0045, .02), 'cromo' if NOME != 'caixote' else 'preto', .003, seg=1)
    for i in range(-5, 6): p.caixa((i*wF*.16, yg, F+.0), (.004, hg*.95, .016), 'preto', .002, seg=1)
    p.caixa((0, yg, F+.06), (.055, .022, .01), 'vermelho', .008)
    p.caixa((0, bF+.055, F+.085), (wF*.985,.06,.045), 'cromo', .04, seg=4)
    for s in (-1, 1): p.caixa((s*wF*.97, bF+.06, F-.1), (.03,.055,.2), 'cromo', .028, seg=3); p.caixa((s*.3, bF+.05, F+.13), (.03,.085,.03), 'cromo', .025, seg=3)
    p.caixa((0, bB+.07, B-.1), (wB*.99,.055,.045), 'cromo', .04, seg=4)
    for s in (-1, 1): p.caixa((s*wB*.98, bB+.07, B+.06), (.03,.05,.19), 'cromo', .028, seg=3)
else:
    for i in range(-3, 4): p.caixa((0, alt(.2)+i*.022, F-.03), (wF*.7,.003,.02), 'preto', .001, seg=1)
    p.caixa((0, .17, F-.05), (wF*1.06,.012,.22), 'preto', .01); p.caixa((0, .21, B+.1), (wB*.8,.01,.2), 'preto', .008, rot=(0,.18,0))
    for i in range(-3, 4): p.caixa((i*.17, .24, B+.02), (.006,.06,.16), 'preto', .003)
    for s in (-1, 1): p.caixa((s*.96, .22, .05), (.05,.012,.85), 'preto', .01)
for s in (-1, 1):
    if C['luz'] == 'quad': farol(s*wF*.79, yg, .07); farol(s*wF*.57, yg, .07)
    if C['luz'] == 'redondo': farol(s*wF*.76, yg, .098)
    if C['luz'] == 'ret': p.caixa((s*wF*.74, yg, arco(wF*.74)-.03), (.15,.082,.045), 'cromo', .02); p.caixa((s*wF*.74, yg, arco(wF*.74)+.012), (.132,.064,.012), 'farol', .01)
    if C['luz'] == 'fenda':
        p.caixa((s*wF*.80, alt(.72), F-.055), (.19,.045,.10), 'preto', .03, rot=(s*.42,0,-s*.10)); p.caixa((s*wF*.80, alt(.73), F-.048), (.165,.016,.107), 'farol', .012, rot=(s*.42,0,-s*.10))
    q = altB(.62); tz = lambda x: arcoB(x)+.005
    if NOME == 'trovao':
        for x in (.38,.57,.76): p.caixa((s*wB*x, q, tz(wB*x)), (.068,.062,.022), 'cromo', .012); p.caixa((s*wB*x, q, tz(wB*x)-.012), (.058,.052,.02), 'lanterna', .012)
    elif NOME == 'bravo':
        for x in (.56,.67,.78): p.caixa((s*wB*x, q, tz(wB*x)), (.036,.082,.022), 'cromo', .01); p.caixa((s*wB*x, q, tz(wB*x)-.012), (.028,.073,.02), 'lanterna', .01)
    elif NOME == 'ronin': p.caixa((s*wB*.46, q+.02, tz(wB*.46)), (wB*.42,.02,.02), 'lanterna', .012, rot=(-s*.09,0,0))
    else: p.caixa((s*wB*.72, q, tz(wB*.72)), (.1,.078,.02), 'cromo', .012); p.caixa((s*wB*.72, q, tz(wB*.72)-.012), (.09,.068,.02), 'lanterna', .012)
    my = TOP(t3)+.1; mz = Z(t3)-.28; wb = C['gw'][0]
    p.tubo([(s*wb*.97, my-.06, mz), (s*(wb+.1), my-.01, mz)], .014, 'preto'); p.caixa((s*(wb+.15), my, mz), (.085,.052,.04), 'pintura', .036, seg=4); p.caixa((s*(wb+.15), my, mz-.036), (.072,.04,.006), 'cromo', .005)
    p.caixa((s*(W(.45)+.0), lerp(BOT(.45), TOP(.45), .78), Z(lerp(t1,t3,.28))), (.014,.014,.07), 'cromo', .01) # maçaneta
    x = .44; p.torno((s*x, bB-.045, B+.02), [(-.14,.052),(.6,.052),(.6,.001)], 'cromo', 18, 'z'); p.torno((s*x, bB-.045, B+.02), [(-.14,.052),(-.14,.044),(.0,.044),(.0,.001)], 'preto', 18, 'z')
    p.tubo([(s*.33,.2,zr-.1),(s*.33,.13,B-.3),(s*.33,.11,B-.72)], .017, 'aluminio'); p.torno((s*.33,.085,B-.74), [(-.02,.001),(-.02,.055),(.02,.055),(.02,.001)], 'borracha', 16)
    p.tubo([(s*.33,.3,B+.1),(s*.33,.13,B-.35)], .011, 'aluminio')
p.caixa((0, altB(.62), arcoB(0)+.0), (.2,.062,.006), 'placa', .004)
p.torno((.34, bB+.12, B-.16), [(-.13,.001),(-.13,.06),(-.11,.075),(.11,.075),(.13,.06),(.13,.001)], 'vermelho', 20); p.caixa((.34, bB+.12, B-.07), (.03,.03,.09), 'aluminio')
tc = lerp(t3, 1, .42); hz, ht = Z(tc), TOP(tc)+.03
if C['capo'] == 'blower':
    p.caixa((0, ht+.03, hz), (.21,.05,.34), 'preto', .02)
    for s in (-1, 1):
        p.caixa((s*.21, ht+.05, hz), (.07,.045,.27), 'cromo', .02, rot=(0,0,-s*.5))
        for i in range(4): p.tubo([(s*.24, ht+.07, hz-.2+i*.13), (s*.15, ht+.12, hz-.17+i*.11)], .006, 'vermelho', 6)
    p.caixa((0, ht+.17, hz), (.155,.08,.27), 'aluminio', .05, seg=4)
    for i in range(-5, 6): p.caixa((0, ht+.17, hz+i*.046), (.165,.087,.006), 'aluminio', .004, seg=1)
    p.torno((0, ht+.17, hz+.33), [(-.05,.001),(-.05,.075),(.03,.075),(.03,.001)], 'cromo', 24, 'z'); p.caixa((0, ht+.06, hz+.34), (.07,.13,.018), 'borracha', .015)
    p.caixa((0, ht+.265, hz), (.13,.018,.2), 'aluminio', .008); p.caixa((0, ht+.345, hz+.01), (.185,.065,.2), 'pintura', .04, seg=4); p.caixa((0, ht+.35, hz+.205), (.165,.046,.012), 'preto', .006)
    for x in (-.105, 0, .105): p.torno((x, ht+.35, hz+.222), [(-.006,.001),(-.006,.043),(.004,.043),(.004,.001)], 'vermelho', 20, 'z')
if C['capo'] == 'cowl': p.caixa((0, ht+.035, hz-.12), (.28,.075,.52), 'pintura', .06, rot=(0,.05,0), seg=5); p.caixa((0, ht+.055, hz+.405), (.215,.034,.02), 'preto', .01)
if C['capo'] == 'ressalto': p.caixa((0, ht-.0, hz), (.2,.05,.34), 'pintura', .045, rot=(0,.08,0), seg=5); p.caixa((0, ht+.018, hz+.335), (.14,.018,.02), 'preto', .01)
if C['capo'] == 'vent':
    for s in (-1, 1):
        for i in range(4): p.caixa((s*.36, ht+.012-i*.009, hz-.16+i*.1), (.15,.008,.036), 'preto', .006, rot=(0,-.35,0))
for s in (-1, 1): p.torno((s*.62, TOP(.95)+.022, Z(.95)), [(-.004,.001),(-.004,.022),(.006,.02),(.012,.001)], 'aluminio', 14, 'y')
if C['asa'] == 'bico': p.caixa((0, TOP(.02)+.05, B+.07), (wB*.96,.026,.13), 'pintura', .024, rot=(0,.24,0), seg=4)
if C['asa'] == 'teto': p.caixa((0, C['roof']-.015, Z(t1)-.17), (.6,.02,.17), 'pintura', .018, rot=(0,.10,0), seg=4)
if C['asa'] == 'gt':
    p.caixa((0, 1.3, B+.12), (.86,.014,.15), 'preto', .013, rot=(0,.16,0), seg=4)
    for s in (-1, 1): p.caixa((s*.46, 1.1, B+.17), (.009,.2,.055), 'aluminio', .006, rot=(0,-.1,0)); p.caixa((s*.865, 1.28, B+.12), (.006,.09,.18), 'preto', .005)
if C.get('cacamba'):
    for i in range(-5, 6): p.caixa((i*.13, .655, Z(.2)), (.035,.008,L*.172), 'pintura', .006, seg=1)
    p.torno((0, .8, Z(.1)), [(-.42,.001),(-.42,.12),(-.40,.14),(.40,.14),(.42,.12),(.42,.001)], 'aluminio', 24)
# interior, gaiola e piloto
yb = TOP(.45); R_ = C['roof']; zA, zB = Z(lerp(t2, t3, .3)), Z(lerp(t0, t1, .8)); wt = C['gw'][1]
p.caixa((0, yb-.03, Z((t0+t3)/2)), (C['gw'][0]*.9,.012,(Z(t3)-Z(t0))*.46), 'preto', .004); p.caixa((0, yb+.045, Z(t3)-.34), (C['gw'][0]*.84,.06,.13), 'banco', .05, seg=3)
for s in (-1, 1):
    p.tubo([(s*C['gw'][0]*.80, yb-.02, zB), (s*wt*.86, R_-.1, zB), (s*wt*.86, R_-.075, zB+.1), (s*wt*.84, R_-.07, zA-.1), (s*wt*.95, R_-.15, zA+.05), (s*C['gw'][0]*.84, yb, Z(t3)-.3)], .019, 'aluminio')
    p.caixa((s*.36, yb+.1, Z(jm)-.02), (.19,.21,.055), 'banco', .05, rot=(0,-.2,0), seg=4)
p.tubo([(-wt*.86, R_-.09, zB), (wt*.86, R_-.09, zB)], .019, 'aluminio'); p.tubo([(-wt*.86, R_-.1, zB), (C['gw'][0]*.7, yb, zB)], .016, 'aluminio')
dz = Z(jm)+.13; dy = yb; p.caixa((.36, dy+.05, dz), (.2,.17,.11), 'macacao', .09, seg=4)
p.torno((.36, min(dy+.285, R_-.17), dz+.03), [(-.13,.001),(-.125,.06),(-.08,.105),(0,.125),(.07,.108),(.115,.06),(.125,.001)], 'capacete', 24, 'y'); p.caixa((.36, min(dy+.285, R_-.17)+.005, dz+.1), (.095,.038,.06), 'vidro', .03, seg=3)
for s in (-1, 1): p.tubo([(.36+s*.19, dy+.13, dz+.02), (.36+s*.21, dy+.0, dz+.18), (.36+s*.12, dy+.08, dz+.36)], [.055,.046,.036], 'macacao')
p.torno((.36, dy+.09, dz+.38), [(-.012,.14),(0,.152),(.012,.14),(0,.13),(-.012,.14)], 'preto', 24, 'z', Matrix.Rotation(.35, 3, 'X'))
pecas = p.objeto('pecas', 40, False)
ativa(corpo, cabine, pecas); bpy.ops.object.join(); corpo.name = 'corpo'
# --- rodas (x positivo = lado de fora) ---
def roda(nome, R, w, raios):
    q = Malha(); r = R*.62
    q.torno((0,0,0), [(-w*.8,r*.98),(-w*.95,R*.70),(-w,R*.82),(-w*.95,R*.93),(-w*.78,R*.985),(-w*.5,R),(w*.5,R),(w*.78,R*.985),(w*.95,R*.93),(w*.965,R*.865),(w*.985,R*.855),(w,R*.82),(w*.95,R*.70),(w*.8,r*.98)], 'borracha', 56)
    q.torno((0,0,0), [(w*.8,r*.97),(w*.94,r*1.04),(w*.97,r*1.0),(w*.93,r*.93),(w*.5,r*.90),(-w*.85,r*.90),(-w*.85,r*1.0)], 'cromo', 48)
    q.torno((0,0,0), [(w*.05,.03),(w*.05,r*.78),(-w*.15,r*.78),(-w*.15,.03)], 'freio', 32); q.caixa((-w*.05, r*.55, r*.3), (w*.28+.02, r*.26, r*.17), 'vermelho', .015)
    for i in range(raios):
        a = i/raios*math.tau
        for d in (-.13, .13): b_ = a+d; q.caixa((w*.58, math.cos(b_)*r*.56, math.sin(b_)*r*.56), (.014, r*.40, r*.055), 'cromo', .012, rot=(0,b_,0), seg=2)
        q.torno((w*.72, math.cos(a+.63)*r*.19, math.sin(a+.63)*r*.19), [(-.02,.011),(.012,.011),(.014,.001)], 'aluminio', 6)
    q.torno((0,0,0), [(w*.35,r*.30),(w*.62,r*.30),(w*.72,r*.26),(w*.74,r*.12),(w*.84,r*.11),(w*.87,.001)], 'cromo', 28); q.torno((0,0,0), [(-w*.5,r*.9),(-w*.5,.01)], 'preto', 24)
    return q.objeto(nome, 35, False)
rf, rr = roda('roda_d', RF, .10, 5), roda('roda_t', RR, .165, 5)
xF, xR = W(C['zf'])-.085, W(C['zr'])-.13; oclusao([rf, rr], .12, 32, False); rf.location = (9,0,0); rr.location = (12,0,0); oclusao([corpo], .45, 64)
rf.location = rr.location = (0,0,0); corpo['medidas'] = [zf, zr, RF, RR, xF, xR, F, B, yg if C['luz'] != 'fenda' else alt(.73), altB(.62), Z(t0), Z(t1), Z(t2), Z(t3), wF, wB, L]
import json; json.dump(dict(zip('zf zr RF RR xF xR F B yFarol yLant g0 g1 g2 g3 wF wB L'.split(), list(corpo['medidas']))), open(f'{SAI}/{NOME}.json', 'w')); exporta(f'{SAI}/{NOME}.glb', [corpo, rf, rr])
for o, x, y, z in ((rf, xF, RF, zf), (rr, xR, RR, zr)):
    for s in (-1, 1): d = o.copy(); bpy.context.collection.objects.link(d); d.location = P((s*x, y, z)); d.rotation_euler = (0, 0, 0 if s > 0 else math.pi)
rf.hide_render = rr.hide_render = True; bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; g.data.materials.append(material('concreto'))
foto(f'{SAI}/{NOME}_f.png', (3.9,1.3,5.6), (0,.6,.1), 48, hdr=HDR); foto(f'{SAI}/{NOME}_t.png', (-3.8,1.5,-5.6), (0,.6,-.1), 48)

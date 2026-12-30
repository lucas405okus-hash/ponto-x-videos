# Luvas e mangas: mão do corpo livre (MPFB, CC0) levada para o esqueleto original, mais mangas e proteções por código.
# python3 bracos.py original.glb mao.npz pasta
import sys, os, json, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from malha import *
b = open(sys.argv[1], "rb").read(); l = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + l]); B = b[28 + l:]; S = J["skins"][0]; a = J["accessors"][S["inverseBindMatrices"]]; v_ = J["bufferViews"][a["bufferView"]]
IB = np.frombuffer(B, np.float32, a["count"] * 16, v_.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 4, 4).transpose(0, 2, 1); NOMES = [J["nodes"][i]["name"] for i in S["joints"]]
C = {n: np.linalg.inv(m)[:3, 3] for n, m in zip(NOMES, IB)}; Y = {n: np.linalg.inv(m)[:3, 1] for n, m in zip(NOMES, IB)}; IX = {n: i for i, n in enumerate(NOMES)}
un = lambda x: x / (np.linalg.norm(x) + 1e-12)
def minrot(a, b):
    v, c = np.cross(a, b), a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
d = np.load(sys.argv[2]); O = [str(x)[:-2] for x in d["ossos"]]; H = {n: d["cab"][i].astype(float) for i, n in enumerate(O)}; T = {n: d["cau"][i].astype(float) for i, n in enumerate(O)}; hv, hf, hw = d["v"].astype(float), d["f"], d["w"].astype(float)
DE = {"index": "index", "middle": "middle", "ring": "ring", "pinky": "pink"}; FIM = {"index": .066, "middle": .070, "ring": .066, "pinky": .056}
# palma: afim ajustada nos nós dos dedos, no punho e na espessura
def quadro(f, l): f = un(f); l = un(l - f * (l @ f)); return np.array([f, l, np.cross(f, l)]).T
Qh = quadro(H["middle_01"] - H["hand"], H["index_01"] - H["pinky_01"]); Qt = quadro(C["middle1.R"] - C["hand.R"], C["index1.R"] - C["pink1.R"]); Rm = Qt @ Qh.T
pares = [(H["hand"], C["hand.R"])] + [(H[k + "_01"], C[v + "1.R"]) for k, v in DE.items()]; pares += [(a + Qh[:, 2] * .02, b + Qt[:, 2] * .0215) for a, b in list(pares)]; pares += [(H["hand"] + Qh[:, 1] * .03, C["hand.R"] + Qt[:, 1] * .031)]
A = np.array([np.r_[a, 1] for a, _ in pares]); M, *_ = np.linalg.lstsq(A, np.array([b for _, b in pares]), rcond=None); palma = lambda p: np.c_[p, np.ones(len(p))] @ M
def seg(ha, hb, ta, tb, esp):
    x, y = un(hb - ha), un(tb - ta); R = minrot(Rm @ x, y) @ Rm; k = np.linalg.norm(tb - ta) / np.linalg.norm(hb - ha)
    return lambda p: ((p - ha) * esp + np.outer((p - ha) @ x, x) * (k - esp)) @ R.T + ta
F, alvo = {"hand": palma}, {"hand": "hand.R", "lowerarm": "lower_arm.R"}
for k, v in DE.items():
    ta, tb = C[v + "1.R"], C[v + "2.R"]; dr = un(Y[v + "2.R"]); tc = tb + dr * FIM[k] * .52; td = tb + dr * FIM[k]; E = 1.27 if k != "pinky" else 1.32
    for i, (a_, b_, c_, e_) in enumerate(((H[k + "_01"], H[k + "_02"], ta, tb), (H[k + "_02"], H[k + "_03"], tb, tc), (H[k + "_03"], T[k + "_03"], tc, td))): F[f"{k}_0{i + 1}"] = seg(a_, b_, c_, e_, E); alvo[f"{k}_0{i + 1}"] = v + ("1.R" if i == 0 else "2.R")
cm = palma(H["thumb_01"][None])[0]; ta, tb = C["thumb1.R"], C["thumb2.R"]; td = tb + un(Y["thumb2.R"]) * .040
F["thumb_01"] = seg(H["thumb_01"], H["thumb_02"], cm, ta, 1.05); F["thumb_02"] = seg(H["thumb_02"], H["thumb_03"], ta, tb, 1.20); F["thumb_03"] = seg(H["thumb_03"], T["thumb_03"], tb, td, 1.20); alvo.update(thumb_01="hand.R", thumb_02="thumb1.R", thumb_03="thumb2.R")
F["lowerarm"] = seg(H["lowerarm"], H["hand"], C["hand.R"] - V(np.linalg.norm(H["hand"] - H["lowerarm"]) * 1.05, 0, 0), C["hand.R"], 1.08)
W = hw / hw.sum(1)[:, None]; p = sum(W[:, i:i + 1] * F[n](hv) for i, n in enumerate(O))
# borda do pano: corta no punho da luva e alisa (couro grosso não mostra unha nem tendão)
n = len(p); fica = p[hf][:, :, 0].min(1) > .925; hf = hf[fica]; viz = [set() for _ in range(n)]
for q in hf:
    for i in range(4): viz[q[i]] |= {q[i - 1], q[(i + 1) % 4]}
def lapl(x, k, f=.5, peso=None):
    I = np.concatenate([np.full(len(z), i) for i, z in enumerate(viz)]).astype(int); K = np.concatenate([np.array(sorted(z), int) for z in viz]).astype(int); g = np.maximum(np.bincount(I, minlength=n), 1)[:, None]
    for _ in range(k): m = np.zeros_like(x); np.add.at(m, I, x[K]); u = m / g; u[[not z for z in viz]] = x[[not z for z in viz]]; q = f if peso is None else f * peso[:, None]; x = x * (1 - q) + u * q
    return x
def norma(p, f):
    t = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); c = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); s = np.zeros_like(p)
    for i in range(3): np.add.at(s, t[:, i], c)
    return s / (np.linalg.norm(s, axis=1)[:, None] + 1e-12)
usados = np.unique(hf); cen = p[usados].mean(0); nn = norma(p, hf)
if ((p[usados] - cen) * nn[usados]).sum() < 0: hf = hf[:, ::-1]; nn = -nn
q = lapl(p, 5, .5); q = lapl(q, 5, -.52); nn = lapl(norma(q, hf), 3); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; p = q + nn * .0026
Wt = np.zeros((n, len(NOMES)))
for i, o in enumerate(O): Wt[:, IX[alvo[o]]] += W[:, i]
Wt = lapl(Wt, 2); t = np.clip((p[:, 0] - .950) / .060, 0, 1); t = t * t * (3 - 2 * t); perto = p[:, 0] < 1.02; s_ = Wt[:, IX["hand.R"]] + Wt[:, IX["lower_arm.R"]]; Wt[perto, IX["hand.R"]] = (s_ * t)[perto]; Wt[perto, IX["lower_arm.R"]] = (s_ * (1 - t))[perto]; Wt /= Wt.sum(1)[:, None]
# material por região: palma e polpa em couro, dorso em tecido técnico
dor = nn @ Qt[:, 2]; fx = p[hf].mean(1); fd = dor[hf].mean(1); mat = np.where(fd > .10, TECIDO, COURO); mat[fx[:, 0] < .972] = COURO
R = []   # (peça, função de peso)
class Mao(Peca): pass
def tri(f): return np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
R.append((Peca(p, tri(hf), COURO, 180), Wt))
NV = nn
def rigido(*ossos):
    w = np.zeros(len(NOMES))
    for k, x in ossos: w[IX[k]] = x
    return w
def por_perto(o):   # segue a luva mais próxima
    d2 = ((o.v[:, None] - p[None, usados]) ** 2).sum(2); i = np.argsort(d2, 1)[:, :4]; k = 1 / (np.take_along_axis(d2, i, 1) + 1e-6); k /= k.sum(1)[:, None]; return (Wt[usados][i] * k[:, :, None]).sum(1)
# ponto da superfície do dorso: joga de fora para dentro
from numpy.linalg import norm
TR = p[tri(hf)]
def raio(o, dr):
    e1, e2 = TR[:, 1] - TR[:, 0], TR[:, 2] - TR[:, 0]; h = np.cross(dr, e2); a = (e1 * h).sum(1); a = np.where(np.abs(a) < 1e-14, 1e-14, a); s = o - TR[:, 0]; u = (s * h).sum(1) / a; q = np.cross(s, e1); v = (q @ dr) / a; t = (e2 * q).sum(1) / a; ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0)
    return t[ok].min() if ok.any() else None
def placa(c, eu, ev, tu, tv, esp, mat, nu=9, nv=7, bojo=.0, pot=4, base=.0004, liso=50):
    """Placa moldada sobre a luva: grade (u,v) assentada por raios, com borda chanfrada."""
    nz = un(np.cross(eu, ev)); nz = nz if nz @ Qt[:, 2] > 0 else -nz; G = np.zeros((nu, nv, 3)); K = np.zeros((nu, nv)); us, vs = np.linspace(-1, 1, nu), np.linspace(-1, 1, nv); Z = np.full((nu, nv), np.nan)
    for i, u in enumerate(us):
        for j, v in enumerate(vs):
            r = (abs(u) ** pot + abs(v) ** pot) ** (1 / pot); f = max(abs(u), abs(v)) / r if r > 0 else 1; G[i, j] = c + eu * u * f * tu + ev * v * f * tv; t = raio(G[i, j] + nz * .08, -nz); Z[i, j] = .08 - t if t else np.nan; K[i, j] = max(abs(u), abs(v))
    md = np.nanmedian(Z); Z = np.where(np.isnan(Z) | (Z < md - .012), md - .010, Z)
    for _ in range(3): Z[1:-1, 1:-1] = Z[1:-1, 1:-1] * .5 + (Z[:-2, 1:-1] + Z[2:, 1:-1] + Z[1:-1, :-2] + Z[1:-1, 2:]) * .125
    topo = G + nz * (Z + base + esp * np.where(K > .99, .25, 1) + bojo * (1 - K ** 2))[:, :, None]; borda = [(i, 0) for i in range(nu)] + [(nu - 1, j) for j in range(1, nv)] + [(i, nv - 1) for i in range(nu - 2, -1, -1)] + [(0, j) for j in range(nv - 2, 0, -1)]
    v = list(topo.reshape(-1, 3)); T_ = [t for i in range(nu - 1) for j in range(nv - 1) for t in ((i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1), (i * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1))]; k = len(v); v += [topo[i, j] - nz * (esp * .25 + .003) for i, j in borda]; m = len(borda)
    for q in range(m): a0, a1 = borda[q][0] * nv + borda[q][1], borda[(q + 1) % m][0] * nv + borda[(q + 1) % m][1]; T_ += [(a0, k + q, k + (q + 1) % m), (a0, k + (q + 1) % m, a1)]
    o = Peca(v, T_, mat, liso); nt = np.cross(o.v[o.t[:, 1]] - o.v[o.t[:, 0]], o.v[o.t[:, 2]] - o.v[o.t[:, 0]]).sum(0)
    if nt @ nz < 0: o.t = o.t[:, ::-1]
    return o
def soma(o, w=None): R.append((o, np.tile(w, (len(o.v), 1)) if w is not None and w.ndim == 1 else (w if w is not None else por_perto(o)))); return o
fu, la, do = Qt[:, 0], Qt[:, 1], Qt[:, 2]
# protetor dos nós: concha única larga, com quatro ressaltos, e tira laranja
jn = {k: C[v + "1.R"] for k, v in DE.items()}; meio = (jn["index"] + jn["pinky"]) / 2; lk = un(jn["index"] - jn["pinky"])
for k in DE:
    v = DE[k]; e = un(C[v + "2.R"] - C[v + "1.R"]); g_ = un(lk - e * (lk @ e)); r = .0116 if k != "pinky" else .0104
    soma(placa(jn[k] + e * .002, e, g_, .0165, r, .0036, PLACA, 7, 7, .0042, 3.0), rigido((v + "1.R", .45), ("hand.R", .55)))
    soma(placa(jn[k] + e * .037, e, g_, .0125, r * .80, .0020, PLACA, 7, 5, .0014, 3.2), rigido((v + "1.R", 1)))
    e2 = un(Y[v + "2.R"]); g2 = un(lk - e2 * (lk @ e2)); soma(placa(C[v + "2.R"] + e2 * .017, e2, g2, .0100, r * .74, .0016, COURO, 5, 5, .0010, 3.2), rigido((v + "2.R", 1)))
soma(placa(C["hand.R"] + fu * .066 + la * .002, fu, la, .0215, .0260, .0022, PLACA, 7, 9, .0012, 5), rigido(("hand.R", 1)))
soma(placa(C["hand.R"] + fu * .066 + la * .002, fu, la, .0032, .0190, .0042, LARANJA, 3, 9, .0004, 6), rigido(("hand.R", 1)))
e = un(C["thumb2.R"] - C["thumb1.R"])
# punho da luva: faixa com fecho; seção medida na própria malha
def secao(x, k=36):
    q = p[usados]; s = q[np.abs(q[:, 0] - x) < .012]; c = (s[:, 1:].min(0) + s[:, 1:].max(0)) / 2; A_ = np.linspace(0, 2 * np.pi, k, endpoint=False); an = np.arctan2(s[:, 2] - c[1], s[:, 1] - c[0]); rr = np.hypot(*(s[:, 1:] - c).T); o = np.argsort(an); return c, A_, np.interp(A_, an[o] % (2 * np.pi) if False else np.sort(an % (2 * np.pi)), rr[np.argsort(an % (2 * np.pi))], period=2 * np.pi)
def faixa(x0, x1, folga, esp, mat, k=36, q=.0012):
    c, A_, r = secao((x0 + x1) / 2, k)
    for _ in range(3): r = r * .5 + (np.roll(r, 1) + np.roll(r, -1)) * .25
    an = [np.c_[np.full(k, x), c[0] + np.cos(A_) * (r + f), c[1] + np.sin(A_) * (r + f)] for x, f in ((x0, folga - .002), (x0, folga + esp - q), (x0 + q, folga + esp), (x1 - q, folga + esp), (x1, folga + esp - q), (x1, folga - .002))]
    return orienta(Peca(*costura(an), mat, 45))
pw = lambda o: (lambda t: np.array([rigido(("hand.R", a), ("lower_arm.R", 1 - a)) for a in t * t * (3 - 2 * t)]))(np.clip((o.v[:, 0] - .950) / .060, 0, 1))
for x0, x1, fo, es, m in ((.926, .934, .0014, .0030, COURO), (.950, .9655, .0004, .0030, COURO), (.9675, .990, .0004, .0036, POLIM), (.9772, .9805, .0036, .0008, LARANJA)):
    o = faixa(x0, x1, fo, es, m); soma(o, pw(o))
o = placa(V(.979, C["hand.R"][1] + .004, C["hand.R"][2]), fu, la, .0095, .0125, .0042, PLACA, 5, 7, .0006, 6); soma(o, pw(o))
# manga: tubo com dobras, mais folgada que a luva
def suave(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
rng = np.random.default_rng(7); ND = [(rng.uniform(-1, 1), rng.uniform(0, 6.28), rng.integers(1, 4), rng.uniform(.75, 1.3)) for _ in range(7)]
def manga(nx, na, x0=.30, x1=.952, fora=0.):
    xs = x0 + (x1 - x0) * np.linspace(0, 1, nx) ** .85; an = []; A_ = np.linspace(0, 2 * np.pi, na, endpoint=False); cp, _, rp = secao(.95, na)
    for x in xs:
        u = (x - .683) / .303; c = np.array([np.interp(x, [.36, .683, .986], [.033, .006, cp[0] - .000]), np.interp(x, [.36, .683, .986], [.2, .2, cp[1]])]); r = np.interp(x, [.30, .42, .60, .683, .76, .86, .94, .952], [.072, .070, .062, .0600, .0590, .0510, .0425, .0415])
        el = 1 + .07 * np.cos(2 * A_); dob = np.zeros(na)
        for i, (a0, f, k, e_) in enumerate(ND):   # dobras oblíquas
            fz = x * 88 * e_ + k * np.sin(A_ + f) * 1.6 + f; dob += (1 - np.abs(np.sin(fz * .5))) ** 2.2 * (.5 + .5 * np.sin(A_ * k + f * 2)) * .42
        amp = .0024 + .0040 * np.exp(-((x - .683) / .07) ** 2) + .0034 * np.exp(-((x - .905) / .035) ** 2); amp *= 1 - suave(x, .930, .940)
        an.append(np.c_[np.full(na, x), c[0] + np.cos(A_) * (r * el + dob * amp - amp * .8 + fora), c[1] + np.sin(A_) * (r * el + dob * amp - amp * .8 + fora)])
    return an
an = manga(54, 28); c = an[-1].mean(0)   # barra virada para dentro
an += [np.r_[[c]] + (an[-1] - c) * V(1, .95, .95) + V(.0022, 0, 0), np.r_[[c]] + (an[-1] - c) * V(1, .80, .80) + V(-.012, 0, 0)]; vm, tm = costura(an); mg = orienta(Peca(vm, tm, TECIDO, 180))
def pb(o):
    x = o.v[:, 0]; a_ = suave(x, .625, .745); W_ = np.zeros((len(x), len(NOMES))); W_[:, IX["lower_arm.R"]] = a_; W_[:, IX["upper_arm.R"]] = 1 - a_; return W_
soma(mg, pb(mg))
# barra com costura e tira de ajuste
def cinta(x0, x1, alto, mat, na=30, q=.0010):
    base = lambda x: manga(2, na, x - .0005, x + .0005 if x < .951 else .952)[0]; an = []
    for x, f in ((x0, -.004), (x0, alto - q), (x0 + q, alto), (x1 - q, alto), (x1, alto - q), (x1, -.004)):
        s = base(x); c = s.mean(0); u = s - c; L = norm(u, axis=1)[:, None]
        L2 = np.maximum(L[:, 0], (np.roll(L[:, 0], 1) + np.roll(L[:, 0], -1)) / 2); an.append(c + u / L * (L2 + f)[:, None])
    return orienta(Peca(*costura(an), mat, 45))
for x0, x1, al, m in ((.934, .950, .0016, TECIDO), (.852, .872, .0030, POLIM)): o = cinta(x0, x1, al, m); soma(o, pb(o))
esq = []   # só no braço esquerdo: aparelho de pulso
def poe_no_dorso(o, x, alt): c = V(x, np.interp(x, [.683, .986], [.006, .002]), np.interp(x, [.683, .986], [.2, .2])); return o.mv(*(c + V(0, 0, alt)))
for o in [prisma([(-.024, -.018), (.024, -.018), (.024, .018), (-.024, .018)], 0, .011, PLACA, .0025, .005, eixo="z", n=2), prisma([(-.0185, -.0125), (.0185, -.0125), (.0185, .0125), (-.0185, .0125)], .0105, .0118, LENTE, .0004, .002, eixo="z", n=2, seg=1), prisma([(-.0165, -.0105), (.004, -.0105), (.004, -.0080), (-.0165, -.0080)], .0116, .0122, LARANJA, .0002, eixo="z", seg=1), prisma([(-.0165, -.0055), (.012, -.0055), (.012, -.0040), (-.0165, -.0040)], .0116, .0122, PONTO, .0002, eixo="z", seg=1)]:
    o = poe_no_dorso(o, .862, .048); esq.append((o, pb(o)))
def monta(lst, espelho):
    v, nr, m, g, j, w, mk = [], [], [], [], [], [], []
    for i, (o, W_) in enumerate(lst):
        o = Peca(o.v, o.t, o.mat, o.liso); a, b_, c = (o.v[o.t[:, k]] for k in range(3)); ok = norm(np.cross(b_ - a, c - a), axis=1) > 1e-11; o.t = o.t[ok]
        if o.liso >= 180 and len(o.v) == n: N = NV[o.t]
        else: N = normais(o)
        X = o.v[o.t]; ix = np.argsort(-W_, 1)[:, :4]; ww = np.take_along_axis(W_, ix, 1); ww /= ww.sum(1)[:, None]; jj = ix[o.t]; ww = ww[o.t]; fz = MK[o.t] if o.liso >= 180 and len(o.v) == n else np.full(o.t.shape, 9.)
        if espelho: X, N = X * V(-1, 1, 1), N * V(-1, 1, 1); X, N, jj, ww, fz = (z[:, ::-1] for z in (X, N, jj, ww, fz)); jj = MAPA[jj]
        v.append(X); nr.append(N); m += [o.mat] * len(o.t); g += [i] * len(o.t); j.append(jj); w.append(ww); mk.append(fz)
    return dict(v=np.concatenate(v).astype(np.float32), n=np.concatenate(nr).astype(np.float32), m=np.array(m, np.uint8), g=np.array(g, np.int32), j=np.concatenate(j).astype(np.uint8), w=np.concatenate(w).astype(np.float32), mk=np.concatenate(mk).astype(np.float32))
MAPA = np.array([IX.get(x[:-2] + (".L" if x.endswith(".R") else ".R"), i) if x[-2:] in (".R", ".L") else i for i, x in enumerate(NOMES)])
# primeiro o direito (n1 triângulos), depois o esquerdo espelhado com os cantos invertidos, por fim o aparelho
MK = lapl((NV @ Qt[:, 2])[:, None], 3)[:, 0] - .14; MK = np.minimum(MK, (p[:, 0] - .992) / .02)   # >0: dorso de tecido; <0: couro
NV = lapl(norma(p, hf), 1); NV /= norm(NV, axis=1)[:, None] + 1e-9
D, E_, X_ = monta(R, False), monta(R, True), monta(esq, True); fim = {k: np.concatenate([D[k], E_[k], X_[k]]) for k in D}; fim["g"] = np.concatenate([D["g"], E_["g"] + 1000, X_["g"] + 2000]); fim["n1"] = np.array(len(D["v"]))
np.savez_compressed(sys.argv[3] + "/fps_arms_extended.npz", **fim); print("bracos", len(fim["v"]), "tri; mao", int(sum(len(o.t) for o, _ in R[:1])))

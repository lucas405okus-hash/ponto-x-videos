# Modelagem por código só com numpy: prismas com quina dupla, tornos, perfis costurados e normais ponderadas.
# Eixos da arma: x direita, y cima, -z cano. Perfis laterais são listas de (z, y).
import numpy as np
METAL, POLIDO, POLIM, GRIP, LARANJA, FUNDO, LATAO, LENTE, PONTO, POLIM2, COURO, TECIDO, PLACA = range(13)
def V(*a): return np.array(a, float)
def area2(p): x, y = p[:, 0], p[:, 1]; return float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
def ccw(p): p = np.asarray(p, float); return p if area2(p) > 0 else p[::-1]
def arredonda(p, r, n=3):
    """Arredonda as quinas de um polígono. Cada ponto pode trazer o próprio raio: (a, b, raio)."""
    q = [(np.array(a[:2], float), a[2] if len(a) > 2 else r) for a in p]; s = []
    for i, (c, k) in enumerate(q):
        a, b = q[i - 1][0], q[(i + 1) % len(q)][0]; u, w = a - c, b - c; lu, lw = np.linalg.norm(u), np.linalg.norm(w)
        if k <= 0 or lu < 1e-9 or lw < 1e-9: s.append(c); continue
        u, w = u / lu, w / lw; ang = np.arccos(np.clip(u @ w, -1, 1))
        if ang > 3.05: s.append(c); continue
        d = min(k / np.tan(ang / 2), lu * .48, lw * .48); m = n if ang < 2.6 else max(n - 1, 1)
        for t in np.linspace(0, 1, m + 1): s.append((1 - t) ** 2 * (c + u * d) + 2 * t * (1 - t) * c + t * t * (c + w * d))
    return np.array(s)
def recua(p, d):
    """Desloca o contorno para dentro do material (contorno anti-horário)."""
    a = p - np.roll(p, 1, 0); b = np.roll(p, -1, 0) - p
    a /= np.linalg.norm(a, axis=1)[:, None] + 1e-12; b /= np.linalg.norm(b, axis=1)[:, None] + 1e-12
    na, nb = np.c_[-a[:, 1], a[:, 0]], np.c_[-b[:, 1], b[:, 0]]; m = na + nb; k = 1 + (na * nb).sum(1)
    return p + m / np.maximum(k, .35)[:, None] * d
def orelhas(p):
    ix = list(range(len(p))); T = []
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(ix) > 3:
        melhor = None
        for k in range(len(ix)):
            i, j, l = ix[k - 1], ix[k], ix[(k + 1) % len(ix)]; a, b, c = p[i], p[j], p[l]; ar = cr(a, b, c)
            if ar <= 1e-14: continue
            q = p[[m for m in ix if m not in (i, j, l)]]
            if len(q):
                f = (cr(a, b, q.T) > 1e-13) & (cr(b, c, q.T) > 1e-13) & (cr(c, a, q.T) > 1e-13)
                if f.any(): continue
            q_ = ar / (np.linalg.norm(a - b) ** 2 + np.linalg.norm(c - b) ** 2 + np.linalg.norm(a - c) ** 2)
            if melhor is None or q_ > melhor[0]: melhor = (q_, k, (i, j, l))
            if q_ > .2: break
        if melhor is None:   # sobra sem área
            ix.pop(min(range(len(ix)), key=lambda k: abs(cr(p[ix[k - 1]], p[ix[k]], p[ix[(k + 1) % len(ix)]])))); continue
        T.append(melhor[2]); ix.pop(melhor[1])
    return T + [tuple(ix)]
def ponte(p, furos):
    """Liga os furos ao contorno; devolve índices no conjunto de todos os pontos."""
    todos = [p] + furos; ini = np.cumsum([0] + [len(x) for x in todos]); P = np.concatenate(todos); ix = list(range(len(p)))
    for h, k in sorted(((h, k) for k, h in enumerate(furos)), key=lambda t: -t[0][:, 0].max()):
        hi = [ini[k + 1] + i for i in range(len(h))]; m = max(hi, key=lambda i: P[i, 0])
        def cruza(a, b):
            for lst in [ix] + [[ini[q + 1] + i for i in range(len(f))] for q, f in enumerate(furos)]:
                for u, w in zip(lst, lst[1:] + lst[:1]):
                    if len({a, b, u, w}) < 4: continue
                    A, B, C, D = P[a], P[b], P[u], P[w]; c = lambda x, y, z: (y[0] - x[0]) * (z[1] - x[1]) - (y[1] - x[1]) * (z[0] - x[0])
                    if c(A, B, C) * c(A, B, D) < 0 and c(C, D, A) * c(C, D, B) < 0: return True
            return False
        for e in sorted(range(len(ix)), key=lambda e: np.linalg.norm(P[ix[e]] - P[m])):
            if not cruza(ix[e], m): break
        s = hi.index(m); ix = ix[:e + 1] + hi[s:] + hi[:s + 1] + ix[e:]
    return P, ix
class Peca:
    def __init__(s, v, t, mat, liso=42): s.v = np.asarray(v, float).reshape(-1, 3); s.t = np.asarray(t, int).reshape(-1, 3); s.mat = mat; s.liso = liso; s.ammo = False; s.alto = False
    def mv(s, x=0, y=0, z=0): s.v = s.v + V(x, y, z); return s
    def gira(s, eixo, graus, c=(0, 0, 0)):
        a = np.radians(graus); k, l = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[eixo]; v = s.v - V(*c); w = v.copy()
        w[:, k] = v[:, k] * np.cos(a) - v[:, l] * np.sin(a); w[:, l] = v[:, k] * np.sin(a) + v[:, l] * np.cos(a); s.v = w + V(*c); return s
    def esp(s): v = s.v * V(-1, 1, 1); p = Peca(v, s.t[:, ::-1], s.mat, s.liso); p.ammo, p.alto = s.ammo, s.alto; return p
    def deforma(s, f): s.v = f(s.v.copy()); return s
    def cop(s): p = Peca(s.v.copy(), s.t.copy(), s.mat, s.liso); p.ammo, p.alto = s.ammo, s.alto; return p
def costura(aneis, fecha=True):
    """Liga anéis (m, n, 3) em sequência."""
    m, n = len(aneis), len(aneis[0]); T = []
    for i in range(m - 1):
        for j in range(n if fecha else n - 1):
            a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n; T += [(a, b, d), (a, d, c)]
    return np.concatenate(aneis), T
def prisma(p, a0, a1, mat, q=.0015, r=0, furos=(), eixo="x", n=3, seg=2, liso=42):
    """Polígono extrudado de a0 a a1 com quina arredondada. eixo x: pontos (z,y); z: (x,y); y: (x,z)."""
    p = ccw(arredonda(p, r, n)); fs = [ccw(arredonda(f, 0 if len(f) > 9 else r, n))[::-1] for f in furos]; q = min(q, abs(a1 - a0) * .45); A0, A1 = min(a0, a1), max(a0, a1)
    if q > 0:
        k = np.linspace(0, np.pi / 2, seg + 1); cam = [(A0 + q * (1 - np.sin(t)), q * (1 - np.cos(t)) if seg > 1 else q * (t > 1)) for t in k]
        cam = [(A0 + q * (1 - np.cos(t)), q * (1 - np.sin(t))) for t in k]; cam = cam + [(A0 + A1 - a, d) for a, d in cam[::-1]]
    else: cam = [(A0, 0), (A1, 0)]
    vs, T, base = [], [], 0; dim = lambda c, a: np.c_[np.full(len(c), a), c[:, 1], c[:, 0]] if eixo == "x" else (np.c_[c, np.full(len(c), a)] if eixo == "z" else np.c_[c[:, 0], np.full(len(c), a), c[:, 1]])
    for c in [p] + fs:
        v, t = costura([dim(recua(c, d) if d > 0 else c, a) for a, d in cam]); vs.append(v); T += [tuple(np.array(x) + base) for x in t]; base += len(v)
    P, ix = ponte(recua(p, cam[0][1]) if q else p, [recua(f, cam[0][1]) if q else f for f in fs]); tam = [len(p)] + [len(f) for f in fs]; mapa0, mapa1, b = [], [], 0
    for l in tam: mapa0 += list(range(b, b + l)); mapa1 += list(range(b + (len(cam) - 1) * l, b + len(cam) * l)); b += len(cam) * l
    for a, b_, c in orelhas(P[ix]): i, j, k = ix[a], ix[b_], ix[c]; T += [(mapa1[i], mapa1[j], mapa1[k]), (mapa0[k], mapa0[j], mapa0[i])]
    o = Peca(np.concatenate(vs), T, mat, liso); return orienta(o)
def orienta(o):
    a, b, c = (o.v[o.t[:, i]] for i in range(3))
    if np.einsum("ij,ij->", np.cross(a, b), c) < 0: o.t = o.t[:, ::-1]
    return o
def caixa(c, m, mat, q=.0015, seg=1, liso=42):
    x, y, z = c; a, b, d = V(*m) / 2; e = int(np.argmin(m))
    if e == 0: return prisma([(z - d, y - b), (z + d, y - b), (z + d, y + b), (z - d, y + b)], x - a, x + a, mat, q, q, n=max(seg, 1), seg=seg, liso=liso)
    if e == 1: return prisma([(x - a, z - d), (x + a, z - d), (x + a, z + d), (x - a, z + d)], y - b, y + b, mat, q, q, eixo="y", n=max(seg, 1), seg=seg, liso=liso)
    return prisma([(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)], z - d, z + d, mat, q, q, eixo="z", n=max(seg, 1), seg=seg, liso=liso)
def torno(perfil, mat, c=(0, 0), n=20, eixo="z", liso=38, canelura=None):
    """Perfil (z, raio) girado; c = centro no plano. Raio 0 fecha."""
    A = np.linspace(0, 2 * np.pi, n, endpoint=False); an = []
    for z, r in perfil:
        rr = np.full(n, max(r, 1e-6))
        if canelura and canelura[0] <= z <= canelura[1]: rr = rr - np.where(np.arange(n) % canelura[2] == 0, canelura[3], 0)
        a = np.c_[np.cos(A) * rr, np.sin(A) * rr, np.full(n, z)]
        if eixo == "x": a = a[:, [2, 1, 0]]
        if eixo == "y": a = a[:, [0, 2, 1]]
        an.append(a + (V(c[0], c[1], 0) if eixo == "z" else V(0, c[1], c[0]) if eixo == "x" else V(c[0], 0, c[1])))
    v, t = costura(an); t = np.array(t); a, b, d = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; t = t[np.linalg.norm(np.cross(b - a, d - a), axis=1) > 1e-11]
    return orienta(Peca(v, t, mat, liso))
def tubo(z0, z1, r, mat, c=(0, 0), ri=0, n=20, q=.001, eixo="z", fundo=.02):
    z0, z1 = min(z0, z1), max(z0, z1); p = [(z0, ri or 0), (z0, r - q), (z0 + q, r), (z1 - q, r), (z1, r - q), (z1, 0)]
    if ri: p = [(z0 + min(fundo, (z1 - z0) * .8), 0), (z0 + min(fundo, (z1 - z0) * .8), ri), (z0 + q, ri), (z0, ri + q), (z0, r - q), (z0 + q, r), (z1 - q, r), (z1, r - q), (z1, 0)]
    return torno(p, mat, c, n, eixo)
def anel(z0, z1, r, ri, mat, c=(0, 0), n=20, q=.001, eixo="z", dentro=False):
    if not dentro: return torno([(z0, ri), (z0, r - q), (z0 + q, r), (z1 - q, r), (z1, r - q), (z1, ri)], mat, c, n, eixo)
    p = [(z0 + q, ri), (z0, ri + q), (z0, r - q), (z0 + q, r), (z1 - q, r), (z1, r - q), (z1, ri + q), (z1 - q, ri), (z0 + q, ri)]; return torno(p, mat, c, n, eixo)
def ret(w, h, r, n=3):
    """Seção retangular arredondada de largura w e altura h, com número fixo de pontos."""
    r = min(r, w * .499, h * .499); s = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for t in np.radians(np.linspace(a, a + 90, n + 1)): s.append((cx + r * np.cos(t), cy + r * np.sin(t)))
    return np.array(s)
def perfil(secoes, mat, eixo="z", n=3, liso=60, tampa=.0025):
    """Corpo costurado: cada seção é (posição, cx, cy, largura, altura, raio) ao longo do eixo. eixo z: plano xy; eixo y: plano xz."""
    s = [list(x) for x in secoes]
    if tampa:
        d = 1 if s[-1][0] > s[0][0] else -1; f = lambda x, k: [x[0] + k * tampa * d * 1.0, x[1], x[2], x[3] - 2 * tampa, x[4] - 2 * tampa, max(x[5] - tampa, .0008)]
        s = [f(s[0], -0.0)] + [[s[0][0] + d * tampa, *s[0][1:]]] + s[1:-1] + [[s[-1][0] - d * tampa, *s[-1][1:]]] + [f(s[-1], 0)]
    an = []
    for a, cx, cy, w, h, r in s:
        c = ret(w, h, r, n) + V(cx, cy); an.append(np.c_[c, np.full(len(c), a)] if eixo == "z" else np.c_[c[:, 0], np.full(len(c), a), c[:, 1]])
    v, t = costura(an); m = len(an[0]); t += [(0, i + 1, i) for i in range(1, m - 1)]; b = len(v) - m; t += [(b, b + i, b + i + 1) for i in range(1, m - 1)]
    return orienta(Peca(v, t, mat, liso))
def trilho(z0, z1, y, mat=METAL, w=.030, passo=.0125, h=.009, x=0):
    """Trilho com dentes, topo em y+h."""
    s = [prisma([(x - w * .36, y), (x + w * .36, y), (x + w * .36, y + h * .45), (x - w * .36, y + h * .45)], z0, z1, mat, .0006, eixo="z", seg=1)]
    k = int((z1 - z0) / passo)
    for i in range(k):
        a = z0 + (i + .5) * (z1 - z0) / k; e = passo * .29
        s.append(prisma([(x - w * .36, y + h * .3), (x + w * .36, y + h * .3), (x + w / 2, y + h * .62), (x + w * .38, y + h), (x - w * .38, y + h), (x - w / 2, y + h * .62)], a - e, a + e, mat, .0007, eixo="z", seg=1))
    return s
def parafuso(x, y, z, r=.004, mat=POLIDO, alt=.0012, n=10):
    """Cabeça de parafuso sextavado virada para o lado de x."""
    s = 1 if x > 0 else -1; p = [(0, r), (alt, r * .84), (alt, r * .5), (alt * .15, r * .45), (alt * .15, 0)]
    o = torno([(x + s * a, b) for a, b in p], mat, (z, y), n, "x"); return o
def fresta(p, largura, x, mat=FUNDO, fundo=.55, fecha=False):
    """Risco em baixo relevo que só existe no modelo de detalhe (vira textura): pontos (z,y) na face lateral x."""
    p = [np.array(a, float) for a in p]; s = 1 if x > 0 else -1; o = []
    if fecha: p = p + [p[0]]
    for a, b in zip(p, p[1:]):
        d = (b - a) / (np.linalg.norm(b - a) + 1e-12); a = a - d * largura * .3; b = b + d * largura * .3; m = np.array([-d[1], d[0]]); L = max(largura * .62, .0012); q = [(-L, 0), (-L * .45, -L * fundo), (L * .45, -L * fundo), (L, 0)]
        v = [(x + s * .0004 + s * h, *(e + m * k)[::-1]) for e in (a, b) for k, h in q]
        for i in range(3):
            pc = Peca([v[i], v[i + 1], v[i + 5], v[i + 4]], [(0, 1, 2), (0, 2, 3)], mat if i == 1 else None, 1); nn = np.cross(pc.v[1] - pc.v[0], pc.v[2] - pc.v[0])
            if nn[0] * s < 0: pc.t = pc.t[:, ::-1]
            pc.alto = True; o.append(pc)
    return o
def normais(o):
    """Normal por canto: média ponderada pela área das faces vizinhas dentro do ângulo liso."""
    a, b, c = (o.v[o.t[:, i]] for i in range(3)); fn = np.cross(b - a, c - a); ar = np.linalg.norm(fn, axis=1); u = fn / (ar[:, None] + 1e-15)
    ch = np.round(o.v[o.t.reshape(-1)] / 2e-6).astype(np.int64); _, inv = np.unique(ch, axis=0, return_inverse=True); inv = inv.reshape(-1); f = np.repeat(np.arange(len(o.t)), 3)
    od = np.argsort(inv, kind="stable"); lim = np.searchsorted(inv[od], np.arange(inv.max() + 2)); S = np.zeros((len(f), 3)); cs = np.cos(np.radians(o.liso))
    for i in range(inv.max() + 1):
        g = od[lim[i]:lim[i + 1]]; fg = f[g]; U = u[fg]; M = (U @ U.T) > cs; S[g] = M @ (U * ar[fg][:, None])
    L = np.linalg.norm(S, axis=1); S = np.where(L[:, None] > 1e-14, S / (L[:, None] + 1e-15), u[f]); return S.reshape(-1, 3, 3)
def limpa(o):
    a, b, c = (o.v[o.t[:, i]] for i in range(3)); o.t = o.t[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-10]; return o
def achata(ps):
    r = []
    for p in ps:
        if isinstance(p, Peca): r.append(p)
        elif p is not None: r += achata(p)
    return r
def dois(*ps): return [q for p in achata(ps) for q in (p, p.esp())]

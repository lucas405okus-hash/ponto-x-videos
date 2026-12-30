"""Malhas em numpy puro: tubos, mechas, chapas chanfradas, normais. Mundo do Blender: Z para cima, frente -Y, esquerda da pessoa +X."""
import numpy as np
A = lambda *a: np.array(a, float)
nz = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
S = lambda x, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
G = lambda x, s: np.exp(-(np.asarray(x) / s) ** 2)
class Malha:
    def __init__(s, nome, V, F, mat, uv=None, osso=None, w=None, cont=.0011, N=None):
        F = np.asarray(F, int); F = F if F.shape[1] == 4 else np.c_[F, -np.ones(len(F), int)]
        s.nome, s.V, s.F, s.mat, s.osso, s.w, s.cont, s.N = nome, np.asarray(V, float), F, mat, osso, w, cont, N; s.uv = np.full((len(s.V), 2), .5) if uv is None else np.asarray(uv, float)
    def tri(s): F = s.F; q = F[:, 3] >= 0; return np.r_[F[:, :3], F[q][:, [0, 2, 3]]]
    def normais(s):
        if s.N is not None: return s.N
        return normais(s.V, s.tri())
def normais(V, T):
    n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, T[:, k], n)
    return nz(N)
def une(nome, ms, mat=None, cont=None):
    V, F, U, k = [], [], [], 0
    for m in ms: f = m.F.copy(); f[f >= 0] += k; V.append(m.V); F.append(f); U.append(m.uv); k += len(m.V)
    return Malha(nome, np.concatenate(V), np.concatenate(F), mat or ms[0].mat, np.concatenate(U), ms[0].osso, None, ms[0].cont if cont is None else cont)
def grade(n, m, ciclo=False):   # n linhas x m colunas
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m if ciclo else m - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); k = (j + 1) % m
    return np.c_[i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j]
def catmull(P, n, folga=.5):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1) ** folga)]; t = np.linspace(0, d[-1], n); Q = np.empty((n, P.shape[1]))
    m = np.gradient(P, d, axis=0) if len(P) > 2 else np.repeat((P[1:] - P[:1]) / d[-1], 2, 0); i = np.clip(np.searchsorted(d, t, "right") - 1, 0, len(P) - 2); h = (d[i + 1] - d[i])[:, None]; u = ((t - d[i])[:, None]) / h
    return (2*u**3-3*u**2+1)*P[i] + (u**3-2*u**2+u)*h*m[i] + (-2*u**3+3*u**2)*P[i+1] + (u**3-u**2)*h*m[i+1]
def tubo(nome, P, r, mat, k=12, fora=None, achata=1., tampa=True, osso=None, cont=.0011):
    """tubo ao longo de P; r por ponto; achata = espessura/largura no eixo 'fora'"""
    P = np.asarray(P, float); n = len(P); r = np.broadcast_to(r, (n,)); T = nz(np.gradient(P, axis=0))
    o = np.broadcast_to(A(0, 0, 1) if fora is None else fora, P.shape); o = o + 1e-4 * A(.3, .5, .1); X = nz(np.cross(T, o)); O = np.cross(X, T); a = np.linspace(0, 2 * np.pi, k, endpoint=False); ac = np.broadcast_to(achata, (n,))
    V = P[:, None] + X[:, None] * (np.cos(a)[None, :, None] * r[:, None, None]) + O[:, None] * (np.sin(a)[None, :, None] * (r * ac)[:, None, None]); V = V.reshape(-1, 3); F = grade(n, k, True)
    if tampa:
        c = len(V); V = np.r_[V, P[:1], P[-1:]]; j = np.arange(k); q = (j + 1) % k; F = np.r_[F, np.c_[q, j, np.full(k, c), -np.ones(k, int)], np.c_[(n - 1) * k + j, (n - 1) * k + q, np.full(k, c + 1), -np.ones(k, int)]]
    return Malha(nome, V, F, mat, osso=osso, cont=cont)
def caixa(c, t, q=.004, R=None, mat="metal", afina=None):
    """caixa chanfrada: centro, medidas, chanfro; afina=(eixo, fator) estreita uma ponta"""
    h = np.asarray(t, float) / 2; q = min(q, h.min() * .8); V, idx = [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for e in range(3): p = h - q; p[e] = h[e]; idx[(sx, sy, sz, e)] = len(V); V.append(p * (sx, sy, sz))
    F = []
    for e in range(3):
        a, b = (e + 1) % 3, (e + 2) % 3
        for s_ in (-1, 1):
            L = []
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = [0] * 3; k[e] = s_; k[a] = x; k[b] = y; L.append(idx[(*k, e)])
            F.append(L if s_ > 0 else L[::-1])
        for x in (-1, 1):   # quinas paralelas a e
            for y in (-1, 1):
                k = lambda z, f: idx[tuple({e: z, a: x, b: y}[i] for i in range(3)) + (f,)]; L = [k(-1, a), k(-1, b), k(1, b), k(1, a)]; F.append(L if x * y > 0 else L[::-1])
    for (sx, sy, sz) in [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]:
        L = [idx[(sx, sy, sz, i)] for i in range(3)]; F.append((L if sx * sy * sz > 0 else L[::-1]) + [-1])
    V = np.array(V)
    if afina: e, f = afina; u = (V[:, e] / h[e] + 1) / 2; g = 1 + (f - 1) * u; V = np.where(np.arange(3) == e, V, V * g[:, None])
    F = np.array(F); T = F[:, :3]; n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ruim = (n * V[T].mean(1)).sum(1) < 0
    for i in np.where(ruim)[0]: L = [x for x in F[i] if x >= 0][::-1]; F[i, :len(L)] = L
    if R is not None: V = V @ np.asarray(R).T
    V = V + c; f3 = np.repeat(F, 1, 0); return dura(Malha("cx", V, f3, mat))
def dura(m):   # separa vertices por face: sombreamento chapado; guarda normais; o casco usa posicoes soldadas
    P, F, U, N = [], [], [], []; k = 0
    for f in m.F:
        L = [x for x in f if x >= 0]; p = m.V[L]; n = nz(np.cross(p[1] - p[0], p[2] - p[0])); P += list(p); U += list(m.uv[L]); N += [n] * len(L); F.append(list(range(k, k + len(L))) + [-1] * (4 - len(L))); k += len(L)
    r = Malha(m.nome, P, F, m.mat, U, m.osso, None, m.cont); r.duro = True; return r
def cil(c, r, h, eixo="z", mat="metal", k=20, r2=None, q=.15):
    r2 = r if r2 is None else r2; z = A(-.5, -.5, -.5 + q * .5, .5 - q * .5, .5, .5) * h; R = A(0, r * .86, r, r2, r2 * .86, 0); a = np.linspace(0, 2 * np.pi, k, endpoint=False)
    V = np.stack([np.outer(R, np.cos(a)), np.outer(R, np.sin(a)), np.repeat(z[:, None], k, 1)], 2).reshape(-1, 3); F = grade(6, k, True)
    if eixo == "x": V = V[:, [2, 0, 1]]
    if eixo == "y": V = V[:, [1, 2, 0]]
    m = Malha("cil", V + c, F, mat); return m
def rot(eixo, g):
    x, y, z = nz(np.asarray(eixo, float)); t = np.radians(g); c, s = np.cos(t), np.sin(t); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + s * K + (1 - c) * K @ K

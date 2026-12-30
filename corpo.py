"""Corpo do MPFB em numpy: pose por ossos, roupas tiradas do próprio corpo com corte liso, peças assentadas por raio."""
import os
from forma import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
class Corpo:
    def __init__(s, arq, altura, larg=1.):
        d = np.load(arq); k = altura / d["v"][:, 2].max(); s.k = k; e = A(larg, 1, 1); s.V = d["v"].astype(float) * k * e; F = d["f"]; s.T = np.r_[F[:, :3], F[F[:, 3] >= 0][:, [0, 2, 3]]]; s.nomes = list(map(str, d["nomes"])); s.pai = d["pai"]; s.id = {n: i for i, n in enumerate(s.nomes)}
        s.W = np.zeros((len(s.V), len(s.nomes)), np.float32); np.put_along_axis(s.W, d["wi"].astype(int), d["ww"], 1); s.W /= s.W.sum(1)[:, None] + 1e-9
        s.O0 = d["cabeca"] * k * e; s.M0 = d["mat"].astype(float); s.M0[:, :3, 3] *= k; s.pecas = []; s.repousa(); s.N = normais(s.V, s.T); s.X = np.abs(s.V[:, 0]); s.Y, s.Z = s.V[:, 1], s.V[:, 2]
        s.w = lambda *p: s.W[:, [i for i, n in enumerate(s.nomes) if any(n.startswith(q) for q in p)]].sum(1)
        P = np.c_[s.X, s.Y, s.Z]; al = lambda a, b: ((P - a) @ (b - a)) / ((b - a) @ (b - a)); s.al = al; o = s.o; s.P = P
        s.braco, s.ante, s.coxa, s.canela = al(o("upperarm_l"), o("lowerarm_l")), al(o("lowerarm_l"), o("hand_l")), al(o("thigh_l"), o("calf_l")), al(o("calf_l"), o("foot_l")); s.wb = s.w("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky"); s.wp = s.w("thigh", "calf", "foot", "ball"); s.wm = s.w("hand", "thumb", "index", "middle", "ring", "pinky")
        s.zp, s.z2, s.z3, s.zn = [o(b)[2] for b in ("pelvis", "spine_02", "spine_03", "neck_01")]
        s.ab, s.ap = s.volta("upperarm_l", "hand_l"), s.volta("thigh_l", "foot_l")
    def volta(s, a, b):   # ângulo em torno do membro
        a, b = s.o(a), s.o(b); d = nz(b - a); x = nz(np.cross(d, A(0, 1, 0))); y = np.cross(d, x); q = s.P - a; return np.arctan2(q @ x, q @ y)
    def o(s, n): return s.O0[s.id[n]]
    # ---- pose ----
    def repousa(s): s.G = np.tile(np.eye(4), (len(s.nomes), 1, 1))
    def desc(s, i): return [j for j in range(len(s.pai)) if j == i or (s.pai[j] >= 0 and s._sob(j, i))]
    def _sob(s, j, i):
        while j >= 0:
            if j == i: return True
            j = s.pai[j]
        return False
    def pos(s, n): i = s.id[n]; return s.G[i, :3, :3] @ s.O0[i] + s.G[i, :3, 3]
    def gira(s, n, R):
        t = s.pos(n); D = np.eye(4); D[:3, :3] = R; D[:3, 3] = t - R @ t
        for j in s.desc(s.id[n]): s.G[j] = D @ s.G[j]
    def roda(s, n, eixo, g): s.gira(n, rot(eixo, g))
    def mira(s, o, de, para):
        a, b = nz(s.pos(de) - s.pos(o)), nz(para - s.pos(o)); c = np.cross(a, b); L = np.linalg.norm(c)
        if L > 1e-7: s.gira(o, rot(c, np.degrees(np.arctan2(L, a @ b))))
    def leva(s, ci, ba, mao, alvo, polo):
        a = s.pos(ci); L1 = np.linalg.norm(s.pos(ba) - a); L2 = np.linalg.norm(s.pos(mao) - s.pos(ba)); d = alvo - a; D = min(np.linalg.norm(d), (L1 + L2) * .995); u = nz(d); x = (L1**2 - L2**2 + D**2) / (2 * D); h = np.sqrt(max(L1**2 - x**2, 0)); w = polo - a; w = nz(w - u * (w @ u)); s.mira(ci, ba, a + u * x + w * h); s.mira(ba, mao, a + u * D); return np.linalg.norm(d) - D
    def orienta(s, l, frente, palma):
        h = "hand_" + l; f = nz(s.pos("middle_01_" + l) - s.pos(h)); b = nz(s.pos("index_01_" + l) - s.pos("pinky_01_" + l)); pal = nz(np.cross(f, b) * (1 if l == "l" else -1)); X = np.stack([f, pal, np.cross(f, pal)], 1); F = nz(frente); P = nz(palma - F * (palma @ F)); Y = np.stack([F, P, np.cross(F, P)], 1); R = Y @ np.linalg.inv(X)
        # metade da torção vai para o antebraço, para o punho não torcer
        eixo = nz(s.pos(h) - s.pos("lowerarm_" + l)); q = R - R.T; v = A(R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]) / 2; tw = np.degrees(2 * np.arctan2(v @ eixo, 1 + np.trace(R))) if 1 + np.trace(R) > 1e-6 else 0
        s.torcao = tw; Rt = rot(eixo, tw * .5); s.gira("lowerarm_" + l, Rt); s.gira(h, R @ np.linalg.inv(Rt))
    def dedos(s, l, g, gi=None, pol=(10, 15, 15)):
        ex = nz(s.pos("index_01_" + l) - s.pos("pinky_01_" + l)) * (1 if l == "r" else -1)
        for d in ("index", "middle", "ring", "pinky"):
            for k in ("01", "02", "03"): s.roda(f"{d}_{k}_{l}", ex, gi if d == "index" and gi is not None else g)
        f = nz(s.pos("middle_01_" + l) - s.pos("hand_" + l))
        pal = nz(np.cross(f, ex)) * (-1 if False else 1); t = nz(s.pos("thumb_03_" + l) - s.pos("thumb_01_" + l)); e2 = np.cross(t, nz(-np.cross(ex, f) * -1))
        for k, a in zip(("01", "02", "03"), pol): s.roda(f"thumb_{k}_{l}", e2 if np.linalg.norm(e2) > .1 else ex, a)
    def posa(s, V, w):   # w: (n, ossos)
        H = np.c_[V, np.ones(len(V))]; R = np.zeros_like(V)
        for j in np.where(w.max(0) > 1e-4)[0]: R += (H @ s.G[j].T)[:, :3] * w[:, j:j + 1]
        return R
    # ---- roupa ----
    def casca(s, nome, d, off, mat, suave=4, borda=.010, dobra=None, cont=.0016, min_ilha=.15, uv=None):
        n = len(s.V); T = s.T; d = np.asarray(d, float); off = np.broadcast_to(np.asarray(off, float), (n,)).copy(); d = np.where(np.abs(d) < 1e-9, 1e-9, d); p = d > 0; c = p[T].sum(1); cheias = T[c == 3]; meio_ = T[(c == 1) | (c == 2)]
        E = np.concatenate([np.sort(meio_[:, [a, b]], 1)[p[meio_[:, a]] != p[meio_[:, b]]] for a, b in ((0, 1), (1, 2), (2, 0))]); E = np.unique(E, axis=0) if len(E) else E.reshape(0, 2); cod = E[:, 0] * n + E[:, 1]; novo = lambda a, b: n + np.searchsorted(cod, np.minimum(a, b) * n + np.maximum(a, b)); t = d[E[:, 0]] / (d[E[:, 0]] - d[E[:, 1]] + 1e-15); nT = [cheias]
        for um in (True, False):
            Q = T[c == (1 if um else 2)]
            if not len(Q): continue
            i = (p[Q] == um).argmax(1); r = np.arange(len(Q)); a, b, e = Q[r, i], Q[r, (i + 1) % 3], Q[r, (i + 2) % 3]
            if um: nT.append(np.c_[a, novo(a, b), novo(a, e)])
            else: nT += [np.c_[novo(a, b), b, e], np.c_[novo(a, b), e, novo(a, e)]]
        T = np.concatenate(nT); L = lambda a: np.concatenate([a, a[E[:, 0]] * (1 - t).reshape(-1, *[1] * (a.ndim - 1)) + a[E[:, 1]] * t.reshape(-1, *[1] * (a.ndim - 1))]); V, off, W = L(s.V), L(off), L(s.W); ex = L(uv) if uv is not None else None; db = L(dobra) if dobra is not None else None
        g = coo_matrix((np.ones(len(T) * 2), (T[:, [0, 1]].ravel(order="F"), T[:, [1, 2]].ravel(order="F"))), (len(V),) * 2); _, il = connected_components(g, False); u_, q_ = np.unique(il[T[:, 0]], return_counts=True); bom = set(u_[q_ > q_.max() * min_ilha]); T = T[[i in bom for i in il[T[:, 0]]]]
        us = np.unique(T); mp = np.full(len(V), -1); mp[us] = np.arange(len(us)); T = mp[T]; V, off, W = V[us], off[us], W[us]; ex = ex[us] if ex is not None else None; db = db[us] if db is not None else None; n = len(V)
        e = np.sort(np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], 1); eu, ct = np.unique(e, axis=0, return_counts=True); bd = eu[ct == 1]; isb = np.zeros(n, bool); isb[bd.ravel()] = True; ee = np.r_[eu[~(isb[eu[:, 0]] & isb[eu[:, 1]])], bd]; a, b = np.r_[ee[:, 0], ee[:, 1]], np.r_[ee[:, 1], ee[:, 0]]; vale = ~isb[a] | isb[b]; a, b = a[vale], b[vale]; gr = np.bincount(a, minlength=n) + 1e-9; Mx = coo_matrix((np.ones(len(a)), (a, b)), (n, n)).tocsr()
        def lap(x, k):
            for _ in range(k): x = x * .5 + (Mx @ x) / (gr if x.ndim == 1 else gr[:, None]) * .5
            return x
        V0 = V; V = lap(V, suave); N = nz(lap(normais(V, T), 4)); enc = lap(np.maximum(0, ((V0 - V) * N).sum(1)), 6); V = V + N * (off + enc + (db if db is not None else 0))[:, None]; W = lap(W, 3) if suave else W
        if borda and len(bd):   # barra virada para dentro
            bn = nz(lap(normais(V, T), 2)); k = np.where(isb)[0]; mm = np.full(n, -1); mm[k] = n + np.arange(len(k)); dt = {tuple(x) for x in bd}; q = [(x, y) for tt in ((0, 1), (1, 2), (2, 0)) for x, y in T[:, tt] if (min(x, y), max(x, y)) in dt] if len(bd) < 60000 else []; q = np.array(q)
            V = np.r_[V, V[k] - bn[k] * borda]; W = np.r_[W, W[k]]; ex = np.r_[ex, ex[k]] if ex is not None else None; T = np.r_[T, np.c_[q[:, 1], q[:, 0], mm[q[:, 0]]], np.c_[q[:, 1], mm[q[:, 0]], mm[q[:, 1]]]]
        m = Malha(nome, V, T, mat, ex, w=W, cont=cont); s.pecas.append(m); return m
    def raio(s, o, d, alvos):
        o, d = A(*o), nz(A(*d)); me = (1e9, None)
        for m in alvos:
            T = m.tri(); a, b, c = m.V[T[:, 0]], m.V[T[:, 1]], m.V[T[:, 2]]; e1, e2 = b - a, c - a; h = np.cross(d, e2); det = (e1 * h).sum(1); det = np.where(np.abs(det) < 1e-14, 1e-14, det); q = o - a; u = (q * h).sum(1) / det; r = np.cross(q, e1); v = r @ d / det; t = (e2 * r).sum(1) / det; ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4)
            if ok.any():
                i = np.where(ok)[0][t[ok].argmin()]
                if t[i] < me[0]: n = nz(np.cross(e1[i], e2[i])); me = (t[i], n if n @ d < 0 else -n)
        return (None, None) if me[1] is None else (o + d * me[0], me[1])
    def assenta(s, ms, onde, dire, osso, alvos, fundo=0., gira=0., reto=.4):
        """peças feitas no plano local (x para o lado, y para cima, z para fora) vão para a superfície"""
        d = nz(A(*dire)); p, n = s.raio(A(*onde) - d * .5, d, alvos)
        if p is None: print("AVISO sem apoio", ms[0].nome, onde); return
        n = nz(n * (1 - reto) - d * reto); up = A(0, 0, 1); y = nz(up - n * (up @ n)); x = np.cross(y, n); R = np.stack([x, y, n], 1) @ rot((0, 0, 1), gira)
        for m in ms:
            m.V = m.V @ R.T + p - n * fundo; m.N = m.N @ R.T if m.N is not None else None; m.osso = osso; s.pecas.append(m)
    def poe(s, ms, osso):
        for m in ms: m.osso = osso; s.pecas.append(m)
    def prontas(s):   # malhas na pose
        r = []
        for m in s.pecas:
            w = m.w if m.w is not None else None
            if w is None: w = np.zeros((len(m.V), len(s.nomes)), np.float32); w[:, s.id[m.osso]] = 1
            q = Malha(m.nome, s.posa(m.V, w), m.F, m.mat, m.uv, None, None, m.cont); q.wr = w; q.V0 = m.V
            if getattr(m, "duro", False): q.duro = True
            elif m.N is not None: g = s.G[s.id[m.osso]][:3, :3] if m.osso else np.eye(3); q.N = m.N @ g.T
            r.append(q)
        return r

# Montador de malhas por material, com colisão em caixas e peças prontas (npz) encaixadas.
import numpy as np, os
def giro(a):
    c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], np.float64)
class Malha:
    def __init__(s): s.m = {}; s.caixas = []; s.oclusores = []; s.luzes = []
    def poe(s, mat, p, n, uv, i, cor=(1, 1, 1), ao=1.0, camada=0, brilho=0.0):
        q = len(p); c = np.empty((q, 4)); c[:, :3] = cor; c[:, 3] = ao; u2 = np.empty((q, 2)); u2[:, 0] = camada; u2[:, 1] = brilho
        s.m.setdefault(mat, []).append([np.asarray(p, np.float64), np.asarray(n, np.float64), np.asarray(uv, np.float64), u2, c, np.asarray(i, np.int64).reshape(-1, 3)])
    def quad(s, mat, o, u, v, camada=0, cor=(1, 1, 1), esc=.5, passo=0, ao=1.0, brilho=0.0, uvo=None):
        # retângulo o + a*u + b*v, normal = u x v; textura em metros
        o, u, v = (np.asarray(x, np.float64) for x in (o, u, v)); lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if lu < 1e-4 or lv < 1e-4: return
        n = np.cross(u, v); n /= np.linalg.norm(n); a = max(1, int(np.ceil(lu / passo))) if passo else 1; b = max(1, int(np.ceil(lv / passo))) if passo else 1
        g, h = np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1)); g, h = g.ravel(), h.ravel(); p = o + g[:, None] * u + h[:, None] * v
        if uvo is None: uvo = (np.dot(o, u / lu), np.dot(o, v / lv))
        uv = np.stack([(uvo[0] + g * lu) * esc, -(uvo[1] + h * lv) * esc], 1); k = np.arange((a + 1) * (b + 1)).reshape(b + 1, a + 1)
        i = np.concatenate([np.stack([k[:-1, :-1], k[1:, 1:], k[:-1, 1:]], 2).reshape(-1, 3), np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:]], 2).reshape(-1, 3)])
        s.poe(mat, p, np.repeat(n[None], len(p), 0), uv, i, cor, ao, camada, brilho)
    def caixa(s, mn, mx, camada=0, cor=(1, 1, 1), chanfro=0.0, mat="obra", faces="xXyYzZ", colide=False, esc=.5, ao=1.0, R=None, brilho=0.0):
        mn, mx = np.minimum(mn, mx).astype(float), np.maximum(mn, mx).astype(float); b = min(chanfro, (mx - mn).min() * .3); E = np.eye(3); ce = (mn + mx) / 2; ini = {k: len(v) for k, v in s.m.items()}
        for ch, ax, sg in (("x", 0, -1), ("X", 0, 1), ("y", 1, -1), ("Y", 1, 1), ("z", 2, -1), ("Z", 2, 1)):
            if ch not in faces: continue
            u, v = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]; U, V = E[u] * (mx[u] - mn[u] - 2 * b), E[v] * (mx[v] - mn[v] - 2 * b); o = mn.copy(); o[u] += b; o[v] += b; o[ax] = mx[ax] if sg > 0 else mn[ax]
            if np.dot(np.cross(U, V), E[ax]) * sg < 0: o = o + U; U = -U
            s.quad(mat, o, U, V, camada, cor, esc, 0, ao, brilho)
        if b > 0:
            for ax in range(3):
                u, v = (ax + 1) % 3, (ax + 2) % 3
                for su in (-1, 1):
                    for sv in (-1, 1):
                        A = ce.copy(); A[u] = mx[u] if su > 0 else mn[u]; A[v] = (mx[v] - b) if sv > 0 else (mn[v] + b); B = ce.copy(); B[u] = (mx[u] - b) if su > 0 else (mn[u] + b); B[v] = mx[v] if sv > 0 else mn[v]
                        A[ax] = B[ax] = mn[ax] + b; L = E[ax] * (mx[ax] - mn[ax] - 2 * b); W = B - A; o = A
                        if np.dot(np.cross(L, W), E[u] * su + E[v] * sv) < 0: o = A + L; L = -L
                        s.quad(mat, o, L, W, camada, cor, esc, 0, ao, brilho)
        if R is not None:
            for k, v in s.m.items():
                for e in v[ini.get(k, 0):]: e[0] = (e[0] - ce) @ R.T + ce; e[1] = e[1] @ R.T
        if colide: s.caixas.append((ce, (mx - mn) / 2, R if R is not None else np.eye(3)))
    def viga(s, a, b, larg=.08, alt=None, camada=4, cor=(1, 1, 1), chanfro=0.0, colide=False, mat="obra"):
        # barra retangular entre dois pontos
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d /= L; up = np.array([0, 1, 0.]) if abs(d[1]) < .95 else np.array([1., 0, 0]); x = np.cross(up, d); x /= np.linalg.norm(x); y = np.cross(d, x); c = (a + b) / 2; alt = alt or larg
        s.caixa(c - [larg / 2, alt / 2, L / 2], c + [larg / 2, alt / 2, L / 2], camada, cor, chanfro, mat, colide=colide, R=np.stack([x, y, d], 1))
    def tubo(s, pts, raio, camada=4, cor=(1, 1, 1), lados=8, mat="obra", tampa=False, esc=.5, raios=None):
        P = np.asarray(pts, float); n = len(P); T = np.gradient(P, axis=0) if n > 2 else np.repeat((P[1:] - P[:-1]), 2, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.array([0, 1., 0]) if abs(T[0, 1]) < .9 else np.array([1., 0, 0])
        p, no, uv = [], [], []; c = 0; a = np.linspace(0, 2 * np.pi, lados + 1); x = np.cross(up, T[0]); x /= np.linalg.norm(x)
        for k in range(n):
            x = x - T[k] * np.dot(x, T[k]); x /= np.linalg.norm(x); y = np.cross(T[k], x); r = raio if raios is None else raios[k]; d = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y; p.append(P[k] + d * r); no.append(d); c += np.linalg.norm(P[k] - P[k - 1]) if k else 0
            uv.append(np.stack([a * max(raio, .16) * esc, np.full(lados + 1, c * esc)], 1))
        k = np.arange(n * (lados + 1)).reshape(n, -1); q = np.stack([k[:-1, :-1], k[1:, 1:], k[:-1, 1:], k[:-1, :-1], k[1:, :-1], k[1:, 1:]], 2).reshape(-1, 3); s.poe(mat, np.vstack(p), np.vstack(no), np.vstack(uv), q[:, ::-1], cor, 1, camada)
        if tampa:
            for e, sg in ((0, -1), (n - 1, 1)):
                pp = np.vstack([P[e], p[e]]); i = np.array([[0, j + 1, j + 2] for j in range(lados)]); i = i if sg > 0 else i[:, ::-1]; s.poe(mat, pp, np.repeat(T[e][None] * sg, len(pp), 0), pp[:, [0, 2]] * esc, i[:, ::-1], cor, 1, camada)
    def peca(s, partes, pos, ang=0.0, esc=1.0, R=None, ao=1.0, base=0.0):
        # partes: [(material, p, n, uv, i)]
        M = giro(ang) if R is None else R
        for mat, p, n, uv, i in partes:
            y = p[:, 1] - p[:, 1].min(); s.poe(mat, (p * esc) @ M.T + pos, n @ M.T, uv, i, (1, 1, 1), ao if not base else np.clip(base + (1 - base) * y / .5, 0, 1) * ao)
    def solido(s, mn, mx, R=None):
        mn, mx = np.asarray(mn, float), np.asarray(mx, float); s.caixas.append(((mn + mx) / 2, np.abs(mx - mn) / 2, np.eye(3) if R is None else R))
    def soma(s, o, pos=(0, 0, 0), ang=0.0):
        R = giro(ang)
        for k, v in o.m.items():
            for p, n, uv, u2, c, i in v: s.m.setdefault(k, []).append([p @ R.T + pos, n @ R.T, uv, u2, c, i])
        s.caixas += [(R @ c + pos, h, R @ r) for c, h, r in o.caixas]; s.oclusores += [(R @ c + pos, h, R @ r) for c, h, r in o.oclusores]; s.luzes += [(R @ np.asarray(p) + pos, *q) for p, *q in o.luzes]
    def fecha(s):
        r = {}
        for k, v in s.m.items():
            b = np.cumsum([0] + [len(x[0]) for x in v]); r[k] = [np.concatenate([x[j] for x in v]).astype(np.float32) for j in range(5)] + [np.concatenate([x[5] + b[j] for j, x in enumerate(v)]).astype(np.int32)]
        return r
def carrega(pasta, prefixo="", mat=None):
    # npz -> {nome: [(material, p, n, uv, i)]}
    r = {}
    for f in sorted(os.listdir(pasta)):
        if not f.endswith(".npz") or f == "plantas.npz": continue
        d = np.load(pasta + "/" + f); nome = f[:-4]
        r[nome] = [(mat, d["p"], d["n"], d["uv"], d["i"])] if "p" in d else [(prefixo + str(d[f"m{k}"]), d[f"p{k}"], d[f"n{k}"], d[f"uv{k}"], d[f"i{k}"]) for k in range(int(d["q"]))]
        r[nome] = [(m, p, n, uv, i[:, ::-1]) for m, p, n, uv, i in r[nome]]   # o Godot desenha a face no sentido horário
    return r

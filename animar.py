"""python3 animar.py entrada.glb saida.glb <nome>: põe as animações no .glb por conta (só numpy). Mundo do glTF: Y para cima, frente +Z, direita da pessoa -X."""
import sys, json, struct
import numpy as np
FPS = 30; nz = lambda v: v / (np.linalg.norm(v) + 1e-12); V = lambda *a: np.array(a, float); pi2 = 2 * np.pi
def eixo(a, g):
    a = nz(np.asarray(a, float)); t = np.radians(g); x, y, z = a; c, s = np.cos(t), np.sin(t); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + s * K + (1 - c) * K @ K
def giro(yaw=0, pitch=0, roll=0): return eixo((0, 1, 0), yaw) @ eixo((1, 0, 0), pitch) @ eixo((0, 0, 1), roll)   # pitch + inclina para a frente
def q2m(q): x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def m2q(m):
    K = np.array([[m[0,0]-m[1,1]-m[2,2], 0, 0, 0], [m[0,1]+m[1,0], m[1,1]-m[0,0]-m[2,2], 0, 0], [m[0,2]+m[2,0], m[1,2]+m[2,1], m[2,2]-m[0,0]-m[1,1], 0], [m[2,1]-m[1,2], m[0,2]-m[2,0], m[1,0]-m[0,1], m.trace()]]) / 3
    w, v = np.linalg.eigh(K); return v[:, -1]
def slerp(A, B, t):
    q = m2q(A.T @ B); q = q * np.sign(q[3] + 1e-12); a = 2 * np.arccos(np.clip(q[3], -1, 1)); return A if a < 1e-6 else A @ eixo(q[:3], np.degrees(a) * t)
def quadro(d, n): d = nz(d); n = nz(n - d * (n @ d)); return np.stack([d, n, np.cross(d, n)], 1)
def curva(t, ks, ciclo=True):   # Hermite suave; ks = [(tempo, valor)]
    T = np.array([k[0] for k in ks], float); X = np.array([k[1] for k in ks], float)
    if ciclo: t = t % 1; T = np.r_[T[-2] - 1, T[-1] - 1, T, T[0] + 1, T[1] + 1]; X = np.concatenate([X[-2:], X, X[:2]])
    else: t = np.clip(t, T[0], T[-1])
    S = (X[1:] - X[:-1]) / (np.diff(T).reshape(-1, *[1] * (X.ndim - 1))); m = np.zeros_like(X); a, b = S[:-1], S[1:]; m[1:-1] = np.where(a * b > 0, 2 * a * b / np.where(np.abs(a + b) < 1e-9, 1, a + b), 0)
    i = int(np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 2)); h = T[i+1] - T[i]; u = (t - T[i]) / h
    return (2*u**3-3*u**2+1) * X[i] + (u**3-2*u**2+u) * h * m[i] + (-2*u**3+3*u**2) * X[i+1] + (u**3-u**2) * h * m[i+1]
sv = lambda x: (lambda u: u * u * (3 - 2 * u))(min(max(x, 0), 1))

class Boneco:
    def __init__(s, arq):
        b = open(arq, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; s.j = json.loads(b[20:20+n]); s.bin = bytearray(b[28+n:]); N = s.N = s.j["nodes"]; s.par = {c: i for i, k in enumerate(N) for c in k.get("children", [])}; s.id = {k["name"]: i for i, k in enumerate(N)}
        js = set(s.j["skins"][0]["joints"]); s.R, s.P, s.ordem = {}, {}, []
        def anda(i, R, P):
            k = N[i]; R2 = R @ q2m(k.get("rotation", [0, 0, 0, 1])); P2 = P + R @ np.array(k.get("translation", [0, 0, 0]), float)
            if i in js: s.R[k["name"]], s.P[k["name"]] = R2, P2; s.ordem.append(k["name"])
            for c in k.get("children", []): anda(c, R2, P2)
        for c in N[s.id["esqueleto"]]["children"]: anda(c, np.eye(3), np.zeros(3))
        s.pai = {n_: (N[s.par[s.id[n_]]]["name"] if N[s.par[s.id[n_]]]["name"] in s.P else None) for n_ in s.ordem}
        a = s.j["accessors"][s.j["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]; s.chao = a["min"][1]; s.alt = a["max"][1]
        d = lambda a, b: np.linalg.norm(s.P[a] - s.P[b]); s.coxa, s.canela = d("thigh_l", "calf_l"), d("calf_l", "foot_l"); s.perna = s.coxa + s.canela; s.falta = 0
    # ---------- monta uma pose a partir de poucos controles ----------
    def pose(s, c, arma_e):
        D, P0, P = {}, s.P, {}; D["Root"] = np.eye(3); P["Root"] = P0["Root"]
        def poe(n, d): p = s.pai[n]; D[n] = d; P[n] = P[p] + D[p] @ (P0[n] - P0[p])
        D["pelvis"] = c["quadril"]; P["pelvis"] = P0["pelvis"] + c["pos"]
        E = c["peito"]; poe("spine_01", slerp(D["pelvis"], E, .25)); poe("spine_02", slerp(D["pelvis"], E, .6)); poe("spine_03", E); poe("neck_01", slerp(E, c["cabeca"], .45)); poe("head", c["cabeca"])
        om = c.get("ombros", (0, 0, 0, 0))   # sobe e avança, esquerdo e direito
        poe("clavicle_l", E @ giro(-om[1], 0, om[0])); poe("clavicle_r", E @ giro(om[3], 0, -om[2])); poe("upperarm_l", E); poe("upperarm_r", E)
        for l, k in (("l", 0), ("r", 1)):   # pernas
            poe("thigh_" + l, D["pelvis"]); a = P["thigh_" + l]; alvo, Dp, dedo = c["pes"][k]; pol = nz(Dp @ V(0, 0, 1) * V(1, 0, 1) + c.get("joelho", (0, 0))[k] * V(1, 0, 0)) + V(0, .25, 0)
            d1, d2, n, falta = s.dois(a, alvo, s.coxa, s.canela, pol); s.falta = max(s.falta, falta); X = V(1, 0, 0)
            r1 = P0["calf_" + l] - P0["thigh_" + l]; r2 = P0["foot_" + l] - P0["calf_" + l]; D["thigh_" + l] = quadro(d1, n) @ quadro(r1, X).T; poe("calf_" + l, quadro(d2, n) @ quadro(r2, X).T); poe("foot_" + l, Dp); poe("ball_" + l, Dp @ eixo((1, 0, 0), dedo))
        if callable(c["arma"]): Ga, Gp = c["arma"](P, D)
        else: Ga, Gp = c["arma"]
        ei, ci, la = Ga[:, 2], Ga[:, 1], -Ga[:, 0]; no = lambda *q: Gp + Ga @ (np.array(q) * arma_e)
        cmp = lambda l: np.linalg.norm(P0["middle_01_" + l] - P0["hand_" + l]); solta = c.get("solta", 0.)
        fr = nz(ei * .75 + ci * .25); fl = nz(-la * .45 + ei * .8 + ci * .12); pe_ = nz(ci * .75 + la * c.get("vira", .8)); zf = c.get("guarda", .245)
        for l, T, F, Pa, polo, ded in (("r", no(-.012, -.045, -.045) - fr * cmp("r") * .78 + la * .024, fr, -la, c["polos"][1], (24, 50)), ("l", no(0, .012, zf) - fl * cmp("l") * .8 - pe_ * .036, fl, pe_, c["polos"][0], (44, 44))):
            sg = 1 if l == "l" else -1; Bm = quadro(F, Pa)
            if l == "l" and solta > 0: T2, F2, Pa2 = c["livre"]; T = T * (1 - solta) + T2 * solta; Bm = slerp(Bm, quadro(F2, Pa2), solta); ded = tuple(x * (1 - solta) + 22 * solta for x in ded)
            f0 = nz(P0["middle_01_" + l] - P0["hand_" + l]); s0 = nz(P0["index_01_" + l] - P0["pinky_01_" + l]); p0 = nz(np.cross(f0, s0) * sg); Dm = Bm @ quadro(f0, p0).T
            u, lo, h = "upperarm_" + l, "lowerarm_" + l, "hand_" + l; r1, r2 = P0[lo] - P0[u], P0[h] - P0[lo]; d1, d2, n, falta = s.dois(P[u], T, np.linalg.norm(r1), np.linalg.norm(r2), E @ np.asarray(polo, float)); s.fb[l] = max(s.fb[l], falta)
            n0 = np.cross(r1, r2); D[u] = quadro(d1, n) @ quadro(r1, n0).T; poe(lo, quadro(d2, n) @ quadro(r2, n0).T)
            q = m2q(Dm @ D[lo].T); q = q * np.sign(q[3] + 1e-12); tw = 2 * np.degrees(np.arctan2(q[:3] @ d2, q[3])); tw = (tw + 250) % 360 - 250 if l == "l" else (tw + 110) % 360 - 110; s.tw[l].append(tw); D[lo] = eixo(d2, tw * .5) @ D[lo]; poe(h, Dm)
            ex = s0 * (1 if l == "r" else -1)
            for k, d in enumerate(("index", "middle", "ring", "pinky")):
                g = ded[0] if k == 0 else ded[1]
                for z in ("01", "02", "03"): nm = f"{d}_{z}_{l}"; poe(nm, D[s.pai[nm]] @ eixo(ex, g))
            for z, g in (("01", 14), ("02", 22), ("03", 26)):
                nm = f"thumb_{z}_{l}"; dt = nz(P0["thumb_03_" + l] - P0["thumb_01_" + l]); poe(nm, D[s.pai[nm]] @ eixo(np.cross(dt, nz(p0 + f0 * .6)), g * (1 - solta * .7)))
            if l == "r": P["arma"] = Gp + (P[h] - T); D["arma"] = Ga   # a arma acompanha a mão, mesmo se o braço não alcançar
        for n in s.ordem:
            if n not in D: poe(n, D[s.pai[n]])
        return D, P
    def dois(s, a, T, L1, L2, polo):
        d = T - a; m = np.linalg.norm(d); D = min(m, (L1 + L2) * .998); u = nz(d); x = (L1 * L1 - L2 * L2 + D * D) / (2 * D); h = np.sqrt(max(L1 * L1 - x * x, 0)); w = nz(polo - u * (polo @ u)); k = u * x + w * h; return k, u * D - k, np.cross(w, u), m - D
    # pé: ponto de apoio no chão, giro (yaw), rolagem (+ calcanhar no chão, - ponta no chão) e altura
    def pe(s, l, x, z, yaw=0, rola=0, y=0, tomba=0):
        P0 = s.P; t, b = P0["foot_" + l], P0["ball_" + l]; ch = s.chao; r = V(t[0], ch, t[2]); pv = V(t[0], ch, t[2] - .045 * s.alt / 1.8) if rola > 0 else V(b[0], ch + .012, b[2] + .01); Y = eixo((0, 1, 0), yaw); R = eixo((1, 0, 0), -rola)
        p = V(x, ch + y, z) + Y @ (pv - r + R @ (t - pv)); return p, Y @ R @ eixo((0, 0, 1), tomba), (rola if rola < 0 else 0) * .92
    # ---------- grava ----------
    def acess(s, a, tipo, minmax=False):
        a = np.asarray(a, np.float32)
        while len(s.bin) % 4: s.bin.append(0)
        s.j["bufferViews"].append({"buffer": 0, "byteOffset": len(s.bin), "byteLength": a.nbytes}); s.bin += a.tobytes(); k = {"bufferView": len(s.j["bufferViews"]) - 1, "componentType": 5126, "count": len(a), "type": tipo}
        if minmax: k["min"], k["max"] = [float(a.min())], [float(a.max())]
        s.j["accessors"].append(k); return len(s.j["accessors"]) - 1
    def anima(s, nome, dur, f, e, ciclo=True):
        s.falta = 0; s.fb = dict(l=0, r=0); s.tw = dict(l=[], r=[]); n = int(round(dur * FPS)); Q = {b: [] for b in s.ordem}; T = {"pelvis": [], "arma": []}; antes = {}
        for i in range(n + 1):
            D, P = s.pose(f((i % n) / n if ciclo else i / n), e)
            for b in s.ordem:
                p = s.pai[b]; G = D[b] if b == "arma" else D[b] @ s.R[b]; Gp = np.eye(3) if p is None else D[p] @ s.R[p]; q = m2q(Gp.T @ G)
                if b in antes and q @ antes[b] < 0: q = -q
                antes[b] = q; Q[b].append(q)
                if b in T: T[b].append(Gp.T @ (P[b] - P[p]))
        an = {"name": nome, "channels": [], "samplers": []}; te = s.acess(np.arange(n + 1) / FPS, "SCALAR", True); t1 = s.acess(V(0, n / FPS), "SCALAR", True)
        def canal(b, tipo, a, modo):
            a = np.array(a); fixo = np.abs(a - a[0]).max() < 1e-5; an["samplers"].append({"input": t1 if fixo else te, "output": s.acess(a[[0, -1]] if fixo else a, modo), "interpolation": "LINEAR"}); an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": s.id[b], "path": tipo}})
        for b in s.ordem: canal(b, "rotation", Q[b], "VEC4")
        for b in T: canal(b, "translation", T[b], "VEC3")
        s.j.setdefault("animations", []).append(an); pul = max(np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(np.array(Q[b])[1:] * np.array(Q[b])[:-1], 1)), 0, 1))).max() for b in s.ordem)
        print(f"  {nome:11s} {n:3d} quadros  perna falta {s.falta*100:.1f} cm  braço falta {s.fb['l']*100:.1f}/{s.fb['r']*100:.1f} cm  torção {min(s.tw['l']):.0f}..{max(s.tw['l']):.0f} {min(s.tw['r']):.0f}..{max(s.tw['r']):.0f}  maior giro por quadro {pul:.0f}°"); return Q, T
    def salva(s, arq):
        while len(s.bin) % 4: s.bin.append(0)
        s.j["buffers"][0]["byteLength"] = len(s.bin); t = json.dumps(s.j, separators=(",", ":"), ensure_ascii=False).encode(); t += b" " * (-len(t) % 4)
        open(arq, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(s.bin)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(s.bin), b"BIN\0") + s.bin)

JEITO = {   # ritmo (maior = mais lento), abertura dos pés, balanço, arma pesada
 "lince": dict(ritmo=.97, abre=.085, gingo=1.15), "falcao": dict(ritmo=1., abre=.115, gingo=1.), "marreta": dict(ritmo=1.1, abre=.15, gingo=1.15, e=1.18), "faisca": dict(ritmo=.95, abre=.085, gingo=1.05),
 "sentinela": dict(ritmo=1.03, abre=.125, gingo=.6), "colosso": dict(ritmo=1.35, abre=.19, gingo=1.35, e=1.18)}
def animacoes(b, nome):
    J = JEITO[nome]; e = J.get("e", 1.); K = b.alt / 1.85; Lg = b.perna / .93; ab = J["abre"]; gi = J["gingo"]; rt = J["ritmo"]; sen = lambda t, k=1, f=0: np.sin(pi2 * (k * t + f)); ombro = b.P["upperarm_r"]
    def arma_dir(d, pos, rola=0):   # cano na direção d, posição a partir do peito
        d = nz(V(*d)); x = nz(np.cross(V(0, 1, 0), d)); return np.stack([x, np.cross(d, x), d], 1) @ eixo((0, 0, 1), rola), V(*pos) * V(K, K, K)
    def no_peito(d, pos, segue=.6, rola=0, dx=(0, 0, 0)):
        A, p = arma_dir(d, pos, rola)
        return lambda P, D: (slerp(np.eye(3), D["spine_03"], segue) @ A, P["spine_03"] + slerp(np.eye(3), D["spine_03"], .85) @ p + V(*dx))
    baixo = ((.42, -.52, .74), (-.105, .03, .25)); porte = ((.74, -.12, .56), (-.13, .075, .245)); mostra = {"lince": (.50, -.75, .55), "falcao": (.62, -.52, .60), "marreta": (.72, -.40, .62), "faisca": (.55, -.62, .62), "sentinela": (.60, -.36, .72), "colosso": (.66, -.40, .66)}[nome]
    PB = ((.55, -.5, -.12), (-.62, -.42, -.22)); PM = ((.28, -.8, .1), (-.75, -.55, .05))
    def respira(t, k=1): return sen(t, k)
    def parado(t, tranco=0.):
        r = respira(t); w = sen(t, 1, .2)
        return dict(pos=V(.012 * w * gi, -.035 * Lg - .003 * r, 0), quadril=giro(-10, 3, 1.0 * w), peito=giro(-14 + w, 7 - 1.1 * r, -.6 * w), cabeca=giro(2 + 2.5 * sen(t, 1, .55), 2 - .4 * r), ombros=(1.2 * r + 1, 4, 1.2 * r + 1, 2),
            pes=(b.pe("l", ab + .01, .13 * Lg, 8), b.pe("r", -ab - .02, -.13 * Lg, -28)), arma=no_peito(baixo[0], baixo[1], dx=(0, .004 * sen(t, 1, -.07), 0)), polos=PB)
    def mira_arma(coice=0., sobe=0., balx=0., baly=0.):   # coronha no ombro direito
        def f(P, D):
            A = giro(balx, baly) @ eixo((1, 0, 0), -sobe); om = P["upperarm_r"] + D["spine_03"] @ (V(.070, .045, .080) * K); return A, om - A @ (V(0, .045, -.285) * e) - A @ V(0, 0, coice)
        return f
    def mirar(t, coice=0., sobe=0., n=1.):
        r = respira(t) * n; w = sen(t, 1, .25) * n
        return dict(pos=V(.01, -.06 * Lg - .002 * r, .02 - coice * .25), quadril=giro(-24, 5), peito=giro(-33, 14 - .6 * r - sobe * .5, 0), cabeca=giro(-3, 13 + sobe * .25, -7), ombros=(5, 12, 7 + .8 * r, 6),
            pes=(b.pe("l", ab + .015, .20 * Lg, 4), b.pe("r", -ab - .03, -.19 * Lg, -38)), arma=mira_arma(coice, sobe, .25 * w, .3 * r), polos=PM, guarda=.255, vira=.2)
    def atirar(t): return mirar(t, .024 * curva(t, [(0, 0.), (.12, 1.), (.4, .35), (.8, 0.)]), 1.9 * curva(t, [(0, 0.), (.2, 1.), (.5, .4), (.9, 0.)]), 0.)
    # passadas
    Tw, Tr = round(1.02 * rt * np.sqrt(Lg) * FPS / 2) * 2 / FPS, round(.70 * rt * np.sqrt(Lg) * FPS / 2) * 2 / FPS; vw, vr = 1.36 * Lg / Tw, 2.85 * Lg / Tr; b.passo = (Tw, vw, Tr, vr)
    def passada(t, T, v, ap, rola, alto, l, abre, yaw, curto=1.):   # ap = fração do ciclo com o pé no chão
        S = v * T * ap; t = t % 1; ri = curva(t, rola)
        if t < ap: z = S * (.5 - t / ap); y = 0
        else:
            u = (t - ap) / (1 - ap); m = S / ap * (1 - ap); z = (2*u**3-3*u**2+1) * -S/2 + (u**3-2*u**2+u) * -m*.8 + (-2*u**3+3*u**2) * S/2 + (u**3-u**2) * -m*.8; y = curva(u, alto, False)
        sg = 1 if l == "l" else -1; return b.pe(l, sg * abre, z + b.P["foot_l"][2] * 0 - .02, sg * yaw, ri, y)
    def andar(t, mirando=False):
        rola = [(0, 20), (.10, 0), (.36, 0), (.60, -38), (.72, -30), (.90, 14)]; alto = [(0, 0), (.35, .045 * Lg), (.7, .03 * Lg), (1, 0)]; v = vw * (.8 if mirando else 1)
        c = dict(pes=(passada(t, Tw, v, .61, rola, alto, "l", ab * .72, 5), passada(t + .5, Tw, v, .61, rola, alto, "r", ab * .72, 7)))
        s1 = sen(t, 1, .19); f1 = np.cos(pi2 * t); bob = np.cos(pi2 * 2 * (t - .32)); c["pos"] = V(.024 * gi * Lg * s1, (-.034 + .016 * bob) * Lg, .012 * np.sin(pi2 * 2 * t)); y0 = -18 if mirando else -4
        c["quadril"] = giro(y0 * .5 - 6 * gi * f1, 4, -2.6 * gi * sen(t, 1, .08))
        if mirando: c.update(peito=giro(-31 + 2 * f1, 14 + .8 * bob, 0), cabeca=giro(-3, 13, -8), ombros=(5, 12, 7, 6), arma=mira_arma(0, 0, .5 * s1, .4 * bob), polos=PM, guarda=.255, vira=.2)
        else: c.update(peito=giro(-7 + 6.5 * gi * f1, 7 + 1.2 * bob, 1.6 * gi * s1), cabeca=giro(1.2 * f1, 3 - .5 * bob, 0), ombros=(1 - bob, 3 - 3 * f1, 1 - bob, 3 + 3 * f1), arma=no_peito(baixo[0], baixo[1], .7, 2.5 * s1, dx=(.006 * s1, .007 * np.cos(pi2 * 2 * (t - .40)), 0)), polos=PB)
        return c
    def correr(t):
        rola = [(0, 8), (.07, 0), (.17, 0), (.36, -48), (.50, -62), (.72, -30), (.92, 6)]; alto = [(0, 0), (.30, .27 * Lg), (.55, .25 * Lg), (.85, .07 * Lg), (1, 0)]
        c = dict(pes=(passada(t, Tr, vr, .34, rola, alto, "l", ab * .5, 3), passada(t + .5, Tr, vr, .34, rola, alto, "r", ab * .5, 3)))
        f1 = np.cos(pi2 * (t - .02)); s1 = sen(t, 1, .12); bob = -np.cos(pi2 * 2 * (t - .17)); c["pos"] = V(.016 * gi * s1, (-.075 + .034 * bob) * Lg, .03); c["quadril"] = giro(-9 * f1, 12, -3.5 * gi * sen(t, 1, .05))
        c.update(peito=giro(-6 + 12 * f1, 19 - 2.2 * bob, 2.5 * s1), cabeca=giro(2 * f1, 7 - bob, 0), ombros=(2 - 2 * bob, 4 - 6 * f1, 2 - 2 * bob, 4 + 6 * f1), arma=no_peito(porte[0], porte[1], .85, 4 * s1, dx=(.012 * f1, .016 * -np.cos(pi2 * 2 * (t - .26)), 0)), polos=((.6, -.55, -.35), (-.7, -.5, -.4)), guarda=.27); return c
    def mistura(a, c, w):   # leva a pose a até c
        if w <= 0: return a
        o = dict(a); m = lambda x, y: x * (1 - w) + y * w
        for k in ("quadril", "peito", "cabeca"): o[k] = slerp(a[k], c[k], w)
        o["pos"] = m(a["pos"], c["pos"]); o["ombros"] = tuple(m(np.array(a["ombros"], float), np.array(c["ombros"], float))); o["polos"] = tuple(m(np.array(x, float), np.array(y, float)) for x, y in zip(a["polos"], c["polos"])); o["pes"] = tuple((m(x[0], y[0]), slerp(x[1], y[1], w), m(x[2], y[2])) for x, y in zip(a["pes"], c["pes"])); o["guarda"] = m(a.get("guarda", .245), c.get("guarda", .245)); fa, fc = a["arma"], c["arma"]
        def g(P, D): (A, p), (B, q) = fa(P, D), fc(P, D); return slerp(A, B, w), m(p, q)
        o["arma"] = g; return o
    def ferido(t):
        a = parado(0); k = curva(t, [(0, 0.), (.18, 1.), (.42, .55), (.7, .12), (1, 0.)], False); q = curva(t, [(0, 0.), (.28, 1.), (.55, .4), (1, 0.)], False); a["pos"] = a["pos"] + V(-.03 * k, -.05 * q * Lg, -.075 * k); a["quadril"] = giro(-10 - 8 * k, 3 - 5 * k, 2 * k); a["peito"] = giro(-14 - 24 * k, 7 - 19 * k + 9 * q, 7 * k); a["cabeca"] = giro(2 - 12 * q, 2 - 12 * k + 20 * q, 9 * q); a["ombros"] = (1 + 6 * k, 4 - 4 * k, 1 + 9 * k, 2 - 8 * k)
        a["arma"] = no_peito((.42 + .12 * k, -.52 + .34 * k, .74), (-.105, .03 + .035 * k, .25), rola=-12 * k); return a
    def morrer(t):   # tranco, joelhos cedem, cai de costas, assenta
        a = parado(0); s_ = t * Dm; h = lambda ks: curva(s_ / Dm, [(x / Dm, y) for x, y in ks], False); ch = b.chao; m = Lg
        tr = h([(0, 0), (.12, 1), (.35, .5), (.8, 0)]); q = h([(0, 0), (.15, .06), (.55, .55), (.88, 1), (1.02, .965), (1.15, 1)]); esp = b.P["pelvis"][1] - ch
        sobra = {"colosso": .06, "marreta": .06, "faisca": .06, "sentinela": .03}.get(nome, 0)   # mochila e placas nas costas
        a["pos"] = V(.03 * q, -(.035 + h([(0, 0), (.2, .07), (.55, .52), (.88, 1), (1.02, .975), (1.15, 1)]) * (esp - .135 * K - .035 - sobra)), -h([(0, 0), (.15, .05), (.55, .33), (.9, .60), (1.15, .62)]) * m)
        a["quadril"] = giro(-10 - 6 * tr + 14 * q, 3 - 12 * tr - h([(0, 0), (.25, 6), (.6, 52), (.92, 86), (1.15, 85)]), 5 * q); pt = h([(0, 0), (.12, 14), (.3, 8), (.6, 36), (.95, 80), (1.08, 74), (1.25, 77)]); a["peito"] = giro(-14 - 14 * tr + 14 * q, 7 - pt, 6 * tr - 3 * q)
        a["cabeca"] = giro(2 - 10 * tr + 34 * h([(0, 0), (.8, 0), (1.25, 1)]), 2 + h([(0, 0), (.12, -16), (.45, 14), (.8, -28), (1.0, -80), (1.12, -68), (1.35, -73)]), 0); a["ombros"] = (1 + 5 * q, 4 - 4 * q, 1 + 5 * q, 2 - 4 * q)
        d1 = h([(.3, 0), (.95, 1), (1.3, 1)]); d2 = h([(.2, 0), (.8, 1), (1.3, 1)])
        a["pes"] = (b.pe("l", ab + .01 + .07 * d1, (.13 + .10 * d1) * m, 8 + 14 * d1, 46 * d1 + .01, .0), b.pe("r", -ab - .02 - .10 * d2, (-.13 + .02 * d2) * m + .02, -28 - 8 * d2, .01 + 4 * d2, .0)); a["joelho"] = (.35 * d1, -.55 * d2)
        g0 = a["arma"]; w = h([(.25, 0), (.98, 1), (1.3, 1)]); y_ = h([(0, 0), (.3, .06), (.7, .10), (.98, 0), (1.08, .02), (1.2, 0)]); Af = np.stack([V(0, 1, 0), nz(V(-.97, 0, -.25)), nz(V(-.25, 0, .97))], 1); pf = V(-.50 * K, ch + .055 * e, a["pos"][2] * 1 - .02 * K)
        def g(P, D): A, p = g0(P, D); return slerp(A, Af, w), p * (1 - w) + pf * w + V(0, y_, 0)
        a["arma"] = g; a["solta"] = h([(.12, 0), (.5, 1), (1.3, 1)]); L = h([(.3, 0), (1.0, 1), (1.3, 1)]); al = V(.42 * K, 1.25 * K, .30 * K) * (1 - L) + V(.62 * K, ch + .075 * K, a["pos"][2] - .34 * K) * L; a["livre"] = (al, nz(V(.8, .5 * (1 - L) - .06, .3 - .5 * L)), nz(V(.1, .25 + .75 * L, 1 - L))); a["polos"] = ((.7 - .1 * q, -.5 + .2 * q, -.12 - .5 * q), (-.75, -.42 + .1 * q, -.22 - .5 * q)); return a
    Dm = 1.7 * rt ** .5
    olha, torce, peso = {"lince": (-14, 8, 1), "falcao": (10, 0, .6), "marreta": (0, -6, .4), "faisca": (-8, 10, 1.1), "sentinela": (8, 0, .5), "colosso": (4, 0, .3)}[nome]
    def exibir(t):
        r = respira(t, 2); w = sen(t, 1); mec = nome in ("sentinela", "colosso"); oy = olha * .5 + (curva(t, [(0, 0.), (.22, 0.), (.28, 13.), (.55, 13.), (.62, -9.), (.92, -9.)]) if mec else 4 * sen(t, 1, .3) + 2 * sen(t, 2, .1))
        return dict(pos=V((-.028 * peso + .010 * w) * gi, -.022 * Lg - .0025 * r, 0), quadril=giro(-4 + torce * .5, 1.5, 2.2 * peso + .7 * w), peito=giro(torce - 5 + 1.2 * w, 3.5 - 1.5 * r, -2.2 * peso - .6 * w), cabeca=giro(oy, 1 - .5 * r + 1.2 * sen(t, 1, .6), -1.2 * w), ombros=(2 * r + 1, 2, 2 * r + 1, 1),
            pes=(b.pe("l", ab + .055, .05 * Lg, 16), b.pe("r", -ab - .035, -.045 * Lg, -20)), arma=no_peito(mostra, (-.115, .02, .265), .75, dx=(.003 * w, .005 * sen(t, 2, -.06), 0)), polos=PB)
    L_ = [("parado", 3.0 * rt, parado, 1), ("andar", Tw, andar, 1), ("correr", Tr, correr, 1), ("mirar", 2.6 * rt, mirar, 1), ("andar_mira", Tw, lambda t: andar(t, True), 1), ("atirar", .3, atirar, 1), ("ferido", .6, ferido, 0), ("morrer", Dm, morrer, 0), ("exibir", 7.0, exibir, 1)]
    for n, d, f, c in L_:
        Q, T = b.anima(n, d, f, e, bool(c))
        if n == "parado": k = b.N[b.id["arma"]]; k["rotation"] = [float(x) for x in Q["arma"][0]]; k["translation"] = [float(x) for x in T["arma"][0]]

if __name__ == "__main__":
    ent, sai, nome = sys.argv[1:4]; b = Boneco(ent); b.j.pop("animations", None); print(nome, "altura %.2f" % b.alt)
    animacoes(b, nome); b.N[b.id["esqueleto"]]["translation"] = [0, -b.chao, 0]
    for m in b.j["materials"]:
        if m.get("alphaMode") == "BLEND": m["alphaMode"] = "MASK"; m["alphaCutoff"] = .42
    b.salva(sai); print("  passo: andar %.2f s %.2f m/s, correr %.2f s %.2f m/s, %.2f MB" % (*b.passo, (len(b.bin)) / 1e6))

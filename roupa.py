"""Peças de roupa e armadura montadas sobre o Corpo"""
from corpo import *
def ondas(t, a, f, g=.35, s=0.):   # dobras do pano em volta do membro
    p = 2 * np.pi * (t * f + g * np.sin(a + s) + .13 * np.sin(2.3 * a + 1.7 + s) + .10 * np.sin(t * f * 5 + a * 2)); return (np.abs(np.sin(p / 2)) ** .7 - .55)
def calca(c, mat, folga=.012, zi=.27, larga=1., cont=.0016, uvf=None):
    t = c.al(c.o("thigh_l"), c.o("foot_l")); z = c.Z; k = S(t, .05, .3); lado = np.sign(c.V[:, 0]); d = np.minimum((c.zp + .075 - z) * 1., z - zi); d = np.minimum(d, .5 - c.wb)
    off = folga - .006 * S(z, c.zp + .01, c.zp + .06) + .010 * k * larga + .016 * larga * np.exp(-((z - zi - .075) / .05) ** 2) - .006 * S(z, zi + .03, zi); D = ondas(t, c.ap, 9, .30, lado) * (.0045 * S(t, .08, .3) + .006 * np.exp(-((t - .52) / .10) ** 2) + .007 * np.exp(-((z - zi - .07) / .06) ** 2)); return c.casca("calca", d, off, mat, 10, .012, D, cont, uv=uvf)
def blusa(c, mat, folga=.012, barra=.02, punho=.93, solta=1., abre=None, nome="blusa", gola=.0, cont=.0016, manga=0., uvf=None):
    t = np.where(c.braco < 1, np.clip(c.braco, 0, 1) * .5, .5 + np.clip(c.ante, 0, 1.4) * .5); ta = np.where(c.braco < 1, c.braco * .5, .5 + c.ante * .5); fim = .5 + punho * .5; naoc = 1 - c.w("head", "neck") * 1.6
    d = np.minimum(np.where(c.wb > .5, (fim - ta) * .5, 1), np.where(c.wb < .5, c.Z - (c.zp + barra), 1)); d = np.minimum(d, .5 - c.wm); d = np.minimum(d, c.zn + .012 + gola - c.Z + .02 * S(c.Y, -.02, .06)); d = np.minimum(d, np.where(c.wb > .5, 1, .55 - c.wp))
    if abre is not None: d = np.minimum(d, np.where((c.Y < -.01) & (c.wb < .5), c.X - abre(c.Z), 1))
    bra = S(c.wb, .2, .8); off = folga + solta * bra * (.008 + .012 * np.exp(-((t - .52) / .13) ** 2) + .012 * np.exp(-((t - fim + .07) / .05) ** 2)) - .003 * bra * S(t, fim - .03, fim) + manga * bra + .006 * (1 - bra) * S(c.Z, c.zp + .16, c.zp + .06)
    D = bra * ondas(t, c.ab, 7, .35, np.sign(c.V[:, 0])) * (.004 + .007 * np.exp(-((t - .5) / .10) ** 2) + .007 * np.exp(-((t - fim + .08) / .06) ** 2)) * solta; tr = (1 - bra); D = D + tr * .006 * np.sin(c.Z * 60 + np.sin(c.V[:, 0] * 22 + 1) * 1.6) * S(c.Z, c.z2 + .10, c.zp) 
    return c.casca(nome, d, off, mat, 9, .012, D, cont, uv=uvf)
def anel_braco(c, nome, t0, t1, off, mat, lado=0, cont=.0012, antes=True, sup=3):
    ta = c.ante if antes else c.braco; d = np.minimum(ta - t0, t1 - ta) * .25; d = np.minimum(d, c.wb - .4); d = np.minimum(d, .7 - c.wm) if t1 < 1 else d; d = d if not lado else np.minimum(d, c.V[:, 0] * lado); return c.casca(nome, d, off, mat, sup, .008, None, cont)
def anel_perna(c, nome, z0, z1, off, mat, lado=0, cont=.0012, sup=4, frente=None):
    d = np.minimum(c.Z - z0, z1 - c.Z); d = np.minimum(d, c.wp * .5 - .15); d = d if not lado else np.minimum(d, c.V[:, 0] * lado); d = d if frente is None else np.minimum(d, frente - c.Y); return c.casca(nome, d, off, mat, sup, .008, None, cont)
def placa(c, nome, osso_a, osso_b, t0, t1, off, mat, ang=0., abre=1.2, cont=.0014, sup=16, quina=3., lado=0, curva=0., uvf=None):
    """chapa arredondada sobre um membro: recorte em superelipse no plano (comprimento, ângulo)"""
    t = c.al(c.o(osso_a), c.o(osso_b)); a = c.volta(osso_a, osso_b); da = (a - ang + np.pi) % (2 * np.pi) - np.pi; u = (t - (t0 + t1) / 2) / ((t1 - t0) / 2); r = (np.abs(u) ** quina + np.abs(da / (abre * (1 - curva * u))) ** quina) ** (1 / quina); m = c.w(*(x[:-2] for x in (osso_a, osso_b)[:1])) if False else (c.wb if "arm" in osso_a else c.wp); d = np.minimum(1 - r, (m - .25)) * .1; d = d if 'arm' in osso_a else np.minimum(d, c.X - .058 * (c.zp / .95) ** 2.5); d = d if not lado else np.minimum(d, c.V[:, 0] * lado); return c.casca(nome, d, off, mat, sup, .010, None, cont, uv=uvf)
def tronco(c, nome, f, off, mat, sup=20, cont=.0016, borda=.014, wmax=.45):
    d = np.minimum(np.minimum(f, (wmax - c.wb) * .3), (.6 - c.w("head", "neck")) * .3); return c.casca(nome, d, off, mat, sup, borda, None, cont)
def colete(c, mat, off=.024, baixo=None, larg=.150, frente_alta=.065, cont=.0016, nome="colete"):
    baixo = c.z2 - .015 if baixo is None else baixo; topo = c.zn - frente_alta; cava = larg - .03 * S(c.Z, c.z3 + .05, c.z3 + .16); f = np.minimum(np.minimum(c.Z - baixo, topo - c.Z + (.03 * (c.Y > 0))), np.where(c.Z > c.z3 + .02, cava - c.X, 1)); return tronco(c, nome, f, off, mat, 24, cont)
def gola(c, nome, mat, z0=-.045, alt=.075, r0=(.088, .080), r1=(.082, .078), abre=0., cy=None, esp=.007, osso="spine_03", cont=.0014, bico=0.):
    """gola em anel com abertura na frente (graus)"""
    n = 72; a = np.radians(np.linspace(abre / 2, 360 - abre / 2, n)) if abre else np.linspace(0, 2 * np.pi, n); cy = c.o("neck_01")[1] - .004 if cy is None else cy; V = []; H = np.linspace(0, 1, 9); fr = np.cos(a)
    for e, hs in ((0, H), (-esp, H[::-1])):
        for h_ in hs:
            rx, ry = r0[0] + (r1[0] - r0[0]) * h_ + e, r0[1] + (r1[1] - r0[1]) * h_ + e; z = c.zn + z0 - .028 * fr * (1 - h_) + h_ * alt * (1 + bico * np.maximum(fr, 0)) - .012 * fr * h_; V.append(np.c_[np.sin(a) * rx, cy - np.cos(a) * ry - (1 - h_) * .012 * fr, z])
    V = np.concatenate(V); F = grade(18, n); F = np.r_[F, np.c_[17 * n + np.arange(n - 1), 17 * n + np.arange(1, n), np.arange(1, n), np.arange(n - 1)]]; m = Malha(nome, V, F[:, ::-1], mat, cont=cont)
    if abre:
        for i in (0, n - 1): m.F = np.r_[m.F, [[i + n * j, i + n * (j + 1), i + n * (16 - j), i + n * (17 - j)] for j in range(8)]]
    c.poe([m], osso); return m
def capuz_baixo(c, mat, forro, r=.050, osso="spine_03"):
    y0 = c.o("neck_01")[1]; z = c.zn; P = catmull([A(.045, y0 - .118, z - .125), A(.085, y0 - .085, z - .060), A(.112, y0 - .005, z - .002), A(.080, y0 + .085, z + .012), A(0, y0 + .115, z + .012), A(-.080, y0 + .085, z + .012), A(-.112, y0 - .005, z - .002), A(-.085, y0 - .085, z - .060), A(-.045, y0 - .118, z - .125)], 60); t = np.linspace(-1, 1, 60); R = r * (.42 + .58 * (1 - np.abs(t) ** 2.4)); O = nz(P - A(0, y0, z - .02)); m = tubo("capuz", P, R, mat, 16, O, .72, osso=osso, cont=.0016); m.V[:, 2] += .010 * np.sin(np.arange(len(m.V)) * .11) * 0
    Q = catmull([A(.06, y0 + .10, z - .02), A(.05, y0 + .150, z - .06), A(0, y0 + .165, z - .10), A(-.05, y0 + .150, z - .06), A(-.06, y0 + .10, z - .02)], 24); m2 = tubo("capuz2", Q, r * .95, mat, 14, A(0, 1, .3), .6, osso=osso, cont=.0016); c.poe([m, m2], osso)
    for s in (1, -1): q = catmull([A(s * .040, y0 - .122, z - .125), A(s * .042, y0 - .150, z - .18), A(s * .040, y0 - .150, z - .25)], 12); c.poe([tubo("cordao", q, .0035, forro, 8, cont=.0009), tubo("ponteira", [q[-1], q[-1] - A(0, 0, .018)], .005, forro, 8, cont=.0009)], osso)
def luvas(c, mat, mat2=None, t0=.90):
    c.casca("luva", np.minimum(c.wb - .5, np.where(c.wm > .5, 1, c.ante - t0) * .3), .0032, mat, 2, .004, None, .0009)
    if mat2: anel_braco(c, "punho", t0 - .03, .985, .010, mat2)
    for l in ("l", "r"):
        a, b = c.o("index_01_" + l), c.o("pinky_01_" + l); h_ = c.o("hand_" + l)
def bota(c, cor, sola, tira, cano=.285, bico=None, led=None):
    for l, s in (("l", 1), ("r", -1)):
        f, b = c.o("foot_" + l), c.o("ball_" + l); fw = nz((b - f) * (1, 1, 0)); si = np.cross(A(0, 0, 1), fw); o = A(f[0], f[1], 0); k = c.k; ms = []
        def loft(nome, H, W_, mat, z0, mx=1., topo=True, cont=.0016, u0=-.078, u1=.196):
            u = np.r_[u0, u0 + .004, np.linspace(u0 + .014, u1 - .014, 22), u1 - .004, u1]; g = (u - u0) / (u1 - u0); w = W_(g); h_ = H(g); a = np.linspace(-.5 * np.pi, 1.5 * np.pi, 28, endpoint=False); V = []
            for ui, wi, hi in zip(u, w, h_): X = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .72 * wi * mx; Zz = z0 + (hi - z0) * (.5 + .5 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (.62 if topo else .35)); V.append(o + fw * ui + si * X[:, None] + A(0, 0, 1) * Zz[:, None])
            V = np.concatenate(V); F = grade(len(u), 28, True); V = np.r_[V, V[:28].mean(0)[None], V[-28:].mean(0)[None]]; n = len(u) * 28; j = np.arange(28); q = (j + 1) % 28; F = np.r_[F, np.c_[q, j, np.full(28, n), -np.ones(28, int)], np.c_[n - 28 + j, n - 28 + q, np.full(28, n + 1), -np.ones(28, int)]]; return Malha(nome, V, F, mat, cont=cont)
        from cabeca import crv
        W_ = crv([(0, .020), (.03, .030), (.12, .037), (.35, .034), (.55, .040), (.74, .046), (.88, .040), (.96, .028), (1, .012)]); H = crv([(0, .085), (.08, .105), (.25, .118), (.40, .110), (.55, .088), (.72, .070), (.88, .062), (.96, .050), (1, .036)])
        ms += [loft("pe", H, W_, cor, .012), loft("sola", lambda g: .030 + 0 * g + .006 * S(g, .85, 1), lambda g: W_(g) + .006, sola, 0., topo=False, u0=-.086, u1=.203)]
        if bico: ms.append(loft("bico", lambda g: H(.70 + .30 * g) + .004, lambda g: W_(.70 + .30 * g) + .004, bico, .026, u0=.110, u1=.2005))
        J = c.o("calf_" + l); d = nz(J - f); L = (cano - f[2]) / d[2]; t = np.linspace(-.035, L, 12); P = f + d * t[:, None] + fw * (.006 - .010 * S(t, 0, L))[:, None]; r = .047 + .014 * S(t, .02, L); ca = tubo("cano", P, r, cor, 24, fw, 1.14, cont=.0016); ms.append(ca)
        for q, h_ in (((L - .012), .022), ((.045), .020)): i = f + d * q + fw * (.006 - .010 * S(q, 0, L)); rr = .047 + .014 * S(q, .02, L) + .0045; ms.append(tubo("tira", [i - d * h_ / 2, i - d * h_ / 2 * .9, i + d * h_ / 2 * .9, i + d * h_ / 2], [rr - .003, rr, rr, rr - .003], tira, 24, fw, 1.13, cont=.0012)); cx_ = caixa((0, 0, 0), (.026, .008, h_ * 1.1), .002, None, "fivela"); Rm = np.stack([si, -fw * -1, A(0, 0, 1)], 1); cx_.V = cx_.V @ Rm.T + i + fw * (rr * 1.13 + .003); cx_.N = None; cx_ = dura(cx_); cx_.cont = .001; ms.append(cx_)
        if led: i = f + d * .11; ms.append(tubo("led", [i - d * .004, i + d * .004], .062, led, 24, fw, 1.13, cont=0))
        for m in ms:
            w = np.zeros((len(m.V), len(c.nomes)), np.float32); t_ = S((m.V - b) @ fw, -.02, .02) if m.nome not in ("cano", "tira", "led", "cx") else np.zeros(len(m.V)); a_ = S((m.V - f) @ d, -.01, .05) * (m.nome != "sola"); w[:, c.id["ball_" + l]] = t_; w[:, c.id["foot_" + l]] = (1 - t_) * (1 - a_); w[:, c.id["calf_" + l]] = (1 - t_) * a_; m.w = w; c.pecas.append(m)
def bolsa(w, h_, t, mat, aba=None, fecho=None): r = [caixa((0, 0, t / 2), (w, h_, t), min(.012, t * .3), None, mat), caixa((0, h_ * .33, t * .62), (w * 1.06, h_ * .38, t * .98), .008, None, aba or mat)]; r += [caixa((0, h_ * .17, t * 1.10), (w * .26, h_ * .16, .008), .002, None, fecho)] if fecho else []; return r
def capa(c, mat, forro, comp=.50):
    """capa curta de ombro: do pescoço, por cima dos ombros, caindo atrás"""
    ab_ = np.where(c.Y < .0, c.X - .052 - .10 * S(c.zn - c.Z, .04, .20), 1); f = np.where(c.wb > .5, (.56 - c.braco) * .28, c.Z - np.where(c.Y < .02, c.zn - .19, c.zn - .16)); f = np.minimum(np.minimum(f, ab_), c.zn + .004 - c.Z)
    c.casca("capinha", f, .025 + .016 * S(np.where(c.wb > .5, c.braco, 0), .1, .5), mat, 22, .012, None, .0018, uv=U(f))
    y0 = c.o("neck_01")[1] + .005; n, m_ = 90, 34; az = np.radians(np.linspace(-84, 84, n)); V = []; tq = np.linspace(0, 1, m_)   # 0 = costas
    for t in tq:
        q = S(t, 0, .30); on = np.sin(np.degrees(az) * .13) * .5 + np.sin(np.degrees(az) * .071 + 1) * .5; ab = np.abs(np.degrees(az)); cp = comp * (1 - .20 * S(ab, 50, 84)); sx, sy = np.sin(az), np.cos(az); rx = .080 + .130 * q + .050 * S(t, .3, 1); ry = .078 + .066 * q + .085 * S(t, .25, 1) * (sy > 0); lar = 1 + .055 * on * S(t, .25, 1); z = c.zn + .016 - .03 - (.022 * S(t, 0, .12) + .046 * S(t, .10, .32)) * (1 - .15 * sy) - (np.maximum(t - .22, 0) / .78) * cp; V.append(np.c_[sx * rx * lar, y0 + .012 * q + sy * ry * lar, z])
    V = np.concatenate(V); F = grade(m_, n); N = normais(V, np.r_[F[:, :3], F[:, [0, 2, 3]]]); s = 1 if (N[n * 20 + 45] @ A(0, 1, 0)) > 0 else -1; F = F if s > 0 else F[:, ::-1]; N = N * s; k = len(V); V2 = np.r_[V, V - N * .006]; bd = [(i, i + 1) for i in range(n - 1)], [(k - n + i, k - n + i + 1) for i in range(n - 1)], [(i * n, (i + 1) * n) for i in range(m_ - 1)], [(i * n + n - 1, (i + 1) * n + n - 1) for i in range(m_ - 1)]; Q = np.array([(a, b, b + k, a + k) for g in bd for a, b in g]); m = Malha("capa", V2, F, mat, cont=.0018); f2 = Malha("forro", V2, np.r_[F[:, ::-1] + k, Q], forro, cont=.0018)
    b = []; T2 = grade(4, n) + (m_ - 5) * n; T2 = T2 if s > 0 else T2[:, ::-1]; V3 = V + N * .0012; f3 = Malha("barrac", V3, T2, "acento", cont=0); us = np.unique(T2); mp = np.zeros(len(V3), int); mp[us] = np.arange(len(us)); f3 = Malha("barrac", V3[us], mp[T2], "acento", cont=0); c.poe([m, f2, f3], "spine_03")

U = lambda f: np.c_[np.clip(.5 + f / .4, .001, .999), np.full(len(f), .5)]   # campo em metros vira coordenada de cor
def cinto(c, mat, off=.027, z=.035, h_=.020, fivela="fivela"):
    m = tronco(c, "cinto", h_ - np.abs(c.Z - c.zp - z), off, mat, 14, .0012, .008); c.assenta([caixa((0, 0, .003), (.058, .044, .012), .004, None, fivela), caixa((0, 0, .010), (.030, .022, .008), .003, None, "acento")], (0, -.4, c.zp + z), (0, 1, 0), "pelvis", [m]); return m
def na(c, *nomes): return [m for m in c.pecas if m.nome in nomes]

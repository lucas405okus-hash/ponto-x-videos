"""Cabeça anime adulta esculpida por curvas (unidade = altura da cabeça, queixo em z=0, frente -Y), olhos encaixados na superfície e cabelo em mechas."""
from forma import *
def crv(ks):
    x, y = np.array(ks, float).T; d = np.diff(y) / np.diff(x); m = np.r_[d[0], np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / (d[1:] + d[:-1] + 1e-12), 0), d[-1]]
    def f(t):
        t = np.clip(t, x[0], x[-1]); i = np.clip(np.searchsorted(x, t, "right") - 1, 0, len(x) - 2); h = x[i+1] - x[i]; u = (t - x[i]) / h
        return (2*u**3-3*u**2+1)*y[i] + (u**3-2*u**2+u)*h*m[i] + (-2*u**3+3*u**2)*y[i+1] + (u**3-u**2)*h*m[i+1]
    return f
class Rosto:
    def __init__(s, larg=1., queixo=1., olho=(.158, .425), rx=.104, abre=1., inclina=0.):
        s.w = crv([(0, .030), (.018, .066 * queixo), (.05, .112 * queixo), (.10, .172 * queixo), (.16, .230), (.23, .277), (.32, .309), (.42, .326), (.55, .345), (.68, .347), (.80, .315), (.90, .235), (.965, .135), (1, .012)]); s.lg = larg
        s.f = crv([(0, -.262), (.018, -.292), (.05, -.312), (.09, -.316), (.125, -.314), (.16, -.324), (.20, -.327), (.26, -.338), (.36, -.346), (.44, -.350), (.53, -.374), (.64, -.388), (.75, -.368), (.85, -.300), (.93, -.190), (1, 0)])
        s.b = crv([(0, -.20), (.02, -.15), (.05, -.06), (.09, .03), (.13, .10), (.20, .20), (.30, .32), (.42, .41), (.55, .45), (.70, .435), (.82, .345), (.92, .205), (1, .02)])
        s.c = crv([(0, -.225), (.03, -.185), (.08, -.10), (.15, -.03), (.25, .01), (1, .02)]); s.n = 2.25; s.o = olho; s.rx = rx; s.abre = abre * 1.12; s.inc = inclina
    def relevo(s, x, z):
        ax = np.abs(x); nariz = crv([(0, 0), (.245, 0), (.262, .012), (.283, .040), (.31, .034), (.36, .017), (.43, .007), (.52, 0), (1, 0)])(z)
        y = -nariz * G(x, .024 + .012 * S(z, .40, .28)); y = y + .020 * np.exp(-((ax - s.o[0]) / .10) ** 2 - ((z - s.o[1]) / .062) ** 2)
        y = y - .006 * np.exp(-(x / .05) ** 2 - ((z - .150) / .022) ** 2) + .005 * np.exp(-(x / .06) ** 2 - ((z - .118) / .014) ** 2) - .008 * np.exp(-((ax - .20) / .08) ** 2 - ((z - .30) / .07) ** 2)
        return y
    def y(s, x, z):   # frente do rosto em (x,z)
        w = s.w(z) * s.lg; c, f = s.c(z), s.f(z); return c - (c - f) * np.clip(1 - np.clip(np.abs(x) / w, 0, .999) ** s.n, 0, 1) ** (1 / s.n) + s.relevo(x, z)
    def pele(s, mat="pele"):
        z = np.r_[np.linspace(0, .06, 12)[:-1], np.linspace(.06, .60, 80)[:-1], np.linspace(.60, 1, 30)]; na = 128; a = np.linspace(-np.pi, np.pi, na, endpoint=False); V = []
        for q in z:
            w, c = s.w(q) * s.lg, s.c(q); x = w * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / s.n); co = np.cos(a); y = np.where(co > 0, c - (c - s.f(q)) * np.abs(co) ** (2 / s.n), c + (s.b(q) - c) * np.abs(co) ** (2 / s.n)); y = y + s.relevo(x, q) * S(co, 0, .25); V.append(np.c_[x, y, np.full(na, q)])
        V = np.concatenate(V); F = grade(len(z), na, True); F = np.r_[F, np.c_[(np.arange(na) + 1) % na, np.arange(na), np.full(na, len(V)), -np.ones(na, int)]]; V = np.r_[V, [[0, -.23, -.006]]]
        m = Malha("pele", V, F, mat, uv=np.c_[np.clip(V[:, 0] / .8 + .5, 0, 1), np.where(V[:, 1] < .0, np.clip(V[:, 2], 0, 1), .97)]); N = m.normais(); C = nz((V - A(0, .02, .50)) / A(.36, .42, .50) ** 2 * A(1, 1, .45)); q = (S(-V[:, 1], .05, .22) * .72 * S(V[:, 2], .03, .12))[:, None]; m.N = nz(N * (1 - q) + C * q); return m
    # ---- desenhos colados na superfície ----
    def cola(s, nome, x, z, F, mat, sobe, uv=None): V = np.c_[x, s.y(x, z) - sobe, z]; return Malha(nome, V, F, mat, uv, cont=0, N=np.tile(A(0, -1, .0), (len(V), 1)))
    def palpebra(s, u, cima):   # u de -1 (canto de dentro) a 1 (canto de fora)
        if cima: z = crv([(-1, -.022), (-.86, .012), (-.55, .040), (-.1, .053), (.35, .049), (.75, .030), (1, .004)])(u)
        else: z = crv([(-1, -.022), (-.75, -.041), (-.3, -.050), (.2, -.052), (.62, -.043), (.9, -.018), (1, .004)])(u)
        return (z * (s.abre if cima else 1) + s.inc * u) 
    def olhos(s, seco=False):
        ms = []
        for l in (1, -1):
            u = np.linspace(-1, 1, 41); X = lambda u: l * (s.o[0] + u * s.rx); cz = s.o[1]; ord_ = lambda F: F if l > 0 else F[:, ::-1]
            up, lo = s.palpebra(u, 1), s.palpebra(u, 0); t = np.linspace(0, 1, 17)[:, None]; z = cz + lo + (up - lo) * t; x = np.broadcast_to(X(u), z.shape); ms.append(s.cola("olho", x.ravel(), z.ravel(), ord_(grade(17, 41)), "olho", .004, np.c_[((l * x - s.o[0]) / s.rx * .5 + .5).ravel() * .5 + (0 if l > 0 else .5), ((z - cz) / .16 + .5).ravel()]))
            def faixa(nome, u, za, zb, mat, sobe, gross=0):
                x = X(u); n = len(u); V = [np.c_[x, s.y(x, za) - sobe, za], np.c_[x, s.y(x, (za + zb) / 2) - sobe - gross, (za + zb) / 2], np.c_[x, s.y(x, zb) - sobe, zb]]; return Malha(nome, np.concatenate(V), ord_(grade(3, n)), mat, cont=0, N=np.tile(A(0, -1, 0), (3 * n, 1)))
            if seco: ms += [faixa("cilio", np.linspace(-1.06, 1.1, 45), cz + s.palpebra(np.linspace(-1.06, 1.1, 45), 1) - .002, cz + s.palpebra(np.linspace(-1.06, 1.1, 45), 1) + .014, "cilio", .006, .004), faixa("cilio2", u, cz + lo - .008, cz + lo + .001, "cilio", .006, .002)]; continue
            u2 = np.linspace(-1.03, 1.22, 61); b = s.palpebra(np.minimum(u2, 1), 1); g = crv([(-1.03, .000), (-.8, .009), (-.2, .017), (.4, .021), (.85, .026), (1.0, .022), (1.22, .0)])(u2); b = b + np.maximum(u2 - 1, 0) * .13; b = np.where(u2 > 1, b - .004 * S(u2, 1, 1.05), b); ms.append(faixa("cilio", u2, cz + b - .003 * S(u2, -1, -.7), cz + b + g, "cilio", .007, .010))
            for a0, c_, w_ in ((.70, .052, .10), (.93, .046, .10)):   # pontas dos cílios de fora
                q = np.linspace(0, 1, 9); ux = a0 + q * .28; zz = cz + s.palpebra(np.minimum(a0, 1), 1) + .012 + q * c_ * .72 - q * q * .006; ms.append(faixa("ponta", ux, zz - .012 * (1 - q) , zz + .005 * (1 - q) + 1e-4, "cilio", .009, .003))
            ux = np.linspace(.05, 1.0, 25); zz = cz + s.palpebra(ux, 0); gg = .0065 * S(ux, .05, .6); ms.append(faixa("cilio_b", ux, zz - gg, zz + .001, "cilio", .007, .002))
            ux = np.linspace(-.72, .80, 31); zz = cz + s.palpebra(ux, 1) + .034 + .004 * ux; gg = .0042 * np.sin(np.pi * (ux + .72) / 1.52) ** .6; ms.append(faixa("dobra", ux, zz, zz + gg, "linha", .003, 0))
        return ms
    def sobrancelha(s, alt=.532, ang=.012, arco=.012, g=.0125, mat="sobr"):
        ms = []
        for l in (1, -1):
            u = np.linspace(0, 1, 31); x = l * (.062 + u * .205); z = alt + ang * (u - .3) * 2 + arco * np.sin(np.pi * np.clip(u * 1.05, 0, 1)) ; e = g * np.minimum(1, (u + .10) * 5) * (1 - u ** 2.6) + 4e-4
            V = np.concatenate([np.c_[x, s.y(x, z + k * e / 2) - .005 - (.003 if k == 0 else 0), z + k * e / 2] for k in (-1, 0, 1)]); F = grade(3, 31); ms.append(Malha("sobr", V, F if l > 0 else F[:, ::-1], mat, cont=0, N=np.tile(A(0, -1, 0), (93, 1))))
        return ms
    def boca(s, larg=.052, sorri=.010, torto=.004, abre=0.):
        ms = []; u = np.linspace(-1, 1, 41); x = u * larg; z0 = .1755 + sorri * (np.abs(u) ** 2.2) - .003 * np.cos(u * np.pi) + torto * u; e = .0048 * (1 - .75 * np.abs(u) ** 2) + .0012; F = grade(2, 41)
        def fx(n, z1, z2, x, mat, sb): V = np.r_[np.c_[x, s.y(x, z1) - sb, z1], np.c_[x, s.y(x, z2) - sb, z2]]; ms.append(Malha(n, V, grade(2, len(x)), mat, cont=0, N=np.tile(A(0, -1, 0), (len(V), 1))))
        fx("boca", z0 - e / 2, z0 + e / 2, x, "boca", .003); q = np.linspace(-1, 1, 21); xx = q * larg * .42; g = .0040 * (1 - q * q); zz = .143 + .003 * q * q; fx("labio", zz - g / 2, zz + g / 2, xx, "linha", .002)
        q = np.linspace(-1, 1, 15); xx = q * .013 + .002; g = .0042 * (1 - q * q); fx("nariz", .259 + .002 * q * q - g / 2, .259 + .002 * q * q + g / 2, xx, "linha", .003); return ms

# ---------- cabelo ----------
CC, CR = A(0, .030, .575), A(.382, .462, .485)
def pc(az, el, off=0.):   # ponto no casco do cabelo (az 0 = frente, + = esquerda da pessoa)
    a, e = np.radians(az), np.radians(el); d = A(np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)); return CC + d * CR * (1 + off)
def pv(az, z, off=0.):   # abaixo do meio: desce reto
    a = np.radians(az); return A(np.sin(a) * CR[0] * (1 + off), CC[1] - np.cos(a) * CR[1] * (1 + off), z)
def mecha(P, larg, esp=.30, n=22, k=10, brilho=34, perfil=None, gira=0., ponta=.0, raiz=.55, curvo=.35):
    """mecha afilada: P = lista de ('az','el','off') ou xyz marcados com 'x'"""
    Q = np.array([p[1:] if p[0] == "x" else (pv(*p[1:]) if p[0] == "v" else pc(*p)) for p in P], float); C = catmull(Q, n); t = np.linspace(0, 1, n); T = nz(np.gradient(C, axis=0)); O = nz((C - CC) / CR ** 2); O = nz(O - T * (O * T).sum(1)[:, None])
    if gira: c_, s_ = np.cos(np.radians(gira * t)), np.sin(np.radians(gira * t)); O = O * c_[:, None] + np.cross(T, O) * s_[:, None]
    X = np.cross(T, O); w = larg * (raiz + (1 - raiz) * S(t, 0, .35)) * np.clip(1 - S(t, .38, 1.0) * (1 - ponta), 0, 1) ** .85 + 1e-4 if perfil is None else larg * perfil(t); a = np.linspace(0, 2 * np.pi, k, endpoint=False); cx, sx = np.cos(a), np.sin(a); h = np.where(sx > 0, sx ** .8 if False else np.abs(sx), -np.abs(sx) * .35)
    V = C[:, None] + X[:, None] * (cx[None, :, None] * w[:, None, None]) + O[:, None] * ((h[None] - curvo * cx[None] ** 2) * (w * esp)[:, None])[..., None]; V = V.reshape(-1, 3)
    el = np.degrees(np.arcsin(np.clip(nz((V - CC) / CR)[:, 2], -1, 1))); U = np.tile(cx, n); zg = np.tile(np.where(np.arange(k) % 2, 5.5, -4.), n); s_ = 1 - np.abs(el - brilho - zg - 4 * np.sin(Q[0, 0] * 60)) / 6.5 - .5 * np.abs(U) ** 2; F = grade(n, k, True); c = len(V); V = np.r_[V, C[:1], C[-1:]]; j = np.arange(k); q = (j + 1) % k
    F = np.r_[F, np.c_[q, j, np.full(k, c), -np.ones(k, int)], np.c_[(n - 1) * k + j, (n - 1) * k + q, np.full(k, c + 1), -np.ones(k, int)]]
    uv = np.c_[np.clip(np.r_[s_, 0, 0] * .5 + .5, .01, .99), np.r_[np.repeat(t, k), 0, 1]]; m = Malha("mecha", V, F, "cabelo", uv); acerta(m, C); m.risco = []
    if larg > .055:   # riscos finos que desenham os fios
        r_ = np.sin(Q[0, 0] * 91 + Q[-1, 0] * 53); R = V[:n * k].reshape(n, k, 3)
        for ang, a0, a1 in ((64 + 14 * r_, .10, .62), (118 + 10 * r_, .34, .93)):
            q = np.linspace(a0, a1, 24); e = .0045 * np.sin(np.pi * np.linspace(0.02, .98, 24)) ** .7; ij = q * (n - 1); i = np.clip(ij.astype(int), 0, n - 2); f_ = (ij - i)[:, None]; L = []
            for sg in (-1, 1):
                aa = ang / 360 * k + sg * e / np.maximum(w[i], .012) * k / 6.28; j_ = np.floor(aa).astype(int); g_ = (aa - j_)[:, None]; pt = lambda ii: R[ii, j_ % k] * (1 - g_) + R[ii, (j_ + 1) % k] * g_
                p_ = pt(i) * (1 - f_) + pt(i + 1) * f_; L.append(p_ + (O[i] * .0035))
            m.risco.append(Malha("risco", np.concatenate(L), grade(2, 24), "risco", cont=0, N=np.concatenate([O[i], O[i]])))
    return m
def acerta(m, C):   # faces para fora do eixo
    T = m.F[:, :3]; n = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]); g = m.V[T].mean(1); d = g - C[np.argmin(((g[:, None] - C[None]) ** 2).sum(2), 1)]
    if ((n * d).sum(1) < 0).mean() > .5: q = m.F[:, 3] >= 0; F = m.F.copy(); F[q] = F[q][:, ::-1]; F[~q] = F[~q][:, [2, 1, 0, 3]]; m.F = F
def touca(linha, off=.0, brilho=None):
    """casco do couro cabeludo; linha(az) = elevação da borda"""
    az = np.linspace(-180, 180, 96, endpoint=False); V = [];
    for t in np.linspace(0, 1, 26):
        for a in az: e = linha(a); V.append(pc(a, 90 + (e - 90) * t, off - .06 * S(t, .86, 1)))
    V = np.array(V); F = grade(26, 96, True)[:, ::-1]; m = Malha("touca", V, F, "cabelo", np.c_[np.full(len(V), .02), np.repeat(np.linspace(0, .5, 26), 96)]); acerta(m, np.array([CC])); return m

def _r(i): return np.sin(i * 12.9898) * 43758.5453 % 1 * 2 - 1   # variação fixa
def fundo_cabelo(ms, el_fim, larg=.105, passo=17, ini=72, off=.045, ponta_off=.03, alt=None):
    """camada de trás e dos lados, do topo até a borda"""
    for i, az in enumerate(np.arange(ini, 361 - ini, passo)):
        r = _r(i + 3); e = el_fim(az) if callable(el_fim) else el_fim; ms.append(mecha([(180 + (az - 180) * .72, 78, .01), (az, 48, off), (az + r * 2, 12, off + .02), (az + r * 3, e * .55, off + .01), (az + r * 5, e + r * 6, ponta_off + r * .02)], larg, .28))
def cab_lince():
    ms = [touca(lambda a: 40 - 34 * S(abs(a), 42, 74) - 40 * S(abs(a), 80, 130))]
    for i, az in enumerate(np.arange(78, 290, 15)):   # penteado para o rabo baixo
        lado = np.sign(180 - az) or 1; f = abs(180 - az) / 100; ms.append(mecha([(180 + (az - 180) * .80, 76, .015), (az, 46, .05), (180 + (az - 180) * .93, 8, .055), (180 + (az - 180) * .60, -28, .03), ("x", .05 * lado * f, .40, .14)], .105, .26, ponta=.45))
    ms.append(mecha([(12, 80, .03), (24, 58, .10), (14, 30, .15), (2, 6, .14), (-6, -14, .10)], .080, .30))   # franja repartida
    for a0, a1, a2, e, w in ((16, 40, 30, 0, .085), (22, 60, 50, -12, .085), (4, 2, -20, 2, .080), (0, -26, -40, -4, .090), (-6, -48, -58, -14, .088)): ms.append(mecha([(a0, 80, .03), (a1, 56, .09), ((a1 + a2) / 2, 26, .13), (a2, e, .10), (a2 + np.sign(a2) * 8, e - 13, .10)], w, .28))
    for s in (1, -1):   # mechas compridas ao lado do rosto
        ms.append(mecha([(s * 30, 76, .02), (s * 68, 46, .08), (s * 74, 8, .10), ("v", s * 66, .34, .06), ("v", s * 58, .14, -.02), ("v", s * 52, -.02, -.10)], .066, .32)); ms.append(mecha([(s * 40, 72, .02), (s * 82, 40, .07), (s * 86, 4, .09), ("v", s * 80, .34, .06), ("v", s * 74, .20, .0)], .072, .30))
    c = [mecha([("x", x0, .37, .17), ("x", .17 + x0, .46, .06), ("x", .36 + x1, .30, -.12), ("x", .44 + x1, -.02, -.20), ("x", .42 + x1, -.44, -.34), ("x", .37 + x1, -.68, -.66), ("x", .33 + x1 + dx, -.70, z)], w, .5, n=34, raiz=.7) for x0, x1, dx, z, w in ((0, .0, .0, -1.42, .145), (.05, .05, .05, -1.22, .105), (-.04, -.05, -.05, -1.30, .110), (.02, .02, .10, -1.06, .07))]
    a = np.linspace(0, 1, 6); [(setattr(m, 'nome', 'rabo'), [setattr(r_, 'nome', 'rabo') for r_ in m.risco]) for m in c]; ms += c; ms.append(tubo("elastico", [A(.02, .385, .165) + A(.10, .06, -.07) * t for t in a], .060, "led", 14, osso="head")); return ms
def cab_falcao():
    ms = [touca(lambda a: 40 - 30 * S(abs(a), 42, 72) - 38 * S(abs(a), 80, 130))]
    k = 0
    for el0, passo, off, comp in ((-10, 21, .06, 26), (18, 23, .11, 36), (44, 28, .15, 38)):   # camadas repicadas, pontas para fora
        for az in np.arange(66, 296, passo):
            k += 1; r = _r(k); az2 = az + r * 9 + (el0 > 0) * 7; ms.append(mecha([(180 + (az2 - 180) * .8, min(el0 + comp + 14, 84), off * .3), (az2, el0 + comp * .5, off), (az2 + r * 6, el0 - 4, off + .035), (az2 + r * 12, el0 - comp * .75, off + .17 + .05 * r)], .108, .30))
    for a0, a1, a2, e, w, o in ((10, 34, 24, -6, .085, .12), (4, 14, 6, -13, .080, .14), (-4, -8, -14, -3, .078, .13), (-8, -30, -34, -13, .088, .12), (16, 52, 46, -14, .085, .10), (-14, -52, -54, -10, .085, .10)): ms.append(mecha([(a0, 82, .05), (a1, 62, .15), ((a1 + a2) / 2, 34, .19), (a2, 10, o), (a2 - 5, e, o - .02)], w, .32))
    for a, b, w, z in ((-25, -50, .10, .30), (18, 46, .10, .30), (0, -8, .095, .33), (-150, -150, .10, .28), (150, 150, .10, .28), (75, 84, .10, .28), (-80, -84, .10, .28), (180, 176, .10, .30)): ms.append(mecha([(b, 86, .0), (b, 76, .10), (b, 62, .19), (b + 6, 50, z + .03)], w, .36))   # topo arrepiado
    for s in (1, -1): ms.append(mecha([(s * 44, 62, .04), (s * 70, 30, .08), (s * 72, 0, .08), ("v", s * 66, .38, .07), ("v", s * 61, .25, .05)], .062, .32))
    return ms
def cab_marreta():
    ms = [touca(lambda a: 40 - 32 * S(abs(a), 42, 72) - 40 * S(abs(a), 80, 130))]
    fundo_cabelo(ms, lambda a: -46, .11, 17, 70, .055, .05)
    for i, az in enumerate(np.arange(118, 250, 17)): r = _r(i); ms.append(mecha([(az, 20, .04), (az, -14, .07), ("v", az, .22, -.08), ("v", az + r * 6, .02 + .05 * r, -.06), ("v", az + r * 9, -.13 + .05 * r, .06)], .078, .32))   # nuca comprida
    for a0, a1, a2, e, w, o in ((-24, 6, 14, -16, .088, .14), (-26, -14, -4, -9, .085, .15), (-26, 26, 34, -26, .088, .12), (-28, 46, 52, -34, .085, .10), (-32, -36, -30, -2, .080, .11), (-36, -56, -52, -20, .085, .10)):
        m = mecha([(a0, 78, .04), (a1, 60, .13), ((a1 + a2) / 2, 32, .17), (a2, 6, o), (a2 + 3, e, o - .03)], w, .32); m.mat = "cabelo2" if a1 == 6 else "cabelo"; ms.append(m)
    m = mecha([(-26, 80, .06), (14, 66, .16), (24, 36, .20), (26, 8, .15), (30, -18, .11)], .045, .4); m.mat = "cabelo2"; ms.append(m)
    for s in (1, -1): ms.append(mecha([(s * 40, 66, .04), (s * 70, 36, .08), (s * 74, 2, .09), ("v", s * 67, .32, .06), ("v", s * 60, .12, .0)], .068, .32))
    return ms
def cab_faisca():
    ms = [touca(lambda a: 40 - 34 * S(abs(a), 42, 74) - 40 * S(abs(a), 80, 130))]
    for i, az in enumerate(np.arange(80, 282, 14.4)): r = _r(i); ms.append(mecha([(180 + (az - 180) * .75, 78, .02), (az, 48, .07), (az, 8, .10), ("v", az, .36, .10), ("v", az + r * 2, .17, .04), ("v", az + r * 3, .05 + r * .02, -.10)], .112, .26, ponta=.12))
    for i, (a, e) in enumerate(((-44, -13), (-29, -5), (-14, -9), (0, -3), (13, -9), (28, -5), (43, -13))): ms.append(mecha([(a * .5, 80, .03), (a * 1.05, 58, .10), (a * 1.1, 28, .125), (a * 1.05, e + 14, .10), (a + _r(i) * 4, e, .075)], .070, .30, ponta=.1))
    for s in (1, -1):
        ms.append(mecha([(s * 34, 76, .02), (s * 66, 48, .09), (s * 71, 8, .12), ("v", s * 69, .34, .11), ("v", s * 63, .16, .07), ("v", s * 52, .02, .02)], .082, .30, ponta=.05))
        ms.append(mecha([(s * 44, 72, .02), (s * 84, 42, .08), (s * 86, 4, .11), ("v", s * 84, .34, .11), ("v", s * 80, .15, .06), ("v", s * 70, .01, -.04)], .092, .28, ponta=.05))
    ms.append(mecha([(150, 72, .02), (80, 88, .12), (40, 76, .20), (52, 64, .27)], .030, .5)); return ms
def fones(led="led", mic=1, d=.405):
    ms = []
    for s in (1, -1):
        c = A(s * d, .055, .40)
        for r, h_, dx, m in ((.108, .085, 0, "borracha"), (.092, .05, .045, "dura"), (.066, .012, .076, led), (.050, .014, .080, "dura")): q = cil(c + A(s * dx, 0, 0), r, h_, "x", m, 24); ms.append(q)
        ms.append(caixa(c + A(s * .035, .0, .14), (.045, .055, .12), .012, None, "dura"))
    a = np.radians(np.linspace(-88, 88, 41)); P = np.c_[np.sin(a) * (d + .035), np.full(41, .055), .50 + np.cos(a) * .63]; ms.append(tubo("arco", P, .040, "borracha", 12, A(0, 1, 0) * 1., .42, osso="head"))
    if mic: P = catmull([A(mic * (d + .02), -.02, .34), A(mic * (d - .0), -.20, .24), A(mic * .25, -.36, .165), A(mic * .15, -.40, .155)], 16); ms += [tubo("haste", P, .0075, "borracha", 8), tubo("mic", [P[-1] + (P[-1] - P[-2]) * t for t in (0, .3, .8, 1.2)], [.012, .02, .02, .010], "borracha", 10)]
    return ms

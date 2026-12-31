"""python3 ceu.py <saida.png>: céu azul com nuvens de volume (raios marchados em ruído 3D), meia esfera de cima, 2048x527"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 1); L, A = 2048, 527; N = 96
def ruido(n, celulas):
    g = rng.random((celulas,) * 3); q = np.arange(n) * celulas / n
    return map_coordinates(g, np.meshgrid(q, q, q, indexing="ij"), order=3, mode="grid-wrap")
def worley(n, c):
    p = rng.random((c, c, c, 3)); q = (np.arange(n) + .5) * c / n; X = np.stack(np.meshgrid(q, q, q, indexing="ij"), -1); i = X.astype(int); d = np.full((n,) * 3, 9.)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for e in (-1, 0, 1):
                k = i + [a, b, e]; m = k % c; d = np.minimum(d, ((p[m[..., 0], m[..., 1], m[..., 2]] + k - X) ** 2).sum(-1))
    return 1 - np.clip(np.sqrt(d), 0, 1)
forma = .55 * worley(N, 4) + .28 * worley(N, 8) + .17 * worley(N, 16); forma = (forma - forma.min()) / np.ptp(forma)
fino = .6 * worley(N, 10) + .4 * worley(N, 20)
g2 = lambda c: map_coordinates(rng.random((c, c)), np.meshgrid(np.arange(256) * c / 256, np.arange(256) * c / 256, indexing="ij"), order=3, mode="grid-wrap")
cobre = .7 * g2(13) + .3 * g2(27); cobre = (cobre - cobre.min()) / np.ptp(cobre)
B, T = 1.5, 2.45   # base e topo das nuvens (km)
def dens(p, detalhe=True):
    h = (p[2] - B) / (T - B); am = lambda v, s: map_coordinates(v, [p[0] * s, p[1] * s, p[2] * s], order=1, mode="grid-wrap")
    c = map_coordinates(cobre, [p[0] * 256 / 26., p[1] * 256 / 26.], order=1, mode="grid-wrap")
    c = np.clip((c - .53) / .27, 0, 1); perfil = np.clip(h / .10, 0, 1) * np.clip((c * 1.15 - h) / .35, 0, 1)
    d = am(forma, N / 3.0) - (1 - .80 * perfil)
    if detalhe: d = d - (1 - am(fino, N / 1.0)) * .36 * np.clip(1 - d * 2.5, 0, 1)
    return np.clip(d * 3.4, 0, 1) * (perfil > 0)
az = ((np.arange(L) + .5) / L - .5) * 2 * np.pi; el = np.pi / 2 - (np.arange(A) + .5) / A * .515 * np.pi
AZ, EL = np.meshgrid(az, el); D = np.stack([np.sin(AZ) * np.cos(EL), -np.cos(AZ) * np.cos(EL), np.sin(EL)])
sol = np.array([-.455, .747, .485]); sol = sol / np.linalg.norm(sol)   # mesmo sol do mapa (x, z, altura)
alto = np.clip(D[2], 0, 1); cs = np.tensordot(sol, D, 1)
# céu limpo: azul fundo no alto, claro no horizonte
zen, meio, hor = np.array([.045, .175, .56]), np.array([.13, .37, .80]), np.array([.55, .76, .95]); t = alto[..., None]
limpo = np.where(t > .32, meio + (zen - meio) * np.clip((t - .32) / .68, 0, 1) ** .8, hor + (meio - hor) * np.clip(t / .32, 0, 1) ** .62)
limpo = limpo + np.clip(cs, 0, 1)[..., None] ** 9 * [.20, .17, .12] + np.clip(cs, 0, 1)[..., None] ** 180 * [.9, .85, .7] + (cs > .99965)[..., None] * 3.
v = alto > .055; d = D[:, v]; n = d.shape[1]; PA = 56
t0, t1 = B / d[2], np.minimum(T / d[2], B / d[2] + 9); passo = (t1 - t0) / PA; tr = np.ones(n); cor = np.zeros((n, 3)); jit = rng.random(n)
g_ = np.clip(cs[v], -1, 1); hg = lambda k: (1 - k * k) / (1 + k * k - 2 * k * g_) ** 1.5; fase = .55 + .28 * np.minimum(hg(.6), 5)
for i in range(PA):
    vivo = np.where(tr > .015)[0]
    if len(vivo) == 0: break
    p = d[:, vivo] * (t0 + (i + jit) * passo)[vivo]; p = p + np.array([3., 1., 0])[:, None]; de = dens(p); q = np.where(de > .004)[0]
    if len(q) == 0: continue
    pp = p[:, q]; ii = vivo[q]; so = np.zeros(len(q))
    for s, w in ((.05, .06), (.13, .10), (.28, .18), (.55, .3)): so += dens(pp + sol[:, None] * s, False) * w
    luz = np.exp(-so * 4.5) * .7 + np.exp(-so * .9) * .3; h = np.clip((pp[2] - B) / (T - B), 0, 1)
    po = 1 - .45 * np.exp(-de[q] * 9); a = 1 - np.exp(-de[q] * passo[ii] * 11)
    c = (luz * fase[ii] * po)[:, None] * [1.5, 1.45, 1.36] + (.46 + .34 * h)[:, None] * [.80, .89, 1.0]
    cor[ii] += (tr[ii] * a)[:, None] * c; tr[ii] *= 1 - a
r = limpo.copy(); dist = t0; some = np.exp(-np.clip(dist - 5, 0, None) / 9)[:, None]   # nuvem longe se mistura no ar
op = (1 - tr)[:, None]; r[v] = limpo[v] * (1 - op * some) + cor * some
r = r / (1 + np.clip(r - .8, 0, None) * .55)
im = np.clip(r / 1.6, 0, 1) ** (1 / 2.2)   # o shader desfaz: cor^2.2 * 1.6
Image.fromarray((im * 255 + rng.random(im.shape)).clip(0, 255).astype(np.uint8)).save(sys.argv[1], optimize=True)

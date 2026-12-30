# Relevo do Vale: alturas em metros numa grade de 1 m, caminhos, pesos de textura.
# Norte (-z) é o planalto com a encosta, o posto fica no meio e o rio corre ao sul (+z).
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, zoom, distance_transform_edt
MX, MZ = 96, 80                       # meia medida da grade
JX, JZ0, JZ1 = 55.0, -39.0, 39.0      # área de jogo
AGUA = -3.12
X, Z = np.meshgrid(np.arange(-MX, MX + 1, dtype=np.float32), np.arange(-MZ, MZ + 1, dtype=np.float32))
def S(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ruido(rng, escala, forma=X.shape, oit=1, passo=1.0):
    r = np.zeros(forma, np.float32); amp = 1.0; tot = 0
    for _ in range(oit):
        n = (int(forma[0] * passo / escala) + 6, int(forma[1] * passo / escala) + 6); g = rng.random(n).astype(np.float32) * 2 - 1; o = rng.random(2) + 1.5
        yy, xx = np.mgrid[0:forma[0], 0:forma[1]].astype(np.float32); r += amp * map_coordinates(g, [yy * passo / escala + o[0], xx * passo / escala + o[1]], order=3, mode="nearest"); tot += amp; amp *= .5; escala /= 2.03
    return r / tot * 1.6
# caminhos: (x, z, altura); a metade oeste é o espelho, para as duas bases serem justas
NORTE = [(47, -7, 1.2), (39, -14, 2.0), (31, -23, 4.5), (18, -28.5, 4.8), (7, -26.5, 4.9), (0, -26, 5.0)]
CENTRO = [(47, -3, 1.2), (35, -1, .7), (26, 1, 0), (18, 1.5, 0), (9, 5, 0), (0, 6, 0)]
SUL = [(47, 1, 1.2), (38, 11, 0), (30, 19.5, -2.2), (19, 24, -2.72), (9, 26.8, -2.75), (0, 27.8, -2.8)]
RAMPA_N = [(14, -27.5, 4.8), (12.6, -20, 2.6), (12.2, -13, 0), (12, -6, 0), (12, 2, 0)]
RAMPA_S = [(12, 2, 0), (13, 11, 0), (15, 17, -1.5), (16, 24, -2.7)]
MEIO = [CENTRO, NORTE, SUL, RAMPA_N, RAMPA_S]
CAMINHOS = MEIO + [[(-x, z, y) for x, z, y in c] for c in MEIO]
LARG = 2.1
def curva(c, passo=.5):
    # suaviza a linha quebrada com Catmull-Rom
    p = np.array(c, np.float32); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); r = []
    for i in range(1, len(q) - 2):
        n = max(2, int(np.linalg.norm(q[i + 1, :2] - q[i, :2]) / passo)); t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c_, d = q[i - 1:i + 3]
        r.append(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t ** 2 + (3 * b - a - 3 * c_ + d) * t ** 3))
    return np.vstack(r + [p[-1:]])
TRILHAS = [curva(c) for c in CAMINHOS]; PT = np.vstack(TRILHAS)
def dist_caminho(x, z):
    from scipy.spatial import cKDTree
    d, i = cKDTree(PT[:, :2]).query(np.stack([np.ravel(x), np.ravel(z)], 1)); return d.reshape(np.shape(x)).astype(np.float32), PT[i, 2].reshape(np.shape(x))
def relevo(semente, planos=()):
    rng = np.random.default_rng(semente); g, m, f = ruido(rng, 26, oit=2), ruido(rng, 11, oit=2), ruido(rng, 4.2, oit=2); ax = np.abs(X)
    zr = Z - 1.8 * np.sin(X * .085 + semente) - 15 * S(56, 100, -X) + 13 * S(58, 100, X)      # o rio faz curva nas pontas
    bn = Z + 3.2 * np.cos(X * .06) - 1.5                                                    # encosta em arco
    h = 4.7 * S(-14.5, -20.5, Z + g * 1.6)                                   # planalto
    h -= 2.8 * S(13, 21.5, Z + m * 1.2)                                      # barranco até a margem
    h -= .75 * S(28.5, 32, zr + g * 1.5) + 1.3 * S(37, 43, zr + g * 1.5)       # leito do rio
    margem = S(50, 57, zr - 1.5 * g + 2 * m); h += margem * (9 + 5 * g + 2.5 * m) + S(58, 76, Z) * 11
    norte = S(-37.5, -46, bn + 2.2 * g + 1.2 * m); h += norte * (10 + 4.5 * g + 3 * m) + S(-46, -78, Z) * 12
    rio = S(23, 30, zr - g) * (1 - margem)
    lado = S(52.5, 61, ax + 1.6 * m + 2.5 * np.sin(Z * .16 + semente) ** 2 * S(6, 16, np.abs(Z + 3))) * (1 - rio); h += lado * (7.5 + 3.5 * g + 2.5 * m - np.clip(h, -3, 5) * .5) + S(60, 92, ax) * (1 - rio) * 9
    h += 1.1 * S(36, 43, ax) * S(12, 6, Z) * S(-17, -11, Z)                  # terraço das bases
    h = np.where(h > 16, 16 + (h - 16) * .55, h)
    d, y = dist_caminho(X, Z); perto = 1 - S(LARG - .4, LARG + 4.2, d); patio = (1 - S(23, 28, ax)) * S(-14.5, -12.5, Z) * (1 - S(10.5, 13, Z)); base = 1 - S(6, 10, np.hypot(ax - 46.5, Z + 3))
    solto = 1 - np.maximum(np.maximum(perto * .9, patio * .97), base * .92)
    h += solto * (.55 * g + .5 * m + .22 * f) * (1 - .6 * rio); h += (norte + lado + margem).clip(0, 1) * (f * 1.1 + m * 1.3)
    y2 = gaussian_filter(h * 0 + y, 1.2); h = h * (1 - perto) + (y2 + .05 * f) * perto
    h = h * (1 - patio) + (0 + .015 * f) * patio; h = h * (1 - base * .9) + 1.2 * base * .9
    for (cx, cz, r, alt) in planos:                                          # assenta o chão sob peças grandes
        k = 1 - S(r, r + 2.2, np.hypot(X - cx, Z - cz)); h = h * (1 - k) + alt * k
    h = np.where((d > 3) & (ax < 50) & (Z > -36), h, h)
    return h.astype(np.float32), dict(d=d, patio=patio, rio=rio, margem=margem, norte=norte, lado=lado, base=base, g=g, m=m, f=f)
def altura(h, x, z):
    x, z = np.broadcast_arrays(np.asarray(x, np.float32), np.asarray(z, np.float32)); r = map_coordinates(h, [np.atleast_1d(z) + MZ, np.atleast_1d(x) + MX], order=1, mode="nearest"); return r if x.ndim else r[0]
def normais(h):
    dz, dx = np.gradient(h); n = np.dstack([-dx, np.ones_like(h), -dz]); return n / np.linalg.norm(n, axis=2, keepdims=True)
def oclusao(h):
    # fração do céu visível em 12 direções
    ab = np.zeros_like(h)
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        t = np.zeros_like(h)
        for r in (1, 2, 3.5, 6, 10, 16):
            t = np.maximum(t, (map_coordinates(h, [Z + MZ + np.sin(a) * r, X + MX + np.cos(a) * r], order=1, mode="nearest") - h) / r)
        ab += np.sin(np.arctan(t)) ** 1
    return (1 - ab / 12).astype(np.float32)
def imagem(h, arq):
    from PIL import Image
    n = normais(h); l = (n @ np.array([-.6, .6, .5])).clip(0, 1); c = np.where((h < AGUA)[..., None], [60, 110, 140], [150, 160, 120]) * (.25 + .75 * l[..., None])
    d, _ = dist_caminho(X, Z); c = np.where((d < LARG)[..., None], c * [1.25, 1.05, .85], c); inc = np.degrees(np.arccos(n[..., 1])); c = np.where((inc > 38)[..., None], c * [1, .7, .7], c)
    Image.fromarray(c.clip(0, 255).astype(np.uint8)).resize((193 * 6, 161 * 6), Image.BICUBIC).save(arq)
if __name__ == "__main__":
    h, _ = relevo(1); imagem(h, "/tmp/relevo.jpg"); print(h.min(), h.max())

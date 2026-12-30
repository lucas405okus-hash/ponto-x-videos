"""Cores e texturas pintadas em numpy (sRGB 0..1)"""
from forma import *
def h(x): x = x.lstrip("#"); return np.array([int(x[i:i+2], 16) / 255 for i in (0, 2, 4)])
mix = lambda a, b, t: a * (1 - t) + b * t
def olho_tex(c1, c2, c3, branco="#fbfaff", robo=False, r=512, rx=.104, abre=1.):
    """c1 escuro (topo da íris), c2 meio, c3 claro (embaixo). Metade esquerda = olho esquerdo da pessoa (u para fora)"""
    im = np.zeros((r, 2 * r, 3)); v, u = np.mgrid[0:r, 0:r]; z = ((v + .5) / r - .5) * .16; um = ((u + .5) / r * 2 - 1) * rx; e = .0011
    for k in (0, 1):
        x = um * (1 if k == 0 else -1)   # x do mundo relativo ao centro do olho
        c = np.ones((r, r, 3)) * h(branco); ix = -.004 if k == 0 else .004; iz = -.001; a, b = .056, .066; d = np.sqrt(((x - ix) / a) ** 2 + ((z - iz) / b) ** 2)
        som = S(z, .012, .030)[..., None]; c = mix(c, h("#aab4d8") if not robo else h("#20242c"), som * .85)
        def poe(m, cor): nonlocal c; c = mix(c, cor, np.clip(m, 0, 1)[..., None])
        q = lambda d_, r_, m=.055: np.clip((r_ - d_) / (e / m) + .5, 0, 1); t = np.clip((z - iz) / b * .5 + .5, 0, 1)[..., None]
        g = np.where(t > .5, mix(h(c2), h(c1), S(t, .48, .95)), mix(h(c3), h(c2), S(t, .05, .5))); poe(q(d, 1.0), h(c1) * .42); poe(q(d, .90), 0 * g + g)
        an = np.arctan2(z - iz, x - ix); raio = (np.sin(an * 26) > .35) & (d > .48) & (d < .80) & (z < iz + .012); poe(raio * .22, h(c3) * .5 + .5)
        poe(q(np.sqrt(((x - ix) / (a * .62)) ** 2 + ((z - iz + .032) / (b * .33)) ** 2), 1) * .55, h(c3) * .45 + .55)
        poe(q(np.sqrt(((x - ix) / (a * .40)) ** 2 + ((z - iz - .002) / (b * .46)) ** 2), 1), h(c1) * .16)
        poe(S(z, .006, .046) * q(d, .90) * .55, h(c1) * .25)
        poe(q(np.sqrt(((x - ix + .019) / .0165) ** 2 + ((z - iz - .021) / .0190) ** 2), 1), np.ones(3)); poe(q(np.sqrt(((x - ix - .021) / .0085) ** 2 + ((z - iz + .023) / .0095) ** 2), 1), np.ones(3))
        im[:, k * r:(k + 1) * r] = c
    return im
def pele_tex(cor, blush, r=1024, forca=.42, juntas=None, ox=.21, oz=.300):
    v, u = np.mgrid[0:r, 0:r]; x = ((u + .5) / r - .5) * .8; z = (v + .5) / r; c = np.ones((r, r, 3)) * h(cor)
    b = np.exp(-((np.abs(x) - ox) / .068) ** 2 - ((z - oz) / .030) ** 2); c = mix(c, h(blush), (b * forca)[..., None])
    for i in range(3):   # risquinhos de blush
        for s in (1, -1): xx = s * (ox - .026 + i * .026); d = np.abs((x - xx) - s * (z - oz) * .45); c = mix(c, h(blush) * .92, (np.clip((.0021 - d) / .001 + .5, 0, 1) * (np.abs(z - oz) < .013) * forca * .9)[..., None])
    b = np.exp(-(x / .012) ** 2 - ((z - .298) / .012) ** 2); c = mix(c, np.minimum(h(cor) * 1.12, 1), np.clip(b * 2 - .6, 0, 1)[..., None] * .8)
    if juntas is not None:
        for f in juntas: d = np.abs(f(np.abs(x), z)); c = mix(c, h("#9aa3b4"), np.clip((.0028 - d) / .001 + .5, 0, 1)[..., None])
    return c
def cabelo_tex(raiz, meio, ponta, brilho, r=256):
    v, u = np.mgrid[0:r, 0:r] / (r - 1.); c = np.where((v < .5)[..., None], mix(h(raiz), h(meio), S(v, 0, .45)[..., None]), mix(h(meio), h(ponta), S(v, .55, 1)[..., None])); s = u * 2 - 1
    return mix(c, h(brilho), ((s > .28) * 1.)[..., None])

def faixas(*bs):   # [(até u em metros, cor)...] + linha escura fina entre faixas
    u = (np.arange(4096) + .5) / 4096 * .4 - .2; c = np.zeros((4096, 3)); a = -9
    for lim, cor in bs: c[(u >= a) & (u < lim)] = h(cor); a = lim
    return np.repeat(c[None], 2, 0)

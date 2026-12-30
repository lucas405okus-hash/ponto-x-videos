"""python3 compoe.py <nome> <pasta>: junta os passes do Cycles, põe o fundo de estúdio e reduz (suaviza as bordas)"""
import sys, os, numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None; nome, P = sys.argv[1:3]; K = int(os.environ.get("FATOR", 3)); le = lambda k: np.asarray(Image.open(f"{P}/{nome}_{k}.png")).astype(np.float32) / 255
AC = dict(lince=(.12, .62, .78), falcao=(.93, .48, .16), marreta=(.80, .22, .12), faisca=(.90, .42, .62), sentinela=(.95, .45, .12), colosso=(.88, .64, .18))[nome]
for arq in ("corpo", "rosto", "costas"):
    if not os.path.exists(f"{P}/{nome}_{arq}_cor.png"): continue
    c, s, l = le(arq + "_cor"), le(arq + "_som"), le(arq + "_luz"); a = c[..., 3:]; im = np.where(l[..., :3].max(2, keepdims=True) > .12, c[..., :3], s[..., :3]); h, w = im.shape[0] // K, im.shape[1] // K; red = lambda x: x[:h * K, :w * K].reshape(h, K, w, K, -1).mean((1, 3)); im = red(im * a); a = red(a)
    y, x = np.mgrid[0:h, 0:w]; u, v = x / w - .5, y / h; ac = np.array(AC); b0, b1 = np.array([.055, .075, .125]), np.array([.17, .23, .34]); f = b0 + (b1 - b0) * np.clip(v * 1.05, 0, 1)[..., None] ** 1.3; g = np.exp(-(u / .42) ** 2 - ((v - .42) / .40) ** 2)[..., None]; f = f + g * (ac * .30 + .06)
    d = (u * w + v * h * .55) / h; f = f + (((d > .28) & (d < .285)) | ((d > .30) & (d < .33)))[..., None] * ac * .10 + (((d > -.10) & (d < -.095)))[..., None] * ac * .08
    if arq != "rosto":
        ys = np.where(a[..., 0].max(1) > .5)[0].max() / h - .022; xs = (a[..., 0] * u).sum() / a.sum(); hz = 1 / (1 + np.exp(-(v - ys + .075) * 260)); f = f * (1 - hz[..., None]) + (f * .55 + ac * .05 + .035) * hz[..., None]; e = ((u - xs - .04) / .34) ** 2 + ((v - ys + .012) / .030) ** 2; f = f * (1 - .62 * np.exp(-e * 1.2))[..., None]
    r = np.clip(im + f * (1 - a), 0, 1); Image.fromarray((r * 255 + .5).astype(np.uint8)).save(f"{P}/{nome}_{arq}.jpg", quality=95)

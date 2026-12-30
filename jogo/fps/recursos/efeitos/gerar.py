# Gera as texturas dos efeitos (python3 gerar.py, dentro desta pasta).
import numpy as np
from PIL import Image

rng = np.random.default_rng(11)

def ruido(n, base, oitavas=4):
    soma = np.zeros((n, n))
    peso = 0.0
    for o in range(oitavas):
        c = base * 2 ** o
        g = (rng.random((c, c)) * 255).astype(np.uint8)
        soma += np.asarray(Image.fromarray(g).resize((n, n), Image.BICUBIC), float) / 255 * 0.5 ** o
        peso += 0.5 ** o
    return soma / peso

def grade(n):
    v = np.linspace(-1, 1, n)
    return np.meshgrid(v, v)

def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def salvar(nome, rgba):
    Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), "RGBA").save(nome)

# fumaça: 4 variações de nuvem, borda sempre zerada
atlas = np.ones((256, 256, 4))
for i in range(4):
    x, y = grade(128)
    r = np.hypot(x, y) + (ruido(128, 4) - 0.5) * 0.9
    a = suave(1.0, 0.15, r) * suave(1.0, 0.7, np.hypot(x, y)) * (0.45 + 0.9 * ruido(128, 5))
    l, c = divmod(i, 2)
    atlas[l * 128:(l + 1) * 128, c * 128:(c + 1) * 128, 3] = np.clip(a, 0, 1)
    atlas[l * 128:(l + 1) * 128, c * 128:(c + 1) * 128, :3] = (0.7 + 0.5 * ruido(128, 6))[..., None]
salvar("fumaca.png", atlas)

# bola de fogo: 16 quadros, do branco quente à fuligem
folha = np.zeros((512, 512, 4))
n1, n2 = ruido(256, 8, 5), ruido(256, 14, 4)
for i in range(16):
    t = i / 15
    x, y = grade(128)
    d = np.hypot(x, y)
    o = int(i * 4)
    r1 = n1[o:o + 128, o // 2:o // 2 + 128]
    r2 = n2[127 - o:255 - o, o:o + 128]
    raio = 0.45 + 0.45 * t ** 0.5
    r = d / raio + (r1 - 0.5) * 1.5 + (r2 - 0.5) * 0.7
    a = suave(1.05, 0.55, r) * suave(1.0, 0.8, d)
    calor = np.clip(1.25 - t * 1.25 - r * 0.55 + (r2 - 0.5) * 1.6, 0, 1)
    cor = np.zeros((128, 128, 3))
    paradas = [0, 0.18, 0.4, 0.65, 1.0]
    tons = np.array([[0.09, 0.07, 0.07], [0.45, 0.07, 0.01], [1.0, 0.36, 0.03], [1.0, 0.72, 0.18], [1.0, 0.98, 0.85]])
    for k in range(3):
        cor[..., k] = np.interp(calor, paradas, tons[:, k])
    l, c = divmod(i, 4)
    folha[l * 128:(l + 1) * 128, c * 128:(c + 1) * 128, :3] = cor
    folha[l * 128:(l + 1) * 128, c * 128:(c + 1) * 128, 3] = a * (1.0 - suave(0.6, 1.05, t))
salvar("fogo.png", folha)

# marca de queimado com respingos radiais
x, y = grade(256)
d = np.hypot(x, y)
ang = np.arctan2(y, x)
raios = rng.random(48)
raios = np.interp(ang, np.linspace(-np.pi, np.pi, 49), np.append(raios, raios[0]))
r1 = ruido(256, 6, 5)
a = suave(0.95, 0.15, d + (r1 - 0.5) * 0.8 - raios ** 3 * 0.35) * suave(1.0, 0.85, d)
m = np.zeros((256, 256, 4))
m[..., :3] = (ruido(256, 16) * 0.07)[..., None]
m[..., 3] = a * 0.9
salvar("queimado.png", m)

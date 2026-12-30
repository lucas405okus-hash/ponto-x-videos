# Gera os sons e a textura de desgaste do inimigo blindado.
import os, wave
import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
R = 22050
rng = np.random.default_rng(5)


def t(d):
    return np.arange(int(R * d)) / R


def grave(x, n):
    return np.convolve(x, np.ones(n) / n, "same")


def ruido(d, n=1):
    return grave(rng.uniform(-1, 1, int(R * d)), n)


def varre(f0, f1, d):
    return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, int(R * d))) / R)


def salva(nome, x):
    x = x / max(np.abs(x).max(), 1e-6) * 0.9
    fim = min(300, len(x))
    x[-fim:] *= np.linspace(1, 0, fim)
    with wave.open(os.path.join(AQUI, nome + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(R)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


x = t(1.0)
salva("carga", (varre(120, 1100, 1.0) + 0.5 * varre(183, 1660, 1.0) + 0.3 * ruido(1.0, 4)) * (0.15 + x ** 1.6) * (0.75 + 0.25 * np.sign(varre(8, 40, 1.0))))
x = t(0.5)
salva("tiro", (varre(260, 45, 0.5) + ruido(0.5, 6) * 1.4) * np.exp(-x * 9))
x = t(1.1)
salva("bum", (varre(90, 30, 1.1) * 1.2 + ruido(1.1, 14) * 3) * np.exp(-x * 4.5))
x = t(0.35)
salva("passo", (varre(75, 38, 0.35) + ruido(0.35, 30) * 2) * np.exp(-x * 14) + 0.12 * ruido(0.35, 2) * np.exp(-x * 40))
x = t(0.18)
salva("escudo_tiro", (np.sin(2 * np.pi * 1450 * x) + 0.6 * np.sin(2 * np.pi * 2170 * x) + 0.3 * ruido(0.18)) * np.exp(-x * 26))
x = t(0.9)
cacos = sum(np.sin(2 * np.pi * f * x) * np.exp(-x * rng.uniform(5, 14)) for f in rng.uniform(900, 5200, 14))
salva("quebra", cacos * 0.25 + ruido(0.9, 2) * np.exp(-x * 8) * 1.5 + varre(600, 60, 0.9) * np.exp(-x * 5))
x = t(0.7)
salva("volta", (varre(200, 900, 0.7) + varre(300, 1350, 0.7) * 0.5) * np.sin(np.pi * x / 0.7))
x = t(0.6)
salva("aviso", np.sign(varre(150, 320, 0.6)) * 0.5 * (np.sin(2 * np.pi * 9 * x) > -0.3) + ruido(0.6, 8))
x = t(1.3)
salva("morte", (varre(220, 25, 1.3) + ruido(1.3, 10) * 2.5) * np.exp(-x * 2.6) + np.sign(varre(60, 15, 1.3)) * 0.2 * np.exp(-x * 2))


def mancha(n):
    # ruído que repete sem emenda
    a = np.fft.fft2(rng.standard_normal((256, 256)))
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(256), np.fft.fftfreq(256)))
    b = np.real(np.fft.ifft2(a * np.exp(-(f * n) ** 2)))
    return (b - b.min()) / (b.max() - b.min())


sujeira = np.clip(mancha(14) * 0.7 + mancha(3) * 0.3, 0, 1)
gasto = np.clip((mancha(9) * 0.65 + mancha(2) * 0.35 - 0.62) * 7, 0, 1)
for _ in range(90):
    p = rng.uniform(0, 256, 2)
    d = rng.uniform(-1, 1, 2)
    d /= np.linalg.norm(d)
    for i in range(int(rng.uniform(5, 30))):
        q = (p + d * i).astype(int) % 256
        gasto[q[1], q[0]] = 0.8
Image.fromarray((np.dstack([sujeira, gasto, mancha(5)]) * 255).astype(np.uint8)).save(os.path.join(AQUI, "desgaste.png"))

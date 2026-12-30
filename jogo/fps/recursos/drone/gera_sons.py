import os, wave
import numpy as np

R = 22050
AQUI = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(5)


def grava(nome, x, pico=0.8):
    x = x / np.max(np.abs(x)) * pico
    with wave.open(os.path.join(AQUI, nome), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(R)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def tempo(s):
    return np.arange(int(R * s)) / R


# 1 s com frequências inteiras e ruído periódico: o laço não estala
t = tempo(1.0)
motor = np.zeros_like(t)
for f in (92, 95, 98, 101):
    for h, a in ((1, 1.0), (2, 0.6), (3, 0.45), (5, 0.2), (8, 0.1)):
        motor += a * np.sin(2 * np.pi * f * h * t + rng.random() * 6.28)
esp = np.zeros(R // 2 + 1, complex)
esp[700:3500] = np.exp(1j * rng.random(2800) * 6.28)
ar = np.fft.irfft(esp, R)
motor += ar / ar.std() * 0.7 * (1 + 0.4 * np.sin(2 * np.pi * 46 * t))
grava("motor.wav", motor, 0.6)

t = tempo(0.6)
fase = 2 * np.pi * np.cumsum(700 + 1500 * t / 0.6) / R
pulsa = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (8 * t + 14 * t * t)))
grava("aviso.wav", (np.sin(fase) + 0.3 * np.sin(2 * fase)) * pulsa * np.minimum(1, t * 30), 0.7)

t = tempo(0.18)
fase = 2 * np.pi * np.cumsum(1500 * np.exp(-t * 16) + 180) / R
tiro = (np.sign(np.sin(fase)) * 0.5 + np.sin(fase) + rng.standard_normal(len(t)) * 0.6 * np.exp(-t * 60)) * np.exp(-t * 22)
grava("tiro.wav", tiro, 0.8)

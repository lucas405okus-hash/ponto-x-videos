# Sons próprios do modo Contra Squad (numpy). Rode nesta pasta.
import numpy as np, wave
R = 32000
rng = np.random.default_rng(4)
def grava(nome, x):
    x = x / np.abs(x).max() * 0.85
    w = wave.open(nome, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
    w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
def tempo(s): return np.arange(int(R * s)) / R
def suave(x, n): return np.convolve(x, np.ones(n) / n, "same")
t = tempo(0.5)
f = 140 + 620 * np.minimum(t / 0.16, 1) ** 0.6
fase = 2 * np.pi * np.cumsum(f) / R
x = (np.sin(fase) + 0.5 * np.sin(2.01 * fase) + 0.25 * np.sin(3.02 * fase)) * np.exp(-t * 7)
x += suave(rng.standard_normal(t.size), 6) * np.exp(-((t - 0.15) / 0.03) ** 2) * 1.6
x *= np.minimum(t / 0.005, 1)
grava("parede_sobe.wav", x)
t = tempo(0.9)
x = suave(rng.standard_normal(t.size), 3) * np.exp(-t * 18) * 1.6
for i in range(26):
    ini = rng.uniform(0, 0.35); d = np.maximum(t - ini, 0); fr = rng.uniform(1600, 5200)
    x += (t > ini) * np.sin(2 * np.pi * fr * d) * np.exp(-d * rng.uniform(14, 34)) * rng.uniform(0.1, 0.3)
x += np.sin(2 * np.pi * 95 * t) * np.exp(-t * 14) * 0.8
grava("parede_quebra.wav", x)

# Gera todo o áudio do Núcleo Zero por síntese (numpy). Reproduzível: python3 ferramentas/sons.py
# Precisa de ffmpeg com libvorbis para os laços (ambiente e música).
import os, subprocess, tempfile, wave, zlib
import numpy as np

SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jogo", "fps", "recursos", "audio")
SR = 44100
SRL = 22050  # laços


def rng(nome):
    return np.random.default_rng(zlib.crc32(nome.encode()))


def n_(s, sr=SR):
    return int(round(s * sr))


def tempo(n, sr=SR):
    return np.arange(n) / sr


def filtro(x, baixo=None, alto=None, sr=SR, ordem=2, circular=False):
    """passa-alta em `baixo`, passa-baixa em `alto` (resposta suave, no domínio da frequência)"""
    n = len(x) if circular else 2 * len(x)
    f = np.fft.rfftfreq(n, 1 / sr)
    h = np.ones_like(f)
    if baixo:
        h *= 1 - 1 / np.sqrt(1 + (f / baixo) ** (2 * ordem))
    if alto:
        h /= np.sqrt(1 + (f / alto) ** (2 * ordem))
    return np.fft.irfft(np.fft.rfft(x, n) * h, n)[:len(x)]


def ruido(r, n, baixo=None, alto=None, sr=SR, circular=False):
    x = filtro(r.standard_normal(n), baixo, alto, sr, circular=circular)
    return x / (np.abs(x).max() + 1e-9)


def env(n, dec, atq=0.0008, sr=SR):
    t = tempo(n, sr)
    return np.minimum(t / atq, 1) * np.exp(-t / dec)


def varre(n, f0, f1, dec, sr=SR):
    t = tempo(n, sr)
    f = f1 + (f0 - f1) * np.exp(-t / dec)
    return np.sin(2 * np.pi * np.cumsum(f) / sr)


def soma(dur, *partes, sr=SR):
    x = np.zeros(n_(dur, sr))
    for quando, sinal, g in partes:
        i = n_(quando, sr)
        m = min(len(sinal), len(x) - i)
        if m > 0:
            x[i:i + m] += sinal[:m] * g
    return x


def metal(r, dur, freqs, dec, chiado=0.3):
    n = n_(dur)
    t = tempo(n)
    x = sum(np.sin(2 * np.pi * f * r.uniform(0.97, 1.03) * t + r.uniform(0, 6)) * np.exp(-t / (dec * r.uniform(0.6, 1.2))) for f in freqs) / len(freqs)
    x += chiado * ruido(r, n, 1800, 9000) * np.exp(-t / (dec * 0.25))
    return x * np.minimum(t / 0.0006, 1)


def clique(r, f=2600, dec=0.012):
    return metal(r, dec * 6, [f, f * 1.53, f * 2.31, f * 0.47], dec, 0.8)


def baque(r, f=110, dec=0.05, corte=900):
    n = n_(dec * 6)
    return varre(n, f * 1.8, f, 0.02) * env(n, dec, 0.002) + 0.6 * ruido(r, n, 60, corte) * env(n, dec * 0.5)


def sala(r, x, cauda=0.8, mistura=0.25, escuro=3500, sr=SR, circular=False):
    """reverberação de sala metálica: primeiras reflexões, difusão decaindo e modos ressonantes"""
    n = n_(cauda, sr)
    t = tempo(n, sr)
    ir = ruido(r, n, 90, escuro, sr) * np.exp(-t / (cauda / 5.5)) * np.minimum(t / 0.012, 1) * 0.35
    for atraso, g in [(0.011, 0.7), (0.017, -0.55), (0.029, 0.5), (0.043, -0.38), (0.061, 0.27), (0.083, -0.2)]:
        ir[n_(atraso, sr)] += g
    for f in [231, 347, 523, 809, 1187]:
        ir += 0.012 * np.sin(2 * np.pi * f * t) * np.exp(-t / (cauda / 6))
    ir /= np.sqrt(np.sum(ir ** 2))
    if circular:
        molhado = np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(ir, len(x)), len(x))
        seco = x
    else:
        m = len(x) + n
        molhado = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)
        seco = np.pad(x, (0, n))
    molhado *= np.sqrt(np.mean(seco ** 2) / (np.mean(molhado ** 2) + 1e-12))
    return seco + molhado * mistura


def fecha(x, pico=0.89, drive=0.0, sr=SR, fim=0.03):
    x = filtro(x, 28, None, sr)
    x /= np.abs(x).max() + 1e-9
    if drive:
        x = np.tanh(x * drive) / np.tanh(drive)
    # corta o silêncio do fim e fecha em zero, sem estalo
    vivo = np.nonzero(np.abs(x) > 0.004)[0]
    x = x[:min(len(x), vivo[-1] + n_(fim, sr))].copy()
    a, b = n_(0.0006, sr), min(n_(fim, sr), len(x))
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b) ** 2
    return x * pico / (np.abs(x).max() + 1e-9)


def grava(nome, x, sr=SR):
    with wave.open(os.path.join(SAIDA, nome + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(np.round(np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def grava_ogg(nome, x, sr=SRL, q=3):
    with tempfile.TemporaryDirectory() as d:
        tmp = os.path.join(d, "a.wav")
        with wave.open(tmp, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(np.round(np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:a", "libvorbis", "-q:a", str(q), "-map_metadata", "-1",
                        "-fflags", "+bitexact", "-flags:a", "+bitexact", os.path.join(SAIDA, nome + ".ogg")], check=True)


def grupo(nome, faz, variacoes=3, tom=1.03):
    """variações + AudioStreamRandomizer (sorteia sem repetir e varia o tom)"""
    for i in range(variacoes):
        r = rng(nome + str(i))
        grava(f"{nome}_{i + 1}", faz(r, [1.0, 0.94, 1.06][i]))
    t = f'[gd_resource type="AudioStreamRandomizer" load_steps={variacoes + 1} format=3]\n\n'
    for i in range(variacoes):
        t += f'[ext_resource type="AudioStream" path="res://fps/recursos/audio/{nome}_{i + 1}.wav" id="{i + 1}"]\n'
    t += f"\n[resource]\nrandom_pitch = {tom}\nstreams_count = {variacoes}\n"
    for i in range(variacoes):
        t += f'stream_{i}/stream = ExtResource("{i + 1}")\nstream_{i}/weight = 1.0\n'
    open(os.path.join(SAIDA, nome + ".tres"), "w").write(t)


# ---------- armas ----------
def tiro(f0, f1, dec, estalo, corpo, cauda, mistura, mec=None, sub=0.0, dur=0.3):
    def faz(r, k):
        n = n_(dur)
        transiente = ruido(r, n_(0.012), 900 * k, 11000) * env(n_(0.012), 0.0025, 0.0002)
        grave = varre(n, f0 * k, f1 * k, dec * 0.35) * env(n, dec, 0.0015)
        sopro = ruido(r, n, 80, 1900 * k) * env(n, dec * 0.6)
        brilho = ruido(r, n, 1500, 6500 * k) * env(n, 0.018)
        medio = ruido(r, n, 280 * k, 3200 * k) * env(n, 0.02 + dec * 0.45)  # o que o alto-falante do celular reproduz
        partes = [(0, transiente, estalo), (0.001, grave, corpo), (0.001, sopro, corpo * 0.6), (0.001, medio, corpo * 1.1), (0.002, brilho, estalo * 0.6),
                  (0.028, clique(r, 2100 * k, 0.008), 0.16), (0.055, clique(r, 1500 * k, 0.01), 0.11)]
        if sub:
            partes.append((0.004, varre(n, f1 * 1.5 * k, f1 * 0.75 * k, 0.08) * env(n, dec * 1.3, 0.006), sub))
        x = soma(dur, *partes)
        x = np.tanh(x * 1.5)
        x = sala(r, x, cauda, mistura)
        if mec:
            x = soma(len(x) / SR + 0.05, (0, x, 1), *[(q, s, g) for q, s, g in mec(r, k)])
        return fecha(x, 0.89, 1.3)
    return faz


def bomba_mec(r, k):
    return [(0.30, clique(r, 900 * k, 0.018), 0.2), (0.30, baque(r, 180, 0.03, 2500), 0.12),
            (0.46, clique(r, 1300 * k, 0.015), 0.24), (0.47, baque(r, 220, 0.025, 3000), 0.12)]


def ferrolho_mec(r, k):
    return [(0.27, clique(r, 1700 * k, 0.012), 0.14), (0.34, ruido(r, n_(0.09), 1200, 5000) * np.hanning(n_(0.09)), 0.07),
            (0.45, clique(r, 2300 * k, 0.014), 0.17)]


def armas():
    grupo("tiro_pistola", tiro(260, 75, 0.055, 1.0, 0.8, 0.55, 0.22, dur=0.25))
    grupo("tiro_fuzil", tiro(190, 58, 0.085, 0.9, 1.0, 0.65, 0.24, sub=0.35, dur=0.35))
    grupo("tiro_metralhadora", tiro(150, 46, 0.085, 0.8, 1.05, 0.45, 0.22, sub=0.55, dur=0.3))
    grupo("tiro_escopeta", tiro(130, 40, 0.17, 0.85, 1.15, 1.0, 0.3, bomba_mec, sub=0.8, dur=0.6))
    grupo("tiro_precisao", tiro(170, 36, 0.2, 1.25, 1.05, 1.5, 0.36, ferrolho_mec, sub=0.7, dur=0.7))


# ---------- recarga, troca, vazio ----------
def mecanica():
    r = rng("recarga")
    desliza = lambda d, a, b: ruido(r, n_(d), a, b) * np.hanning(n_(d))
    etapas = {
        "sai": soma(0.3, (0, clique(r, 1900), 0.6), (0.03, desliza(0.13, 700, 4000), 0.35), (0.13, baque(r, 160, 0.025), 0.3)),
        "entra": soma(0.3, (0, desliza(0.07, 900, 5000), 0.25), (0.06, baque(r, 140, 0.035, 2000), 0.8), (0.062, clique(r, 2400), 0.55)),
        "ferrolho": soma(0.34, (0, clique(r, 1300, 0.016), 0.6), (0.02, desliza(0.09, 1000, 6000), 0.3),
                         (0.14, clique(r, 2000, 0.018), 0.9), (0.14, baque(r, 180, 0.02, 3000), 0.5)),
        "cinta": soma(0.45, *[(i * 0.055 + float(r.uniform(0, 0.012)), clique(r, float(r.uniform(2200, 3800)), 0.006), 0.35) for i in range(7)]),
        "tampa": soma(0.35, (0, baque(r, 120, 0.04, 1800), 0.7), (0.005, metal(r, 0.25, [640, 1010, 1730], 0.05), 0.6)),
        "cartucho": soma(0.22, (0, desliza(0.06, 600, 3000), 0.3), (0.045, baque(r, 200, 0.022, 2500), 0.6), (0.05, clique(r, 1600, 0.008), 0.5)),
        "bomba": soma(0.45, (0, clique(r, 900, 0.018), 0.8), (0.0, baque(r, 180, 0.03, 2500), 0.6), (0.17, clique(r, 1300, 0.016), 1.0), (0.17, baque(r, 220, 0.03, 3000), 0.6)),
    }
    for nome, x in etapas.items():
        grava("recarga_" + nome, fecha(sala(r, x, 0.25, 0.1), 0.75))
    grava("troca", fecha(sala(r, soma(0.45, (0, desliza(0.2, 300, 3000), 0.35), (0.16, clique(r, 1500, 0.014), 0.7),
                                    (0.27, clique(r, 2500, 0.012), 0.6), (0.27, baque(r, 150, 0.025), 0.4)), 0.25, 0.1), 0.7))
    grava("vazio", fecha(soma(0.12, (0, clique(r, 3100, 0.009), 1.0), (0.012, clique(r, 1800, 0.006), 0.4)), 0.6))
    for nome, fs, dec in [("cartucho_caindo", [3900, 5600, 7300], 0.05), ("cartucho_escopeta", [900, 1450, 2100], 0.025)]:
        def faz(rr, k, fs=fs, dec=dec):
            p = [(t, metal(rr, dec * 5, [f * k * m for f in fs], dec, 0.1), g) for t, g, m in [(0, 1, 1.0), (0.11, 0.55, 1.04), (0.18, 0.3, 0.98), (0.22, 0.16, 1.02)]]
            return fecha(soma(0.5, *p), 0.5)
        grupo(nome, faz, 3, 1.08)


# ---------- corpo, impactos, confirmações, explosão ----------
def corpo():
    def passo_metal(r, k):
        x = soma(0.22, (0, baque(r, 95 * k, 0.035, 1200), 0.9), (0.006, metal(r, 0.18, [310 * k, 505 * k, 870 * k, 1420 * k], 0.035, 0.15), 0.5),
                 (0.035, ruido(r, n_(0.05), 1500, 6000) * env(n_(0.05), 0.012), 0.12))
        return fecha(sala(r, x, 0.35, 0.16), 0.7)

    def passo_concreto(r, k):
        x = soma(0.2, (0, baque(r, 80 * k, 0.028, 500), 1.0), (0.004, ruido(r, n_(0.09), 500 * k, 3200) * env(n_(0.09), 0.018, 0.004), 0.4),
                 (0.04, ruido(r, n_(0.06), 1200, 4500) * env(n_(0.06), 0.012, 0.006), 0.18))
        return fecha(sala(r, x, 0.2, 0.08), 0.65)

    grupo("passo_metal", passo_metal, 3, 1.06)
    grupo("passo_concreto", passo_concreto, 3, 1.06)
    r = rng("corpo")
    grava("pouso", fecha(sala(r, soma(0.35, (0, baque(r, 60, 0.07, 700), 1.0), (0.025, baque(r, 90, 0.04, 1500), 0.6),
                                    (0.04, metal(r, 0.2, [420, 690, 1130], 0.04), 0.25)), 0.4, 0.16), 0.85))
    grava("pulo", fecha(soma(0.2, (0, ruido(r, n_(0.16), 250, 1800) * np.hanning(n_(0.16)), 0.6), (0, baque(r, 110, 0.02), 0.3)), 0.45))

    def ferido(r, k):
        n = n_(0.3)
        t = tempo(n)
        dente = sum(np.sin(2 * np.pi * h * np.cumsum(125 * k - 120 * t) / SR) / h for h in range(1, 14))
        voz = (filtro(dente, 450, 900) + 0.5 * filtro(dente, 1000, 1500)) * env(n, 0.07, 0.012)
        voz /= np.abs(voz).max()
        x = soma(0.35, (0, baque(r, 70 * k, 0.06, 600), 1.0), (0, ruido(r, n_(0.08), 700, 3500) * env(n_(0.08), 0.015), 0.5), (0.02, voz, 0.6))
        return fecha(x, 0.85, 1.2)

    grupo("ferido", ferido, 3, 1.05)

    def bate(t0):
        n = n_(0.22)
        return (t0, varre(n, 95, 46, 0.03) * env(n, 0.05, 0.006) + 0.25 * ruido(r, n, 40, 220) * env(n, 0.03, 0.006), 1.0)

    a, b = bate(0.0), bate(0.21)
    grava("batimento", fecha(soma(0.48, a, (b[0], b[1], 0.65)), 0.85, 1.4))

    def imp_metal(r, k):
        x = soma(0.3, (0, ruido(r, n_(0.02), 2000, 10000) * env(n_(0.02), 0.003, 0.0002), 0.8),
                 (0.002, metal(r, 0.28, [1180 * k, 1910 * k, 2770 * k, 4310 * k], 0.055, 0.2), 0.8))
        return fecha(sala(r, x, 0.3, 0.14), 0.7)

    def imp_robo(r, k):
        n = n_(0.14)
        zap = np.sin(2 * np.pi * np.cumsum(np.repeat(r.uniform(700, 3200, 28), n // 28 + 1)[:n]) / SR) * env(n, 0.035)
        x = soma(0.25, (0, baque(r, 190 * k, 0.03, 4000), 0.9), (0.001, metal(r, 0.16, [520 * k, 830 * k, 1390 * k], 0.03, 0.5), 0.7), (0.012, zap, 0.22))
        return fecha(sala(r, x, 0.25, 0.1), 0.75, 1.3)

    grupo("impacto_metal", imp_metal, 3, 1.08)
    grupo("impacto_robo", imp_robo, 3, 1.08)


def nota(f, dur, dec, harm=(1, 0.3, 0.1), atq=0.003, sr=SR):
    n = n_(dur, sr)
    t = tempo(n, sr)
    return sum(a * np.sin(2 * np.pi * f * (i + 1) * t) for i, a in enumerate(harm)) * env(n, dec, atq, sr)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


def avisos():
    r = rng("avisos")
    grava("critico", fecha(soma(0.22, (0, clique(r, 3300, 0.005), 0.4), (0, nota(midi(96), 0.18, 0.04), 0.8), (0.035, nota(midi(103), 0.18, 0.05), 0.7)), 0.7))
    grava("abate", fecha(soma(0.45, (0, baque(r, 90, 0.05, 2000), 0.8), (0, clique(r, 2200, 0.008), 0.4),
                            (0.02, nota(midi(79), 0.3, 0.07), 0.6), (0.09, nota(midi(86), 0.35, 0.1), 0.7), (0.09, nota(midi(91), 0.3, 0.07), 0.3)), 0.8))
    grava("coleta", fecha(soma(0.4, *[(i * 0.05, nota(midi(m), 0.25, 0.06), 0.6) for i, m in enumerate([72, 76, 79, 84])]), 0.6))
    grava("compra", fecha(sala(r, soma(0.6, (0, clique(r, 2000), 0.5), (0.04, metal(r, 0.4, [2093, 2637, 3136], 0.12, 0.05), 0.7),
                                     (0.12, metal(r, 0.4, [2794, 3520, 4186], 0.14, 0.05), 0.7), (0, baque(r, 130, 0.04), 0.4)), 0.4, 0.14), 0.7))
    grava("botao", fecha(soma(0.08, (0, nota(midi(88), 0.06, 0.014, (1, 0.2)), 0.8), (0, clique(r, 3500, 0.003), 0.25)), 0.45, fim=0.012))
    grava("jogar", fecha(sala(r, soma(0.5, (0, baque(r, 70, 0.08, 1500), 1.0), (0, nota(midi(55), 0.4, 0.12, (1, 0.6, 0.4, 0.25, 0.15)), 0.6),
                                    (0.07, nota(midi(62), 0.4, 0.14, (1, 0.5, 0.3, 0.2)), 0.5)), 0.5, 0.18), 0.75))
    sopro = lambda m, d, dec: nota(midi(m), d, dec, (1, 0.6, 0.42, 0.28, 0.18, 0.1), 0.015) + nota(midi(m) * 1.006, d, dec, (1, 0.5, 0.3), 0.015)
    v = [(i * 0.14, sopro(m, 0.45, 0.16), 0.5) for i, m in enumerate([62, 66, 69])]
    v += [(0.45, sopro(m, 1.8, 0.6), 0.45) for m in [62, 69, 74, 78]] + [(0.45, baque(r, 55, 0.2, 800), 1.0)]
    grava("vitoria", fecha(sala(r, soma(2.3, *v), 1.0, 0.22), 0.85))
    d = [(i * 0.32, sopro(m, 0.8, 0.3), 0.5) for i, m in enumerate([62, 58, 55])]
    d += [(0.96, sopro(m, 1.8, 0.7), 0.45) for m in [38, 45, 50, 53]] + [(0.96, baque(r, 40, 0.3, 400), 1.0)]
    grava("derrota", fecha(sala(r, filtro(soma(2.8, *d), None, 2200), 1.2, 0.26), 0.85))
    n = n_(1.1)
    sirene = sum(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.clip(tempo(n) / 0.7, 0, 1))) / SR) for f in [220, 221.7, 330])
    sirene = filtro(np.tanh(sirene), 150, 2200) * np.minimum(tempo(n) / 0.25, 1) * np.clip((1.1 - tempo(n)) / 0.3, 0, 1)
    grava("onda", fecha(sala(r, soma(1.4, (0, sirene / np.abs(sirene).max(), 0.55), (0, baque(r, 50, 0.18, 600), 1.0),
                                   (0.7, baque(r, 50, 0.22, 700), 1.0)), 0.9, 0.24), 0.8))


def explosao():
    r = rng("explosao")
    n = n_(1.8)
    x = soma(2.0, (0, ruido(r, n_(0.03), 500, 12000) * env(n_(0.03), 0.006, 0.0002), 0.9),
             (0.002, varre(n, 120, 30, 0.12) * env(n, 0.42, 0.004), 1.2),
             (0.002, ruido(r, n, 30, 260) * env(n, 0.4, 0.006), 1.0),
             (0.004, ruido(r, n, 250, 3000) * env(n, 0.16), 1.3),
             *[(float(r.uniform(0.15, 0.9)), metal(r, 0.2, [float(r.uniform(500, 2500)), float(r.uniform(2500, 5000))], 0.03), 0.09) for _ in range(9)])
    grava("explosao", fecha(sala(r, np.tanh(x * 1.6), 1.8, 0.34, 2500), 0.89, 1.5, fim=0.25))

    def quica(r, k):
        x = soma(0.25, (0, baque(r, 150 * k, 0.025, 1800), 0.8), (0, metal(r, 0.2, [760 * k, 1240 * k, 2050 * k], 0.035, 0.3), 0.8))
        return fecha(sala(r, x, 0.35, 0.15), 0.7)

    grupo("granada", quica, 3, 1.06)


# ---------- laços (circulares: tudo que passa do fim volta para o começo) ----------
def poe(buf, quando, sinal, g=1.0):
    i = n_(quando, SRL) % len(buf)
    np.add.at(buf, (i + np.arange(len(sinal))) % len(buf), sinal * g)


def laco(x, pico):
    x = filtro(x, 30, None, SRL, circular=True)
    return x * pico / (np.abs(x).max() + 1e-9)


def inteiro(f, dur):
    """frequência com número inteiro de ciclos no laço"""
    return round(f * dur) / dur


def reator():
    r = rng("reator")
    dur = 12.0
    n = n_(dur, SRL)
    t = tempo(n, SRL)
    onda = lambda f, fase=0.0: np.sin(2 * np.pi * inteiro(f, dur) * t + fase)
    x = 0.5 * onda(48) + 0.35 * onda(48.4, 1) + 0.18 * onda(96.2) + 0.07 * onda(144.5) + 0.03 * onda(289)
    x *= 0.8 + 0.2 * onda(0.25)
    x += 0.22 * ruido(r, n, 40, 320, SRL, True) * (0.75 + 0.25 * onda(1 / 6, 2))
    x += 0.035 * ruido(r, n, 1400, 5000, SRL, True) * (0.6 + 0.4 * onda(1 / 4, 4))
    x += 0.025 * onda(741) * np.clip(onda(1 / 3), 0, 1) ** 3
    ev = np.zeros(n)
    for quando, f in [(1.7, 310), (4.9, 190), (7.6, 440), (10.4, 250)]:
        m = n_(1.2, SRL)
        tm = tempo(m, SRL)
        g = sum(np.sin(2 * np.pi * f * h * tm) * np.exp(-tm / d) for h, d in [(1, 0.3), (2.76, 0.18), (5.4, 0.08)])
        poe(ev, quando, g * np.minimum(tm / 0.004, 1), 0.05)
    x += sala(r, ev, 2.0, 1.2, 3000, SRL, True)
    grava_ogg("reator", laco(x, 0.6), q=3)


def corda(m, dur, atq, sol, harm=(1, 0.5, 0.33, 0.2, 0.12)):
    n = n_(dur, SRL)
    t = tempo(n, SRL)
    x = sum(a * (np.sin(2 * np.pi * midi(m) * (i + 1) * t) + np.sin(2 * np.pi * midi(m) * 1.004 * (i + 1) * t + 1)) for i, a in enumerate(harm))
    return x * np.clip(t / atq, 0, 1) * np.clip((dur - t) / sol, 0, 1) / 2


def lobby():
    r = rng("lobby")
    bpm = 84
    b = 60 / bpm
    dur = 32 * b
    x = np.zeros(n_(dur, SRL))
    for c, acorde in enumerate([[50, 57, 65, 69], [46, 53, 62, 69], [41, 57, 60, 64], [48, 55, 62, 67]]):
        t0 = c * 8 * b
        for m in acorde:
            poe(x, t0, corda(m, 8 * b + 1.2, 1.4, 1.6, (1, 0.35, 0.15, 0.05)), 0.11)
        poe(x, t0, corda(acorde[0] - 12, 8 * b + 0.3, 0.2, 0.5, (1, 0.3)), 0.22)
        for i, k in enumerate([0, 2, 3, 1, 2, 3, 1, 2]):
            poe(x, t0 + i * b, nota(midi(acorde[k] + 12), 1.4, 0.35, (1, 0.2, 0.05), 0.01, SRL), 0.12 if i % 2 == 0 else 0.07)
    x = sala(r, x, 2.2, 0.5, 4000, SRL, True)
    grava_ogg("musica_lobby", laco(x, 0.55))


def combate():
    bpm = 105
    b = 60 / bpm
    dur = 32 * b
    n = n_(dur, SRL)
    raizes = [38, 38, 34, 36]  # ré, ré, si bemol, dó
    # base: baixo pulsando em colcheias e colchão grave
    r = rng("base")
    x = np.zeros(n)
    for c, raiz in enumerate(raizes):
        t0 = c * 8 * b
        for m in [raiz + 12, raiz + 19, raiz + 24]:
            poe(x, t0, corda(m, 8 * b + 0.4, 0.5, 0.5, (1, 0.3, 0.15)), 0.07)
        for i in range(16):
            poe(x, t0 + i * b / 2, nota(midi(raiz), b * 0.6, 0.16, (1, 0.55, 0.3, 0.15, 0.08), 0.008, SRL), 0.4 if i % 4 == 0 else 0.24)
    grava_ogg("combate_base", laco(sala(r, x, 0.9, 0.18, 2500, SRL, True), 0.6))
    # percussão
    r = rng("percussao")
    x = np.zeros(n)
    m = n_(0.35, SRL)
    bumbo = varre(m, 130, 45, 0.03, SRL) * env(m, 0.12, 0.002, SRL)
    caixa = ruido(r, m, 250, 6000, SRL) * env(m, 0.07, 0.001, SRL) + 0.5 * varre(m, 260, 180, 0.02, SRL) * env(m, 0.05, 0.001, SRL)
    prato = ruido(r, n_(0.08, SRL), 5000, None, SRL) * env(n_(0.08, SRL), 0.018, 0.001, SRL)
    for c in range(8):
        t0 = c * 4 * b
        for q in [0, 1.5, 2]:
            poe(x, t0 + q * b, bumbo, 0.9)
        for q in [1, 3]:
            poe(x, t0 + q * b, caixa, 0.55)
        for i in range(8):
            poe(x, t0 + i * b / 2, prato, 0.22 if i % 2 else 0.12)
        if c % 4 == 3:
            for i in range(4):
                poe(x, t0 + (3 + i / 4) * b, caixa, 0.2 + 0.1 * i)
    grava_ogg("combate_percussao", laco(sala(r, x, 0.6, 0.14, 4000, SRL, True), 0.7))
    # tensão: arpejo em semicolcheias e cordas dissonantes
    r = rng("tensao")
    x = np.zeros(n)
    for c, raiz in enumerate(raizes):
        t0 = c * 8 * b
        for m_ in [raiz + 36, raiz + 37]:
            poe(x, t0, corda(m_, 8 * b + 0.3, 2.5, 0.4, (1, 0.6, 0.4, 0.3)), 0.07)
        for i in range(32):
            poe(x, t0 + i * b / 4, nota(midi(raiz + 36 + [0, 7, 12, 13][i % 4]), 0.2, 0.045, (1, 0.5, 0.25), 0.003, SRL), 0.2 if i % 4 == 0 else 0.11)
    grava_ogg("combate_tensao", laco(sala(r, x, 1.0, 0.25, 5000, SRL, True), 0.5))


if __name__ == "__main__":
    os.makedirs(SAIDA, exist_ok=True)
    for f in [armas, mecanica, corpo, avisos, explosao, reator, lobby, combate]:
        f()
    total = sum(os.path.getsize(os.path.join(SAIDA, a)) for a in os.listdir(SAIDA) if not a.endswith(".import"))
    print(len(os.listdir(SAIDA)), "arquivos,", round(total / 1e6, 2), "MB")

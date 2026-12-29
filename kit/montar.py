"""Monta um vídeo narrado.  python3 kit/montar.py <slug> [teste]
Usa roteiros/<slug>.json, audio/<slug>/NN.wav e videos/<slug>/cena.js.
teste: só a folha de quadros. Sem teste: fila/<slug>.mp4 e a folha."""
import base64, io, json, os, pathlib, subprocess, sys, zlib
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

R, FPS = 44100, 30
raiz = pathlib.Path(__file__).resolve().parent.parent
slug, teste = sys.argv[1], len(sys.argv) > 2
rot = json.loads((raiz / f"roteiros/{slug}.json").read_text(encoding="utf-8"))

def ler(p):
    d = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(R), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(d, "f4").copy()
    forte = np.flatnonzero(abs(x) > .01)          # corta silêncio das pontas
    return x[max(0, forte[0] - 1500):forte[-1] + 3500]

falas, partes, t = [], [], .15
for i, f in enumerate(rot["falas"], 1):
    f = f if isinstance(f, dict) else {"voz": rot.get("voz", "alex"), "t": f}
    texto = f["t"]; x = ler(raiz / f"audio/{slug}/{i:02d}.wav"); x = x / abs(x).max()
    falas.append({"ini": round(t, 3), "fim": round(t + len(x) / R, 3), "texto": texto, "voz": f["voz"]}); partes.append((t, x))
    t += len(x) / R + (.42 if texto[-1] in ".!?" else .2)
DUR = round(falas[-1]["fim"] + (2.6 if rot.get("serie") else 1.4), 2); n = int(DUR * R)
print("duração", DUR, [f["ini"] for f in falas])

def musica():
    """Trilha própria, sorteada pelo nome do vídeo."""
    g = np.random.default_rng(zlib.crc32(slug.encode())); o = np.zeros(n)
    T = lambda d: np.arange(int(R * d)) / R
    def add(t, x, v):
        i = int(t * R); x = x[:max(0, n - i)]; o[i:i + len(x)] += x * v
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    pluck = lambda f, d=.7: (np.sin(2*np.pi*f*T(d)) + .35*np.sin(4*np.pi*f*T(d))*np.exp(-T(d)*6)) * np.exp(-T(d)*6) * np.minimum(1, T(d)*200)
    bumbo = np.sin(2*np.pi*(52*T(.3) + 3*(1-np.exp(-T(.3)*30)))) * np.exp(-T(.3)*13)
    if rot.get("clima") == "drama":               # piano lento, com baque no gancho final
        b, tom, k = 60 / 72, int(g.integers(45, 50)), 0
        def piano(f, d=2.4): x = T(d); return sum(a*np.sin(2*np.pi*f*h*x)*np.exp(-x*(1.6+h*.9)) for h, a in ((1, 1), (2, .45), (3, .18), (4, .08))) * np.minimum(1, x*300)
        while k * b / 2 < DUR:
            q = [[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]][(k // 8) % 4]
            if k % 8 == 0:
                d = 4*b; e = np.minimum(1, T(d)) * np.minimum(1, d-T(d))
                for s in q: add(k*b/2, e*(np.sin(2*np.pi*hz(tom+s)*T(d)) + np.sin(2*np.pi*hz(tom+s)*1.005*T(d))), .10)
                add(k*b/2, piano(hz(tom + q[0] - 12), 3), .5)
            add(k*b/2, piano(hz(tom + 12 + q[[0, 1, 2, 1, 2, 1, 0, 1][k % 8]] + (12 if k % 8 == 4 else 0))), .32)
            k += 1
        x = T(2.2); add(falas[-1]["fim"] + .1, np.sin(2*np.pi*(46*x + 4*(1-np.exp(-x*12)))) * np.exp(-x*2.2), 1.1)
        chuva = np.convolve(g.standard_normal(n), np.ones(5)/5, "same"); o += chuva * .035
        return o / abs(o).max()
    tom, b = int(g.integers(43, 50)), 60 / float(g.integers(96, 112))
    prog = [[0, 8, 3, 10], [0, 5, 8, 7], [0, 3, 8, 10]][int(g.integers(3))]
    k = 0
    while k * b < DUR:
        t = k * b; r = tom + prog[(k // 4) % 4]; menor = prog[(k // 4) % 4] in (0, 5, 7)
        ac = [r, r + 12, r + (15 if menor else 16), r + 19]
        if k % 4 == 0:
            d = 4 * b; e = np.minimum(1, T(d)*2) * np.minimum(1, (d-T(d))*2)
            for m in ac: add(t, e * (np.sin(2*np.pi*hz(m)*T(d)) + np.sin(2*np.pi*hz(m)*1.004*T(d))), .045)
        add(t, bumbo, .5 if k % 2 == 0 else .25)
        for j, q in enumerate([1, 3, 2, 3]): add(t + j*b/4, pluck(hz(ac[q] + 12)), .11 if j % 2 == 0 else .08)
        add(t + b/2, np.diff(g.standard_normal(int(R*.05)) * np.exp(-T(.05)*90), prepend=0), .06)
        k += 1
    for f in falas[1:]:
        x = T(.3); w = np.convolve(g.standard_normal(len(x)) * np.sin(np.pi*x/.3)**2, np.ones(12)/12, "same"); add(max(0, f["ini"] - .25), w, .25)
    return o / abs(o).max()

fila = raiz / "fila"; fila.mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); g = b.new_page()
    erros = []; g.on("pageerror", lambda e: erros.append(str(e)))
    g.goto((raiz / "kit/pagina.html").as_uri())
    g.evaluate(f"window.FALAS={json.dumps(falas)};window.DUR={DUR};window.ROT={json.dumps(rot)}")
    g.evaluate("document.fonts.load('900 90px Montserrat')")
    # um único script, para as duas partes dividirem as mesmas constantes
    g.add_script_tag(content=(raiz / "kit/base.js").read_text(encoding="utf-8") + "\n" + ((raiz / "kit/dorama.js").read_text(encoding="utf-8") if rot.get("serie") else "") + "\n" + (raiz / f"videos/{slug}/cena.js").read_text(encoding="utf-8"))
    assert not erros, erros
    quadro = lambda t: base64.b64decode(g.evaluate("t=>{draw(t);return document.getElementById('c').toDataURL('image/jpeg',.93).split(',')[1]}", t))
    ts = [0] + [round(f["ini"] + (f["fim"] - f["ini"]) * .75, 2) for f in falas] + [DUR - .05]
    col = 4; lin = -(-len(ts) // col); folha = Image.new("RGB", (col*432, lin*768))
    for i, q in enumerate(ts): folha.paste(Image.open(io.BytesIO(quadro(q))).resize((432, 768)), (i % col*432, i//col*768))
    folha.save(fila / f"{slug}.png")
    if not teste:
        v = np.zeros(n)
        for t0, x in partes: i = int(t0*R); v[i:i+len(x)] += x[:n-i]
        v /= abs(v).max()
        env = np.convolve(abs(v), np.ones(6000)/6000, "same"); env = np.convolve(np.minimum(1, env/.04), np.ones(8000)/8000, "same")
        mix = v*.85 + musica() * (.34 - .22*env) * np.minimum(1, (DUR - np.arange(n)/R)/.6)
        tmp = fila / f"{slug}.tmp.mp4"; wav = fila / f"{slug}.f32"
        (mix / max(1, abs(mix).max())).astype("f4").tofile(wav)
        f = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-c:v","mjpeg","-framerate",str(FPS),"-i","-","-f","f32le","-ar",str(R),"-ac","1","-i",str(wav),
            "-map","0:v","-map","1:a","-c:v","libx264","-crf","21","-preset","veryfast","-pix_fmt","yuv420p","-af","loudnorm=I=-14:TP=-1.5","-ar","44100","-ac","2","-c:a","aac","-b:a","160k","-t",str(DUR),"-movflags","+faststart",str(tmp)], stdin=subprocess.PIPE)
        for i in range(int(DUR*FPS)): f.stdin.write(quadro(i/FPS))
        f.stdin.close(); assert f.wait() == 0
        wav.unlink(); os.replace(tmp, fila / f"{slug}.mp4"); print("pronto", fila / f"{slug}.mp4", os.path.getsize(fila / f"{slug}.mp4"))
    assert not erros, erros
    b.close()

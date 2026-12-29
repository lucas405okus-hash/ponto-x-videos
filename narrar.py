"""Narração do Ponto X. Lê roteiros/*.json e grava uma fala por arquivo em audio/<roteiro>/NN.wav."""
import json, pathlib, subprocess, sys, traceback, urllib.request
import numpy as np
import soundfile as sf

BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
modelos = pathlib.Path("modelos"); modelos.mkdir(exist_ok=True)

def kokoro():
    from kokoro_onnx import Kokoro
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not (modelos / f).exists():
            urllib.request.urlretrieve(BASE + f, modelos / f)
    k = Kokoro(str(modelos / "kokoro-v1.0.onnx"), str(modelos / "voices-v1.0.bin"))
    def falar(voz):
        def f(texto, saida):
            audio, taxa = k.create(texto, voice=voz, speed=1.05, lang="pt-br")
            sf.write(saida, audio, taxa)
        return f
    return {"alex": falar("pm_alex"), "dora": falar("pf_dora"), "santa": falar("pm_santa")}

def piper():
    voz = "pt_BR-faber-medium"
    subprocess.run([sys.executable, "-m", "piper.download_voices", voz, "--data-dir", str(modelos)], check=True)
    def f(texto, saida):
        subprocess.run([sys.executable, "-m", "piper", "-m", voz, "--data-dir", str(modelos), "-f", str(saida), "--", texto], check=True)
    return {"faber": f}

def edge():
    # vozes neurais da Microsoft; uso não oficial, pode parar de funcionar
    import asyncio, edge_tts
    def falar(voz, ritmo):
        def f(texto, saida):
            mp3 = str(saida) + ".mp3"
            asyncio.run(edge_tts.Communicate(texto, voz, rate=ritmo).save(mp3))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ar", "24000", "-ac", "1", str(saida)], check=True)
            pathlib.Path(mp3).unlink()
        return f
    return {"francisca": falar("pt-BR-FranciscaNeural", "+4%"), "thalita": falar("pt-BR-ThalitaMultilingualNeural", "+4%"), "antonio": falar("pt-BR-AntonioNeural", "+0%")}

vozes = {}
for motor in (kokoro, piper, edge):
    try:
        vozes.update(motor())
    except Exception:
        traceback.print_exc()
if not vozes:
    sys.exit("Nenhuma voz funcionou")

from faster_whisper import WhisperModel
ouvido = WhisperModel("small", device="cpu", compute_type="int8")

def em16k(wav):
    x, taxa = sf.read(str(wav), dtype="float32")
    x = x.mean(axis=1) if x.ndim > 1 else x
    n = int(len(x) * 16000 / taxa)
    return np.interp(np.arange(n) * taxa / 16000, np.arange(len(x)), x).astype("float32")

for r in sorted(pathlib.Path("roteiros").glob("*.json")):
    # cada fala é um texto (voz do campo "voz", padrão alex) ou {"voz","t"}; saída: audio/<roteiro>/NN.wav
    rot = json.loads(r.read_text(encoding="utf-8"))
    falas = [f if isinstance(f, dict) else {"voz": rot.get("voz", "alex"), "t": f} for f in rot["falas"]]
    pasta = pathlib.Path("audio") / r.stem
    marca = pasta / "conferencia.json"
    if marca.exists() and [(c["voz"], c["texto"]) for c in json.loads(marca.read_text(encoding="utf-8"))] == [(f["voz"], f["t"]) for f in falas]:
        continue
    pasta.mkdir(parents=True, exist_ok=True)
    conf = []
    for i, f in enumerate(falas, 1):
        wav = pasta / f"{i:02d}.wav"
        vozes[f["voz"]](f["t"], wav)
        # reconhece a fala de volta para conferir a pronúncia
        ouvi = " ".join(s.text.strip() for s in ouvido.transcribe(em16k(wav), language="pt")[0])
        conf.append({"voz": f["voz"], "texto": f["t"], "ouvido": ouvi, "segundos": round(sf.info(str(wav)).duration, 2)})
    marca.write_text(json.dumps(conf, ensure_ascii=False, indent=1), encoding="utf-8")

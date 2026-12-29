"""Narração com Qwen3-TTS (Apache 2.0), sem placa de vídeo. Uso: python narrar_qwen.py promo-01 Ryan"""
import json, pathlib, sys, time
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
nome, voz = sys.argv[1], sys.argv[2]
falas = json.loads(pathlib.Path(f"roteiros/{nome}.json").read_text(encoding="utf-8"))["falas"]
torch.set_num_threads(4); torch.manual_seed(7)
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice", device_map="cpu", dtype=torch.float32)
print("VOZES", m.get_supported_speakers())
from faster_whisper import WhisperModel
ouvido = WhisperModel("small", device="cpu", compute_type="int8")
d = pathlib.Path(f"audio/{nome}-qwen-{voz.lower()}"); d.mkdir(parents=True, exist_ok=True); conf = []
for i, t in enumerate(falas, 1):
    t0 = time.time(); w, sr = m.generate_custom_voice(text=t, language="Portuguese", speaker=voz); w = np.asarray(w[0], dtype="float32")
    a = d / f"{i:02d}.wav"; sf.write(a, w, sr, subtype="PCM_16")
    n = int(len(w) * 16000 / sr); x = np.interp(np.arange(n) * sr / 16000, np.arange(len(w)), w).astype("float32")
    o = " ".join(s.text.strip() for s in ouvido.transcribe(x, language="pt")[0])
    conf.append({"voz": voz, "texto": t, "ouvido": o, "segundos": round(len(w) / sr, 2)}); print(i, round(time.time() - t0), "s |", o, flush=True)
(d / "conferencia.json").write_text(json.dumps(conf, ensure_ascii=False, indent=1), encoding="utf-8")

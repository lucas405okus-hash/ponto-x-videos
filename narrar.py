"""Narra um vídeo: python narrar.py 2026-12-31-10  (Kokoro, voz brasileira pf_dora)"""
import json, pathlib, sys, urllib.request, difflib, re
import numpy as np, soundfile as sf
from videos import V
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
n=sys.argv[1]; m=pathlib.Path("modelos_voz"); m.mkdir(exist_ok=True); B="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
for f in ("kokoro-v1.0.onnx","voices-v1.0.bin"):
    if not (m/f).exists(): urllib.request.urlretrieve(B+f,m/f)
k=Kokoro(str(m/"kokoro-v1.0.onnx"),str(m/"voices-v1.0.bin")); w=WhisperModel("small",device="cpu",compute_type="int8"); d=pathlib.Path("audio")/n; d.mkdir(parents=True,exist_ok=True); c=[]
z=lambda s:re.sub(r"[^\w ]","",s.lower())
for i,f in enumerate(V[n]["falas"],1):
    a,sr=k.create(f["t"],voice="pf_dora",speed=1.1,lang="pt-br"); sf.write(d/f"{i:02d}.wav",a,sr,subtype="PCM_16")
    x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype("float32"); o=" ".join(s.text.strip() for s in w.transcribe(x,language="pt")[0]); r=difflib.SequenceMatcher(None,z(f["t"]),z(o)).ratio()
    c.append({"texto":f["t"],"ouvido":o}); print(f"OUVI {r:.2f} {n} {i} | {f['t']} | {o}",flush=True)
    assert r>.6,"narração ruim"
(d/"conferencia.json").write_text(json.dumps(c,ensure_ascii=False))

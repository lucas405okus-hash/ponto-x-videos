"""Narra uma aula ou dica: python aulas/narrar_aula.py <id> <voz>. Usa vozes do Brasil (Kokoro, Apache 2.0)."""
import json, pathlib, re, sys, urllib.request
import numpy as np, soundfile as sf
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from curso import A
from kokoro_onnx import Kokoro
id,voz=sys.argv[1:3]; m=pathlib.Path("modelos"); m.mkdir(exist_ok=True); B="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
for f in ("kokoro-v1.0.onnx","voices-v1.0.bin"):
    if not (m/f).exists(): urllib.request.urlretrieve(B+f,m/f)
k=Kokoro(str(m/"kokoro-v1.0.onnx"),str(m/"voices-v1.0.bin")); nome="aula-%02d-%02d"%tuple(map(int,id.split("."))); d=pathlib.Path("audio")/nome; d.mkdir(parents=True,exist_ok=True)
from faster_whisper import WhisperModel; w=WhisperModel("small",device="cpu",compute_type="int8"); conf=[]
for i,f in enumerate(A[id]["falas"],1):
    a,sr=k.create(f["t"],voice=voz,speed=1.03,lang="pt-br"); p=d/f"{i:02d}.wav"; sf.write(p,a,sr,subtype="PCM_16")
    o=" ".join(s.text.strip() for s in w.transcribe(np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype('float32'),language="pt")[0]); conf.append({"voz":voz,"texto":f["t"],"ouvido":o,"segundos":round(len(a)/sr,2)}); print("OUVI",id,i,"|",f["t"],"|",o,flush=True)
(d/"conferencia.json").write_text(json.dumps(conf,ensure_ascii=False,indent=1),encoding="utf-8")

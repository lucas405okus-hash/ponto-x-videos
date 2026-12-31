import json,pathlib,re,difflib,urllib.request,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
B="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
for f in ("kokoro-v1.0.onnx","voices-v1.0.bin"): urllib.request.urlretrieve(B+f,f)
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); w=WhisperModel("small",device="cpu",compute_type="int8"); d=pathlib.Path("/tmp/s/voz"); d.mkdir(parents=True,exist_ok=True)
z=lambda s:re.sub(r"[^\w ]","",s.lower()); L=[]
for n,t,voz,vel,tom,*dito in json.load(open("falas.json")):   # tom<1 baixa a voz (reamostra; a velocidade compensa a duracao)
    best=None
    for tm,v,vz in [(t2,v_,vz_) for t2 in ([tom,tom+.04,tom+.08] if tom<1 else [tom]) for v_,vz_ in [(vel,voz),(vel-.04,voz),(vel+.04,voz),(vel-.08,voz)]+([(vel,"pm_alex"),(vel-.08,"pm_alex")] if voz[1]=="m" else [])]:
        a,sr=k.create(dito[0] if dito else t,voice=vz,speed=v/tm,lang="pt-br"); a=np.interp(np.arange(0,len(a),tm),np.arange(len(a)),a)
        x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype("float32"); o=" ".join(s.text.strip() for s in w.transcribe(x,language="pt")[0]); r=difflib.SequenceMatcher(None,z(t),z(o)).ratio()
        if best is None or r>best[0]: best=(r,v,a,o,vz,tm)
        if r>.97: break
    sf.write(d/f"{n}.wav",best[2],sr,subtype="PCM_16"); L.append(f"{best[0]:.2f} {best[4]} {best[1]:.2f} tom{best[5]} {len(best[2])/sr:.2f}s {n} | {t} | {best[3]}")
(d/"ouvi.txt").write_text("\n".join(L))

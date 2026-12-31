# Voz do Juca: Kokoro pt-br masculina, mais aguda e rouca; escolhe a voz mais bem transcrita.
import json,pathlib,re,difflib,urllib.request,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
B="https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
for f in ("kokoro-v1.0.onnx","voices-v1.0.bin"): urllib.request.urlretrieve(B+f,f)
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin"); w=WhisperModel("small",device="cpu",compute_type="int8"); d=pathlib.Path("/tmp/s/voz"); d.mkdir(parents=True,exist_ok=True)
z=lambda s:re.sub(r"[^\w ]","",s.lower()); P=1.17
def papagaio(a,sr):
    a=np.interp(np.arange(0,len(a)-1,P),np.arange(len(a)),a); t=np.arange(len(a))/sr
    r=a*(1+.26*np.sin(2*np.pi*71*t+1.8*np.sin(2*np.pi*23*t)))                     # rouquidao
    r+=.35*sosfilt(butter(2,[1500,3400],'bandpass',fs=sr,output='sos'),r)          # bico: anasalado
    r=np.tanh(r*2.2)/2.2; return (r*.9/np.abs(r).max()).astype('float32')
falas=json.load(open("falas.json")); res={}
for voz in ("pm_alex","pm_santa"):
    res[voz]=[]
    for n,t in falas:
        best=None
        for v in (.98,.92,1.04,.88):
            a,sr=k.create(t,voice=voz,speed=v/P*1.04,lang="pt-br"); a=papagaio(a,sr); x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype("float32"); o=" ".join(s.text.strip() for s in w.transcribe(x,language="pt")[0]); q=difflib.SequenceMatcher(None,z(t),z(o)).ratio()
            if best is None or q>best[0]: best=(q,v,a,o,sr,n,t)
            if q>.97: break
        res[voz].append(best)
L=[]
for voz,l in res.items():
    L.append(f"== {voz} media {np.mean([b[0] for b in l]):.3f}")
    for q,v,a,o,sr,n,t in l: L.append(f"{q:.2f} {v} {len(a)/sr:.2f}s {n} | {t} | {o}"); sf.write(d/f"{voz}_{n}.wav",a,sr,subtype="PCM_16")
(d/"ouvi.txt").write_text("\n".join(L))

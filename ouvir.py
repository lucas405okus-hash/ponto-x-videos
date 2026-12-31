import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
n=sys.argv[1]
m=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8",cpu_threads=4)
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"p/{n}.ogg","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True,check=True).stdout,np.int16).astype("float32")/32768
s,_=m.transcribe(a,language="pt",word_timestamps=True,vad_filter=True,condition_on_previous_text=False,initial_prompt="Live do El Gato conversando com o Claude, criando um jogo de banco, CDI, juros, no chat.")
o=int(n)*960
json.dump([{"i":round(x.start+o,2),"f":round(x.end+o,2),"t":x.text.strip(),"w":[[round(w.start+o,2),round(w.end+o,2),w.word] for w in x.words]} for x in s],open(f"{n}.json","w"),ensure_ascii=False)

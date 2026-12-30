"""Junta narração e animação: python3 render.py aula-01-01 [--fotos]"""
import base64, json, pathlib, subprocess, sys
import wave
import numpy as np
def ler(a):
    with wave.open(str(a)) as w: return np.frombuffer(w.readframes(w.getnframes()),dtype="<i2").astype("float32")/32768, w.getframerate()
def gravar(a,x,sr):
    with wave.open(str(a),"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(x,-1,1)*32767).astype("<i2").tobytes())
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from curso import A, legenda
from playwright.sync_api import sync_playwright
aqui=pathlib.Path(__file__).parent; nome=sys.argv[1]; FPS=24; ID=".".join(str(int(x)) for x in nome.split("-")[1:]) if nome.startswith("aula") else ""; AULA=A.get(ID); TITULO=AULA["titulo"] if AULA else ""; VERT=nome.startswith(("promo","dica")); LW,LH=(720,1280) if VERT else (1280,720)
PAUSA=.12 if VERT else .35
aud=aqui.parent/"audio"/(next((a[4:] for a in sys.argv if a.startswith("voz=")),nome)); conf=json.loads((aud/"conferencia.json").read_text())
wavs=[ler(aud/f"{i+1:02d}.wav") for i in range(len(conf))]; SR=wavs[0][1]
def apara(x):  # tira o silêncio das pontas
    k=np.where(np.abs(x)>.012)[0]; return x[max(0,k[0]-int(.04*SR)):k[-1]+int(.1*SR)] if len(k) else x
wavs=[(apara(x),SR) for x,_ in wavs]
falas=[]
for i,(c,(x,_)) in enumerate(zip(conf,wavs)): falas.append({"t":legenda(c["texto"]),"dur":len(x)/SR,"pausa":PAUSA,"c":AULA["falas"][i].get("c") if AULA else None})
for f in falas:  # prompts e respostas ficam na tela o tempo de ler
    c=f["c"]; f["vis"]=f["dur"]
    if c and c[0] in ("pedido","resposta","coment"): f["vis"]=max(f["dur"],min(8.5,len("".join(c[1:] if c[0]!="pedido" else c[1:2]))/22+1)); f["pausa"]+=f["vis"]-f["dur"]
t=.4 if not VERT else .05; partes=[]
for f in falas: partes.append(t); t+=f["dur"]+f["pausa"]
total=t+(1.6 if VERT else .8); mix=np.zeros(int(total*SR)+SR,dtype="float32")
for p,(x,_) in zip(partes,wavs): i=int(p*SR); mix[i:i+len(x)]+=x
voz=mix[:int(total*SR)]; passo=SR//FPS
rms=np.array([np.sqrt(np.mean(voz[i:i+passo]**2)) for i in range(0,len(voz)-passo,passo)]); boca=np.clip(rms/(np.percentile(rms,95)+1e-6),0,1).round(2).tolist()
# trilha bem baixa, feita por código (sem direitos de terceiros)
tr=np.zeros(len(voz),dtype="float32"); ac=[[261.6,329.6,392,493.9],[220,261.6,329.6,392],[174.6,220,261.6,329.6],[196,246.9,293.7,392]]; bt=.42
for n in range(int(total/bt)):
    f=ac[(n//8)%4][[0,2,1,3,2,1,3,2][n%8]]*(2 if n%4==3 else 1); i=int(n*bt*SR); k=np.arange(int(1.1*SR))/SR
    s=(np.sin(2*np.pi*f*k)+.3*np.sin(4*np.pi*f*k))*np.exp(-k*4.5)*np.minimum(k*200,1); e=min(len(tr),i+len(s)); tr[i:e]+=s[:e-i]
voz=voz/np.abs(voz).max()*.9; som=voz+tr/np.abs(tr).max()*.045; fim=int(.6*SR); som[-fim:]*=np.linspace(1,0,fim)
saida=aqui.parent/"saida"; saida.mkdir(exist_ok=True); gravar(saida/"a.wav",som,SR)
dados={"titulo":TITULO,"falas":falas,"fps":FPS,"boca":boca}
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":LW,"height":LH}); er=[]; pg.on("pageerror",lambda e:er.append(str(e)))
    pg.set_content(f'<body style="margin:0"><canvas id="c" width="{LW}" height="{LH}"></canvas>')
    for a in ("motor.js",*(["promo-01.js"] if nome.startswith("dica") else []),nome+".js" if (aqui/(nome+".js")).exists() else "modelos.js"): pg.add_script_tag(content=(aqui/a).read_text())
    T=pg.evaluate("d=>carregar(d)",dados); assert abs(T-total)<.05 or VERT,(T,total); print("dura",round(T,1),"s",er)
    pega=lambda t:base64.b64decode(pg.evaluate("t=>{quadro(t);return cv.toDataURL('image/jpeg',.93).split(',')[1]}",t))
    if "--fotos" in sys.argv:
        from PIL import Image; import io
        q=pg.evaluate("DAD.falas.map(f=>f.ini+f.dur*.85)"); FW,FH=(300,533) if VERT else (480,270)
        if VERT: q=[0]+[x for f in pg.evaluate("DAD.falas.map(f=>[f.ini+f.dur*.4,f.ini+f.dur*.92])") for x in f]
        nc=8 if VERT else 4; W=Image.new("RGB",(nc*FW,((len(q)-1)//nc+1)*FH))
        for i,s in enumerate(q): W.paste(Image.open(io.BytesIO(pega(s))).resize((FW,FH)),(i%nc*FW,i//nc*FH))
        W.save(saida/"fotos.png")
    else:
        ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-","-i",str(saida/"a.wav"),"-c:v","libx264","-preset","medium","-crf","23" if VERT else "26","-pix_fmt","yuv420p","-c:a","aac","-b:a","112k","-movflags","+faststart","-shortest",str(saida/(nome+".mp4"))],stdin=subprocess.PIPE)
        for i in range(int(T*FPS)): ff.stdin.write(pega(i/FPS))
        ff.stdin.close(); ff.wait()
    print("erros",er); b.close()

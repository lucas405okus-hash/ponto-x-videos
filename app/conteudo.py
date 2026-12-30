"""Gera app/assets/conteudo.js e as capas a partir das aulas prontas em app/assets/*.mp4"""
import json, pathlib, subprocess, sys
r=pathlib.Path(__file__).parent; sys.path.insert(0,str(r.parent/"aulas")); from curso import A
NOMES=[("2.2",0,"Testar a ligação das contas"),("2.3",0,"Primeira postagem de teste"),("3.1",0,"Tema e estilo"),("3.2",0,"Quantidade e horários"),("4.1",0,"Gancho dos 3 primeiros segundos"),("4.2",0,"História em três partes"),("4.3",0,"Revisar o texto"),("4.3",1,"Conferir os fatos"),("5.1",0,"Ficha do personagem"),("5.1",1,"Imagem de referência"),("5.2",0,"Mesmo rosto em cada cena"),("5.3",0,"Dar movimento à imagem"),("7.1",0,"Tarefa agendada"),("7.2",0,"Juiz antes de postar"),("7.3",0,"Quando a postagem falha"),("8.1",0,"Responder comentários"),("8.2",0,"Ler os números"),("8.3",0,"Melhorar o pedido")]
P=[{"aula":i,"nome":n,"texto":[f["c"][1] for f in A[i]["falas"] if f["c"][0]=="pedido"][k]} for i,k,n in NOMES]
P.insert(4,{"aula":"3.3","nome":"O pedido principal, completo","texto":(r/"pedido.txt").read_text()})
V={}; (r/"assets/capas").mkdir(exist_ok=True)
for i in sorted(A):
    n="aula-%02d-%02d.mp4"%tuple(map(int,i.split("."))); f=r/"assets"/n
    if not f.exists(): print("FALTA",n); sys.exit(1)
    s=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(f)])); V[i]={"arquivo":n,"tempo":f"{int(s//60)}:{int(s%60):02d}","tarefa":A[i]["tarefa"]}
    subprocess.run(["ffmpeg","-v","error","-y","-ss","2.6","-i",str(f),"-frames:v","1","-vf","scale=640:-1","-q:v","5",str(r/f"assets/capas/{i}.jpg")],check=True)
(r/"assets/conteudo.js").write_text("const VIDEOS="+json.dumps(V,ensure_ascii=False)+";\nconst PROMPTS="+json.dumps(P,ensure_ascii=False)+";\n"+(r/"fixo.js").read_text()); print(len(V),"aulas",len(P),"prompts")

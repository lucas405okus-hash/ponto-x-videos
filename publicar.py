"""Leva os vídeos prontos para o site e atualiza a agenda: python publicar.py <pasta dos mp4> <pasta gh-pages>"""
import datetime, json, pathlib, shutil, sys
from videos import V
de,site=map(pathlib.Path,sys.argv[1:]); v=site/"v"; v.mkdir(exist_ok=True); a=v/"agenda.json"; ag=json.loads(a.read_text()) if a.exists() else {}
for f in sorted(de.rglob("*.mp4")):
    if f.stem in V: shutil.copy(f,v/f.name); ag[f.stem]={"video":f"https://lucas405okus-hash.github.io/ponto-x-videos/v/{f.name}","legenda":V[f.stem]["legenda"]}
lim=(datetime.date.today()-datetime.timedelta(days=10)).isoformat()
for k in [k for k in ag if k[:10]<lim]: ag.pop(k); (v/f"{k}.mp4").unlink(missing_ok=True)
a.write_text(json.dumps(dict(sorted(ag.items())),ensure_ascii=False,indent=1)); print(len(ag),"na agenda")

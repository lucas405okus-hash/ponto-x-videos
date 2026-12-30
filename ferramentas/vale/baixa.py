# baixa.py <destino>: modelos (glTF 1k), texturas e céus do Poly Haven (CC0) usados no Vale.
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from lista import MODELOS, CAPTURAS, ARVORES, TEXTURAS, CEUS
dst = sys.argv[1]
def pega(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "nucleo-zero/0.1"}), timeout=300).read()
def api(p): return json.loads(pega("https://api.polyhaven.com/" + p))
def salva(u, a):
    os.makedirs(os.path.dirname(a), exist_ok=True); open(a, "wb").write(pega(u))
def modelo(i):
    try:
        f = api("files/" + i)["gltf"]; g = f.get("1k", f[sorted(f)[0]])["gltf"]; d = f"{dst}/modelos/{i}"
        salva(g["url"], d + "/modelo.gltf")
        for c, v in g["include"].items(): salva(v["url"], f"{d}/{c}")
        for c, v in api("files/" + i).items():
            if "alpha" in c.lower() and "1k" in v: e = "png" if "png" in v["1k"] else "jpg"; salva(v["1k"][e]["url"], f"{d}/alfa/{os.path.basename(v['1k'][e]['url'])}"); print("ALFA", i, c, os.path.basename(v["1k"][e]["url"]))
        return i, "ok"
    except Exception as e: return i, repr(e)[:150]
def textura(i):
    try:
        f = api("files/" + i); r = []
        for nome, chaves in [("cor", ("Diffuse", "diff", "col")), ("nor", ("nor_gl",)), ("rug", ("Rough",)), ("ao", ("AO",)), ("alt", ("Displacement",))]:
            for c in chaves:
                if c in f: salva(f[c]["1k"]["jpg"]["url"], f"{dst}/texturas/{i}_{nome}.jpg"); r.append(nome); break
        return i, " ".join(r)
    except Exception as e: return i, repr(e)[:150]
def ceu(i):
    try: salva(api("files/" + i)["hdri"]["2k"]["hdr"]["url"], f"{dst}/ceus/{i}.hdr"); return i, "ok"
    except Exception as e: return i, repr(e)[:150]
with ThreadPoolExecutor(8) as ex:
    et = open(os.path.dirname(os.path.abspath(__file__)) + "/etapas.txt").read().split()
    for f, l in [(modelo, [m[0] for m in MODELOS] * ("pecas" in et) + CAPTURAS * ("capturas" in et) + ARVORES * ("arvores" in et or "galhos" in et)), (textura, TEXTURAS * ("texturas" in et)), (ceu, CEUS * ("texturas" in et))]:
        for i, r in ex.map(f, l): print("BAIXOU" if len(r) < 25 else "AVISO", i, r, flush=True)

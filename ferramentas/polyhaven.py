# Baixa materiais, céu e objetos livres (CC0) do Poly Haven.
import json, os, sys, urllib.request
dst = sys.argv[1]; os.makedirs(dst, exist_ok=True)
def pega(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "nucleo-zero/0.1"}), timeout=90).read()
def api(p): return json.loads(pega("https://api.polyhaven.com/" + p))
def salva(u, a):
    os.makedirs(os.path.dirname(a), exist_ok=True); open(a, "wb").write(pega(u))
def tenta(f):
    try: return f()
    except Exception as e: print("AVISO", f.__name__, repr(e)[:200])
def escolhe(tipo, desejos, palavras):
    ids = list(api("assets?t=" + tipo))
    r = [d for d in desejos if d in ids]
    return r + [i for p in palavras for i in ids if p in i and i not in r]
def materiais():
    for nome, des, pal in [("metal", ["metal_plate", "metal_plate_02"], ["metal"]), ("tecido", ["fabric_pattern_07", "denim_fabric"], ["fabric", "denim"])]:
        i = escolhe("textures", des, pal)[0]; f = api("files/" + i)
        salva(f["nor_gl"]["1k"]["jpg"]["url"], f"{dst}/{nome}_nor.jpg")
        salva(f["Rough"]["1k"]["jpg"]["url"], f"{dst}/{nome}_rough.jpg"); print("MATERIAL", nome, i)
def ceu():
    i = escolhe("hdris", ["industrial_workshop_foundry", "machine_shop_02", "autoshop_01"], ["workshop", "warehouse", "garage"])[0]
    salva(api("files/" + i)["hdri"]["1k"]["hdr"]["url"], f"{dst}/ceu.hdr"); print("CEU", i)
def objetos():
    n = 0
    for i in escolhe("models", ["Barrel_01", "Barrel_02", "barrel_03", "barrel_stove", "metal_tool_chest", "ammo_box", "industrial_storage_box", "propane_tank", "metal_jerrycan"], ["barrel", "crate", "tool_chest", "jerrycan", "gas_"]):
        if n >= 6: break
        try:
            g = api("files/" + i)["gltf"]["1k"]["gltf"]; d = f"{dst}/obj/{n}"
            salva(g["url"], f"{d}/modelo.gltf")
            for c, v in g["include"].items(): salva(v["url"], f"{d}/{c}")
            print("OBJETO", n, i); n += 1
        except Exception as e: print("AVISO", i, repr(e)[:150])
tenta(materiais); tenta(ceu); tenta(objetos)

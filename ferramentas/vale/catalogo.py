# Folhas de contato do Poly Haven para escolher modelos, texturas e céus com os olhos.
import io, json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
dst = sys.argv[1]; os.makedirs(dst, exist_ok=True)
def pega(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "nucleo-zero/0.1"}), timeout=60).read()
def api(p): return json.loads(pega("https://api.polyhaven.com/" + p))
def mini(i):
    try: return i, Image.open(io.BytesIO(pega(f"https://cdn.polyhaven.com/asset_img/thumbs/{i}.png?width=170&height=170"))).convert("RGBA")
    except Exception: return i, None
def folha(nome, itens, texto, col=12):
    if not itens: return
    c = 172; h = 190; im = Image.new("RGB", (col * c, -(-len(itens) // col) * h), (70, 75, 80)); d = ImageDraw.Draw(im)
    with ThreadPoolExecutor(12) as ex:
        for k, (i, m) in enumerate(ex.map(mini, itens)):
            x, y = k % col * c, k // col * h
            if m: m.thumbnail((170, 170)); im.paste(m, (x, y), m)
            d.text((x + 2, y + 166), i[:27], fill=(255, 255, 255)); d.text((x + 2, y + 177), texto(i), fill=(255, 220, 120))
    im.save(f"{dst}/{nome}.jpg", quality=80)
M = api("assets?t=models"); T = api("assets?t=textures"); H = api("assets?t=hdris")
tem = lambda a, *p: any(x in " ".join(a["categories"] + a["tags"]).lower() for x in p)
poli = lambda i: f'{M[i].get("polycount", "?")} tri'
nat = [i for i in M if tem(M[i], "nature", "plants", "trees", "rocks", "ground cover")]
ind = [i for i in M if i not in nat and tem(M[i], "industrial", "exterior", "structure", "vehicle", "container", "concrete", "street", "fence", "military", "barrier")]
folha("natureza", nat, poli); folha("industrial", ind, poli)
chao = [i for i in T if tem(T[i], "terrain", "rock", "grass", "mud", "gravel", "moss", "cliff", "forest")]
folha("chao", chao, lambda i: "", 14)
obra = [i for i in T if i not in chao and tem(T[i], "corrugated", "metal", "concrete", "asphalt", "industrial")]
folha("obra", obra, lambda i: "", 14)
ceu = [i for i in H if tem(H[i], "outdoor", "skies") and tem(H[i], "sunrise-sunset", "sunset", "golden", "overcast", "morning", "fog", "mist", "cloud") and tem(H[i], "nature", "skies", "field", "mountain")]
folha("ceu", ceu, lambda i: "", 12)
json.dump({"modelos": {i: [M[i].get("polycount"), M[i].get("dimensions"), M[i]["categories"]] for i in nat + ind}, "ceu": ceu}, open(dst + "/catalogo.json", "w"))
print("CATALOGO", len(nat), len(ind), len(chao), len(obra), len(ceu))

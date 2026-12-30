# leve.py <npz do tps> <trabalho> [volta]: prepara e recolhe a simplificação das peças do tps-demo
import sys, json, numpy as np, os
from malha import carrega
from pacote import grava
ent, trab = sys.argv[1:3]; P = carrega(ent); alvo = {"container2": 900, "container3": 800, "container4topbottom": 1000, "container4bare1": 1900, "carro": 9000, "empilhadeira": 1300, "reactorcylinder": 1700, "cargolift": 600, "cargobox3": 1450, "cargobox1_a": 1156, "smallbox1": 852, "cargobox3lid": 250}
if len(sys.argv) == 3:
    d = {}
    for n, l in P.items():
        tot = sum(len(x[4]) for x in l); a = alvo.get(n, max(120, int(tot * .48))); junto = {}
        for x in l: junto.setdefault(x[0], []).append(x)
        for m, g in junto.items():
            b = np.cumsum([0] + [len(x[1]) for x in g]); k = f"{n}~{m}"; i = np.vstack([x[4] + b[j] for j, x in enumerate(g)]); d.update({k + "|p": np.vstack([x[1] for x in g]), k + "|n": np.vstack([x[2] for x in g]), k + "|uv": np.vstack([x[3] for x in g]), k + "|i": i, k + "|alvo": int(a * len(i) / tot)})
    GR = {"covered_car": 1100, "portable_generator": 900, "old_military_compressor": 900, "concrete_road": 170, "arrel_0": 210, "old_tyre": 180, "jerrycan": 180, "wooden_": 230, "old_military_crate": 220, "rock_moss": 330, "rock_face": 400, "dead_tree": 420, "tree_stump": 320}
    for f in sorted(os.listdir(trab)):
        if "__" not in f or f[:5] == "baixo" or not f.endswith(".npz"): continue
        q = np.load(trab + "/" + f); k = "@" + f[:-4] + "~x"; n = len(q["i"]); d.update({k + "|p": q["p"], k + "|n": q["n"], k + "|uv": q["uv"], k + "|i": q["i"], k + "|alvo": next((v for c, v in GR.items() if c in f), n)})
        if "pedra__rock" in f:
            b = "@baixo__" + f[7:-4] + "~x"; u, w = np.unique(np.round(q["p"], 3), axis=0, return_inverse=True); t = w.ravel()[q["i"]]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; fn = np.cross(u[t[:, 1]] - u[t[:, 0]], u[t[:, 2]] - u[t[:, 0]]); nn = np.zeros_like(u); [np.add.at(nn, t[:, c], fn) for c in range(3)]; nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
            d.update({b + "|p": u, b + "|n": nn, b + "|uv": np.zeros((len(u), 2)), b + "|i": t, b + "|alvo": 150 if "face" in f else 100})
    grava(trab + "/tps_cheio", d)
    from PIL import Image
    from texturas import imp
    R = sys.argv[3] if False else os.environ["RECURSOS"]; L = os.environ["TPS"]; ps = [("textures/props/container2", 0, 0), ("textures/props/container3", 1024, 0), ("textures/props/container4", 0, 1024), ("forklift/flying_forklift", 1024, 1024)]
    for t, q in (("albedo", 90), ("normal", 90), ("orm", 88)):
        im = Image.new("RGB", (2048, 2048)); [im.paste(Image.open(f"{L}/{a}_{t}.png").convert("RGB").resize((1024, 1024), Image.LANCZOS), (x, y)) for a, x, y in ps]; im = im if t != "orm" else im.resize((1024, 1024), Image.LANCZOS); n = "cofre_" + {"albedo": "cor", "normal": "nor", "orm": "orm"}[t] + ".jpg"; im.save(f"{R}/{n}", quality=q, subsampling=0); imp(n)
else:
    from pacote import le
    d = le(trab + "/tps_cheio"); j = json.load(open(trab + "/tps_leve.json")); os.makedirs(trab + "/tps", exist_ok=True); s = {}
    for k, i in j.items():
        i = np.array(i, np.int32); u, inv = np.unique(i, return_inverse=True); n, m = k.split("~"); CF = {"container2": (0, 0), "container3": (.5, 0), "container4": (0, .5), "flying_forklift": (.5, .5)}; uvk = d[k + "|uv"][u]; uvk, m = (np.clip(uvk, .002, .998) * .5 + CF[m], "cofre") if m in CF else (uvk, m); s.setdefault(n, []).append((m, d[k + "|p"][u], d[k + "|n"][u], uvk, inv.reshape(-1, 3)[:, ::-1] if n[0] != "@" else inv.reshape(-1, 3)))
    for k in [k for k in s if k[0] == "@"]: m, p, n, uv, i = s.pop(k)[0]; np.savez_compressed(f"{trab}/{k[1:]}.npz", p=p, n=n, uv=uv, i=i)
    for n, l in s.items(): np.savez_compressed(f"{trab}/tps/{n}.npz", q=len(l), **{f"{a}{k}": v for k, x in enumerate(l) for a, v in zip(("m", "p", "n", "uv", "i"), x)}); print(n, sum(len(x[4]) for x in P[n]), "->", sum(len(x[4]) for x in l), end="; ")

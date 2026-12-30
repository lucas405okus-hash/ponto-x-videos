# leve.py <npz do tps> <trabalho> [volta]: prepara e recolhe a simplificação das peças do tps-demo
import sys, json, numpy as np, os
from malha import carrega
from pacote import grava
ent, trab = sys.argv[1:3]; P = carrega(ent); alvo = {"container2": 1500, "container3": 1300, "container4topbottom": 1600, "container4bare1": 1900, "carro": 9000, "empilhadeira": 2600, "reactorcylinder": 1700, "cargolift": 1100, "cargobox3": 1000, "cargobox3lid": 600}
if len(sys.argv) == 3:
    d = {}
    for n, l in P.items():
        tot = sum(len(x[4]) for x in l); a = alvo.get(n, max(120, int(tot * .55))); junto = {}
        for x in l: junto.setdefault(x[0], []).append(x)
        for m, g in junto.items():
            b = np.cumsum([0] + [len(x[1]) for x in g]); k = f"{n}~{m}"; i = np.vstack([x[4] + b[j] for j, x in enumerate(g)]); d.update({k + "|p": np.vstack([x[1] for x in g]), k + "|n": np.vstack([x[2] for x in g]), k + "|uv": np.vstack([x[3] for x in g]), k + "|i": i, k + "|alvo": int(a * len(i) / tot)})
    q = np.load(trab + "/pedra__rock_face_01_0.npz"); k = "PEDRA~pedra"
    d.update({k + "|p": q["p"], k + "|n": q["n"], k + "|uv": q["uv"], k + "|i": q["i"], k + "|alvo": 950}); grava(trab + "/tps_cheio", d)
else:
    from pacote import le
    d = le(trab + "/tps_cheio"); j = json.load(open(trab + "/tps_leve.json")); os.makedirs(trab + "/tps", exist_ok=True); s = {}
    for k, i in j.items():
        i = np.array(i, np.int32); u, inv = np.unique(i, return_inverse=True); n, m = k.split("~"); s.setdefault(n, []).append((m, d[k + "|p"][u], d[k + "|n"][u], d[k + "|uv"][u], inv.reshape(-1, 3)))
    m, p, n, uv, i = s.pop("PEDRA")[0]; np.savez_compressed(trab + "/pedra__rock_face_01_0.npz", p=p, n=n, uv=uv, i=i); print("parede", len(i))
    for n, l in s.items(): np.savez_compressed(f"{trab}/tps/{n}.npz", q=len(l), **{f"{a}{k}": v for k, x in enumerate(l) for a, v in zip(("m", "p", "n", "uv", "i"), x)}); print(n, sum(len(x[4]) for x in P[n]), "->", sum(len(x[4]) for x in l), end="; ")

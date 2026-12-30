# tps.py <pasta level do tps-demo> <saida>: separa as peças que o Vale usa (CC BY 3.0) em .npz
import json, struct, sys, os, re, numpy as np
ent, sai = sys.argv[1:]; os.makedirs(sai, exist_ok=True)
T = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def le(f):
    d = open(f, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20 + n]); b = d[28 + n:]
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(b, T[a["componentType"]], a["count"] * N[a["type"]], o).reshape(a["count"], -1)
    mundo = {}
    def m(i, pai):
        x = j["nodes"][i]; M = np.eye(4)
        if "matrix" in x: M = np.array(x["matrix"]).reshape(4, 4).T
        else:
            a, b_, c, w = x.get("rotation", [0, 0, 0, 1]); s = x.get("scale", [1, 1, 1])
            R = np.array([[1 - 2 * (b_ * b_ + c * c), 2 * (a * b_ - c * w), 2 * (a * c + b_ * w)], [2 * (a * b_ + c * w), 1 - 2 * (a * a + c * c), 2 * (b_ * c - a * w)], [2 * (a * c - b_ * w), 2 * (b_ * c + a * w), 1 - 2 * (a * a + b_ * b_)]])
            M[:3, :3] = R * s; M[:3, 3] = x.get("translation", [0, 0, 0])
        mundo[i] = pai @ M
        for f_ in x.get("children", []): m(f_, mundo[i])
    for i in j["scenes"][0]["nodes"]: m(i, np.eye(4))
    return j, acc, mundo
def partes(j, acc, nd, M):
    for p in j["meshes"][nd["mesh"]]["primitives"]:
        a = p["attributes"]; P = acc(a["POSITION"]) @ M[:3, :3].T + M[:3, 3]; n = acc(a["NORMAL"]) @ np.linalg.inv(M[:3, :3]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        i = acc(p["indices"]).reshape(-1, 3).astype(np.int32)
        if np.linalg.det(M[:3, :3]) < 0: i = i[:, ::-1]
        yield j["materials"][p["material"]]["name"] if "material" in p else "-", P, n, acc(a["TEXCOORD_0"]), i
def grava(nome, l, assenta=True):
    P = np.concatenate([x[1] for x in l]); lo, hi = P.min(0), P.max(0); d = np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2])
    s = {}
    for k, (m, p, n, uv, i) in enumerate(l): s.update({f"p{k}": (p - d).astype(np.float32), f"n{k}": n.astype(np.float32), f"uv{k}": uv.astype(np.float32), f"i{k}": i, f"m{k}": m})
    np.savez_compressed(f"{sai}/{nome}.npz", q=len(l), **s); print(nome, sum(len(x[4]) for x in l), np.round(hi - lo, 2), sorted({x[0] for x in l}))
j, acc, W = le(ent + "/geometry/models/props.glb")
quer = "container2 container3 container2door1 container3door1 cargobox1_a cargobox2 cargobox3 cargobox3lid cargobox4 cargobox5a cargobox5b barrier floodlight barrel2 barrel3 barrelcart gastriple gastank1 gastank2 steelbeam pellet cargolift largepipe reactorcylinder transitbarrierdirection smallbox1 smallbox2 smallbox4 tripodlight wheelstop container4topbottom container4bare1 lightstick".split()
feito = set(); nos = [(i, x) for i, x in enumerate(j["nodes"]) if "mesh" in x and "colonly" not in x["name"]]
for i, x in nos:
    b = re.sub(r"[._]?\d+$", "", x["name"]).removeprefix("prop_")
    for q in [b, x["name"].removeprefix("prop_").split(".")[0]]:
        if q in quer and q not in feito:
            feito.add(q); M = np.eye(4); s = np.linalg.norm(W[i][:3, :3], axis=0); M[:3, :3] = np.diag(s); grava(q, list(partes(j, acc, x, M)))
print("faltou", set(quer) - feito)
corpo = [i for i, x in nos if x["name"].startswith("scificar_body") and "door" not in x["name"] and "arm" not in x["name"]]
for k, i in enumerate(corpo):
    c = W[i][:3, 3]; print(k, j["nodes"][i]["name"], [x["name"] for h, x in nos if "scificar" in x["name"] and np.linalg.norm(W[h][:3, 3] - c) < 6][:14])
B = corpo[0]; M0 = np.linalg.inv(W[B]); l = []
for h, x in nos:
    if "scificar" in x["name"] and np.linalg.norm(W[h][:3, 3] - W[B][:3, 3]) < 6: l += list(partes(j, acc, x, M0 @ W[h]))
grava("carro", l)
j, acc, W = le(ent + "/forklift/flying_forklift.glb")
for i, x in enumerate(j["nodes"]):
    if x["name"].startswith("Yellow"): grava("empilhadeira", list(partes(j, acc, x, np.eye(4))))

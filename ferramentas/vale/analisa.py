# analisa.py <modelos> <saida> <modelo>: separa madeira e folhagem e mede cada galho solto da árvore.
import json, sys, os, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ent, sai, nome = sys.argv[1:]; os.makedirs(sai, exist_ok=True)
j = json.load(open(f"{ent}/{nome}/modelo.gltf")); d = f"{ent}/{nome}/"
bufs = [np.memmap(d + b["uri"], np.uint8, "r") for b in j["buffers"]]
T = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def acc(i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; n = N[a["type"]]; t = T[a["componentType"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); c = a["count"]
    s = v.get("byteStride", 0)
    if s and s != n * t().itemsize: return np.lib.stride_tricks.as_strided(np.frombuffer(bufs[v["buffer"]][o:o + s * c].tobytes(), t), (c, n), (s, t().itemsize)).copy()
    return np.frombuffer(bufs[v["buffer"]][o:o + c * n * t().itemsize].tobytes(), t).reshape(c, n)
print("ARVORE", nome, [(m["name"], m.get("alphaMode")) for m in j["materials"]], "nós", [(x["name"], x.get("translation")) for x in j["nodes"]][:12])
for nd in j["nodes"]:
    if "mesh" not in nd: continue
    for k, p in enumerate(j["meshes"][nd["mesh"]]["primitives"]):
        pos = acc(p["attributes"]["POSITION"]).astype(np.float32); idx = acc(p["indices"]).ravel().astype(np.int64); mat = j["materials"][p["material"]]["name"]
        _, w = np.unique(np.round(pos, 4), axis=0, return_inverse=True); w = w.ravel(); t = w[idx].reshape(-1, 3); n = w.max() + 1
        _, lab = connected_components(coo_matrix((np.ones(len(t) * 2, np.int8), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (n, n)), False)
        lv = lab[w]; q = lab.max() + 1; o = np.argsort(lv, kind="stable"); ini = np.searchsorted(lv[o], np.arange(q)); P = pos[o]
        lo = np.minimum.reduceat(P, ini); hi = np.maximum.reduceat(P, ini); cont = np.diff(np.r_[ini, len(P)]); com = np.linalg.norm(hi - lo, axis=1)
        print("PRIM", nd["name"], k, mat, "tri", len(t), "pedacos", q, "tamanho pct10/50/90/max", np.round(np.percentile(com, [10, 50, 90, 100]), 2), "tri/pedaco", len(t) // q, "caixa", np.round(pos.min(0), 1), np.round(pos.max(0), 1), "atrib", list(p["attributes"]), flush=True)
        g = np.argsort(-com)[:1500]; lin = []
        for c in g:
            r = P[ini[c]:ini[c] + cont[c]]; e = r - r.mean(0); r = r[:: max(1, len(r) // 400)]; u = np.linalg.svd(e[:: max(1, len(e) // 400)], full_matrices=False)[2][0]; s = (r - r.mean(0)) @ u
            lin.append(np.r_[r[s.argmin()], r[s.argmax()], com[c], cont[c]])
        np.savez_compressed(f"{sai}/{nome}_{nd['name']}_{k}_{mat}.npz", galhos=np.array(lin, np.float32), amostra=pos[:: max(1, len(pos) // 60000)])

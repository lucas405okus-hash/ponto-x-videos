"""python3 exporta.py <nome> <pasta>: monta o personagem em numpy e grava as malhas para o Blender"""
import sys, numpy as np, gente
from forma import *
nome, pasta = sys.argv[1:3]; c, M, ms = gente.monta(nome); D = {}; mats = list(M)
def casco(m):
    T = m.tri(); q = np.round(m.V0, 5) if hasattr(m, "V0") else np.round(m.V, 5)
    if getattr(m, "duro", False) or True:
        _, i = np.unique(q, axis=0, return_inverse=True); i = i.ravel(); n = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]); N = np.zeros((i.max() + 1, 3))
        for k in range(3): np.add.at(N, i[T[:, k]], n)
        return m.V + nz(N)[i] * m.cont
for i, m in enumerate(ms):
    D[f"V{i}"], D[f"T{i}"], D[f"U{i}"], D[f"N{i}"] = m.V.astype(np.float32), m.tri().astype(np.int32), m.uv.astype(np.float32), m.normais().astype(np.float32); D[f"I{i}"] = np.array([mats.index(m.mat), m.cont > 0, m.nome not in ("haste", "mic")])
    if m.cont: D[f"C{i}"] = casco(m).astype(np.float32)
for j, k in enumerate(mats):
    a = M[k]
    if "tex" in a: D[f"t{j}"] = a["tex"].astype(np.float32)
    D[f"m{j}"] = np.r_[a.get("cor", np.ones(3)), a.get("som", (.62, .60, .74)), float(a.get("cel", True)), a.get("rim", .35), a.get("metal", 2.)]
cab = [m for m in ms if m.nome == "pele"][0].V; D["cab"] = cab.mean(0); D["alt"] = max(m.V[:, 2].max() for m in ms if m.nome in ("mecha", "touca", "arco")); D["n"] = np.array([len(ms), len(mats)]); np.savez_compressed(f"{pasta}/{nome}.npz", **D); print("EXPORTA", nome, len(ms), "peças", sum(len(m.tri()) for m in ms), "tris", "alt %.2f" % D["alt"])

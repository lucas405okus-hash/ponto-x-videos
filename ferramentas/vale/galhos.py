# galhos.py <modelos> <saida> <arvore>: dá cada raminho ao galho principal mais perto e desenha os
# melhores galhos de frente (cor, normal, recorte) para virar cartões das árvores próximas.
import json, sys, os, numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ent, sai, nome = sys.argv[1:]; os.makedirs(sai, exist_ok=True); d = f"{ent}/{nome}/"; j = json.load(open(d + "modelo.gltf"))
bufs = [np.memmap(d + b["uri"], np.uint8, "r") for b in j["buffers"]]
T = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def acc(i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); t = T[a["componentType"]]; n = N[a["type"]]
    r = np.frombuffer(bufs[v["buffer"]][o:o + a["count"] * n * t().itemsize].tobytes(), t).reshape(-1, n)
    return r / np.iinfo(t).max if a.get("normalized") else r
def figura(m):
    q = j["materials"][m]["pbrMetallicRoughness"].get("baseColorTexture")
    if not q: return None
    im = j["images"][j["textures"][q["index"]]["source"]]["uri"]; return np.asarray(Image.open(d + im).convert("RGB"))
def prim(p):
    a = p["attributes"]; pos = acc(a["POSITION"]).astype(np.float32); t = acc(p["indices"]).ravel().astype(np.int64).reshape(-1, 3)
    _, w = np.unique(np.round(pos, 4), axis=0, return_inverse=True); w = w.ravel(); n = w.max() + 1; q = w[t]
    _, l = connected_components(coo_matrix((np.ones(len(t) * 2, np.int8), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), (n, n)), False)
    uv = acc(a["TEXCOORD_0"]) if "TEXCOORD_0" in a else np.zeros((len(pos), 2)); im = figura(p["material"]); c = uv[t].mean(1) % 1.0
    cor = im[(c[:, 1] * (im.shape[0] - 1)).astype(int), (c[:, 0] * (im.shape[1] - 1)).astype(int)] if im is not None else np.full((len(t), 3), 90, np.uint8)
    return pos[t], l[w][t[:, 0]], cor
info = {}; quadro = 0
for nd in j["nodes"]:
    if "mesh" not in nd: continue
    P = {j["materials"][p["material"]]["name"]: p for p in j["meshes"][nd["mesh"]]["primitives"]}
    tr = acc(next(P[m] for m in P if "trunk" in m)["attributes"]["POSITION"])
    ys = np.linspace(0, tr[:, 1].max(), 48); fat = [tr[np.abs(tr[:, 1] - y) < .25] for y in ys]
    ce = np.array([f.mean(0) for f in fat]); raio = np.array([np.median(np.hypot(*(f - f.mean(0))[:, [0, 2]].T)) for f in fat])
    eixo = lambda q: np.stack([np.interp(q[:, 1], ys, ce[:, 0]), q[:, 1], np.interp(q[:, 1], ys, ce[:, 2])], 1)
    bp, bl, bc = prim(next(P[m] for m in P if m.endswith("bark"))); tp, tl, tc = prim(next(P[m] for m in P if "twig" in m))
    nb = bl.max() + 1; prin = []
    for c in range(nb):
        v = bp[bl == c].reshape(-1, 3); h = np.linalg.norm((v - eixo(v))[:, [0, 2]], axis=1); a, b = v[h.argmin()], v[h.argmax()]
        if h.min() < .4 and np.linalg.norm(b - a) > .5: prin.append((a, b))
    A = np.array([x[0] for x in prin]); B = np.array([x[1] for x in prin])
    def dono(tri, lab):
        n = lab.max() + 1; cen = np.stack([np.bincount(lab, tri[:, :, k].mean(1), n) for k in range(3)], 1) / np.bincount(lab, minlength=n)[:, None]; r = np.empty(n, np.int32)
        for s in range(0, n, 20000):
            c = cen[s:s + 20000, None]; u = B - A; f = np.clip(((c - A) * u).sum(2) / (u * u).sum(1), 0, 1.25); r[s:s + 20000] = np.linalg.norm(c - (A + f[..., None] * u), axis=2).argmin(1)
        return r[lab]
    od, ob = dono(tp, tl), dono(bp, bl); gal = []
    for g in range(len(A)):
        v = np.concatenate([tp[od == g][::7].reshape(-1, 3), bp[ob == g].reshape(-1, 3)]); n_t = int((od == g).sum())
        u = (B[g] - A[g]) / np.linalg.norm(B[g] - A[g]); lado = np.cross(u, [0, 1, 0]); lado /= np.linalg.norm(lado) + 1e-9; nor = np.cross(lado, u); r = v - A[g]
        x, y, z = r @ u, r @ lado, r @ nor
        gal.append({"base": A[g].tolist(), "ponta": B[g].tolist(), "comp": float(np.percentile(x, 99.5)), "larg": np.percentile(y, [1, 99]).tolist(), "alto": np.percentile(z, [2, 98]).tolist(), "tri": n_t, "u": u.tolist(), "lado": lado.tolist(), "nor": nor.tolist()})
    info[nd["name"]] = {"eixo": np.c_[ys, ce[:, 0], ce[:, 2], raio].tolist(), "galhos": gal}
    cand = sorted([g for g in range(len(gal)) if gal[g]["comp"] > .9 and gal[g]["tri"] > 800], key=lambda g: -gal[g]["tri"] / (gal[g]["comp"] * (gal[g]["larg"][1] - gal[g]["larg"][0]) + .2))
    comp = sorted(cand[:24], key=lambda g: gal[g]["comp"]); esc = [comp[int(i)] for i in np.linspace(0, len(comp) - 1, 6)] if comp else []
    for g in dict.fromkeys(esc):
        q = gal[g]; tri = np.concatenate([tp[od == g], bp[ob == g]]); cor = np.concatenate([tc[od == g], bc[ob == g]]); r = tri - A[g]; u, l, n = (np.array(q[k]) for k in ("u", "lado", "nor"))
        X, Y, Z = r @ u, r @ l, r @ n; x0, x1 = -.05, np.percentile(X, 99.8); y0, y1 = np.percentile(Y, .3), np.percentile(Y, 99.7); W, H = 2048, int(2048 * (y1 - y0) / (x1 - x0)); H = max(64, H)
        px = np.stack([(X - x0) / (x1 - x0) * W, (y1 - Y) / (y1 - y0) * H], 2); nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12
        nn = np.stack([nn @ u, nn @ l, nn @ n], 1); nn *= np.where(nn[:, 2:] < 0, -1, 1); zt = Z.mean(1); prof = np.clip((zt - np.percentile(zt, 3)) / (np.ptp(np.percentile(zt, [3, 97])) + 1e-6), 0, 1)
        a = Image.new("RGBA", (W, H), (0, 0, 0, 0)); b = Image.new("RGB", (W, H), (128, 128, 255)); da, db = ImageDraw.Draw(a), ImageDraw.Draw(b); nc = (nn * 127 + 128).clip(0, 255).astype(int); cc = (cor * (.62 + .38 * prof[:, None])).astype(int)
        for k in np.argsort(zt): pt = [tuple(z) for z in px[k]]; da.polygon(pt, fill=(*cc[k].tolist(), 255)); db.polygon(pt, fill=tuple(nc[k].tolist()))
        a.resize((1024, H // 2), Image.LANCZOS).save(f"{sai}/{nome}_{quadro}_cor.png"); b.resize((1024, H // 2), Image.LANCZOS).save(f"{sai}/{nome}_{quadro}_nor.png")
        info.setdefault("quadros", []).append({"n": quadro, "de": nd["name"], "g": g, "x": [float(x0), float(x1)], "y": [float(y0), float(y1)]}); quadro += 1
    print("GALHOS", nome, nd["name"], len(gal), "quadros", quadro, flush=True)
json.dump(info, open(f"{sai}/{nome}.json", "w"))

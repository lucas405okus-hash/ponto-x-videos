# Monta o glb final: esqueleto e animações do original (MIT), malhas novas.
# python3 monta.py original.glb pasta_malhas saida.glb   (malhas .npz: v n uv m [j w])
import json, os, struct, sys, numpy as np
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
ARMAS = ["pistol", "assualt", "lmg", "shotgun", "rifle"]
b = open(sys.argv[1], "rb").read(); l = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + l]); B = b[28 + l:]
def le(i):
    a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; d = np.dtype(CT[a["componentType"]])
    return np.ndarray((a["count"], n), d, B, v.get("byteOffset", 0) + a.get("byteOffset", 0), (v.get("byteStride") or d.itemsize * n, d.itemsize)).copy()
buf, ac, bv = bytearray(), [], []
def poe(a, tipo, alvo=None, lim=False):
    a = np.ascontiguousarray(a); a = a.reshape(len(a), -1)
    while len(buf) % 4: buf.append(0)
    v = dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes); alvo and v.update(target=alvo); buf.extend(a.tobytes()); bv.append(v)
    c = dict(bufferView=len(bv) - 1, componentType={np.dtype(t): k for k, t in CT.items()}[a.dtype], count=len(a), type=tipo)
    if lim: c.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    ac.append(c); return len(ac) - 1
def malha(nome):
    d = np.load(f"{sys.argv[2]}/{nome}.npz"); ok = ~d["alto"] if "alto" in d else np.ones(len(d["v"]), bool); v, n, m = d["v"][ok].reshape(-1, 3), d["n"][ok].reshape(-1, 3), np.repeat(d["m"][ok], 3)
    uv = d["uv"].reshape(-1, 2).astype(np.float32) if "uv" in d else np.c_[(m + .5) / 16, np.full(len(m), .5)].astype(np.float32)
    if "uv" in d and len(uv) != len(v): raise SystemExit("uv de " + nome)
    cols = [np.round(v * 1e5), np.round(n * 200), np.round(uv * 8192)]; ch = np.concatenate(cols, 1).astype(np.int64); _, pri, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
    # vértices na ordem em que os triângulos usam (melhor para o cache da GPU)
    ordem = np.full(len(pri), -1); k = 0
    pr = np.full(len(pri), len(inv)); np.minimum.at(pr, inv, np.arange(len(inv))); od = np.argsort(pr); ordem[od] = np.arange(len(od)); inv = ordem[inv]; sel = pri[od]
    p = dict(attributes=dict(POSITION=poe(v[sel].astype(np.float32), "VEC3", 34962, True), NORMAL=poe(n[sel].astype(np.float32), "VEC3", 34962), TEXCOORD_0=poe(uv[sel], "VEC2", 34962)), material=0)
    if "j" in d: p["attributes"].update(JOINTS_0=poe(d["j"].reshape(-1, 4)[sel].astype(np.uint8), "VEC4", 34962), WEIGHTS_0=poe(d["w"].reshape(-1, 4)[sel].astype(np.float32), "VEC4", 34962))
    p["indices"] = poe(inv.astype(np.uint16 if len(sel) < 65535 else np.uint32), "SCALAR", 34963); print(nome, len(inv) // 3, "tri", len(sel), "vert"); return dict(name=nome, primitives=[p])
novas = []; antigas = J["meshes"]
for i, n in enumerate(J["nodes"]):
    if "mesh" not in n: continue
    base = n["name"].removesuffix("_ammo"); k = n.pop("mesh")
    if base in ARMAS or n["name"].startswith("fps_arms"):
        if os.path.exists(f"{sys.argv[2]}/{n['name']}.npz"): novas.append(malha(n["name"]))
        else:
            p = antigas[k]["primitives"][0]; q = dict(attributes={a: poe(le(x), J["accessors"][x]["type"], 34962, a == "POSITION") for a, x in p["attributes"].items()}, material=0); q["indices"] = poe(le(p["indices"]), "SCALAR", 34963); novas.append(dict(name=n["name"], primitives=[q]))
        n["mesh"] = len(novas) - 1
    elif "skin" in n: n.pop("skin")
for s in J["skins"]: s["inverseBindMatrices"] = poe(le(s["inverseBindMatrices"]), "MAT4")
usa = [a for a in J["animations"] if a["name"].rsplit("_", 1)[0] in ARMAS or a["name"] == "heal"]; rest = {}
for a in usa:
    for c in a["channels"]: q = a["samplers"][c["sampler"]]; rest.setdefault((a["name"], c["target"]["node"], c["target"]["path"]), le(q["output"])[0])
for a in usa:
    for c in a["channels"]:
        q = a["samplers"][c["sampler"]]; t, v = le(q["input"]), le(q["output"])
        if a["name"].endswith("_fire"):   # o tiro termina exatamente na pose de descanso da arma (primeiro quadro da recarga)
            r = rest.get((a["name"][:-5] + "_reload", c["target"]["node"], c["target"]["path"]))
            if r is not None:
                f = np.clip(t / t.max(), 0, 1); f = f * f * (3 - 2 * f); r = np.where((v @ r)[:, None] < 0, -r, r) if v.shape[1] == 4 else r; v = (v * (1 - f) + r * f).astype(np.float32)
                if v.shape[1] == 4: v /= np.linalg.norm(v, axis=1)[:, None]
        q["_t"], q["_v"] = t, v
    for q in a["samplers"]:
        t, v = q.pop("_t"), q.pop("_v")
        if len(v) > 1 and np.abs(v - v[0]).max() < 1e-6: t, v = t[[0, -1]], v[[0, -1]]   # canal parado: só as pontas
        h = t.tobytes(); q["input"] = tempos[h] if h in (tempos := globals().setdefault("TEMPOS", {})) else tempos.setdefault(h, poe(t, "SCALAR", None, True)); q["output"] = poe(v, "VEC" + str(v.shape[1]))
J.update(meshes=novas, animations=usa, accessors=ac, bufferViews=bv, materials=[dict(name="armas", pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.7))]); J.pop("extensionsUsed", 0); J["asset"]["generator"] = "Nucleo Zero"
while len(buf) % 4: buf.append(0)
J["buffers"] = [dict(byteLength=len(buf))]; j = json.dumps(J, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
open(sys.argv[3], "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(buf), 0x004E4942) + bytes(buf)); print("GLB", 28 + len(j) + len(buf))

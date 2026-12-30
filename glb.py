"""python3 glb.py <nome> <pasta> <saida> [prepara]: escreve o .glb leve (pele, atlas de cores, contorno por casco invertido) e põe as animações"""
import sys, os, io, json, struct, subprocess, numpy as np, gente
from forma import *; from armas import arma
from PIL import Image; from scipy.spatial import cKDTree
nome, P, SAI = sys.argv[1:4]
def pecas_():
    c, M, ms = gente.monta(nome, False); r = []
    for m in ms:
        if m.mat == "risco" or m.nome in ("risco", "arma", "dobra", "cordao", "ponteira"): continue
        r.append(m)
    return c, M, r
def orca(ms, total):
    fx = {"pele": 1500, "olho": 90, "cilio": 90, "cilio_b": 24, "ponta": 12, "sobr": 28, "boca": 24, "labio": 8, "nariz": 8, "luva": 1700, "pescoco": 120, "touca": 200, "pe": 170, "sola": 110, "bico": 90, "cano": 90, "tira": 60}; q = []; livre = []
    for i, m in enumerate(ms):
        n = len(m.tri()); T = m.tri(); a = np.linalg.norm(np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]), axis=1).sum() / 2
        if getattr(m, "duro", False): q.append(n)
        elif m.nome in fx: q.append(min(n, fx[m.nome]))
        else: q.append(0); livre.append((i, a ** .6 * (1.5 if m.nome == "mecha" else 1), n))
    resto = total - sum(q); s = sum(w for _, w, _ in livre)
    for i, w, n in livre: q[i] = int(min(n, max(12, resto * w / s)))
    return q
def atlas(M, ms):
    im = np.zeros((1024, 1024, 3)); lz = np.zeros((1024, 1024, 3)); mp = {}; y = 520; cx_ = 0
    red = lambda t, h_, w: np.asarray(Image.fromarray((np.clip(t, 0, 1) * 255).astype(np.uint8)).resize((w, h_), 1 if False else Image.LANCZOS)) / 255.
    for k in dict.fromkeys(m.mat for m in ms):
        a = M[k]
        if "tex" in a:
            t = a["tex"]; h_ = t.shape[0]
            if h_ == 1024: r = (0, 0, 512, 512)
            elif h_ == 512: r = (512, 0, 512, 256)
            elif h_ == 256: r = (512 + 128 * (k == "cabelo2"), 256, 128, 128)
            else: r = (0, y, 1024, 8); y += 10
            im[r[1]:r[1] + r[3], r[0]:r[0] + r[2]] = red(t, r[3], r[2]) if h_ > 8 else t[0][np.linspace(0, 4095, 1024).astype(int)][None]
        else: r = (512 + 16 * (cx_ % 32), 400 + 16 * (cx_ // 32), 16, 16); cx_ += 1; im[r[1]:r[1] + 16, r[0]:r[0] + 16] = a["cor"]
        if k == "led": lz[r[1]:r[1] + 16, r[0]:r[0] + 16] = a["cor"]
        mp[k] = r
    return im, lz, mp
class Glb:
    def __init__(s): s.b = bytearray(); s.j = dict(asset=dict(version="2.0", generator="Nucleo Zero"), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987)], extensionsUsed=["KHR_materials_unlit"])
    def vista(s, d, alvo=None):
        while len(s.b) % 4: s.b.append(0)
        s.j["bufferViews"].append(dict(buffer=0, byteOffset=len(s.b), byteLength=len(d), **({"target": alvo} if alvo else {}))); s.b += d; return len(s.j["bufferViews"]) - 1
    def ac(s, a, tipo, ct, alvo=None, mm=False):
        s.j["accessors"].append(dict(bufferView=s.vista(a.tobytes(), alvo), componentType=ct, count=len(a), type=tipo, **(dict(min=[float(x) for x in a.min(0)], max=[float(x) for x in a.max(0)]) if mm else {}))); return len(s.j["accessors"]) - 1
    def imagem(s, im, fmt="PNG"): f = io.BytesIO(); Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(f, fmt, **(dict(optimize=True) if fmt == "PNG" else dict(quality=90))); s.j["images"].append(dict(bufferView=s.vista(f.getvalue()), mimeType="image/png")); s.j["textures"].append(dict(source=len(s.j["images"]) - 1, sampler=0)); return len(s.j["textures"]) - 1
    def malha(s, n, V, N, U, T, mat, J=None, W=None):
        g = lambda a: np.asarray(np.c_[a[:, 0], a[:, 2], -a[:, 1]], np.float32); at = dict(POSITION=s.ac(g(V), "VEC3", 5126, 34962, True), NORMAL=s.ac(g(N), "VEC3", 5126, 34962), TEXCOORD_0=s.ac(U.astype(np.float32), "VEC2", 5126, 34962))
        if J is not None: at["JOINTS_0"] = s.ac(J.astype(np.uint8), "VEC4", 5121, 34962); at["WEIGHTS_0"] = s.ac(W.astype(np.float32), "VEC4", 5126, 34962)
        s.j["meshes"].append(dict(name=n, primitives=[dict(attributes=at, indices=s.ac(T.astype(np.uint32).ravel(), "SCALAR", 5125, 34963), material=mat)])); return len(s.j["meshes"]) - 1
    def mats(s, im, lz):
        t, l = s.imagem(im), s.imagem(lz[::2, ::2]); s.j["materials"] = [dict(name="anime", pbrMetallicRoughness=dict(baseColorTexture=dict(index=t), metallicFactor=0, roughnessFactor=.95), emissiveTexture=dict(index=l), emissiveFactor=[1, 1, 1], doubleSided=True), dict(name="contorno", pbrMetallicRoughness=dict(baseColorFactor=[.006, .005, .011, 1], metallicFactor=0, roughnessFactor=1), extensions=dict(KHR_materials_unlit={}))]
    def salva(s, arq):
        while len(s.b) % 4: s.b.append(0)
        s.j["buffers"] = [dict(byteLength=len(s.b))]; j = json.dumps(s.j, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); open(arq, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(s.b)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(s.b), 0x004E4942) + bytes(s.b))
def casco(V, T, d):
    _, i = np.unique(np.round(V, 4), axis=0, return_inverse=True); i = i.ravel(); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros((i.max() + 1, 3))
    for k in range(3): np.add.at(N, i[T[:, k]], n)
    N = nz(N)[i]; return V + N * d[:, None], -N
def junta(ms, M, nJ=0, dec=None):
    im, lz, mp = atlas(M, ms); X = [[] for _ in range(6)]; H = []; k = 0
    for i, m in enumerate(ms):
        V0 = m.V0 if hasattr(m, "V0") else m.V; N0 = m.N if m.N is not None else normais(V0, m.tri())
        if dec is not None and f"V{i}" in dec: V, T, U = dec[f"V{i}"].astype(float), dec[f"T{i}"], dec[f"U{i}"]
        else: V, T, U = V0, m.tri(), m.uv
        d, q = cKDTree(V0).query(V, 1); N = N0[q]; r = mp[m.mat]; uv = np.c_[(r[0] + np.clip(U[:, 0], 0, 1) * (r[2] - 2) + 1) / 1024, (r[1] + np.clip(U[:, 1], 0, 1) * (r[3] - 2) + 1) / 1024] if "tex" in M[m.mat] else np.tile([(r[0] + 8) / 1024, (r[1] + 8) / 1024], (len(V), 1))
        for l, a in zip(X, (V, N, uv, T + k, m.wr[q] if hasattr(m, "wr") else np.zeros((len(V), 1)), np.full(len(V), m.cont))): l.append(a)
        if m.cont and m.nome not in ("tira", "luva", "cx"): H.append(T + k)
        k += len(V)
    V, N, U, T, W, C = map(np.concatenate, X); H = np.concatenate(H); return im, lz, V, N, U, T, W, C, H
if __name__ == "__main__" and nome != "armas":
    c, M, ms = pecas_(); dq = f"{P}/{nome}_leve.npz"
    if len(sys.argv) > 4:
        q = orca(ms, 13000); D = dict(n=len(ms))
        for i, m in enumerate(ms): D[f"V{i}"], D[f"T{i}"], D[f"U{i}"], D[f"q{i}"] = m.V0.astype(np.float32), m.tri().astype(np.int32), m.uv.astype(np.float32), q[i]
        np.savez_compressed(f"{P}/{nome}_jogo.npz", **D); print("orçamento", sum(q)); sys.exit()
    im, lz, V, N, U, T, W, C, H = junta(ms, M, dec=np.load(dq) if os.path.exists(dq) else None); g = Glb(); g.mats(im, lz); nb = len(c.nomes); J = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, J, 1); w /= w.sum(1)[:, None]
    hv, hn = casco(V, H, np.maximum(C, .0012) * 1.35); us = np.unique(H); mp = np.zeros(len(V), int); mp[us] = np.arange(len(us)); a, b = g.malha(nome, V, N, U, T, 0, J, w), g.malha("contorno", hv[us], hn[us], U[us], mp[H][:, ::-1], 1, J[us], w[us])
    G = lambda p: [float(p[0]), float(p[2]), float(-p[1])]; ns = g.j["nodes"]; ns.append(dict(name="esqueleto", children=[])); O = np.r_[c.O0, [c.o("hand_r")]]; nomes = c.nomes + ["arma"]; pai = list(c.pai) + [c.id["hand_r"]]
    for i, n in enumerate(nomes):
        ns.append(dict(name=n, translation=G(O[i] - (O[pai[i]] if pai[i] >= 0 else 0)))); f = ns[pai[i] + 1] if pai[i] >= 0 else ns[0]; f.setdefault("children", []).append(i + 1)
    ib = np.tile(np.eye(4, dtype=np.float32), (len(nomes), 1, 1)); ib[:, :3, 3] = [[-x for x in G(o)] for o in O]; g.j["skins"] = [dict(name="esqueleto", joints=list(range(1, len(nomes) + 1)), inverseBindMatrices=g.ac(ib.transpose(0, 2, 1).reshape(-1, 16), "MAT4", 5126), skeleton=0)]
    ns += [dict(name=nome, mesh=a, skin=0), dict(name="contorno", mesh=b, skin=0)]; ns[0]["children"] += [len(ns) - 2, len(ns) - 1]; g.j["scenes"][0]["nodes"] = [0]; f = f"{P}/{nome}_cru.glb"; g.salva(f)
    print("GLB", nome, "tris", len(T), "+ contorno", len(H), "vértices", len(V)); r = subprocess.run([sys.executable, os.path.join(gente.AQ, "animar.py"), f, f"{SAI}/{nome}.glb", nome], capture_output=True, text=True); print((r.stdout + r.stderr)[-1500:]); print("MB %.2f" % (os.path.getsize(f"{SAI}/{nome}.glb") / 1e6))
elif nome == "armas":
    for t, n in (("longa", "lince"), ("fuzil", "falcao"), ("pesada", "marreta"), ("curta", "faisca")):
        _, M, _ = gente.monta(n, False); ms = arma(t)[0]; im, lz, V, N, U, T, W, C, H = junta([setattr(m, "nome", "arma") or m for m in ms], M); g = Glb(); g.mats(im[390:530, 500:], lz[390:530, 500:]); U = (U * 1024 - [500, 390]) / [524, 140]; C[:] = .0012; hv, hn = casco(V, H, C * 1.3); a, b = g.malha("arma_" + t, V, N, U, T, 0), g.malha("contorno", hv, hn, U, H[:, ::-1], 1); g.j["nodes"] = [dict(name="arma_" + t, mesh=a), dict(name="contorno", mesh=b)]; g.j["scenes"][0]["nodes"] = [0, 1]; g.salva(f"{SAI}/arma_{t}.glb"); print("ARMA", t, len(T), "+", len(H))

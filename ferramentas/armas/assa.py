# Blender 4.5 sem tela: tira faces escondidas, abre UV e assa cor, normal e ORM.
# blender -b -P assa.py -- nome pasta_malhas pasta_saida lado
import bpy, bmesh, sys, os, time, zlib, struct, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
nome, ent, sai, LADO = sys.argv[sys.argv.index("--") + 1:][:4]; LADO = int(LADO); SS = 2; BR = nome == "bracos"; t0 = time.time()
def diz(*a): print("ASSA", nome, "%.0fs" % (time.time() - t0), *a, flush=True)
METAL, POLIDO, POLIM, GRIP, LARANJA, FUNDO, LATAO, LENTE, PONTO, POLIM2, COURO, TECIDO, PLACA = range(13)
bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; cena.render.engine = "CYCLES"; cena.cycles.device = "CPU"
partes = ["fps_arms_extended"] if BR else [nome, nome + "_ammo"]; D = [dict(np.load(f"{ent}/{p}.npz")) for p in partes]
# ---------- faces escondidas: nenhum raio escapa ----------
def escondidas(v, n):
    tr = BVHTree.FromPolygons([Vector(x) for x in v.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(v))]); K = 40; k = np.arange(K) + .5; ph = np.arccos(1 - 2 * k / K); th = np.pi * (1 + 5 ** .5) * k; dirs = [Vector(x) for x in np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]]; r = np.zeros(len(v), bool)
    for i in range(len(v)):
        a, b, c = v[i]; f = np.cross(b - a, c - a); f = Vector(f / (np.linalg.norm(f) + 1e-15)); livre = False
        for w in ((1 / 3, 1 / 3, 1 / 3), (.88, .06, .06), (.06, .88, .06), (.06, .06, .88), (.47, .47, .06), (.06, .47, .47), (.47, .06, .47)):
            o = Vector(a * w[0] + b * w[1] + c * w[2]) + f * 2e-4
            for d in dirs:
                if d.dot(f) > .08 and tr.ray_cast(o, d, 3.0)[0] is None: livre = True; break
            if livre: break
        r[i] = not livre
    return r
for d in D:
    baixo = ~d["alto"] if "alto" in d else np.ones(len(d["v"]), bool); d["det"] = {k: d[k][~baixo] for k in ("v", "m")}
    if BR: d["fica"] = np.arange(len(d["v"])); continue
    ix = np.nonzero(baixo)[0]; h = escondidas(d["v"][ix].astype(float), None); 
    # peças repetidas: some só o que está escondido em todas
    gl = d["g"]; ini = {k: int(np.argmax(gl == k)) for k in np.unique(gl)}; loc = np.arange(len(gl)) - np.array([ini[k] for k in gl]); ch = d["rep"][gl].astype(np.int64) * 100000 + loc; vis = np.zeros(len(gl), bool); vis[ix[~h]] = True; vv = np.zeros(ch.max() + 1, bool); vv[ch[vis]] = True
    d["ch"] = ch; d["fica"] = ix[vv[ch[ix]]]; h = np.zeros(len(ix) - len(d["fica"]) + 1); diz("escondidas", int(h.sum()), "de", len(ix))
# ---------- malha para UV ----------
def malha(v, g, mats, rot):
    """Vértices soldados dentro de cada peça; mantém a ordem dos cantos."""
    q = np.concatenate([np.round(v.reshape(-1, 3) / 2e-6), np.repeat(g, 3)[:, None]], 1).astype(np.int64); _, pri, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1, 3); me = bpy.data.meshes.new(rot)
    me.from_pydata([tuple(x) for x in v.reshape(-1, 3)[pri].astype(float)], [], [tuple(int(y) for y in x) for x in inv]); assert len(me.polygons) == len(v), (len(me.polygons), len(v))
    me.polygons.foreach_set("material_index", mats.astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(v), bool)); o = bpy.data.objects.new(rot, me); cena.collection.objects.link(o); return o
def bom(v, g):   # nada de triângulo com canto repetido depois de soldar
    q = np.round(v / 2e-6).astype(np.int64); return ~((q[:, 0] == q[:, 1]).all(1) | (q[:, 1] == q[:, 2]).all(1) | (q[:, 0] == q[:, 2]).all(1))
vs, ns, ms, gs, qual, idx, mk = [], [], [], [], [], [], []
for i, d in enumerate(D):
    f = d["fica"]; f = f[bom(d["v"][f], None)]
    if BR:   # assa o braço direito e o aparelho; o esquerdo usa a mesma textura espelhada
        n1 = int(d["n1"]); f = f[(f < n1) | (f >= 2 * n1)]; mk.append(d["mk"][f])
    d["usa"] = f
    if not BR: rp = d["rep"][d["g"][f]] == d["g"][f]; d["tudo"] = f; f = d["usa"] = f[rp]; d["sobra"] = d["tudo"][~rp]
    vs.append(d["v"][f] + np.array([2.0 * i, 0, 0], np.float32)); ns.append(d["n"][f]); ms.append(d["m"][f]); gs.append(d["g"][f] + 100000 * i); qual += [i] * len(f)
v, nr, m, g, qual = np.concatenate(vs), np.concatenate(ns), np.concatenate(ms), np.concatenate(gs), np.array(qual); diz("triangulos", len(v))
obj = malha(v, g, m, "baixo"); me = obj.data; bpy.context.view_layer.objects.active = obj; obj.select_set(True)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(58 if BR else 50), island_margin=.002, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); diz("ilhas"); bpy.ops.object.mode_set(mode="OBJECT")
# ilhas menos vistas (direita, baixo, dentro) ganham menos textura: escala pelo sentido da normal
uvl = me.uv_layers.active; uv = np.empty(len(me.loops) * 2, np.float32); uvl.data.foreach_get("uv", uv); uv = uv.reshape(-1, 3, 2)
if not BR:
    ch = np.round(uv.reshape(-1, 2) * 1e5).astype(np.int64); ch = np.c_[ch, np.repeat(g, 3)]; _, inv = np.unique(ch, axis=0, return_inverse=True); inv = inv.reshape(-1, 3); pai = np.arange(inv.max() + 1)
    def raiz(a):
        while pai[a] != a: pai[a] = pai[pai[a]]; a = pai[a]
        return a
    for a, b, c in inv: ra, rb, rc = raiz(a), raiz(b), raiz(c); pai[rb] = ra; pai[raiz(rc)] = ra
    il = np.array([raiz(a) for a in inv[:, 0]]); fn = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); ar = np.linalg.norm(fn, axis=1)
    for k in np.unique(il):
        s = il == k; n_ = fn[s].sum(0) / (ar[s].sum() + 1e-15); e = 1.0
        if n_[1] < -.6: e = .72
        elif n_[0] > .6: e = .85
        elif n_[2] < -.6: e = .75
        z = v[s][:, :, 2].mean()
        if z < -.62 or z > .20: e *= .85
        c = uv[s].reshape(-1, 2).mean(0); uv[s] = (uv[s] - c) * e + c
    uvl.data.foreach_set("uv", uv.reshape(-1))
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
try: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=.0030, shape_method="CONCAVE")
except Exception as e: print("AVISO pack", e); bpy.ops.uv.pack_islands(rotate=True, margin=.002)
bpy.ops.object.mode_set(mode="OBJECT"); uvl = me.uv_layers.active; uvl.data.foreach_get("uv", uvf := np.empty(len(me.loops) * 2, np.float32)); uv = uvf.reshape(-1, 3, 2)
a2 = np.abs(np.cross(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0])).sum() / 2; diz("uv ocupado %.0f%%" % (a2 * 100), "faixa", uv.min(), uv.max())
if not BR:
    rs = np.concatenate([d["v"][d["sobra"]] + np.array([2.0 * i, 0, 0], np.float32) for i, d in enumerate(D)])
    if len(rs): malha(rs, np.arange(len(rs)), np.zeros(len(rs), int), "sombra")
    diz("modelos", len(v), "repetidos", len(rs))
me.normals_split_custom_set([tuple(x) for x in nr.reshape(-1, 3).astype(float)])
if BR: at = me.attributes.new("mk", "FLOAT", "CORNER"); at.data.foreach_set("value", np.concatenate(mk).reshape(-1).astype(np.float32))
# ---------- materiais ----------
def hexa(h): h = h.lstrip("#"); return tuple(((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 255 / 12.92 for c in (int(h[i:i + 2], 16) for i in (0, 2, 4))) + (1.0,)
class Nos:
    def __init__(s, nome):
        s.m = bpy.data.materials.new(nome); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.o = s.n("OutputMaterial"); s.co = s.n("TexCoord").outputs["Object"]; s.em = s.n("Emission"); s.bs = s.n("BsdfDiffuse"); s.img = s.n("TexImage")
    def n(s, tipo, liga={}, **k):
        n = s.t.nodes.new("ShaderNode" + tipo)
        for a, v in k.items(): setattr(n, a, v)
        for a, v in liga.items(): s.liga(v, n.inputs[a])
        return n
    def liga(s, v, e):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, e)
        else: e.default_value = v
    def ruido(s, esc, det=4., rug=.55, vet=None): return s.n("TexNoise", {"Vector": vet or s.co, "Scale": esc, "Detail": det, "Roughness": rug}).outputs[0]
    def faixa(s, x, a, b, c=0., d=1.): return s.n("MapRange", {0: x, 1: a, 2: b, 3: c, 4: d}, interpolation_type="SMOOTHSTEP").outputs[0]
    def mat(s, op, a, b=0.): return s.n("Math", {0: a, 1: b}, operation=op).outputs[0]
    def mist(s, f, a, b, modo="MIX"):
        x = s.n("Mix", data_type="RGBA", blend_type=modo); s.liga(f, x.inputs[0]); s.liga(a, x.inputs[6]); s.liga(b, x.inputs[7]); return x.outputs[2]
    def mf(s, f, a, b): x = s.n("Mix"); s.liga(f, x.inputs[0]); s.liga(a, x.inputs[2]); s.liga(b, x.inputs[3]); return x.outputs[0]
    def relevo(s, alt, forca, dist, antes=None):
        b = s.n("Bump", {"Height": alt, "Strength": forca, "Distance": dist}); antes and s.t.links.new(antes, b.inputs["Normal"]); return b.outputs[0]
TOM = {"pistol": ("#62676e", "#2c2e31"), "assualt": ("#5e636a", "#2f3133"), "lmg": ("#5c6062", "#3a3e34"), "shotgun": ("#565a60", "#2b2c2e"), "rifle": ("#62666c", "#4a473b")}.get(nome, ("#44474b", "#2a2c2e"))
#        cor, metálico, aspereza, gasto, cor do gasto, metálico do gasto, aspereza do gasto
P = {METAL: (TOM[0], .70, .44, .85, "#b9b6ae", 1., .27), POLIDO: ("#8f9296", 1., .25, .35, "#cfcdc8", 1., .18), POLIM: (TOM[1], 0., .60, .50, "#75736d", 0., .46), GRIP: ("#1d1e20", 0., .82, .30, "#4a4a49", 0., .6), LARANJA: ("#d95a0e", 0., .46, .75, "#3a3633", .3, .5), FUNDO: ("#070708", 0., .85, 0., "#111111", 0., .8),
     LATAO: ("#b98c3f", 1., .28, .4, "#dcc083", 1., .2), LENTE: ("#0b1a33", .5, .06, 0., "#0b1a33", .5, .06), PONTO: ("#f1f0e4", 0., .5, 0., "#ffffff", 0., .5), POLIM2: ("#46433b", 0., .6, .4, "#75736d", 0., .5), COURO: ("#29292b", 0., .67, .45, "#5a544c", 0., .5), TECIDO: ("#40453b", 0., .93, .25, "#6b6c5f", 0., .9), PLACA: ("#26282b", 0., .48, .6, "#7a7873", 0., .42)}
def material(k):
    s = Nos(f"m{k}"); cor, met, asp, gasto, cg, mg, ag = P[k]; c = hexa(cor); geo = s.n("NewGeometry").outputs["Normal"]
    ao = s.n("AmbientOcclusion", {"Distance": .030}, samples=8).outputs["AO"]; ao2 = s.n("AmbientOcclusion", {"Distance": .006}, samples=6).outputs["AO"]
    bev = s.n("Bevel", {"Radius": .0016 if not BR else .0020}, samples=6).outputs[0]; dt = s.n("VectorMath", {0: bev, 1: geo}, operation="DOT_PRODUCT").outputs["Value"]; quina = s.faixa(s.mat("SUBTRACT", 1., dt), .006, .070)
    grande, medio, fino = s.ruido(6., 6., .7), s.ruido(42., 6., .72), s.ruido(260., 3., .6); nor = geo; mancha = s.faixa(grande, .32, .68)
    # gasto nas quinas, quebrado por ruído, só no que é convexo
    f = s.mat("MULTIPLY", quina, s.faixa(medio, .40, .60)); f = s.mat("MULTIPLY", f, s.faixa(ao2, .45, .75)); f = s.mat("MULTIPLY", f, s.mf(mancha, .45, 1.)); f = s.mat("MULTIPLY", f, gasto)
    ris = s.n("Mapping", {"Vector": s.co, "Rotation": (.5, .35, .2), "Scale": (900., 900., 22.)}).outputs[0]; risco = s.mat("MULTIPLY", s.faixa(s.ruido(1., 2., .5, ris), .70, .76), s.faixa(medio, .52, .66)); 
    if k in (METAL, POLIM, PLACA, LARANJA): f = s.mat("MAXIMUM", f, s.mat("MULTIPLY", risco, .30 * gasto))
    base = s.mist(1., c, s.mist(mancha, (.80, .80, .81, 1), (1.12, 1.11, 1.09, 1)), "MULTIPLY"); r = s.mf(medio, asp - .10, asp + .10); mt = met
    if k == METAL: nor = s.relevo(fino, .10, .0004, nor)
    if k in (POLIM, PLACA, POLIM2): nor = s.relevo(s.ruido(900., 2., .6), .30, .0004, nor)
    if k == GRIP:   # textura antiderrapante
        vo = s.n("TexVoronoi", {"Vector": s.co, "Scale": 430.}, feature="F1").outputs[0]; nor = s.relevo(s.faixa(vo, .15, .60, 1., 0.), .75, .0009, nor); base = s.mist(s.faixa(vo, .3, .7), base, (.006, .006, .006, 1))
    if k == LARANJA: r = s.mf(medio, .38, .58)
    if k == COURO:
        at = s.n("Attribute", attribute_name="mk").outputs["Fac"]; pano = s.faixa(at, -.010, .010); junta = s.mat("SUBTRACT", 1., s.faixa(s.mat("ABSOLUTE", at), .015, .075))   # costura entre couro e tecido
        vo = s.n("TexVoronoi", {"Vector": s.co, "Scale": 520.}, feature="DISTANCE_TO_EDGE").outputs[0]; graos = s.faixa(vo, .0, .22); vinco = s.faixa(s.ruido(48., 3., .5), .42, .60)
        n1 = s.relevo(graos, .30, .0005, geo); n1 = s.relevo(vinco, .40, .0022, n1); n2 = s.relevo(s.ruido(700., 1., .5), .6, .0008, geo); n2 = s.relevo(s.ruido(30., 3., .5), .45, .004, n2)
        x = s.n("Mix", data_type="VECTOR"); s.liga(pano, x.inputs[0]); s.liga(n1, x.inputs[4]); s.liga(n2, x.inputs[5]); nor = s.relevo(s.mat("SUBTRACT", 1., junta), .85, .0016, s.n("VectorMath", {0: x.outputs[1]}, operation="NORMALIZE").outputs[0])
        base = s.mist(s.mat("MULTIPLY", s.mat("SUBTRACT", 1., graos), .5), base, (.004, .004, .004, 1)); base = s.mist(pano, base, s.mist(mancha, hexa("#3a3e41"), hexa("#4a4f51"))); base = s.mist(s.mat("MULTIPLY", junta, .75), base, (.006, .006, .006, 1)); r = s.mf(pano, r, .9)
    if k == TECIDO:   # pano resistente com manchas discretas e dobras
        m1 = s.faixa(s.ruido(11., 3., .5), .47, .50); m2 = s.faixa(s.ruido(17., 3., .5, s.n("Mapping", {"Vector": s.co, "Location": (3., 1., 7.)}).outputs[0]), .55, .58)
        base = s.mist(m2, s.mist(m1, hexa("#3f443b"), hexa("#4d5146")), hexa("#2c302b")); base = s.mist(1., base, s.mist(mancha, (.78, .78, .76, 1), (1.1, 1.1, 1.08, 1)), "MULTIPLY")
        an = s.n("Mapping", {"Vector": s.co, "Scale": (34., 13., 13.)}).outputs[0]; d1 = s.n("TexNoise", {"Vector": an, "Scale": 1., "Detail": 3., "Roughness": .5, "Distortion": .8}).outputs[0]; nor = s.relevo(d1, 1., .017, nor); nor = s.relevo(s.ruido(95., 2., .5), .30, .0016, nor); nor = s.relevo(s.ruido(800., 1., .5), .40, .0006, nor)
        base = s.mist(1., base, s.mist(s.faixa(d1, .3, .7), (.72, .72, .72, 1), (1.14, 1.14, 1.14, 1)), "MULTIPLY")
    # poeira e graxa nos cantos fechados
    suj = s.mat("MULTIPLY", s.faixa(ao, .92, .35), s.faixa(medio, .30, .62)); suj = s.mat("MULTIPLY", suj, .55 if k not in (LENTE, PONTO, FUNDO) else 0.); po = hexa("#4a3d30") if k in (METAL, POLIM, GRIP, PLACA, TECIDO, POLIDO) else hexa("#1a1613")
    base = s.mist(f, base, hexa(cg)); base = s.mist(suj, base, po); r = s.mf(f, r, ag); r = s.mf(suj, r, .85); mt = s.mf(f, met, mg); mt = s.mf(suj, mt, met * .35)
    orm = s.n("CombineColor", {0: ao, 1: r, 2: mt}).outputs[0]; s.liga(nor, s.bs.inputs["Normal"]); s.pas = {"cor": base, "orm": orm}; return s
usados = sorted(set(int(x) for x in m)); M = {}; 
for k in range(13): M[k] = material(k) if k in usados else Nos(f"vazio{k}"); me.materials.append(M[k].m)
diz("materiais", usados); T = LADO * SS; res = {}
def passe(nm, tipo, amostras, s2a=False):
    im = bpy.data.images.new(nm, T, T, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.generated_color = (0, 0, 0, 0)
    for k, s in M.items():
        s.img.image = im; s.t.nodes.active = s.img
        if hasattr(s, "pas"):
            if nm in s.pas: s.liga(s.pas[nm], s.em.inputs[0])
            s.t.links.new((s.bs if tipo == "NORMAL" else s.em).outputs[0], s.o.inputs[0])
    cena.cycles.samples = amostras; kw = dict(use_selected_to_active=True, cage_extrusion=.0016, max_ray_distance=.0036) if s2a else {}
    bpy.ops.object.bake(type=tipo, margin=0 if s2a else 10 * SS, use_clear=True, **kw); a = np.empty(T * T * 4, np.float32); im.pixels.foreach_get(a); res[nm] = a.reshape(T, T, 4)[..., :3]; diz("passe", nm, "media", res[nm].mean((0, 1)).round(3))
cena.render.bake.margin_type = "EXTEND"
passe("cor", "EMIT", 10); passe("orm", "EMIT", 24); passe("nor", "NORMAL", 10)
# riscos e frisos em baixo relevo
dv = [d["det"]["v"] + np.array([2.0 * i, 0, 0], np.float32) for i, d in enumerate(D) if len(d["det"]["v"])]
if dv:
    dv = np.concatenate(dv); dm = np.concatenate([d["det"]["m"] for d in D if len(d["det"]["v"])]); o2 = malha(dv, np.arange(len(dv)) // 2, (dm == FUNDO).astype(int), "detalhe")
    for c in ((1, 0, 0, 1), (1, 1, 0, 1)):
        s = Nos("det"); s.em.inputs[0].default_value = c; o2.data.materials.append(s.m); s.t.links.new(s.em.outputs[0], s.o.inputs[0]); s.guarda = True; M["d" + str(c)] = s
    for tipo, nm in (("EMIT", "dmask"), ("NORMAL", "dnor")):
        bpy.ops.object.select_all(action="DESELECT"); o2.select_set(True); obj.select_set(True); bpy.context.view_layer.objects.active = obj; ds = [s for k, s in M.items() if isinstance(k, str)]
        for s in ds: s.t.links.new((s.em if tipo == "EMIT" else s.bs).outputs[0], s.o.inputs[0])
        passe(nm, tipo, 6, True)
    q = np.clip(res["dmask"][..., :1], 0, 1); fu = np.clip(res["dmask"][..., 1:2], 0, 1); q = np.where(q > .5, 1., 0.); res["nor"] = np.where(q > 0, res["dnor"], res["nor"]); res["cor"] = res["cor"] * (1 - q * .45) * (1 - fu * .75); res["orm"][..., :1] *= 1 - q * .30 - fu * .30; res["orm"][..., 1:2] = np.maximum(res["orm"][..., 1:2], q * .6); diz("detalhe cobre %.2f%%" % (q.mean() * 100))
def reduz(a): return a.reshape(LADO, SS, LADO, SS, 3).mean((1, 3))
def png(arq, a):
    a = (np.clip(a, 0, 1)[::-1] * 255 + .5).astype(np.uint8); h, w, _ = a.shape; raw = np.c_[np.zeros((h, 1), np.uint8), a.reshape(h, -1)].tobytes(); ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d)); open(arq, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 8)) + ch(b"IEND", b""))
c = np.clip(reduz(res["cor"]), 0, 1); png(f"{sai}/{nome}_cor.png", np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)); png(f"{sai}/{nome}_orm.png", reduz(res["orm"]))
n_ = reduz(res["nor"]) * 2 - 1; L = np.linalg.norm(n_, axis=2, keepdims=True); n_ = np.where(L > .2, n_ / np.maximum(L, 1e-6), np.array([0, 0, 1.])); png(f"{sai}/{nome}_nor.png", n_ * .5 + .5)
# ---------- malhas com UV (glTF tem v para baixo) ----------
uv = uv.copy(); uv[..., 1] = 1 - uv[..., 1]
for i, (p, d) in enumerate(zip(partes, D)):
    s = qual == i; f = d["usa"]; u = uv[s]; ch = [k for k in ("v", "n", "m", "g", "j", "w") if k in d]
    if BR:
        n1 = int(d["n1"]); full = np.full((len(d["v"]), 3, 2), np.nan, np.float32); full[f] = u; full[n1:2 * n1] = full[:n1][:, ::-1]; ok = ~np.isnan(full).any((1, 2)); np.savez_compressed(f"{sai}/{p}.npz", uv=full[ok], **{k: d[k][ok] for k in ch})
    else:
        tab = np.zeros((d["ch"].max() + 1, 3, 2), np.float32); tab[d["ch"][f]] = u; f = d["tudo"]; u = tab[d["ch"][f]].copy(); e = d["esp"][d["g"][f]]; u[e] = u[e][:, ::-1]; np.savez_compressed(f"{sai}/{p}.npz", uv=u, **{k: d[k][f] for k in ch})
diz("PRONTO")

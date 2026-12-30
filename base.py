"""Peças comuns: pessoa do MPFB, roupas sob medida (cascas tiradas do próprio corpo), materiais, arma, pose e luz."""
import bpy, bmesh, importlib, math, os, sys
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

def mp(mod, nome):
    for a in list(sys.modules):
        if a.endswith(mod): return getattr(importlib.import_module(a), nome)
    raise RuntimeError(mod)
HumanService = mp("mpfb.services.humanservice", "HumanService"); AssetService = mp("mpfb.services.assetservice", "AssetService")
TargetService = mp("mpfb.services.targetservice", "TargetService"); LocationService = mp("mpfb.services.locationservice", "LocationService")

# ---------- materiais ----------
def hexa(h):
    h = h.lstrip("#"); return tuple((((int(h[i:i+2], 16) / 255) + .055) / 1.055) ** 2.4 if int(h[i:i+2], 16) > 10 else int(h[i:i+2], 16) / 255 / 12.92 for i in (0, 2, 4)) + (1,)
class Nos:
    def __init__(s, nome):
        s.m = bpy.data.materials.new(nome); s.m.use_nodes = True; s.t = s.m.node_tree; s.p = s.t.nodes["Principled BSDF"]
        s.co = s.t.nodes.new("ShaderNodeTexCoord")
    def n(s, tipo, liga={}, **k):
        n = s.t.nodes.new("ShaderNode" + tipo)
        for a, v in k.items(): setattr(n, a, v)
        for a, v in liga.items():
            e = n.inputs[a]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, e)
            else: e.default_value = v
        return n
    def ruido(s, esc, det=4, rug=.55, vet=None):
        return s.n("TexNoise", {"Vector": vet or s.co.outputs["Object"], "Scale": esc, "Detail": det, "Roughness": rug}).outputs["Fac"]
    def rampa(s, f, pontos, modo="LINEAR"):
        r = s.n("ValToRGB", {"Fac": f}); r.color_ramp.interpolation = modo; e = r.color_ramp.elements
        while len(e) < len(pontos): e.new(.5)
        for i, (p, c) in enumerate(pontos): e[i].position = p; e[i].color = c if len(c) == 4 else (*c, 1)
        return r.outputs["Color"]
    def mist(s, f, a, b, modo="MIX"):
        x = s.n("Mix", data_type="RGBA", blend_type=modo); x.inputs[0].default_value = 1
        for k, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[k])
            else: x.inputs[k].default_value = v
        return x.outputs[2]
    def poe(s, k, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, s.p.inputs[k])
        else: s.p.inputs[k].default_value = v
    def relevo(s, alt, forca, dist=.002, antes=None):
        b = s.n("Bump", {"Height": alt, "Strength": forca, "Distance": dist})
        if antes: s.t.links.new(antes, b.inputs["Normal"])
        return b.outputs["Normal"]
_mat = {}
def tecido(nome, cores, esc=9, rug=.88, trama=900, vinco=1.0):
    if nome in _mat: return _mat[nome]
    s = Nos(nome); c = [hexa(x) for x in cores]
    if len(c) > 1:
        a = s.ruido(esc, 3, .5); b = s.ruido(esc * 1.7, 4, .6)
        cor = s.rampa(a, [(0, c[0]), (.46, c[1 % len(c)]), (.57, c[2 % len(c)])], "CONSTANT")
        m = s.rampa(b, [(0, (0, 0, 0)), (.6, (1, 1, 1))], "CONSTANT"); cor = s.mist(m, cor, c[-1])
    else: cor = c[0]
    suj = s.rampa(s.ruido(3.5, 6, .7), [(.3, (.62, .60, .56)), (.7, (1, 1, 1))]); s.poe("Base Color", s.mist(.75, cor, suj, "MULTIPLY"))
    s.poe("Roughness", rug); s.poe("Sheen Weight", .25); s.poe("Specular IOR Level", .25)
    v = s.relevo(s.ruido(26, 3, .5), .55 * vinco, .010); w = s.relevo(s.ruido(9, 2, .45), .5 * vinco, .02, v)
    s.poe("Normal", s.relevo(s.ruido(trama, 1, .5), .35, .0008, w)); _mat[nome] = s.m; return s.m
def pintura(nome, cor, metal=.0, rug=.5, gasto=.5, base="#6d6f70", mancha=.28, linhas=0, nervura=0):
    if nome in _mat: return _mat[nome]
    s = Nos(nome); g = s.n("NewGeometry"); q = s.rampa(g.outputs["Pointiness"], [(.525, (0, 0, 0)), (.60, (1, 1, 1))])
    r = s.rampa(s.ruido(60, 6, .75), [(.42, (0, 0, 0)), (.58, (1, 1, 1))]); f = s.mist(1.0, q, r, "MULTIPLY"); f2 = s.mist(1.0, f, (gasto,) * 3 + (1,), "MULTIPLY")
    suj = s.rampa(s.ruido(7, 8, .72), [(.32, (.72, .71, .69)), (.66, (1, 1, 1))]); c = s.mist(mancha, hexa(cor), suj, "MULTIPLY")
    s.poe("Base Color", s.mist(f2, c, hexa(base))); s.poe("Metallic", s.mist(f2, (metal,) * 3 + (1,), (.9,) * 3 + (1,)))
    s.poe("Roughness", s.rampa(s.ruido(22, 6, .7), [(.3, (max(rug - .13, .05),) * 3), (.7, (min(rug + .14, 1),) * 3)]))
    n0 = None
    if linhas:   # frestas entre chapas
        mp_ = s.n("Mapping", {"Vector": s.co.outputs["Object"], "Rotation": (math.pi / 2, .12, 0)}); br = s.n("TexBrick", {"Vector": mp_.outputs["Vector"], "Scale": linhas, "Mortar Size": .012, "Mortar Smooth": .1, "Brick Width": .9, "Row Height": .55}); n0 = s.relevo(s.rampa(br.outputs["Fac"], [(0, (1, 1, 1)), (1, (0, 0, 0))]), .9, .003)
    if nervura:
        w_ = s.n("TexWave", {"Vector": s.co.outputs["Object"], "Scale": nervura, "Distortion": .6, "Detail": 1.}, bands_direction="Z"); n0 = s.relevo(w_.outputs["Fac"], .9, .004, n0)
    s.poe("Normal", s.relevo(s.ruido(420, 2, .6), .12, .0006, n0)); _mat[nome] = s.m; return s.m
def luz(nome, cor, forca):
    if nome in _mat: return _mat[nome]
    s = Nos(nome); s.poe("Base Color", (0, 0, 0, 1)); s.poe("Emission Color", hexa(cor)); s.poe("Emission Strength", forca); _mat[nome] = s.m; return s.m
def vidro(nome, cor, rug=.06):
    if nome in _mat: return _mat[nome]
    s = Nos(nome); s.poe("Base Color", hexa(cor)); s.poe("Metallic", .85); s.poe("Roughness", rug); s.poe("Coat Weight", 1.0); _mat[nome] = s.m; return s.m

# ---------- pessoa ----------
def acha(sub, nomes):
    for n in nomes:
        for e in ("", ".mhclo", ".mhmat"):
            try: p = AssetService.find_asset_absolute_path(n + e, asset_subdir=sub)
            except Exception: p = None
            if p: return p
    print("AVISO sem recurso", sub, nomes); return None
class Pessoa:
    def __init__(s, nome, macro, alvos={}, pele=(), cabelo=(), sobrancelha=("eyebrow001",), olhos="brown", raca=(0, 1, 0), tom=None):
        s.tom = tom
        d = TargetService.get_default_macro_info_dict(); d.update(macro); d["race"] = dict(zip(("asian", "caucasian", "african"), raca))
        c = s.c = HumanService.create_human(macro_detail_dict=d); s.nome = nome; c.name = nome
        raiz = LocationService.get_mpfb_data("targets")
        for k, v in alvos.items():
            for lado in (("l-", "r-") if k.startswith("*") else ("",)):
                g, a = k.lstrip("*").split("/"); f = f"{raiz}/{g}/{lado}{a}.target.gz"
                if os.path.exists(f): TargetService.load_target(c, f, weight=v)
                else: print("AVISO alvo", f)
        s.r = HumanService.add_builtin_rig(c, "game_engine"); s.partes = []
        p = acha("skins", pele)
        if p: HumanService.set_character_skin(p, c, skin_type="MAKESKIN")
        for sub, n, t in (("eyes", ("high-poly", "low-poly"), "Eyes"), ("eyebrows", sobrancelha, "Eyebrows"), ("eyelashes", ("eyelashes02", "eyelashes01"), "Eyelashes"), ("teeth", ("teeth_base",), "Teeth"), ("hair", cabelo, "Hair")):
            if not n: continue
            f = acha(sub, n)
            if not f: continue
            try: o = HumanService.add_mhclo_asset(f, c, asset_type=t, subdiv_levels=0, material_type="MAKESKIN"); s.partes.append(o); setattr(s, t.lower(), o)
            except Exception as e: print("AVISO", f, repr(e)[:200])
        bpy.context.view_layer.objects.active = c; TargetService.bake_targets(c)
        for m in list(c.modifiers):
            if m.type == "MASK":
                with bpy.context.temp_override(object=c, active_object=c, selected_objects=[c]): bpy.ops.object.modifier_apply(modifier=m.name)
        if c.data.shape_keys: c.shape_key_clear()
        x = c.modifiers.new('fino', 'SUBSURF'); x.levels = x.render_levels = 1
        with bpy.context.temp_override(object=c, active_object=c, selected_objects=[c]): bpy.ops.object.modifier_move_to_index(modifier='fino', index=0); bpy.ops.object.modifier_apply(modifier='fino')
        s.le()
        for m in c.data.materials:   # pele viva
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED":
                        lk = n.inputs["Base Color"].links
                        if lk and s.tom:
                            o_ = lk[0].from_socket; mx = m.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; m.node_tree.links.new(o_, mx.inputs[6]); mx.inputs[7].default_value = (*s.tom, 1); m.node_tree.links.new(mx.outputs[2], n.inputs["Base Color"])
                        n.inputs["Subsurface Weight"].default_value = .12; n.inputs["Subsurface Radius"].default_value = (.012, .004, .002); n.inputs["Subsurface Scale"].default_value = 1; n.inputs["Specular IOR Level"].default_value = .38
                        if not n.inputs["Roughness"].is_linked: n.inputs["Roughness"].default_value = .46
                        t = m.node_tree; no = t.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 900; tc = t.nodes.new("ShaderNodeTexCoord"); t.links.new(tc.outputs["Object"], no.inputs["Vector"])
                        b = t.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .12; b.inputs["Distance"].default_value = .0006; t.links.new(no.outputs["Fac"], b.inputs["Height"]); t.links.new(b.outputs["Normal"], n.inputs["Normal"])
        if s.c.data.shape_keys: s.c.shape_key_clear()
        print("PESSOA", nome, len(c.data.vertices), "altura %.2f" % s.v[:, 2].max())
    def le(s):
        me = s.c.data; n = len(me.vertices); s.v = np.empty(n * 3); me.vertices.foreach_get("co", s.v); s.v = s.v.reshape(-1, 3)
        s.nv = np.empty(n * 3); me.vertices.foreach_get("normal", s.nv); s.nv = s.nv.reshape(-1, 3)
        nomes = [g.name for g in s.c.vertex_groups]; ossos = {b.name for b in s.r.data.bones}; s.dom = np.array([""] * n, dtype=object); s.pe = {b: np.zeros(n) for b in ossos}
        for i, v in enumerate(me.vertices):
            m = 0
            for g in v.groups:
                k = nomes[g.group]
                if k in ossos:
                    s.pe[k][i] = g.weight
                    if g.weight > m: m = g.weight; s.dom[i] = k
    def osso(s, n): return np.array(s.r.data.bones[n].head_local)
    def de(s, *pref): return np.array([any(d.startswith(p) for p in pref) for d in s.dom])
    # casca: copia uma região do corpo, alisa, afasta e engrossa. Sai do tamanho certo e já presa aos ossos.
    def casca(s, nome, sel, longe, esp, mat, suave=0, sub=0, quina=.0025, duro=True, elipse=0, fecha=False):
        o = s.c.copy(); o.data = s.c.data.copy(); bpy.context.scene.collection.objects.link(o); o.name = s.nome + "_" + nome
        for m in list(o.modifiers): o.modifiers.remove(m)
        suave *= 3; sub = 0
        longe = np.broadcast_to(np.asarray(longe, float), (len(s.v),)); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
        ly = bm.verts.layers.float.new("longe")
        for i, v in enumerate(bm.verts): v[ly] = longe[i]
        bmesh.ops.delete(bm, geom=[v for i, v in enumerate(bm.verts) if not sel[i]], context="VERTS")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        for _ in range(4):   # tira pontas soltas que viram espetos
            f = [v for v in bm.verts if len(v.link_faces) < 2]
            if not f: break
            bmesh.ops.delete(bm, geom=f, context="VERTS"); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        vis_, ilhas = set(), []
        for v in bm.verts:
            if v in vis_: continue
            fila, il = [v], []; vis_.add(v)
            while fila:
                a = fila.pop(); il.append(a)
                for e in a.link_edges:
                    b = e.other_vert(a)
                    if b not in vis_: vis_.add(b); fila.append(b)
            ilhas.append(il)
        if ilhas: M_ = max(map(len, ilhas)); bmesh.ops.delete(bm, geom=[v for il in ilhas if len(il) < max(M_ * .2, 6) for v in il], context="VERTS")
        if not bm.verts: print("AVISO casca vazia", nome); bm.free(); bpy.data.objects.remove(o); return None
        bm.verts.ensure_lookup_table(); bm.verts.index_update()
        co = np.array([v.co for v in bm.verts]); viz = []
        for v in bm.verts:
            b = [e.other_vert(v).index for e in v.link_edges if e.is_boundary]; viz.append(b if b else [e.other_vert(v).index for e in v.link_edges])
        ii = np.repeat(np.arange(len(viz)), [len(x) for x in viz]); jj = np.concatenate([np.array(x) for x in viz]); q = np.bincount(ii, minlength=len(viz))[:, None]
        lf = np.array([v[ly] for v in bm.verts])
        def lapl(a, k):
            for _ in range(k):
                m = np.zeros_like(a); np.add.at(m, ii, a[jj]); a = a * .5 + m / q * .5
            return a
        co0 = co.copy()
        if suave:
            co = lapl(co, suave)
        for v, c in zip(bm.verts, co): v.co = c
        bm.normal_update(); nn = lapl(np.array([v.normal for v in bm.verts]), 3 + suave // 3); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
        enc = np.maximum(0, ((co0 - co) * nn).sum(1)); enc = lapl(enc[:, None], 4)[:, 0]; co = co + nn * (lf + enc)[:, None]
        if elipse:   # aproxima de um ovo liso: cabeça de máquina
            cc, rr = elipse[1], elipse[2]; d = (co - cc) / rr; L = np.linalg.norm(d, axis=1)[:, None]; alvo_ = cc + d / L * rr * (1 + (lf[:, None]) / rr.mean()); co = co * (1 - elipse[0]) + alvo_ * elipse[0]
        for v, c in zip(bm.verts, co): v.co = c
        if fecha: bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bm.normal_update(); bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); o.data.materials.append(mat)
        for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
        a = o.modifiers.new("Armature", "ARMATURE"); a.object = s.r
        if sub: x = o.modifiers.new("sub", "SUBSURF"); x.levels = x.render_levels = sub
        if esp:
            x = o.modifiers.new("esp", "SOLIDIFY"); x.thickness = esp; x.offset = 1; x.use_even_offset = False
        if duro and quina:
            x = o.modifiers.new("quina", "BEVEL"); x.width = quina; x.segments = 2; x.limit_method = "ANGLE"; x.angle_limit = math.radians(40)
        s.partes.append(o); return o
    def funde(s, o, voxel, alisa=6, sola=None):
        a = o.modifiers["Armature"]; o.modifiers.remove(a); r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; r.use_smooth_shade = True; q = o.modifiers.new("s", "SMOOTH"); q.iterations = alisa; q.factor = .5
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); m = o.data.materials[0]; o.modifiers.clear(); o.data = me; me.materials.clear(); me.materials.append(m); o.vertex_groups.clear()
        from mathutils.kdtree import KDTree
        k = KDTree(len(s.v))
        for i, c in enumerate(s.v): k.insert(c, i)
        k.balance(); nm = [g.name for g in s.c.vertex_groups]; gr = {b: o.vertex_groups.new(name=b) for b in s.pe}
        for v in me.vertices:
            soma = {}
            for _, i, d in k.find_n(v.co, 4):
                for b in ("foot_l", "foot_r", "ball_l", "ball_r", "calf_l", "calf_r", "thigh_l", "thigh_r"):
                    w = s.pe[b][i] / (d + .004)
                    if w: soma[b] = soma.get(b, 0) + w
            t = sum(soma.values()) or 1
            for b, w in soma.items(): gr[b].add([v.index], w / t, "REPLACE")
        if sola:   # solado grosso no formato da própria bota
            me.materials.append(sola)
            for p in me.polygons:
                if max(me.vertices[i].co.z for i in p.vertices) < .036: p.material_index = 1
            nn = [v.normal.copy() for v in me.vertices]
            for v, q in zip(me.vertices, nn):
                if v.co.z < .034:
                    h = Vector((q.x, q.y, 0)); v.co += h * .009
                    if v.co.z < .014: v.co.z = -.012 + (.006 if int(math.floor(v.co.y / .014)) % 2 else 0)
        for p in me.polygons: p.use_smooth = True
        x = o.modifiers.new("Armature", "ARMATURE"); x.object = s.r; return o
    def esconde(s, sel):   # tira a pele que ficou embaixo da roupa
        bm = bmesh.new(); bm.from_mesh(s.c.data); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(sel[v.index] for v in f.verts)], context="FACES"); bm.to_mesh(s.c.data); bm.free()
    def bvh(s, *objs):
        dg = bpy.context.evaluated_depsgraph_get(); vs, fs = [], []
        for o in objs:
            e = o.evaluated_get(dg); m = e.to_mesh(); k = len(vs); vs += [e.matrix_world @ v.co for v in m.vertices]; fs += [tuple(i + k for i in p.vertices) for p in m.polygons]; e.to_mesh_clear()
        return BVHTree.FromPolygons(vs, fs)
    # peça dura encostada na superfície: solta um raio de fora para dentro e assenta
    def peca(s, nome, forma, onde, dire, osso, mat, arv, fundo=0., gira=0., seg=2, quina=.004, curva=0):
        d = Vector(dire).normalized(); o0 = Vector(onde) - d * .6; h = arv.ray_cast(o0, d, 1.5)
        if h[0] is None: print("AVISO peca", nome); return None
        n = h[1] if h[1].dot(d) < 0 else -h[1]; n = (n * .6 - d * .4).normalized(); cima = Vector((0, 0, 1)); y = (cima - n * cima.dot(n)).normalized() if abs(n.z) < .95 else Vector((0, -1, 0)); x = y.cross(n)
        M = Matrix((x, y, n)).transposed().to_4x4(); M.translation = h[0] - n * fundo; M = M @ Matrix.Rotation(gira, 4, "Z")
        o = solido(s.nome + "_" + nome, forma, mat, quina, seg, corta=6 if curva else 0); o.matrix_world = M
        if curva:
            V = np.array([v.co for v in o.data.vertices]); lx, ly_ = np.abs(V[:, 0]).max(), np.abs(V[:, 1]).max(); G = []
            for a in np.linspace(-lx, lx, 9):
                for b in np.linspace(-ly_, ly_, 9):
                    h2 = arv.ray_cast(M @ Vector((a, b, .25)), -(M.to_3x3() @ Vector((0, 0, 1))), .5)
                    if h2[0] is not None: G.append((a, b, (M.inverted() @ h2[0]).z))
            if len(G) > 20:
                G = np.array(G); A = lambda a, b: np.c_[np.ones_like(a), a, b, a * a, a * b, b * b]; w = np.ones(len(G))
                for _ in range(3): k_, *_r = np.linalg.lstsq(A(G[:, 0], G[:, 1]) * w[:, None], G[:, 2] * w, rcond=None); e_ = np.abs(G[:, 2] - A(G[:, 0], G[:, 1]) @ k_); w = 1 / (1 + (e_ / .015) ** 2)
                z = A(V[:, 0], V[:, 1]) @ k_
                for v, dz in zip(o.data.vertices, z): v.co.z += float(np.clip(dz * curva, -.09, .05)) - fundo * .3
        s.prende(o, osso); return o
    def prende(s, o, osso):
        bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); g = o.vertex_groups.new(name=osso); g.add(range(len(o.data.vertices)), 1, "REPLACE")
        a = o.modifiers.new("Armature", "ARMATURE"); a.object = s.r; s.partes.append(o)
    # superfície limpa em volta da cabeça: capacete, óculos, viseira e rosto de máquina
    def faixa(s, nome, c, rr, az0, az1, lo, hi, esp, mat, osso="head", n=56, m=14, cil=False, quina=.0015):
        inteiro = abs(az1 - az0) >= 359.9; A = np.radians(np.linspace(az0, az1, n, endpoint=not inteiro)); f = lambda q, a: q(math.degrees((a + math.pi) % (2 * math.pi) - math.pi)) if callable(q) else q; V, Fc = [], []
        for a in A:
            z0, z1 = f(lo, a), f(hi, a)
            for j in range(m):
                z = z0 + (z1 - z0) * j / (m - 1); t = max(min((z - c[2]) / rr[2], .9995), -.9995); q = 1 if cil else math.sqrt(1 - t * t); V.append((c[0] + rr[0] * q * math.sin(a), c[1] - rr[1] * q * math.cos(a), z))
        k = len(A)
        for i in range(k if inteiro else k - 1):
            for j in range(m - 1): a, b = i * m + j, ((i + 1) % k) * m + j; Fc.append((a, b, b + 1, a + 1))
        me = bpy.data.meshes.new(nome); me.from_pydata(V, [], Fc); me.materials.append(mat); o = bpy.data.objects.new(s.nome + "_" + nome, me); bpy.context.scene.collection.objects.link(o)
        if inteiro:
            bm = bmesh.new(); bm.from_mesh(me); topo = [e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts) > c[2] + rr[2] * .97]
            if topo: bmesh.ops.holes_fill(bm, edges=topo, sides=0)
            bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        x = o.modifiers.new("esp", "SOLIDIFY"); x.thickness = esp; x.offset = 1; x.use_even_offset = True
        if quina: x = o.modifiers.new("quina", "BEVEL"); x.width = quina; x.segments = 2; x.limit_method = "ANGLE"; x.angle_limit = math.radians(40)
        s.prende(o, osso); return o
# formas: lista de ("cx", centro, medidas) ou ("cil", centro, raio, altura, eixo)
def solido(nome, formas, mat, quina=.004, seg=2, corta=0):
    bm = bmesh.new()
    for f in formas:
        if f[0] == "cx": M = Matrix.Translation(f[1]) @ (f[3] if len(f) > 3 else Matrix()) @ Matrix.Diagonal((*f[2], 1)); r = bmesh.ops.create_cube(bm, size=1, matrix=M); corta and bmesh.ops.subdivide_edges(bm, edges=list({e for v in r['verts'] for e in v.link_edges if e.calc_length() > .035}), cuts=corta, use_grid_fill=True)
        else:
            R = {"z": Matrix(), "x": Matrix.Rotation(math.pi / 2, 4, "Y"), "y": Matrix.Rotation(math.pi / 2, 4, "X")}[f[4]]
            r = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=f[2], radius2=f[5] if len(f) > 5 else f[2], depth=f[3], matrix=Matrix.Translation(f[1]) @ R)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    if quina:
        b = o.modifiers.new("quina", "BEVEL"); b.width = quina; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(40); b.harden_normals = True
    return o

# ---------- fuzil original: aponta para -Y, punho na origem ----------
def fuzil(cor="#2c2e30", det="#17181a", acento="#c8691f", pesado=False):
    pm = pintura("arma_" + cor, cor, .55, .42, .8); pp = pintura("poli_" + det, det, .0, .62, .15); ac = pintura("acento_" + acento, acento, .1, .45, .5); vi = vidro("lente", "#1b3b57")
    e = 1.18 if pesado else 1.; R = lambda a: Matrix.Rotation(math.radians(a), 4, "X"); P = []
    P.append(solido("a_corpo", [("cx", (0, -.07, .052), (.046, .26, .062)), ("cx", (0, -.045, .092), (.040, .30, .022)), ("cx", (0, -.055, .008), (.034, .12, .035))], pm))
    P.append(solido("a_guarda", [("cx", (0, -.32, .060), (.050, .25, .056)), ("cx", (0, -.32, .094), (.030, .25, .014))], pp, .007))
    P.append(solido("a_trilho", [("cx", (0, .06 - i * .024, .108), (.030, .012, .010)) for i in range(21)], pp, .0015, 1))
    P.append(solido("a_cano", [("cil", (0, -.54, .060), .0105, .24, "y"), ("cil", (0, -.655, .060), .018, .075, "y"), ("cil", (0, -.44, .060), .017, .03, "y")], pm, .002))
    P.append(solido("a_punho", [("cx", (0, .012, -.045), (.034, .046, .115), R(-16))], pp, .010, 3))
    P.append(solido("a_pente", [("cx", (0, -.095, -.062), (.030, .066, .13), R(9)), ("cx", (0, -.118, -.142), (.034, .070, .05), R(16))] if not pesado else [("cx", (.01, -.11, -.08), (.09, .13, .14))], pm, .006))
    P.append(solido("a_gatilho", [("cx", (0, -.030, -.018), (.012, .062, .005)), ("cx", (0, -.026, -.004), (.006, .008, .026), R(14))], pp, .001, 1))
    P.append(solido("a_coronha", [("cil", (0, .105, .058), .016, .12, "y"), ("cx", (0, .215, .040), (.040, .13, .072)), ("cx", (0, .272, .024), (.042, .026, .125))], pp, .010, 3))
    P.append(solido("a_mira", [("cx", (0, -.055, .126), (.036, .085, .018)), ("cx", (0, -.055, .158), (.046, .075, .046))], pp, .008, 3)); P.append(solido("a_lente", [("cil", (0, -.0945, .158), .0175, .004, "y"), ("cil", (0, -.0155, .158), .0175, .004, "y")], vi, 0))
    P.append(solido("a_acento", [("cx", (.0245, -.09, .058), (.003, .07, .014)), ("cx", (-.0245, -.09, .058), (.003, .07, .014))], ac, .001, 1)); P.append(solido("a_frente", [("cx", (0, -.355, .005), (.030, .034, .085), R(-8))], pp, .009, 3))
    P.append(solido("a_lanterna", [("cil", (.037, -.38, .066), .013, .085, "y"), ("cx", (.028, -.37, .066), (.014, .03, .02))], pm, .002))
    pai = bpy.data.objects.new("fuzil", None); bpy.context.scene.collection.objects.link(pai)
    for p in P: p.parent = pai
    pai.scale = (e,) * 3; return pai

# ---------- pose ----------
def roda(p, osso, eixo, graus):   # gira um osso em torno de um eixo do mundo
    b = p.r.pose.bones[osso]; bpy.context.view_layer.update(); M = b.matrix.copy(); t = M.translation.copy()
    b.matrix = Matrix.Translation(t) @ Matrix.Rotation(math.radians(graus), 4, Vector(eixo)) @ Matrix.Translation(-t) @ M; bpy.context.view_layer.update()
def leva(p, cima, baixo, mao, alvo, polo):   # braço ou perna até o ponto (dois ossos)
    bpy.context.view_layer.update(); pb = p.r.pose.bones; a = pb[cima].head.copy(); L1 = (pb[baixo].head - a).length; L2 = (pb[mao].head - pb[baixo].head).length
    T = Vector(alvo); d = T - a; D = min(d.length, (L1 + L2) * .995); u = d.normalized(); x = (L1 * L1 - L2 * L2 + D * D) / (2 * D); h = math.sqrt(max(L1 * L1 - x * x, 0)); w = Vector(polo) - a; w = (w - u * w.dot(u)).normalized(); cot = a + u * x + w * h
    def mira(o, de, para):
        b = pb[o]; bpy.context.view_layer.update(); f = pb[de].head - b.head; q = f.rotation_difference(para - b.head); M = b.matrix.copy(); t = M.translation.copy(); b.matrix = Matrix.Translation(t) @ q.to_matrix().to_4x4() @ Matrix.Translation(-t) @ M; bpy.context.view_layer.update()
    mira(cima, baixo, cot); mira(baixo, mao, a + u * D)
def dedos(p, lado, graus, polegar=25):
    b = p.r.pose.bones; M = b["hand_" + lado]; bpy.context.view_layer.update()
    pt = b["pinky_01_" + lado].head; it = b["index_01_" + lado].head; eixo = (it - pt).normalized() * (1 if lado == "r" else -1)
    for d in ("index", "middle", "ring", "pinky"):
        for k in ("01", "02", "03"): roda(p, f"{d}_{k}_{lado}", eixo, graus * (.5 if d == "index" and lado == "r" else 1))
def orienta(p, mao, lado, frente, palma):   # dedos para 'frente', palma virada para 'palma'
    b = p.r.pose.bones; bpy.context.view_layer.update(); h = b[mao]; f = (b["middle_01_" + lado].head - h.head).normalized(); s = (b["index_01_" + lado].head - b["pinky_01_" + lado].head).normalized(); pal = f.cross(s) * (1 if lado == "l" else -1)
    pal.normalize(); s2 = f.cross(pal); A = Matrix((f, pal, s2)).transposed(); F = Vector(frente).normalized(); P = Vector(palma); P = (P - F * P.dot(F)).normalized(); B = Matrix((F, P, F.cross(P))).transposed(); q = (B @ A.inverted()).to_4x4()
    M = h.matrix.copy(); t = M.translation.copy(); h.matrix = Matrix.Translation(t) @ q @ Matrix.Translation(-t) @ M; bpy.context.view_layer.update()
def em_guarda(p, arma, alt=0., mira=False, olha=6, peso=0, cano=(.62, -.60, -.52), torce=0):
    """Arma cruzada no peito, cano para baixo e para o lado, pés abertos."""
    o = p.osso; ps = o("spine_03"); esc = p.v[:, 2].max() / 1.8
    for l, s in (("l", 1), ("r", -1)):
        roda(p, "thigh_" + l, (0, 1, 0), -s * 5); roda(p, "foot_" + l, (0, 0, 1), s * 12); roda(p, "foot_" + l, (0, 1, 0), s * 5)
    roda(p, "spine_01", (1, 0, 0), 3); roda(p, "spine_01", (0, 0, 1), torce); roda(p, "head", (0, 0, 1), olha - torce); roda(p, "thigh_r", (0, 0, 1), -peso); roda(p, "thigh_r", (1, 0, 0), peso * .5); roda(p, "calf_r", (1, 0, 0), -peso * .7); roda(p, "foot_r", (1, 0, 0), peso * .25)
    bpy.context.view_layer.update(); peito = p.r.pose.bones["spine_03"].head; dir_ = Vector(cano).normalized() if not mira else Vector((.05, -1, 0)).normalized()
    pos = peito + Vector((-.115 * esc, -.27 * esc, -.02 + alt)); z = Vector((0, 0, 1)); y = -dir_; x = y.cross(z).normalized(); z = x.cross(y); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = pos; arma.matrix_world = M @ Matrix.Diagonal((*arma.scale, 1)); bpy.context.view_layer.update()
    G = arma.matrix_world; punho = G @ Vector((-.012, .045, -.045)); frente = G @ Vector((0, -.33, .012)); eixo = (G.to_3x3() @ Vector((0, -1, 0))).normalized(); cima = (G.to_3x3() @ Vector((0, 0, 1))).normalized(); lat = eixo.cross(cima)
    comp = lambda l: (p.r.pose.bones["middle_01_" + l].head - p.r.pose.bones["hand_" + l].head).length
    fr = (eixo * .75 + cima * .25).normalized(); leva(p, "upperarm_r", "lowerarm_r", "hand_r", punho - fr * comp("r") * .75 + lat * .022, peito + Vector((-.55, .15, -.35))); orienta(p, "hand_r", "r", fr, -lat); dedos(p, "r", 42)
    fl = (-lat * .55 + eixo * .75 + cima * .1).normalized(); leva(p, "upperarm_l", "lowerarm_l", "hand_l", frente - fl * comp("l") * .8 - cima * .035, peito + Vector((.55, .1, -.45))); orienta(p, "hand_l", "l", fl, cima); dedos(p, "l", 38)

# ---------- estúdio ----------
def estudio(alt, frio="#7fb4ff", quente="#ffb27a"):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("AMOSTRAS", 72)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.use_adaptive_sampling = True
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .25
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.012, .015, .02, 1)
    m_ = Nos("piso"); m_.poe("Base Color", hexa("#22262b")); m_.poe("Roughness", m_.rampa(m_.ruido(2.2, 5), [(.35, (.28,) * 3), (.7, (.55,) * 3)])); m = m_.m; bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(m)
    f = Nos("fundo"); f.poe("Base Color", hexa("#1a1e24")); f.poe("Roughness", 1.); bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 5, 0), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(f.m)
    def area(pos, alvo, tam, forca, cor):
        l = bpy.data.lights.new("l", "AREA"); l.size = tam; l.energy = forca; l.color = hexa(cor)[:3]; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); return o
    c = (0, 0, alt * .62); area((-2.2, -3.0, alt * 1.35), c, 1.7, 200, "#fff1e2"); area((2.8, -1.8, alt * .9), c, 2.4, 130, frio); area((1.7, 2.3, alt * 1.4), c, .9, 330, frio); area((-2.1, 2.0, alt * 1.1), c, .9, 170, quente); area((3.0, 3.4, alt * 1.2), c, 2.0, 160, "#dfe8f5"); area((0, 4.2, .3), (0, 5, 1.4), 2.5, 120, frio)
def foto(arq, alvo, de, lente, w, h, abre=0):
    sc = bpy.context.scene; c = bpy.data.cameras.new("c"); c.lens = lente; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); o.location = de; o.rotation_euler = (Vector(alvo) - Vector(de)).to_track_quat("-Z", "Y").to_euler()
    if abre: c.dof.use_dof = True; c.dof.focus_distance = (Vector(alvo) - Vector(de)).length; c.dof.aperture_fstop = abre
    sc.camera = o; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.filepath = arq; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); print("FOTO", arq)

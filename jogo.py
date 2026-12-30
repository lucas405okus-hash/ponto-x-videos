"""blender -b -P jogo.py -- <nome|fuzil> <pasta>: modelo leve com texturas assadas, pronto para o jogo (as animações entram depois, em animar.py)"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base; from base import *
_acha = base.acha; base.acha = lambda sub, nomes: _acha(sub, ("low-poly",) if sub == "eyes" else nomes)
NOME, PASTA = sys.argv[sys.argv.index("--") + 1:][:2]; os.makedirs(PASTA, exist_ok=True); T0 = time.time()
diz = lambda *a: print("JOGO %5.0fs" % (time.time() - T0), *a, flush=True)
sc = bpy.context.scene; G = 2048

def ativa(*objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[-1]
def cam_int(me, nome):
    return me.attributes.get(nome) or me.attributes.new(nome, "INT", "FACE")

# ---------- malha média de cada peça: sem chanfro, só a face de fora e uma borda virada para dentro ----------
CORTE = {}
def media(o, i, rigido):
    esp = 0
    for m in o.modifiers:
        if m.type in ("SOLIDIFY", "BEVEL", "ARMATURE"):
            m.show_viewport = False
            if m.type == "SOLIDIFY": esp = m.thickness
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world)
    for m in o.modifiers: m.show_viewport = True
    while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
    tem = len(me.uv_layers) > 0
    if tem: me.uv_layers[0].name = "orig"
    else: me.uv_layers.new(name="orig")
    n = bpy.data.objects.new("J_" + o.name, me); sc.collection.objects.link(n)
    for g in o.vertex_groups: n.vertex_groups.new(name=g.name)
    for k in [k.name for k in me.color_attributes]: me.color_attributes.remove(me.color_attributes[k])
    cam_int(me, "peca"); cam_int(me, "proj"); bm = bmesh.new(); bm.from_mesh(me); lp, lb = bm.faces.layers.int["peca"], bm.faces.layers.int["proj"]
    for f in bm.faces: f[lp] = i; f[lb] = 0 if tem else 1
    for k, z in CORTE.items():
        if o.name.endswith(k): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True)
    n["grosso"] = not tem and len(bm.faces) < 700
    if esp:
        bm.normal_update(); ln = bm.verts.layers.float_vector.new("nn"); bd = [e for e in bm.edges if e.is_boundary]
        for v in bm.verts: v[ln] = v.normal
        for v in bm.verts: v.co += v[ln] * esp
        velhas = set(bm.faces); r = bmesh.ops.extrude_edge_only(bm, edges=bd)["geom"]
        for v in r:
            if isinstance(v, bmesh.types.BMVert): v.co -= v[ln] * (esp + .003)
        for f in r:
            if not isinstance(f, bmesh.types.BMFace) or f in velhas: continue
            f[lp] = i; f[lb] = 1
            for l in f.loops:
                q = [x for x in l.edge.link_loops if x.face in velhas]
                if q:
                    if q[0].vert == l.vert: f.normal_flip()
                    break
        bm.verts.layers.float_vector.remove(ln)
    bm.to_mesh(me); bm.free(); return n
def esconde_dentro(pecas, tapam, passo=3):
    vs, fs = [], []
    for o in tapam: k = len(vs); vs += [v.co for v in o.data.vertices]; fs += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
    arv = BVHTree.FromPolygons(vs, fs); D = []
    for i in range(64): z = .12 + .88 * (((i * 13) % 64) + .5) / 64; a = i * 2.39996; q = math.sqrt(1 - z * z); D.append(Vector((q * math.cos(a), q * math.sin(a), z)))
    for o in pecas:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); ve = set()
        for f in bm.faces:
            n = f.normal
            if n.length < .5: continue
            Q = [n.to_track_quat("Z", "X") @ d for d in D]; q = [v.co for v in f.verts]; pts = [f.calc_center_median()]
            if f.calc_area() > 1e-4 or o["grosso"]:   # face grande: olha vários pontos, não só o meio
                for a, b in zip(q[1:], q[2:]):
                    k = min(max(int(max((a - q[0]).length, (b - q[0]).length, (a - b).length) / .012), 2), 14); pts += [q[0] + (a - q[0]) * ((i + .3) / (k + .9)) + (b - q[0]) * ((j + .3) / (k + .9)) for i in range(k) for j in range(k - i)]
            if any(arv.ray_cast(c + n * .0012, d, .6)[0] is None for c in pts for d in Q): ve.add(f)
        for _ in range(0 if o["grosso"] else passo): ve |= {g for f in list(ve) for v in f.verts for g in v.link_faces}
        a = len(bm.faces); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in ve], context="FACES"); bm.to_mesh(o.data); o["antes"] = a
        if not o["grosso"]:   # tira lascas soltas
            vis = set()
            for f in list(bm.faces):
                if f in vis: continue
                fila, il = [f], [f]; vis.add(f)
                while fila:
                    for e in fila.pop().edges:
                        for g in e.link_faces:
                            if g not in vis: vis.add(g); fila.append(g); il.append(g)
                if sum(g.calc_area() for g in il) < 6e-4: bmesh.ops.delete(bm, geom=il, context="FACES")
            bm.to_mesh(o.data)
        bm.free()
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def area(o): return sum(p.area for p in o.data.polygons)
def reduz(o, alvo):
    n = tris(o)
    if n <= alvo or n < 12: return
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = alvo / n; m.use_collapse_triangulate = True; ativa(o); bpy.ops.object.modifier_apply(modifier="d")

# ---------- assar ----------
def princ(mat): return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat and mat.use_nodes else None
def passe(mat, qual):
    t = mat.node_tree; pr = princ(mat); out = next((n for n in t.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if not pr or not out: print("AVISO material", mat.name); return
    if qual == "normal": t.links.new(pr.outputs[0], out.inputs[0]); return
    em = t.nodes.get("JE") or t.nodes.new("ShaderNodeEmission"); em.name = "JE"; co = t.nodes.get("JC") or t.nodes.new("ShaderNodeCombineColor"); co.name = "JC"
    def liga(e, orig, val=None):
        for l in list(e.links): t.links.remove(l)
        if orig is not None and orig.is_linked: t.links.new(orig.links[0].from_socket, e)
        else:
            x = orig.default_value if orig is not None else val
            try: e.default_value = x
            except Exception: e.default_value = (x,) * 3 + (1,)
    liga(em.inputs["Strength"], None, 1.)
    if qual == "cor": liga(em.inputs["Color"], pr.inputs["Base Color"])
    elif qual == "alfa":
        a = pr.inputs["Alpha"]
        if not a.is_linked:
            im = next((n for n in t.nodes if n.type == "TEX_IMAGE" and n.name != "JT" and n.outputs["Alpha"].is_linked), None)
            if im: t.links.new(im.outputs["Alpha"], em.inputs["Color"]); t.links.new(em.outputs[0], out.inputs[0]); return
        liga(em.inputs["Color"], a)
    elif qual == "luz":
        liga(em.inputs["Color"], pr.inputs["Emission Color"]); em.inputs["Strength"].default_value = min(pr.inputs["Emission Strength"].default_value, 1.)
    else: liga(co.inputs[0], None, 1.); liga(co.inputs[1], pr.inputs["Roughness"]); liga(co.inputs[2], pr.inputs["Metallic"]); t.links.new(co.outputs[0], em.inputs["Color"])
    t.links.new(em.outputs[0], out.inputs[0])
def alvo_em(mat, img):
    t = mat.node_tree; n = t.nodes.get("JT") or t.nodes.new("ShaderNodeTexImage"); n.name = "JT"; n.image = img
    for k in t.nodes: k.select = False
    n.select = True; t.nodes.active = n
def tela(nome, cor, r=G):
    im = bpy.data.images.new(nome, r, r, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.generated_color = cor; return im
def le(im): a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
def espalha(a, ok, n=20):   # enche em volta das ilhas
    a = a.copy(); ok = ok.copy()
    for _ in range(n):
        s = np.zeros_like(a); q = np.zeros(ok.shape, np.float32)
        for d, e in ((1, 0), (-1, 0), (1, 1), (-1, 1)): r = np.roll(ok, d, e); s += np.roll(a, d, e) * r[..., None]; q += r
        n_ = ~ok & (q > 0); a[n_] = s[n_] / q[n_][:, None]; ok |= n_
    a[~ok] = a[ok].mean(0) if ok.any() else 0; return a
meio = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def salva(nome, a, jpg=True, cor=False):
    r = a.shape[0]; im = bpy.data.images.new(nome, r, r, alpha=not jpg); im.colorspace_settings.name = "sRGB" if cor else "Non-Color"; x = np.ones((r, r, 4), np.float32); x[..., :a.shape[2]] = np.clip(a, 0, 1)
    im.pixels.foreach_set(x.ravel()); im.file_format = "JPEG" if jpg else "PNG"; f = f"{PASTA}/{nome}." + ("jpg" if jpg else "png"); im.filepath_raw = f; im.save(filepath=f, quality=93); q = bpy.data.images.load(f); q.colorspace_settings.name = im.colorspace_settings.name; return q

def faz_leve(nome, itens, total, fixo, escala, rig=None, tam=1024, cabeca=None, sobre=()):
    """itens: [(objeto original, tipo)], tipo = casca/solido/proprio (assa do próprio material)"""
    medias = []; [medias.append(media(o, i, t)) for i, (o, t) in enumerate(itens)]; diz("médias", sum(map(tris, medias)))
    ch = lambda o: o.name[2:]
    esconde_dentro([m for m, (o, t) in zip(medias, itens) if "hair" not in t], [m for m, (o, t) in zip(medias, itens) if "hair" not in t]); diz("visível", sum(map(tris, medias)))
    viva = [(i, m) for i, m in enumerate(medias) if len(m.data.polygons)]
    alvos = {}; resto = total
    for i, m in viva:
        for k, q in fixo.items():
            if k in ch(m) or k == itens[i][1]: alvos[i] = min(q, tris(m)); resto -= alvos[i]; break
    livres = {i: (area(m) ** .62, tris(m)) for i, m in viva if i not in alvos}
    while livres:
        s = sum(w for w, _ in livres.values()); cheio = [i for i, (w, n) in livres.items() if n <= max(resto * w / s, 14)]
        if not cheio:
            for i, (w, n) in livres.items(): alvos[i] = max(int(resto * w / s), 14)
            break
        for i in cheio: alvos[i] = livres[i][1]; resto -= livres[i][1]; del livres[i]
    for i, m in viva: a = tris(m); reduz(m, alvos[i]); print("   peça %-34s %6d %6d -> %5d" % (ch(m), m.get("antes", 0), a, tris(m)))
    for i, m in enumerate(medias):
        if not len(m.data.polygons): bpy.data.objects.remove(m)
    objs = [m for _, m in viva]; ativa(*objs); bpy.ops.object.join(); F_ = bpy.context.view_layer.objects.active; F_.name = nome; me = F_.data; me.name = nome
    m_ = F_.modifiers.new("t", "TRIANGULATE"); bpy.ops.object.modifier_apply(modifier="t")
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(62)); diz("junto", tris(F_))
    # UV: aproveita o do corpo nas cascas e projeta o resto
    u = me.uv_layers.new(name="jogo", do_init=False); a = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["orig"].data.foreach_get("uv", a); u.data.foreach_set("uv", a); me.uv_layers.active = u; me.uv_layers["orig"].active_render = True
    n = len(me.polygons); pj = np.empty(n, np.int32); me.attributes["proj"].data.foreach_get("value", pj); pc = np.empty(n, np.int32); me.attributes["peca"].data.foreach_get("value", pc)
    sc.tool_settings.use_uv_select_sync = False; bpy.ops.object.mode_set(mode="OBJECT"); sc.tool_settings.mesh_select_mode = (False, False, True); me.vertices.foreach_set("select", [False] * len(me.vertices)); me.edges.foreach_set("select", [False] * len(me.edges)); me.polygons.foreach_set("select", pj == 1); me.update(); bpy.ops.object.mode_set(mode="EDIT")
    if pj.any(): bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0, scale_to_bounds=False)
    bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
    fx = np.ones(n, np.float32)
    for i, (o, t) in enumerate(itens):
        for k, q in escala.items():
            if k in o.name or k == t: fx[pc == i] = q; break
    u = me.uv_layers["jogo"]; u.data.foreach_get("uv", a); a = (a.reshape(-1, 3, 2) * fx[:, None, None]).ravel().astype(np.float32); u.data.foreach_set("uv", a)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=.0022, shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT")
    u = me.uv_layers["jogo"]; u.data.foreach_get("uv", a); q = a.reshape(-1, 3, 2); ar = np.abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])).sum() / 2; diz("UV aproveitamento %.2f" % ar)
    # assar peça por peça
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.render.bake.normal_space = "TANGENT"
    for o in bpy.data.objects: o.hide_render = True
    brilha = any(princ(m) and princ(m).inputs["Emission Strength"].default_value > 0 and not princ(m).inputs["Emission Strength"].is_linked for o, _ in itens for m in o.data.materials)
    TL = {"orm": tela("orm", (0, 0, 0, 0)), "cor": tela("cor", (0, 0, 0, 0)), "normal": tela("normal", (.5, .5, 1, 0))}
    if brilha: TL["luz"] = tela("luz", (0, 0, 0, 0))
    peludo = any("hair" in t for _, t in itens)
    if peludo: TL["alfa"] = tela("alfa", (1, 1, 1, 1))
    am = bpy.data.materials.new("alvo"); am.use_nodes = True
    def pedaco(i):
        o = F_.copy(); o.data = me.copy(); o.modifiers.clear(); sc.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); l = bm.faces.layers.int["peca"]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[l] != i], context="FACES"); bm.to_mesh(o.data); bm.free(); o.data.uv_layers.active = o.data.uv_layers["jogo"]; o.data.uv_layers["orig"].active_render = True; return o
    def assa(q, alvo, fonte, ext, dist):
        o = alvo; o.hide_render = False
        if fonte:
            fonte.hide_render = False; fonte.hide_set(False); alvo_em(am, TL[q]); ativa(fonte, o)
        else:
            for m in o.data.materials: m and m.use_nodes and alvo_em(m, TL[q])
            ativa(o)
        kw = dict(use_selected_to_active=bool(fonte), cage_extrusion=ext, max_ray_distance=dist) if fonte else dict(use_selected_to_active=False)
        bpy.ops.object.bake(type="NORMAL" if q == "normal" else "EMIT", margin=0, use_clear=False, target="IMAGE_TEXTURES", uv_layer="jogo", **kw)
        o.hide_render = True
        if fonte: fonte.hide_render = True
    for q in TL:
        for m in bpy.data.materials: princ(m) and m != am and passe(m, q)
        for i, _ in viva:
            o, t = itens[i]
            if q == "alfa" and "hair" not in t: continue
            if q == "luz" and not any(princ(m) and princ(m).inputs["Emission Strength"].default_value > 0 for m in o.data.materials): continue
            z = pedaco(i)
            if not len(z.data.polygons): bpy.data.objects.remove(z); continue
            if t in ("eyes", "hair"): assa(q, z, None, 0, 0)
            else: z.data.materials.clear(); z.data.materials.append(am); z.data.polygons.foreach_set("material_index", [0] * len(z.data.polygons)); assa(q, z, o, .012, .035)
            d = z.data; bpy.data.objects.remove(z); bpy.data.meshes.remove(d)
        diz("assou", q)
    A = {k: le(v) for k, v in TL.items()}; ok = A["orm"][..., 0] > .5; diz("cobertura %.2f" % ok.mean())
    cor = A["cor"][..., :3]
    if sobre and cabeca is not None:   # sobrancelha e cílios viram pintura na pele
        TL["cor"] = tela("s1", (0, 0, 0, 0)); TL["alfa2"] = tela("s2", (0, 0, 0, 0)); z = pedaco(cabeca); z.data.materials.clear(); z.data.materials.append(am); z.data.polygons.foreach_set("material_index", [0] * len(z.data.polygons))
        for o, forca in sobre:
            for k, q in (("cor", "cor"), ("alfa2", "alfa")):
                TL[k] = tela(k + o.name, (0, 0, 0, 0))
                for m in o.data.materials: passe(m, q)
                TL_ = TL[k]; assa(k, z, o, .007, .013)
            c, f = le(TL["cor"])[..., :3], np.clip(le(TL["alfa2"])[..., :1] * forca, 0, 1); cor = cor * (1 - f) + c * f; print("   pintura", o.name, float(f.sum()))
        bpy.data.objects.remove(z)
    # oclusão com o modelo inteiro
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.light_settings.distance = .22; F_.hide_render = False; ao = tela("ao", (1, 1, 1, 1), 1024); fica = list(me.materials); me.materials.clear(); me.materials.append(am); me.polygons.foreach_set("material_index", [0] * n if len(me.polygons) == n else [0] * len(me.polygons)); alvo_em(am, ao); ativa(F_); sc.cycles.samples = 48
    bpy.ops.object.bake(type="AO", margin=10, use_clear=False, target="IMAGE_TEXTURES", uv_layer="jogo", use_selected_to_active=False); ao = le(ao)[..., :1]; diz("oclusão")
    ok1 = ok; cor = espalha(cor, ok1); orm = espalha(A["orm"][..., :3], ok1); nr = A["normal"][..., :3]; vira = nr[..., 2] < .5; nr = np.where(vira[..., None], 1 - nr, nr); nr = espalha(nr, ok1); cor, orm, nr = meio(cor), meio(orm), meio(nr)
    v_ = nr * 2 - 1; v_ /= np.linalg.norm(v_, axis=2, keepdims=True) + 1e-6; nr = v_ * .5 + .5
    cor = srgb(np.clip(cor * (.72 + .28 * ao), 0, 1)); orm[..., 0:1] = .15 + .85 * ao
    if tam < 1024: cor, orm, nr = meio(cor), meio(orm), meio(nr)
    if peludo: al = espalha(A["alfa"][..., :1], ok1); al = meio(al); cor = np.concatenate([cor, al], 2)
    M = Nos(nome); s = M; I = {"cor": salva(nome + "_cor", cor, not peludo, True), "orm": salva(nome + "_orm", orm), "nor": salva(nome + "_nor", nr)}
    x = {k: s.n("TexImage", image=v) for k, v in I.items()}; s.poe("Base Color", x["cor"].outputs[0]); sp = s.n("SeparateColor", {"Color": x["orm"].outputs[0]}); s.poe("Roughness", sp.outputs[1]); s.poe("Metallic", sp.outputs[2]); s.poe("Normal", s.n("NormalMap", {"Color": x["nor"].outputs[0]}).outputs[0])
    if peludo: s.poe("Alpha", x["cor"].outputs[1])
    if brilha:
        l = meio(meio(espalha(A["luz"][..., :3], ok1, 8))); s.poe("Emission Color", s.n("TexImage", image=salva(nome + "_luz", srgb(np.clip(l, 0, 1)), True, True)).outputs[0]); s.poe("Emission Strength", 2.)
    g = bpy.data.node_groups.get("glTF Material Output") or bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    if not len(g.interface.items_tree): g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    k = s.t.nodes.new("ShaderNodeGroup"); k.node_tree = g; s.t.links.new(sp.outputs[0], k.inputs[0])
    me.materials.clear(); me.materials.append(M.m); M.m.use_backface_culling = False; me.uv_layers.remove(me.uv_layers["orig"]); me.uv_layers["jogo"].active_render = True
    for z in ("peca", "proj"): me.attributes.remove(me.attributes[z])
    if rig:
        nb = {b.name for b in rig.data.bones}
        for g_ in list(F_.vertex_groups):
            if g_.name not in nb: F_.vertex_groups.remove(g_)
        ativa(F_); bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4); bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
        soltos = sum(1 for v in me.vertices if not v.groups); print("   sem peso:", soltos); F_.modifiers.clear(); F_.modifiers.new("Armature", "ARMATURE").object = rig; F_.parent = rig; F_.matrix_parent_inverse = rig.matrix_world.inverted()
        ativa(rig); bpy.ops.object.mode_set(mode="EDIT"); eb = rig.data.edit_bones; h = eb["hand_r"]; b = eb.new("arma"); b.head = h.head; b.tail = h.head + Vector((0, 0, .06)); b.parent = h; b.use_deform = False; bpy.ops.object.mode_set(mode="OBJECT"); rig.name = "esqueleto"
        for pb in rig.pose.bones: pb.matrix_basis = Matrix()
    rig and rig.hide_set(False); ativa(*([F_, rig] if rig else [F_])); arq = f"{PASTA}/{nome}.glb"
    bpy.ops.export_scene.gltf(filepath=arq, export_format="GLB", use_selection=True, export_yup=True, export_animations=False, export_skins=bool(rig), export_def_bones=False, export_image_format="AUTO", export_apply=False, export_morph=False, export_extras=False)
    diz("PRONTO", nome, "tris", tris(F_), "vértices", len(me.vertices), "MB %.2f" % (os.path.getsize(arq) / 1e6))

if NOME == "fuzil":
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
    for n_, k_ in (("fuzil", dict(cor="#34383d")), ("fuzil_pesado", dict(cor="#2a2c2e", pesado=True))):
        a_ = fuzil(**k_); bpy.context.view_layer.update(); T0 = time.time()
        faz_leve(n_, [(o, "solido") for o in a_.children], 2200, {"trilho": 300}, {"mira": 1.2}, tam=512)
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        base._mat.clear()
else:
    fonte = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "personagens.py")).read().split("\ntri = sum(")[0]; exec(compile(fonte, "personagens.py", "exec"), globals()); diz("montado")
    for o in list(bpy.data.objects):
        if o.name == "fuzil" or (o.parent and o.parent.name == "fuzil"): o.hide_render = True
    itens, sobre = [], []; robo = bool(F.get("robo"))
    for m in p.c.data.materials if not robo else ():   # pele fosca: sem o espalhamento de luz do Cycles ela brilha demais
        q = princ(m)
        if q:
            e = q.inputs["Roughness"]; print("   pele aspereza", e.is_linked, e.default_value)
            if not e.is_linked: e.default_value = .62
    for o in [p.c] + p.partes:
        if o.hide_render: continue
        t = next((k for k in ("eyes", "eyebrows", "eyelashes", "teeth", "hair") if getattr(p, k, None) is o), None)
        if o is not p.c and t is None and o.data.shape_keys: o.shape_key_clear()
        if t == "teeth" or "_cinta" in o.name: continue
        if t in ("eyebrows", "eyelashes"): sobre.append((o, 1.25 if t == "eyebrows" else .8)); continue
        itens.append((o, "pele" if o is p.c else (t or "casca"))); print("   item", o.name, t, len(o.data.polygons), [m.type for m in o.modifiers])
    if robo:   # ranhura fina demais cintila na tela do celular
        for n_ in bor.node_tree.nodes:
            if n_.type == "BUMP" and n_.inputs["Distance"].default_value > .003: n_.inputs["Strength"].default_value = .4
    else: CORTE["_calca"] = tornozelo[2] + .150
    fixo = {"pele": 3600 if not F.get("capacete") else 2400, "eyes": 260, "hair": 2300, "_joelho2": 110, "_joelho_": 220, "_luvas": 1900, "_maos": 1900, "_botas": 900, "_pes": 1000}
    esc = {"pele": 2.1, "eyes": 2.6, "hair": .85, "_luvas": .95, "_botas": .8, "_pes": .8, "_solado": .6} if not robo else {"_cranio": 1.2, "_fronte": 1.5, "_mascara": 1.6, "_face": 1.5, "_aro": 1.6, "_lente": 1.6, "_fibra": .8, "_pes": .8}
    faz_leve(NOME, itens, 17000, fixo, esc, rig=p.r, cabeca=0 if not robo else None, sobre=sobre)

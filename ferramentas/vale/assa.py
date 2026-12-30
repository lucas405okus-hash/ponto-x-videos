# blender -b -P assa.py -- <pasta dos modelos> <saida> <modelo> <triangulos> <lado> <pecas>
# Reduz a malha, abre UV nova e assa cor, normal (com o detalhe da malha cheia) e ORM.
import bpy, sys, os, numpy as np, traceback
ent, sai, nome, tri, lado, pecas = sys.argv[sys.argv.index("--") + 1:]
tri, lado, pecas = int(tri), int(lado), int(pecas)
os.makedirs(sai, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f"{ent}/{nome}/modelo.gltf")
C = bpy.context; S = C.scene
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.use_denoising = False
S.render.bake.margin = 6; S.view_settings.view_transform = "Standard"
def so(o, *mais):
    bpy.ops.object.select_all(action="DESELECT")
    for x in (o,) + mais: x.select_set(True)
    C.view_layer.objects.active = o
malhas = [o for o in S.objects if o.type == "MESH" and len(o.data.polygons)]
for o in malhas:
    so(o); bpy.ops.object.make_single_user(object=True, obdata=True)
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM"); bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    if not pecas: bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
if not pecas and len(malhas) > 1:
    so(*malhas); bpy.ops.object.join(); malhas = [C.view_layer.objects.active]
malhas = sorted(malhas, key=lambda o: o.name)
if pecas: malhas = malhas[:pecas]
def troca(o, modo):
    # modo cor/orm: vira emissão para assar o valor puro
    for m in o.data.materials:
        if not m or not m.use_nodes: continue
        nt = m.node_tree; p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None); out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if not p: continue
        e = nt.nodes.get("ASSA") or nt.nodes.new("ShaderNodeEmission"); e.name = "ASSA"
        for l in list(e.inputs[0].links): nt.links.remove(l)
        def liga(ent, alvo):
            if ent.links: nt.links.new(ent.links[0].from_socket, alvo)
            else:
                v = ent.default_value
                try: alvo.default_value = v
                except Exception: alvo.default_value = (v, v, v, 1)
        if modo == "cor": liga(p.inputs["Base Color"], e.inputs[0])
        elif modo == "orm":
            c = nt.nodes.get("JUNTA") or nt.nodes.new("ShaderNodeCombineColor"); c.name = "JUNTA"; c.inputs[0].default_value = 1
            liga(p.inputs["Roughness"], c.inputs[1]); liga(p.inputs["Metallic"], c.inputs[2]); nt.links.new(c.outputs[0], e.inputs[0])
        nt.links.new((p if modo == "" else e).outputs[0], out.inputs[0])
for k, alto in enumerate(malhas):
    try:
        alto.hide_render = False
        so(alto); bpy.ops.object.duplicate(); b = C.view_layer.objects.active
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=0.0002); bpy.ops.object.mode_set(mode="OBJECT")
        n0 = sum(len(p.vertices) - 2 for p in b.data.polygons)
        for _ in range(2):
            n = sum(len(p.vertices) - 2 for p in b.data.polygons)
            if n > tri * 1.1:
                m = b.modifiers.new("d", "DECIMATE"); m.ratio = tri / n; m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d")
        m = b.modifiers.new("t", "TRIANGULATE"); bpy.ops.object.modifier_apply(modifier="t")
        while len(b.data.uv_layers): b.data.uv_layers.remove(b.data.uv_layers[0])
        b.data.uv_layers.new(name="UV")
        bpy.ops.object.shade_smooth_by_angle(angle=0.75)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.006, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
        mat = bpy.data.materials.new("alvo"); mat.use_nodes = True; no = mat.node_tree.nodes.new("ShaderNodeTexImage"); mat.node_tree.nodes.active = no
        b.data.materials.clear(); b.data.materials.append(mat)
        dim = max(b.dimensions); S.render.bake.use_selected_to_active = True; S.render.bake.cage_extrusion = dim * 0.012; S.render.bake.max_ray_distance = dim * 0.03
        so(b, alto); C.view_layer.objects.active = b
        for modo, tipo, am in [("cor", "EMIT", 4), ("orm", "EMIT", 4), ("nor", "NORMAL", 4), ("ao", "AO", 24)]:
            img = bpy.data.images.new(modo, lado, lado, alpha=False); img.colorspace_settings.name = "sRGB" if modo == "cor" else "Non-Color"
            no.image = img; S.cycles.samples = am; troca(alto, modo if tipo == "EMIT" else "")
            if modo == "ao":  # a própria peça, com chão embaixo não: só reentrâncias
                S.render.bake.use_selected_to_active = False; so(b); alto.hide_render = True
            bpy.ops.object.bake(type=tipo)
            img.filepath_raw = f"{sai}/{nome}_{k}_{modo}.png"; img.file_format = "PNG"; img.save()
        alto.hide_render = True
        for x in malhas[k + 1:]: x.hide_render = False
        me = b.data; me.calc_loop_triangles(); L = len(me.loops)
        vi = np.empty(L, np.int32); me.loops.foreach_get("vertex_index", vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
        nn = np.empty(L * 3, np.float32); me.corner_normals.foreach_get("vector", nn); uv = np.empty(L * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv)
        t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", t)
        p = co.reshape(-1, 3)[vi]; nn = nn.reshape(-1, 3); uv = uv.reshape(-1, 2)
        # Z para cima do Blender -> Y para cima do Godot
        p = np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1); nn = np.stack([nn[:, 0], nn[:, 2], -nn[:, 1]], 1); uv = np.stack([uv[:, 0], 1 - uv[:, 1]], 1)
        tudo = np.round(np.concatenate([p, nn, uv], 1), 5); u, inv = np.unique(tudo, axis=0, return_inverse=True); t = inv.ravel()[t].reshape(-1, 3)
        np.savez_compressed(f"{sai}/{nome}_{k}.npz", p=u[:, :3], n=u[:, 3:6], uv=u[:, 6:], i=t, orig=alto.name)
        print("ASSOU", nome, k, alto.name, n0, "->", len(t), "tri", len(u), "vert", [round(x, 2) for x in b.dimensions], flush=True)
        bpy.data.objects.remove(b)
    except Exception as e:
        traceback.print_exc(); print("AVISO", nome, k, repr(e)[:200], flush=True)

# blender -b -P captura.py -- <modelos> <saida> <modelo> <altura px> <angulos> [cima]
# Fotografa cada planta em projeção paralela: cor, normal da câmera e recorte (vira cartão ou impostor).
import bpy, sys, os, math, json, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; ent, sai, nome, px, ang = a[0], a[1], a[2], int(a[3]), int(a[4]); cima = "cima" in a
os.makedirs(sai, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f"{ent}/{nome}/modelo.gltf")
C = bpy.context; S = C.scene
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.use_denoising = False; S.cycles.samples = 24; S.cycles.max_bounces = 0; S.cycles.transparent_max_bounces = 24
S.cycles.pixel_filter_type = "BLACKMAN_HARRIS"; S.cycles.filter_width = 1.2
S.render.film_transparent = True; S.view_settings.view_transform = "Standard"; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.render.use_persistent_data = True
raizes = {}
for o in S.objects:
    if o.type == "MESH" and len(o.data.polygons):
        r = o
        while r.parent: r = r.parent
        raizes.setdefault(r.name if len([x for x in S.objects if not x.parent]) > 1 else o.name, []).append(o)
C.view_layer.update()
def modo(m, normal):
    nt = m.node_tree; p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    if not p: return
    e = nt.nodes.get("E") or nt.nodes.new("ShaderNodeEmission"); e.name = "E"; t = nt.nodes.get("T") or nt.nodes.new("ShaderNodeBsdfTransparent"); t.name = "T"; x = nt.nodes.get("X") or nt.nodes.new("ShaderNodeMixShader"); x.name = "X"
    al = p.inputs["Alpha"]
    if al.links: nt.links.new(al.links[0].from_socket, x.inputs[0])
    else: x.inputs[0].default_value = al.default_value
    nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], out.inputs[0])
    if normal:
        g = nt.nodes.new("ShaderNodeNewGeometry"); v = nt.nodes.new("ShaderNodeVectorTransform"); v.vector_type = "NORMAL"; v.convert_from = "WORLD"; v.convert_to = "CAMERA"
        q = nt.nodes.new("ShaderNodeVectorMath"); q.operation = "MULTIPLY_ADD"; q.inputs[1].default_value = (.5, .5, .5); q.inputs[2].default_value = (.5, .5, .5)
        nt.links.new(g.outputs["Normal"], v.inputs[0]); nt.links.new(v.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], e.inputs[0])
    else:
        b = p.inputs["Base Color"]
        if b.links: nt.links.new(b.links[0].from_socket, e.inputs[0])
        else: e.inputs[0].default_value = b.default_value
# alguns modelos trazem o recorte num arquivo separado
alfas = os.listdir(f"{ent}/{nome}/alfa") if os.path.isdir(f"{ent}/{nome}/alfa") else []
for m in bpy.data.materials:
    p = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.use_nodes else None
    if not p or p.inputs["Alpha"].links or not p.inputs["Base Color"].links or not alfas: continue
    no = p.inputs["Base Color"].links[0].from_node
    if no.type != "TEX_IMAGE": continue
    base = os.path.basename(no.image.filepath or no.image.name).split("_diff")[0].split("_col")[0]
    a = [x for x in alfas if x.startswith(base + "_alpha")] or (alfas if len(alfas) == 1 and "bark" not in base else [])
    if not a: print("AVISO sem alfa", nome, base, alfas); continue
    t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{ent}/{nome}/alfa/{a[0]}"); t.image.colorspace_settings.name = "Non-Color"
    if no.inputs[0].links: m.node_tree.links.new(no.inputs[0].links[0].from_socket, t.inputs[0])
    m.node_tree.links.new(t.outputs[0], p.inputs["Alpha"]); print("CAPTUROU alfa", nome, base, a[0])
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam; cam.data.type = "ORTHO"; cam.data.clip_end = 500
info = {}
for k, r in enumerate(sorted(raizes)[:8]):
    obs = raizes[r]
    for o in S.objects:
        if o.type == "MESH": o.hide_render = o not in obs
    q = np.array([list(o.matrix_world @ Vector(c)) for o in obs for c in o.bound_box]); lo, hi = q.min(0), q.max(0); ce = (lo + hi) / 2
    alt = hi[2] - lo[2]; larg = float(np.hypot(hi[0] - lo[0], hi[1] - lo[1])) if ang > 1 else hi[0] - lo[0]
    info[k] = {"nome": r, "lo": lo.tolist(), "hi": hi.tolist(), "larg": float(larg), "alt": float(alt)}
    vistas = [("a%d" % i, larg, alt, (math.pi / 2, 0, i * 2 * math.pi / ang)) for i in range(ang)]
    if cima: vistas.append(("cima", hi[0] - lo[0], hi[1] - lo[1], (0, 0, 0)))
    for v, w, h, rot in vistas:
        w *= 1.03; h *= 1.03; e = px / max(w, h); S.render.resolution_x = max(8, round(w * e)); S.render.resolution_y = max(8, round(h * e))
        cam.data.ortho_scale = max(w, h); cam.rotation_euler = rot; C.view_layer.update()
        cam.location = Vector(ce) + cam.matrix_world.to_quaternion() @ Vector((0, 0, 100))
        for n in (False, True):
            for m in bpy.data.materials:
                if m.use_nodes: modo(m, n)
            S.view_settings.view_transform = "Raw" if n else "Standard"
            S.render.filepath = f"{sai}/{nome}_{k}_{v}_{'nor' if n else 'cor'}.png"; bpy.ops.render.render(write_still=True)
    print("CAPTUROU", nome, k, r, [round(x, 2) for x in (hi - lo)], sum(len(o.data.polygons) for o in obs), flush=True)
json.dump(info, open(f"{sai}/{nome}.json", "w"))

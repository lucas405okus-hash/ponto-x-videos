"""blender -b -P render.py -- <nome> <pasta>: Cycles com aparência cel (cor, sombra e máscara de luz em passes alinhados)"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector
nome, P = sys.argv[sys.argv.index("--") + 1:][:2]; D = np.load(f"{P}/{nome}.npz"); K = int(os.environ.get("FATOR", 3)); q = float(os.environ.get("ESCALA", 1))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; nm, nt = D["n"]; SOL = Vector((-.45, -.75, .62)).normalized(); CONTRA = Vector((.75, .55, .3)).normalized()
def material(j):
    a = D[f"m{j}"]; m = bpy.data.materials.new(f"m{j}"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = lambda k, **p: (lambda n: ([setattr(n, x, y) for x, y in p.items()], n)[1])(t.nodes.new("ShaderNode" + k)); L = t.links.new; out = N("OutputMaterial")
    if f"t{j}" in D:
        x = D[f"t{j}"]; h, w = x.shape[:2]; im = bpy.data.images.new(f"t{j}", w, h, float_buffer=False, alpha=False); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.concatenate([x, np.ones((h, w, 1), np.float32)], 2).ravel()); im.update(); im.pack(); ti = N("TexImage", image=im, extension="EXTEND", interpolation="Closest" if h < 8 else "Linear"); cor = ti.outputs[0]
    else: r = N("RGB"); r.outputs[0].default_value = (*a[:3], 1); cor = r.outputs[0]
    g = N("NewGeometry"); dot = lambda u, v: (lambda n: ([L(s, n.inputs[i]) if isinstance(s, bpy.types.NodeSocket) else setattr(n.inputs[i], "default_value", s) for i, s in enumerate((u, v))], n.outputs["Value"])[1])(N("VectorMath", operation="DOT_PRODUCT"))
    def mt(op, x, y):
        n = N("Math", operation=op)
        for i, s in enumerate((x, y)): L(s, n.inputs[i]) if isinstance(s, bpy.types.NodeSocket) else setattr(n.inputs[i], "default_value", s)
        return n.outputs[0]
    def mist(f, x, y, modo="MIX"):
        n = N("Mix", data_type="RGBA", blend_type=modo)
        for i, s in ((0, f), (6, x), (7, y)): L(s, n.inputs[i]) if isinstance(s, bpy.types.NodeSocket) else setattr(n.inputs[i], "default_value", s)
        return n.outputs[2]
    fr = mt("LESS_THAN", dot(g.outputs["Normal"], g.outputs["Incoming"]), .38); rim = mt("MULTIPLY", mt("MULTIPLY", fr, mt("GREATER_THAN", dot(g.outputs["Normal"], tuple(CONTRA)), .35)), float(a[7]) if a[6] else 0.)
    lit = cor
    if a[8] < 1.5:   # brilho metálico em mancha
        ha = N("VectorMath", operation="ADD"); L(g.outputs["Incoming"], ha.inputs[0]); ha.inputs[1].default_value = SOL; no = N("VectorMath", operation="NORMALIZE"); L(ha.outputs[0], no.inputs[0]); lit = mist(mt("GREATER_THAN", dot(g.outputs["Normal"], no.outputs[0]), float(a[8])), cor, mist(.32, cor, (1, 1, 1, 1)))
    som = mist(1., cor, (*a[3:6], 1), "MULTIPLY") if a[6] else cor; rc = (.80, .92, 1, 1); S = {}
    for k, c in (("cor", lit), ("som", som)): e = N("Emission"); L(mist(rim, c, rc), e.inputs[0]); S[k] = e.outputs[0]
    if a[6]: d = N("BsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1); S["luz"] = d.outputs[0]
    else: e = N("Emission"); S["luz"] = e.outputs[0]
    m["cel"] = int(a[6]); return m, (lambda k: L(S[k], out.inputs[0]))
MT = [material(j) for j in range(nt)]
cm = bpy.data.materials.new("contorno"); cm.use_nodes = True; t = cm.node_tree; t.nodes.clear(); o_, mx, tr, em, ge = [t.nodes.new("ShaderNode" + k) for k in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "NewGeometry")]; em.inputs[0].default_value = (.075, .06, .10, 1); t.links.new(ge.outputs["Backfacing"], mx.inputs[0]); t.links.new(em.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o_.inputs[0])
def malha(n, V, T, U=None, N=None, mat=None):
    me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], T.tolist()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if U is not None: u = me.uv_layers.new(name="uv"); u.data.foreach_set("uv", U[T.ravel()].ravel())
    if N is not None: me.normals_split_custom_set_from_vertices(N.tolist())
    me.materials.append(mat); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
for i in range(nm):
    mi, cont, somb = D[f"I{i}"]; mat = MT[mi][0]; o = malha(f"p{i}", D[f"V{i}"], D[f"T{i}"], D[f"U{i}"], D[f"N{i}"], mat); o.visible_shadow = bool(somb) and bool(mat["cel"]); o.visible_diffuse = False
    if cont: c = malha(f"c{i}", D[f"C{i}"], D[f"T{i}"][:, ::-1], mat=cm); c.visible_shadow = c.visible_diffuse = c.visible_glossy = False
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.samples = 1; cy.use_adaptive_sampling = False; cy.use_denoising = False; cy.pixel_filter_type = "BOX"; cy.filter_width = .01; cy.max_bounces = 0; cy.diffuse_bounces = 0; cy.transparent_max_bounces = 40; cy.seed = 0
sc.view_settings.view_transform = "Raw"; sc.render.film_transparent = True; sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.compression = 10; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0; w.cycles.sampling_method = "NONE"; cy.use_light_tree = False
l = bpy.data.lights.new("sol", "SUN"); l.energy = math.pi * .98; l.angle = 0; so = bpy.data.objects.new("sol", l); sc.collection.objects.link(so); so.rotation_euler = SOL.to_track_quat("Z", "Y").to_euler()
def foto(arq, alvo, de, lente, w, h):
    c = bpy.data.cameras.new("c"); c.lens = lente; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); o.location = de; o.rotation_euler = (Vector(alvo) - Vector(de)).to_track_quat("-Z", "Y").to_euler(); sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = int(w * q) * K, int(h * q) * K
    for k in ("cor", "som", "luz"):
        for m, liga in MT: liga(k)
        cy.samples = 4 if k == "luz" else 1
        sc.render.filepath = f"{P}/{nome}_{arq}_{k}.png"; bpy.ops.render.render(write_still=True)
alt = float(D["alt"]); x = Vector(D["cab"].tolist()); f = alt / 1.82; ch = nome == "colosso"; f *= .985 if ch else 1
foto("corpo", (.02, 0, .845 * f), (-1.6 * f, -6 * f, 1.3 * f), 101, 900, 1350)
foto("rosto", x + Vector((0, 0, .005)), x + Vector((-.42, -1.55, .03)) * 1.05, 112, 900, 855)
if os.environ.get("COSTAS", "1") == "1": foto("costas", (0, 0, .845 * f), (3 * f, 5.2 * f, 1.4 * f), 101, 600, 900)
print("PRONTO", nome)

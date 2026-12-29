# Blender sem tela: arredonda as quinas das armas (bevel) e recalcula as normais.
# Uso: blender -b -P armas_blender.py -- entrada.glb saida.glb
import bpy, sys, math
entrada, saida = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=entrada)
usar = {"pistol", "assualt", "lmg", "shotgun", "rifle"}
usar |= {u + "_ammo" for u in usar}
novos = []
for o in list(bpy.data.objects):
    if o.type == "MESH" and o.name in usar:
        nome, malha = o.name, o.data.copy()
        o.name = nome + "_velho"
        n = bpy.data.objects.new(nome, malha)
        bpy.context.scene.collection.objects.link(n)
        novos.append(n)
for n in novos:
    antes = len(n.data.polygons)
    if n.data.has_custom_normals:
        bpy.context.view_layer.objects.active = n
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    w = n.modifiers.new("solda", "WELD"); w.merge_threshold = 0.00005
    b = n.modifiers.new("quina", "BEVEL")
    b.width = 0.0016; b.segments = 2; b.limit_method = "ANGLE"; b.angle_limit = math.radians(32)
    b.use_clamp_overlap = True; b.harden_normals = True
    p = n.modifiers.new("normais", "WEIGHTED_NORMAL"); p.keep_sharp = True
    for f in n.data.polygons: f.use_smooth = True
    d = n.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    print("BLENDER", n.name, antes, "->", len(d.polygons), "faces")
bpy.ops.object.select_all(action="DESELECT")
for n in novos: n.select_set(True)
bpy.ops.export_scene.gltf(filepath=saida, export_format="GLB", use_selection=True, export_apply=True, export_tangents=True, export_animations=False)

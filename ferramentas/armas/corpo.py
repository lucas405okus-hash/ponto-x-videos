# Tira do MPFB (corpo CC0) os braços e as mãos: vértices, faces, pesos e ossos em repouso.
import bpy, importlib, sys, numpy as np
def mp(mod, nome):
    for a in list(sys.modules):
        if a.endswith(mod): return getattr(importlib.import_module(a), nome)
    raise RuntimeError(mod)
HumanService = mp("mpfb.services.humanservice", "HumanService"); TargetService = mp("mpfb.services.targetservice", "TargetService")
d = TargetService.get_default_macro_info_dict(); d.update(dict(gender=1.0, age=.5, muscle=.72, weight=.5, height=.6, proportions=.6)); d["race"] = dict(asian=.0, caucasian=1.0, african=.0)
c = HumanService.create_human(macro_detail_dict=d); r = HumanService.add_builtin_rig(c, "game_engine")
bpy.context.view_layer.objects.active = c; TargetService.bake_targets(c)
for m in list(c.modifiers):
    if m.type == "MASK":
        with bpy.context.temp_override(object=c, active_object=c, selected_objects=[c]): bpy.ops.object.modifier_apply(modifier=m.name)
me = c.data; n = len(me.vertices); v = np.array([x.co for x in me.vertices]); nomes = [g.name for g in c.vertex_groups]
ossos = [b.name for b in r.data.bones]; ix = {b: i for i, b in enumerate(ossos)}; W = np.zeros((n, len(ossos)), np.float32)
for i, x in enumerate(me.vertices):
    for g in x.groups:
        k = nomes[g.group]
        if k in ix: W[i, ix[k]] = g.weight
f = np.array([list(p.vertices) + [-1] * (4 - len(p.vertices)) for p in me.polygons if len(p.vertices) <= 4])
uv = np.zeros((len(f), 4, 2), np.float32); L = me.uv_layers.active
for i, p in enumerate(q for q in me.polygons if len(q.vertices) <= 4):
    for j, l in enumerate(p.loop_indices): uv[i, j] = L.data[l].uv if L else (0, 0)
np.savez_compressed(sys.argv[-1], v=v, f=f, uv=uv, w=W, ossos=np.array(ossos), cab=np.array([b.head_local for b in r.data.bones]), cau=np.array([b.tail_local for b in r.data.bones]))
print("CORPO", n, len(f), ossos)

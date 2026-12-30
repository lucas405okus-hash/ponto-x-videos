"""blender -b -P leve.py -- <nome> <pasta>: reduz cada peça (Decimate) para o jogo, guardando a coordenada de cor"""
import bpy, sys, numpy as np
nome, P = sys.argv[sys.argv.index("--") + 1:][:2]; D = np.load(f"{P}/{nome}_jogo.npz"); R = {}; tot = 0; bpy.ops.wm.read_factory_settings(use_empty=True)
for i in range(int(D["n"])):
    V, T, U, alvo = D[f"V{i}"], D[f"T{i}"], D[f"U{i}"], int(D[f"q{i}"])
    if len(T) > alvo:
        me = bpy.data.meshes.new("m"); me.from_pydata(V.tolist(), [], T.tolist()); u = me.uv_layers.new(name="uv"); u.data.foreach_set("uv", U[T.ravel()].ravel()); o = bpy.data.objects.new("o", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = alvo / len(T); m.use_collapse_triangulate = True
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); V = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", V); V = V.reshape(-1, 3); n = len(e.loop_triangles); T = np.empty(n * 3, np.int32); e.loop_triangles.foreach_get("vertices", T); tl = np.empty(n * 3, np.int32); e.loop_triangles.foreach_get("loops", tl); uu = np.empty(len(e.loops) * 2, np.float32); e.uv_layers[0].data.foreach_get("uv", uu); U = np.zeros((len(V), 2), np.float32); U[T] = uu.reshape(-1, 2)[tl]; T = T.reshape(-1, 3); bpy.data.objects.remove(o)
    R[f"V{i}"], R[f"T{i}"], R[f"U{i}"] = V, T, U; tot += len(T)
np.savez_compressed(f"{P}/{nome}_leve.npz", **R); print("LEVE", nome, tot)

"""blender -b -P corpos.py -- <pasta>: corpos adultos esguios do MPFB com rig, guardados em .npz (malha, pesos, ossos)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
pasta = sys.argv[sys.argv.index("--") + 1]; os.makedirs(pasta, exist_ok=True)
B = dict(age=.55, proportions=.75, cupsize=.01, firmness=.5)
C = {"lince": dict(gender=.86, muscle=.50, weight=.36, height=.62), "falcao": dict(gender=.88, muscle=.56, weight=.38, height=.60), "marreta": dict(gender=.92, muscle=.66, weight=.42, height=.66), "faisca": dict(gender=.84, muscle=.46, weight=.36, height=.56),
     "sentinela": dict(gender=.86, muscle=.45, weight=.32, height=.66), "colosso": dict(gender=.95, muscle=.72, weight=.42, height=.98)}
for n, k in C.items():
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
    p = Pessoa(n, {**B, **k}, {}, ("young_caucasian_male",), None, None)
    me = p.c.data; f = np.array([list(q.vertices) + ([-1] if len(q.vertices) == 3 else []) for q in me.polygons if len(q.vertices) in (3, 4)], np.int32)
    os_ = [b for b in p.r.data.bones]; nm = [b.name for b in os_]; w = np.stack([p.pe[b] for b in nm], 1).astype(np.float32); i = np.argsort(-w, 1)[:, :4]
    np.savez_compressed(f"{pasta}/{n}.npz", v=p.v.astype(np.float32), f=f, wi=i.astype(np.uint8), ww=np.take_along_axis(w, i, 1), nomes=np.array(nm), pai=np.array([nm.index(b.parent.name) if b.parent else -1 for b in os_]), mat=np.array([np.array(b.matrix_local) for b in os_]), cabeca=np.array([np.array(b.head_local) for b in os_]), cauda=np.array([np.array(b.tail_local) for b in os_]))
    print("CORPO", n, p.v.shape, f.shape, "alt %.3f" % p.v[:, 2].max(), "ombro %.3f" % (2 * abs(p.osso("upperarm_l")[0])))

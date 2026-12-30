# Gera as malhas (triângulos soltos com normal por canto) em .npz: python3 modela.py pasta [nomes]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from armas import *
def repetidas(ps):
    """Peças iguais (também espelhadas) dividem a mesma área da textura: devolve (modelo, espelhada) de cada uma."""
    r, mod = [], {}
    for i, p in enumerate(ps):
        T = p.v[p.t]; c = T.reshape(-1, 3); c = (c.min(0) + c.max(0)) / 2; achou = (i, False); k = (p.mat, len(p.t), p.alto)
        for j, a in mod.get(k, []):
            if p.alto: break
            b = T - c
            if np.abs(b - a).max() < 3e-5: achou = (j, False); break
            e = (b * V(-1, 1, 1))[:, ::-1]
            if np.abs(e - a).max() < 3e-5: achou = (j, True); break
        if achou[0] == i: mod.setdefault(k, []).append((i, T - c))
        r.append(achou)
    return r
def junta(ps):
    v, n, m, g, a = [], [], [], [], []
    for i, p in enumerate(ps):
        limpa(p); v.append(p.v[p.t]); n.append(normais(p)); k = len(p.t); m += [p.mat if p.mat is not None else 255] * k; g += [i] * k; a += [p.alto] * k
    rp = repetidas(ps)
    return dict(rep=np.array([x[0] for x in rp], np.int32), esp=np.array([x[1] for x in rp], bool), v=np.concatenate(v).astype(np.float32), n=np.concatenate(n).astype(np.float32), m=np.array(m, np.uint8), g=np.array(g, np.int32), alto=np.array(a, bool))
if __name__ == "__main__":
    for k in sys.argv[2:] or TODAS:
        s, m = TODAS[k](); s, m = achata(s), achata(m)
        for nome, ps in ((k, s), (k + "_ammo", m)):
            d = junta(ps); np.savez_compressed(f"{sys.argv[1]}/{nome}.npz", **d); b = d["v"][~d["alto"]]; print(nome, "peças", len(ps), "modelos", len(set(d["rep"])), "triangulos", len(b), "detalhe", int(d["alto"].sum()), "caixa", b.reshape(-1, 3).min(0).round(3), b.reshape(-1, 3).max(0).round(3))

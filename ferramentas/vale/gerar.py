# gerar.py <trabalho> <semente>: compõe o Vale inteiro (relevo, posto, pedras, mata, sombra, rotas) e grava para o empacotador.
import sys, json, numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, label, zoom
from scipy.spatial import cKDTree, ConvexHull
import relevo as R, predios as B
from malha import Malha, giro, carrega
from pacote import grava
trab, sem = sys.argv[1], int(sys.argv[2]); rng = np.random.default_rng(sem * 977 + 5); S = R.S
KIT, PED, TPS = carrega(trab + "/", mat="kit"), {}, carrega(trab + "/tps")
PED = {("baixo_" if k[:5] == "baixo" else "") + k.split("__")[1]: [("pedra", *x[1:]) for x in v] for k, v in KIT.items() if k.startswith(("pedra__", "baixo"))}; KIT = {k.split("__")[1]: v for k, v in KIT.items() if k.startswith("kit__")}
KIT["steel_frame_shelves_01_0"] = [(m, p * .09, n, uv, i) for m, p, n, uv, i in KIT["steel_frame_shelves_01_0"]]
TROCA = {"tile_painted_gun_metal": ("obra", (.30, .32, .34)), "flat_emitter_orange": ("luz", (1, .5, .12)), "flat_emitter_powerful_white": ("luz", (1, .95, .85)), "scifi_car_glass": ("obra", (.08, .1, .12))}
JUNTO = {"container2": "container2door1", "container3": "container3door1"}
def centra(p): q = p.copy(); q[:, [0, 2]] -= (q[:, [0, 2]].max(0) + q[:, [0, 2]].min(0)) / 2; return q
def peca(M, nome, pos, ang=0.0, esc=1.0, dentro=False, colide=True, sujo=.45):
    pos = np.asarray(pos, float); l = KIT.get(nome) or TPS.get(nome) or PED[nome]; P = np.vstack([x[1] for x in l]); d = np.array([(P[:, 0].min() + P[:, 0].max()) / 2, P[:, 1].min(), (P[:, 2].min() + P[:, 2].max()) / 2]); G = giro(ang)
    for m, p, n, uv, i in l:
        q = (p - d) * esc; cor = (1, 1, 1); cam = 0; ao = np.clip(sujo + (1 - sujo) * q[:, 1] / .45, 0, 1)
        if m in TROCA: m, cor = TROCA[m]; cam = B.METAL
        M.poe(m + ("#dentro" if dentro else ""), q @ G.T + pos, n @ G.T, uv, i, cor, ao, cam)
    if colide:
        h = np.ptp(P, 0) / 2 * esc
        if nome in ("floodlight", "tripodlight"): h[[0, 2]] *= .35
        M.caixas.append((pos + [0, h[1], 0], h, G))
    return np.ptp(P, 0) * esc
FORA = ("exterior", "utility", "power")
def K(M, nome, pos, ang=0.0): peca(M, nome, pos, ang, dentro=not nome.startswith(FORA), colide=not nome.startswith(("exterior", "power", "vintage", "korean", "metal_jerrycan")))
# ---------- composição: a metade leste é escrita, a oeste espelha com outra variante
tudo = Malha(); PRED = []; usados = []; planos = []; alt = []
def bota_predio(nome, M, x, z, ang, y): tudo_o = Malha(); tudo_o.soma(M, (x, y, z), ang); tudo_o.nome = nome; PRED.append(tudo_o)
v = lambda l, k: l[int(rng.integers(len(l)))] if k else l[0]
CORES = [B.VERDE, (.62, .66, .70), (.70, .36, .22), (.30, .42, .52)]; cg = rng.permutation(4)
bota_predio("laboratorio", B.laboratorio(K, rng), 0, -4.4, 0, 0)
for s in (1, -1):
    bota_predio("galpao", B.galpao(K, rng, CORES[cg[0 if s > 0 else 1]], s > 0), s * 19.4, -8.4, 0 if s > 0 else np.pi, 0); bota_predio("abrigo", B.abrigo(K, rng, B.AZUL if s < 0 else B.LARANJA), s * 50.2, -4.0, -s * np.pi / 2, 1.2)
bota_predio("bunker", B.bunker(K, rng), 0, -32.6, 0, 5.0); bota_predio("bomba", B.bomba(K, rng), 0, 20.6, 0, -1.75); bota_predio("torre", B.torre(), 9.5, -35.2, .3, 5.0)
for s in (1, -1): bota_predio("tanque", B.tanque(), s * 27.6, -8.6 + (s < 0) * .8, .4 * s + 1.5, .0)
for x, z, a, b in ((-20.5, 3.4, 5.2, 3.0), (20.5, 3.4, 5.2, 3.0), (0, 4.4, 8.2, 3.6)): bota_predio("laje", B.laje(a, b), x, z, 0, 0)
def lugar(x, z, ang, itens, giro_esp=True):
    for s in (1, -1):
        dx, dz = rng.uniform(-.5, .5, 2) if giro_esp else (0, 0); LUG.append((s * x + dx, z + dz, (ang if s > 0 else -ang) + rng.uniform(-.10, .10), itens[(0 if s > 0 else 1) % len(itens)] if len(itens) > 1 and rng.random() < .75 else itens[int(rng.integers(len(itens)))]))
LUG = []
PILHA = {"cont2": [("container3", 0, 0, 0, 0), ("container2", .35, 3.12, .1, .12)], "cont1": [("container2", 0, 0, 0, 0)], "cont1b": [("container4topbottom", 0, 0, 0, 0)], "cont3": [("container3", 0, 0, 0, 0)],
    "caixas": [("cargobox5a", 0, 0, 0, 0), ("cargobox5b", 1.75, 0, .25, .12), ("cargobox3", .1, 1.08, 0, .3)], "caixas2": [("cargobox1_a", 0, 0, 0, 0), ("cargobox3", 1.35, 0, -.2, .2), ("cargobox3", .1, 1.02, .1, -.15)], "caixote": [("cargobox5b", 0, 0, 0, 0), ("smallbox1", .1, 1.08, .3, .4)], "madeira": [("wooden_military_crate_0", 0, 0, 0, 0), ("wooden_military_crate_0", .02, .46, .02, .12), ("wooden_crate_02_0", .95, 0, .1, .5), ("wooden_military_crate_0", .2, .92, 0, -.2)],
    "muro": [("concrete_road_barrier_02_0", -.8, 0, 0, .04), ("concrete_road_barrier_02_0", .82, 0, .05, -.05)], "muro3": [("concrete_road_barrier_0", -1.6, 0, .1, .06), ("concrete_road_barrier_02_0", 0, 0, 0, -.03), ("concrete_road_barrier_0", 1.6, 0, .1, -.08), ("old_tyre_0", 2.8, 0, .2, .5)], "tambores": [("barrel_03_0", 0, 0, 0, 0), ("Barrel_01_0", .7, 0, .15, 1), ("barrel_03_0", .3, 0, .68, 2), ("Barrel_02_0", 1.35, 0, .3, 0)], "gerador": [("portable_generator_0", 0, 0, 0, 0), ("metal_jerrycan_green_0", .8, 0, .2, .4), ("metal_jerrycan_0", 1.0, 0, -.15, 1.2)],
    "carro": [("covered_car_0", 0, 0, 0, 0)], "transito": [("transitbarrierdirection", -1.25, 0, 0, .05), ("transitbarrierdirection", 1.25, 0, .1, -.07)], "cancela": [("barrier", 0, 0, 0, 0)], "farol": [("floodlight", 0, 0, 0, 0)], "canos": [("largepipe", 0, 0, 0, np.pi / 2), ("largepipe", 0, 0, .9, np.pi / 2), ("largepipe", 0, .76, .45, np.pi / 2)], 
    "gas": [("gastriple", 0, 0, 0, 0), ("propane_tank_0", .7, 0, .1, 0)], "elevador": [("cargolift", 0, 0, 0, 0)], "empilhadeira": [("empilhadeira", 0, 0, 0, 0)], "sucata": [("old_tyre_0", 0, 0, 0, 0), ("old_tyre_0", .05, .17, .05, 1), ("metal_trash_can_0", .8, 0, .1, 0)], "sacos": [("cement_bag_0", 0, 0, 0, 0), ("cement_bag_0", .02, .18, .03, .2), ("cement_bag_0", .5, 0, .05, .1), ("pellet", .2, -.02, 0, 0)]}
lugar(20.8, 8.4, np.pi / 2, ["cont2"]); lugar(26.8, 5.6, .25, ["caixas", "caixas2"]); lugar(8.4, 1.6, 1.45, ["muro", "transito"]); lugar(6.6, 9.4, .15, ["caixas2", "caixas"]); lugar(25.6, -2.2, 1.5, ["muro3", "transito"]); lugar(10.2, -12.4, .4, ["caixote", "madeira"]); lugar(15.8, 8.2, 1.3, ["tambores", "gas"]); lugar(33.0, -3.6, .3, ["cont1b", "cont1"])
lugar(44.6, -11.6, 1.35, ["cont3", "cont1"]); lugar(40.6, -5.6, 1.45, ["muro3", "muro3"]); lugar(40.8, 1.8, 1.7, ["muro3", "muro3"]); lugar(47.6, 5.4, .4, ["caixas", "caixas2"]); lugar(51.4, 1.8, .15, ["carro", "carro"]); lugar(51.8, -10.6, .8, ["farol"]); lugar(43.0, 6.8, .5, ["gerador", "sacos"]); lugar(41.8, -8.8, 2.2, ["farol"])
lugar(8.6, -29.6, .35, ["caixas", "caixas2"]); lugar(21.4, -25.4, 1.2, ["muro", "caixote"]); lugar(24.0, -31.6, .9, ["canos", "caixas"]); lugar(13.4, 27.6, 1.35, ["caixote", "caixote"]); lugar(5.6, 25.2, 1.5, ["muro", "muro"]); lugar(29.0, 23.4, 1.1, ["caixas2", "madeira"]); lugar(33.8, 11.6, .8, ["muro", "transito"]); lugar(24.4, 11.6, .1, ["canos", "sacos"])
LUG += [(-1.6, 9.7, 1.45, "empilhadeira"), (2.4, -11.6, .1, "gas"), (-3.0, -11.4, .3, "sucata"), (13.6, -30.2, .7, "gerador"), (-13.2, -4.8, .2, "elevador"), (13.6, -4.6, -.1, "sacos"), (3.4, 23.8, .5, "tambores"), (0.2, -23.6, .1, "muro")]
h0, _ = R.relevo(sem)
for x, z, a, k in LUG:
    big = k.startswith(("cont", "carro", "empil", "reator")); 
    if big and (abs(x) > 26 or z < -14 or z > 11): planos.append((x, z, 3.0 if k.startswith("cont") else 2.4, float(R.altura(h0, x, z))))
planos += [(0, -32.6, 5.0, 5.0), (0, 20.6, 3.9, -1.75), (9.5, -35.2, 1.6, 5.0)]
for s in (1, -1): planos.append((s * 50.2, -4.0, 4.2, 1.2))
h, Z = R.relevo(sem, planos); nor = R.normais(h); chao = lambda x, z: R.altura(h, x, z)
sol = Malha()
def assenta(M, nome, x, z, ang, dy=0.0, esc=1.0, afunda=.04, **k):
    P = np.vstack([q[1] for q in (KIT.get(nome) or TPS.get(nome) or PED[nome])]); a, b = np.ptp(P[:, 0]) / 2 * esc * .8, np.ptp(P[:, 2]) / 2 * esc * .8; G = giro(ang); c = np.array([[u * a, 0, w * b] for u in (-1, 0, 1) for w in (-1, 0, 1)]) @ G.T; y = float(np.min(chao(x + c[:, 0], z + c[:, 2]))); peca(M, nome, (x, y - afunda + dy, z), ang, esc, **k); return y
for x, z, a, k in LUG:
    y0 = None
    for nome, dx, dy, dz, da in PILHA[k]:
        d = giro(a) @ np.array([dx, 0, dz])
        if dy > .1 and y0 is not None: peca(sol, nome, (x + d[0], y0 - .04 + dy, z + d[2]), a + da)
        else: y0 = assenta(sol, nome, x + d[0], z + d[2], a + da) if y0 is None or dy <= .1 else y0
for x0, z0, a, n in ((9.5, -14.3, 0, 1), (-12.0 + 0, -14.3, 0, 1), (27.6, 11.9, 0.05, 2), (-32.6, 11.9, -.05, 2), (14.5, -37.0, 0, 4), (-24.5, -36.6, -.02, 4), (-6.2, 12.2, 0, 2), (1.6, 12.2, 0, 2)):
    c = B.cerca(n, rng); L = 2.5 * n; t = np.linspace(0, L, 6); sol.soma(c, (x0, float(np.min(chao(x0 + np.cos(a) * t, z0 - np.sin(a) * t))), z0), a)
# ---------- ocupação: tudo o que barra o corpo, em 25 cm
PX = 4; HX, HZ = 60, 46; GX, GZ = np.meshgrid(np.arange(-HX, HX, 1 / PX) + .5 / PX, np.arange(-HZ, HZ, 1 / PX) + .5 / PX); T = chao(GX, GZ); piso = T.copy(); obst = np.zeros(GX.shape, bool); topo = T.copy(); objid = np.zeros(GX.shape, np.int32)
def raster(cx, marca=True, soma=None):
    c, hh, Rm = cx; r = np.abs(Rm) @ hh; i0, i1 = [int(np.clip((q + HX) * PX, 0, GX.shape[1])) for q in (c[0] - r[0], c[0] + r[0] + .3)]; j0, j1 = [int(np.clip((q + HZ) * PX, 0, GX.shape[0])) for q in (c[2] - r[2], c[2] + r[2] + .3)]
    if i1 <= i0 or j1 <= j0: return
    s = np.s_[j0:j1, i0:i1]; X_, Z_ = GX[s] - c[0], GZ[s] - c[2]; eixo = np.abs(Rm[1]).argmax()
    if abs(Rm[1]).max() > .97: u = [k for k in range(3) if k != eixo]; m = (np.abs(X_ * Rm[0, u[0]] + Z_ * Rm[2, u[0]]) <= hh[u[0]] + .06) & (np.abs(X_ * Rm[0, u[1]] + Z_ * Rm[2, u[1]]) <= hh[u[1]] + .06); y0, y1 = c[1] - hh[eixo], c[1] + hh[eixo]
    else: m = np.ones(X_.shape, bool); y0, y1 = c[1] - r[1], c[1] + r[1]
    p = piso[s]; baixo = m & (y1 <= T[s] + .3) & (y1 > p - .02); p[baixo] = y1; o = m & (y1 > T[s] + .3) & (y0 < T[s] + 1.9); obst[s] |= o; tp = topo[s]; tp[m] = np.maximum(tp[m], y1)
for M in PRED + [sol]:
    for c in M.caixas: raster(c)
incl = np.degrees(np.arccos(np.clip(map_coordinates(nor[..., 1], [GZ + R.MZ, GX + R.MX], order=1), -1, 1)))
dc, _ = R.dist_caminho(GX, GZ); LIM = lambda x, z: (np.abs(x) < R.JX) & (z > R.JZ0) & (z < R.JZ1)
idx = lambda x, z: (np.clip(((np.asarray(z) + HZ) * PX).astype(int), 0, GX.shape[0] - 1), np.clip(((np.asarray(x) + HX) * PX).astype(int), 0, GX.shape[1] - 1))
# ---------- pedras: cobertura escrita, paredões nas encostas e enchimento por regra
ROCHAS = [f"rock_moss_set_01_{k}" for k in range(6)] + [f"rock_moss_set_02_{k}" for k in (3, 4, 6)]; pedras = Malha(); cascos = []; PEDR = []
def pedra(nome, x, z, ang, esc, afunda=.22, incl_=None, esmaga=1.0):
    fora_ = max(abs(x) - R.JX, R.JZ0 - z, z - R.JZ1 + 2)
    l = PED[("baixo_" if fora_ > 1.5 else "") + nome][0]; p = l[1].copy(); p[:, [0, 2]] -= (p[:, [0, 2]].max(0) + p[:, [0, 2]].min(0)) / 2; p[:, 1] -= p[:, 1].min(); G = giro(ang)
    if incl_ is not None: a, c = np.cos(incl_), np.sin(incl_); G = G @ np.array([[1, 0, 0], [0, a, -c], [0, c, a]])
    p = p * esc * [1, esmaga, 1] @ G.T; H = np.ptp(p[:, 1]); base = p[p[:, 1] < p[:, 1].min() + H * .35]; y = float(np.min(chao(x + base[:, 0], z + base[:, 2]))) - p[:, 1].min() - H * afunda
    q = p + [x, y, z]; ch = chao(q[:, 0], q[:, 2]); ao = np.clip(.42 + .58 * (q[:, 1] - ch) / .7, .42, 1); tm = rng.uniform(.88, 1.08); baixa = fora_ > 1.5; pedras.poe("rocha" if baixa else "pedra", q, l[2] @ G.T, np.stack([np.zeros(len(q)), ao], 1) if baixa else l[3], l[4], (0, 0, 0) if baixa else (tm, tm, tm), 0.0 if baixa else ao); PEDR.append((x, z, np.ptp(p[:, [0, 2]], 0).max() / 2))
    if abs(x) < HX - 1 and abs(z) < HZ - 1:
        v_ = q[ConvexHull(q[::2]).vertices * 2] if len(q) > 40 else q; cascos.append(v_.astype(np.float32)); vis = q[q[:, 1] > ch - .1]
        if len(vis) > 4 and np.ptp(vis[:, [0, 2]], 0).min() > .15:
            hu = ConvexHull(vis[:, [0, 2]], qhull_options="QJ"); e = hu.equations; j0, i0 = idx(vis[:, 0].min() - .5, vis[:, 2].min() - .5); j1, i1 = idx(vis[:, 0].max() + .5, vis[:, 2].max() + .5); s = np.s_[j0:j1 + 1, i0:i1 + 1]; m = np.all(e[:, 0, None, None] * GX[s] + e[:, 1, None, None] * GZ[s] + e[:, 2, None, None] <= .08, 0); obst[s] |= m; topo[s] = np.where(m, np.maximum(topo[s], q[:, 1].max() * .8 + topo[s] * .2), topo[s])
AUT = [(30.6, 8.2, 1.5), (34.6, -10.4, 1.35), (36.8, 15.4, 1.5), (26.6, -20.4, 1.5), (34.2, -26.6, 1.7), (15.4, -23.6, 1.3), (4.6, -23.2, 1.3), (28.8, -27.4, 1.3), (23.2, 27.2, 1.5), (9.6, 23.6, 1.35), (18.2, 20.6, 1.4), (9.2, 30.4, 1.6), (38.6, 21.6, 1.7), (44.8, 13.2, 1.6), (20.4, 15.4, 1.4), (9.4, 15.6, 1.25), (33.4, 27.4, 1.5), (3.2, 31.8, 1.5)]
for x, z, e in AUT:
    for s in (1, -1): pedra(ROCHAS[int(rng.integers(9))], s * x + rng.uniform(-.7, .7), z + rng.uniform(-.7, .7), rng.uniform(0, 6.28), e * rng.uniform(.92, 1.15))
gz, gx = np.gradient(gaussian_filter(h, 1.0)); dec = np.hypot(gx, gz); feitas = []
ys, xs = np.where((dec > .85) & (h > R.AGUA - .3)); ordem = rng.permutation(len(ys)); PAREDE = 0
for k in ordem:
    x, z = xs[k] - R.MX, ys[k] - R.MZ; dj = max(abs(x) - 57, R.JZ0 - z - 3, z - 60, 0)
    if dj > 20 or (len(feitas) and min((x - a) ** 2 + (z - b) ** 2 for a, b in feitas) < (3.9 if dj < 1 else 5.6) ** 2): continue
    if abs(x) < 54 and abs(z) < 38 and R.dist_caminho(np.array([x]), np.array([z]))[0][0] < 4.2: continue
    dx, dz = -gx[ys[k], xs[k]], -gz[ys[k], xs[k]]; feitas.append((x, z)); a = np.arctan2(dx, dz); escarpa = -23 < z < -12 and abs(x) < 50
    if rng.random() < .62: pedra("rock_face_01_0", x, z, a + rng.uniform(-.25, .25), (rng.uniform(.75, .95) if escarpa else rng.uniform(1.2, 2.1)), .16, -.12); PAREDE += 1
    else: pedra(ROCHAS[int(rng.integers(6))], x, z, rng.uniform(0, 6.28), rng.uniform(1.2, 1.7) if escarpa else rng.uniform(1.6, 2.8), .3)
    if len(feitas) > 210: break
for k in range(46):  # pedras do rio e da margem
    x = rng.uniform(-70, 70); z = 33 + rng.uniform(-3, 14)
    if -3.9 < chao(x, z) + 0 < -2.4 + 1 and not (abs(x) < 50 and z < 30.5): pedra(ROCHAS[int(rng.integers(9))], x, z, rng.uniform(0, 6.28), rng.uniform(.4, 1.3), .35)
for nome, x, z, a, e in (("dead_tree_trunk_02_0", 27.4, -34.2, .4, 1.25), ("dead_tree_trunk_02_0", -30.4, -32.8, -.7, 1.3), ("dead_tree_trunk_02_0", 33.0, 30.6, .2, 1.4), ("dead_tree_trunk_02_0", -24.0, 31.4, 2.9, 1.3), ("tree_stump_01_0", 36.4, -19.6, 0, 1.2), ("tree_stump_02_0", -37.6, -18.4, 1, 1.2), ("tree_stump_01_0", -35.0, 24.0, 2, 1.1), ("tree_stump_02_0", 40.0, 17.2, 2, 1.2), ("tree_stump_01_0", -20.2, -34.2, 1, 1.1)): pedra(nome, x, z, a, e, .14)
def anda(): return LIM(GX, GZ) & ~obst & (incl < 36) & (piso > R.AGUA - .75)
# regra da cobertura: nenhum ponto do caminho fica a mais de 7 m de algo que esconda alguém
extra = 0
for _ in range(60):
    alto = obst & (topo - T > .85); dcob = distance_transform_edt(~alto) / PX; pts = R.PT[::3]; d = dcob[idx(pts[:, 0], pts[:, 1])]; k = int(d.argmax())
    if d[k] < 6.2: break
    x, z = pts[k, 0], pts[k, 1]; a = rng.uniform(0, 6.28, 40); r = rng.uniform(2.6, 5.0, 40); cx, cz = x + np.cos(a) * r, z + np.sin(a) * r; j = idx(cx, cz); ok = (dc[j] > 2.5) & (incl[j] < 24) & (distance_transform_edt(~obst)[j] / PX > 1.9) & LIM(cx, cz)
    if not ok.any(): dcob[...] = 0; pts_ruim = (x, z); obst_alt = None; topo[idx([x], [z])] += 0; break
    q = int(np.argmax(ok)); extra += 1
    for s in (1, -1): pedra(ROCHAS[int(rng.integers(9))], s * cx[q], cz[q], rng.uniform(0, 6.28), rng.uniform(1.15, 1.4))
print("PEDRAS", len(PEDR), "paredes", PAREDE, "extra", extra, "cobertura max", round(float(d.max()), 1), "media", round(float(d.mean()), 1))
# ---------- mata
dobs = distance_transform_edt(~obst) / PX; pasto, _ = None, 0; mancha = R.ruido(np.random.default_rng(sem + 40), 17, oit=2); Pl = {}
def bota(n, x, y, z, ang, esc, cor=1.0): Pl.setdefault(n, []).append((x, y, z, ang, esc, cor))
def espalha(q, raio, x0, x1, z0, z1, filtro):
    X = rng.uniform(x0, x1, q); Zz = rng.uniform(z0, z1, q); ok = filtro(X, Zz); X, Zz = X[ok], Zz[ok]; cel = {}; r = []
    for x, z in zip(X, Zz):
        c = (int(x // raio), int(z // raio))
        if any((x - a) ** 2 + (z - b) ** 2 < raio * raio for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in cel.get((c[0] + i, c[1] + j), ())): continue
        cel.setdefault(c, []).append((x, z)); r.append((x, z))
    return np.array(r).reshape(-1, 2)
decl = lambda x, z: map_coordinates(nor[..., 1], [np.asarray(z) + R.MZ, np.asarray(x) + R.MX], order=1, mode="nearest"); mch = lambda x, z: map_coordinates(mancha, [np.asarray(z) + R.MZ, np.asarray(x) + R.MX], order=1, mode="nearest")
dentro = lambda x, z: (np.abs(x) < 53.5) & (np.abs(z) < 38.5)
def f_arv(x, z):
    d, _ = R.dist_caminho(x, z); j = idx(x, z); i = dentro(x, z); y = chao(x, z); pat = (np.abs(x) < 30) & (z > -14.5) & (z < 13)
    return (y > R.AGUA + .45) & (decl(x, z) > .70) & np.where(i, (d > 3.1) & (dobs[j] > 1.5) & ~pat & (np.hypot(np.abs(x) - 46.5, z + 3) > 9.5) & (mch(x, z) > -.25) & (rng.random(len(x)) < .55), True)
A1 = espalha(2600, 3.4, -94, 94, -78, 78, f_arv); troncos = []
for x, z in A1:
    i = bool(dentro(x, z)); k = int(rng.choice(4, p=[.34, .24, .14, .28])); e = rng.uniform(.72, 1.02) if i else rng.uniform(.8, 1.25); y = float(chao(x, z)); bota(f"arvore{k}", x, y - .12, z, rng.uniform(0, 6.28), e, rng.uniform(.82, 1.1))
    if abs(x) < 58 and abs(z) < 44: troncos.append((x, y, z, .26 * e))
for x, y, z, r in troncos: obst |= np.hypot(GX - x, GZ - z) < r + .05
dobs = distance_transform_edt(~obst) / PX; kt = cKDTree(A1)
def f_jov(x, z): d, _ = R.dist_caminho(x, z); j = idx(x, z); i = dentro(x, z); pat = (np.abs(x) < 28) & (z > -13.5) & (z < 11.5); return (chao(x, z) > R.AGUA + .4) & (decl(x, z) > .72) & np.where(i, (d > 3.0) & (dobs[j] > .9) & ~pat & (np.hypot(np.abs(x) - 46.5, z + 3) > 8.5), np.abs(x) < 80) & (kt.query(np.stack([x, z], 1))[0] > 1.6)
JV = espalha(700, 3.0, -80, 80, -62, 62, f_jov)
for x, z in JV: e = rng.uniform(.65, 1.15); bota(f"jovem{int(rng.random() < .5)}", x, float(chao(x, z)) - .06, z, rng.uniform(0, 6.28), e, rng.uniform(.85, 1.12))
pd = np.array([(a, b) for a, b, _ in PEDR]); kp = cKDTree(pd)
def f_arb(x, z): d, _ = R.dist_caminho(x, z); j = idx(x, z); pat = (np.abs(x) < 26.5) & (z > -13) & (z < 11); perto = np.minimum(kt.query(np.stack([x, z], 1))[0], kp.query(np.stack([x, z], 1))[0]); return (chao(x, z) > R.AGUA + .25) & (decl(x, z) > .76) & (d > 2.3) & (dobs[j] > .45) & (piso[j] - T[j] < .02) & ~pat & ((perto < 3.2) | (mch(x, z) > .25)) & (np.hypot(np.abs(x) - 46.5, z + 3) > 6)
for x, z in espalha(2600, 1.9, -62, 62, -46, 34, f_arb):
    n = ("samambaia", "arbusto0", "arbusto1")[int(rng.choice(3, p=[.62, .16, .22]))]; bota(n, x, float(chao(x, z)) - .04, z, rng.uniform(0, 6.28), rng.uniform(.75, 1.3), rng.uniform(.8, 1.12))
def f_mato(x, z): d, _ = R.dist_caminho(x, z); j = idx(x, z); pat = 1 - (np.abs(x) < 25.5) * (z > -13.2) * (z < 11.2); g = np.clip((d - 1.5) / 1.6, 0, 1) * (.18 + .82 * pat) * (1 - .75 * (np.hypot(np.abs(x) - 46.5, z + 3) < 6)) * np.clip(.75 + mch(x, z) * 1.1, .25, 1); return (chao(x, z) > R.AGUA + .12) & (decl(x, z) > .74) & (dobs[j] > .1) & (piso[j] - T[j] < .02) & (rng.random(len(x)) < g)
q = 23000; gx_, gz_ = rng.uniform(-60, 60, q * 2), rng.uniform(-44, 33, q * 2); ok = f_mato(gx_, gz_); GR = np.stack([gx_[ok], gz_[ok]], 1)
for x, z in GR: r_ = rng.random(); m_ = float(mch(np.array([x]), np.array([z]))[0]); n = "flor" if r_ > .985 else ("mato2" if r_ > .84 else ("mato1" if r_ > .42 + m_ * .3 else "mato0")); bota(n, x, float(chao(x, z)) - .02, z, rng.uniform(0, 6.28), rng.uniform(.75, 1.3), rng.uniform(.78, 1.12))
print("PLANTAS", {k: len(v) for k, v in Pl.items()})
# ---------- cor do terreno, oclusão e sombra assada
ax = np.abs(R.X); d1 = Z["d"]; g_, m_, f_ = Z["g"], Z["m"], Z["f"]; ped = S(R.AGUA + .75, R.AGUA + .1, h + .25 * f_); cam = (1 - S(1.3, 2.9, d1 + .7 * f_)) * (1 - ped); pt_ = (1 - S(24.5, 28.5, ax + 1.5 * m_)) * S(-15.2, -13.2, R.Z + m_) * (1 - S(11, 13.2, R.Z + m_)); pt_ = np.maximum(pt_, (1 - S(5.5, 9.5, np.hypot(ax - 46.5, R.Z + 3) + m_)) * .9); perto_a = np.exp(-cKDTree(A1).query(np.stack([R.X.ravel(), R.Z.ravel()], 1))[0].reshape(h.shape) / 2.2)
flo = np.clip(perto_a * 1.1 + .35 * m_ - .1, 0, 1); rel = np.clip(1 - np.maximum.reduce([ped, cam, pt_]), 0, 1); w = np.stack([rel * (1 - flo), rel * flo, cam * (1 - pt_), ped], 2); yard = pt_ * (1 - ped) * (1 - .55 * cam); w[..., 2] = np.maximum(w[..., 2], .55 * cam * pt_)
ao1 = R.oclusao(h); MP = 4; mx, mz = np.meshgrid((np.arange(2 * R.MX * MP) + .5) / MP - R.MX, (np.arange(2 * R.MZ * MP) + .5) / MP - R.MZ); hm = map_coordinates(h, [mz + R.MZ, mx + R.MX], order=1, mode="nearest"); tp = np.zeros(mx.shape, np.float32); ob = np.zeros(mx.shape, np.float32)
j0, i0 = int((R.MZ - HZ) * MP), int((R.MX - HX) * MP); s_ = np.s_[j0:j0 + GX.shape[0], i0:i0 + GX.shape[1]]; tp[s_] = np.maximum(topo - T, 0); ob[s_] = obst; ao = map_coordinates(ao1, [mz + R.MZ, mx + R.MX], order=1, mode="nearest") * (1 - .62 * np.maximum(gaussian_filter(ob, 1.6), .75 * gaussian_filter((tp > 1.9).astype(np.float32), 2.5)))
copa = np.zeros(mx.shape, np.float32); cb = np.zeros(mx.shape, np.float32)
RC = {"arvore0": (2.3, 6, 18), "arvore1": (2.1, 4.5, 13.5), "arvore2": (1.7, 5, 14), "arvore3": (2.6, 6.5, 19), "jovem0": (1.3, .3, 5), "jovem1": (.9, .3, 3.2)}
for n, l in Pl.items():
    if n in RC:
        r, b0, b1 = RC[n]
        for x, y, z, a, e, c in l:
            i, j = int((x + R.MX) * MP), int((z + R.MZ) * MP); q = int(r * e * MP) + 1; sl = np.s_[max(0, j - q):j + q + 1, max(0, i - q):i + q + 1]; k = np.hypot(mx[sl] - x, mz[sl] - z) < r * e * (.8 + .35 * rng.random(mx[sl].shape)); copa[sl] = np.where(k, np.maximum(copa[sl], b1 * e), copa[sl]); cb[sl] = np.where(k, b0 * e, cb[sl])
ao *= 1 - .30 * gaussian_filter((copa > 0).astype(np.float32), 5); SOL = np.array([-.52, 0, .854]); EL = np.radians(29); luz = np.ones(mx.shape, np.float32); solido = hm + tp
for t in np.concatenate([np.arange(.35, 6, .35), np.arange(6, 46, .8)]):
    c = [(mz + SOL[2] * t + R.MZ) * MP - .5, (mx + SOL[0] * t + R.MX) * MP - .5]; y = hm + .05 + t * np.tan(EL); luz = np.minimum(luz, 1 - np.clip((map_coordinates(solido, c, order=1, mode="nearest") - y) / .25, 0, 1))
    k = map_coordinates(copa, c, order=0, mode="constant"); b = map_coordinates(cb, c, order=0, mode="constant"); hb = map_coordinates(hm, c, order=1, mode="nearest"); luz = np.where((k > 0) & (y > hb + b) & (y < hb + k), np.minimum(luz, .25 + 0 * k), luz)
luz = gaussian_filter(luz, 1.1); mac = zoom(R.ruido(np.random.default_rng(sem + 9), 9, oit=3), (mx.shape[0] / h.shape[0], mx.shape[1] / h.shape[1]), order=1)[:mx.shape[0], :mx.shape[1]] * .5 + .5
from PIL import Image
masc = (np.dstack([ao.clip(0, 1), luz.clip(0, 1), mac.clip(0, 1)]) * 255).astype(np.uint8); yy, xx = np.mgrid[0:256, 0:256] / 256 * 2 * np.pi; ro = np.random.default_rng(3); ag = np.zeros((256, 256)); 
for _ in range(70): kx, ky = ro.integers(-14, 15, 2); ag += np.sin(kx * xx + ky * yy + ro.uniform(0, 6.28)) / (3 + np.hypot(kx, ky)) ** 1.15
gy_, gx2 = np.gradient(np.pad(ag, 1, "wrap")); g3 = np.dstack([-gx2[1:-1, 1:-1], gy_[1:-1, 1:-1], np.full(ag.shape, .16)]); g3 /= np.linalg.norm(g3, axis=2, keepdims=True); Image.fromarray(((g3 * .5 + .5) * 255).astype(np.uint8)).save(f"{trab}/onda.png")
Image.fromarray(masc).save(f"{trab}/mascara_{sem}.png")
# ---------- rotas: pontos com folga, ligados quando o corpo passa em linha reta
and_ = anda(); lb, nq = label(and_); prin = np.bincount(lb.ravel())[1:].argmax() + 1; and_ = lb == prin; folga = distance_transform_edt(and_) / PX; cand = [(x, z) for x, z in R.PT[::9, :2]] + [(x + rng.uniform(-1, 1), z + rng.uniform(-1, 1)) for x in np.arange(-52, 53, 5.2) for z in np.arange(-36, 35, 5.2)] + [(s * 46.5, -3 + d) for s in (1, -1) for d in (0, 4, -4)] + [(0, -4.4), (-4.3, -5.2), (4.6, -2.6), (0, -32.6), (0, 20.6), (19.4, -8.4), (-19.4, -8.4), (15.0, -8.4), (-15.0, -8.4), (23.8, -8.4), (-23.8, -8.4), (-3.4, .6), (-4.6, 2.6), (2.0, -30.4), (-2.0, -34.8)]
PTS = []
for x, z in cand:
    j0, i0 = idx(x, z); s_ = np.s_[max(0, j0 - 5):j0 + 6, max(0, i0 - 5):i0 + 6]; f_l = folga[s_]
    if f_l.max() < .62: continue
    a, b = np.unravel_index(f_l.argmax(), f_l.shape) if folga[j0, i0] < .9 else (j0 - s_[0].start, i0 - s_[1].start); x, z = GX[s_][a, b], GZ[s_][a, b]
    if all((x - p[0]) ** 2 + (z - p[1]) ** 2 > 2.4 ** 2 for p in PTS): PTS.append((x, z))
PTS = np.array(PTS); yp = piso[idx(PTS[:, 0], PTS[:, 1])]; LIG = []; kd = cKDTree(PTS)
def passa(a, b, f=.55):
    n = int(np.linalg.norm(b - a) * 6) + 2; t = np.linspace(0, 1, n)[:, None]; q = a + (b - a) * t; j = idx(q[:, 0], q[:, 1]); y = piso[j]; return folga[j].min() >= f and np.abs(np.diff(y)).max() < .28
for i, p in enumerate(PTS):
    n = 0
    for k in sorted(kd.query_ball_point(p, 13.0), key=lambda k: np.hypot(*(PTS[k] - p))):
        if k != i and passa(p, PTS[k]):
            if (min(i, k), max(i, k)) not in LIG: LIG.append((min(i, k), max(i, k)))
            n += 1
            if n >= 7: break
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components, dijkstra
Lg = np.array(LIG); gr = coo_matrix((np.linalg.norm(PTS[Lg[:, 0]] - PTS[Lg[:, 1]], axis=1), (Lg[:, 0], Lg[:, 1])), (len(PTS),) * 2); nc, lc = connected_components(gr, False); fica = lc == np.bincount(lc).argmax(); novo = np.cumsum(fica) - 1; Lg = np.array([(novo[a], novo[b]) for a, b in Lg if fica[a] and fica[b]]); PTS, yp = PTS[fica], yp[fica]
# justiça: distância de cada base ao centro e linhas de visão
gr = coo_matrix((np.linalg.norm(PTS[Lg[:, 0]] - PTS[Lg[:, 1]], axis=1), (Lg[:, 0], Lg[:, 1])), (len(PTS),) * 2); kd = cKDTree(PTS); b = [kd.query([s * 46.5, -3])[1] for s in (-1, 1)]; D = dijkstra(gr, False, b); ce = [kd.query(p)[1] for p in ((0, 5.5), (0, -26), (0, 27))]; print("ROTA", len(PTS), "pontos", len(Lg), "ligações; soltos", int((~fica).sum()), "base->meio oeste/leste", D[:, ce].round(1).tolist(), "base a base", round(float(D[0, b[1]]), 1))
def ve(a, c):
    n = int(np.linalg.norm(c - a) * 3); t = np.linspace(0, 1, n)[:, None]; q = a + (c - a) * t; j = idx(q[:, 0], q[:, 1]); y0, y1 = piso[idx(*a)] + 1.6, piso[idx(*c)] + 1.2; return not (np.maximum(topo[j] * obst[j] + T[j] * ~obst[j], T[j]) > y0 + (y1 - y0) * t[:, 0]).any()
par = [(i, k) for i in range(len(PTS)) for k in range(i + 1, len(PTS)) if np.hypot(*(PTS[i] - PTS[k])) > 10]; am = [par[q] for q in rng.choice(len(par), 6000, replace=False)]; vv = [np.hypot(*(PTS[i] - PTS[k])) for i, k in am if ve(PTS[i], PTS[k])]; print("VISAO pares que se veem %.0f%%; dist p50/p95/max %s; acima de 45 m: %.2f%% dos pares" % (100 * len(vv) / 6000, np.percentile(vv, [50, 95, 100]).round(0), 100 * sum(np.array(vv) > 45) / 6000))
# ---------- grava
sai = {"alturas": h, "nx": 2 * R.MX + 1, "nz": 2 * R.MZ + 1, "pontos": np.stack([PTS[:, 0], yp, PTS[:, 1]], 1), "ligas": Lg, "agua": R.AGUA}
# terreno em blocos de 32 m com saia
bl, bl2 = 48, 40; q = 0
for bz in range(0, 2 * R.MZ, bl2):
    for bx in range(0, 2 * R.MX, bl):
        sl = np.s_[bz:bz + bl2 + 1, bx:bx + bl + 1]; k = np.arange((bl + 1) * (bl2 + 1)).reshape(bl2 + 1, bl + 1); p = np.stack([R.X[sl], h[sl], R.Z[sl]], 2).reshape(-1, 3); nn = nor[sl].reshape(-1, 3); a, b_, c, d = k[:-1, :-1], k[:-1, 1:], k[1:, :-1], k[1:, 1:]; i = np.concatenate([np.stack([a, b_, d], 2).reshape(-1, 3), np.stack([a, d, c], 2).reshape(-1, 3)])
        cor = w[sl].reshape(-1, 4).clip(0, 1); uv = np.stack([yard[sl].ravel(), ao1[sl].ravel()], 1); P_, N_, C_, U_, I_ = [p], [nn], [cor], [uv], [i]; base = k.size
        for e in (k[0], k[-1][::-1], k[:, 0][::-1], k[:, -1]): t = p[e] - [0, 1.2, 0]; P_.append(t); N_.append(nn[e]); C_.append(cor[e]); U_.append(uv[e]); n1 = len(e); a = np.arange(n1 - 1); I_.append(np.concatenate([np.stack([e[:-1], base + a + 1, e[1:]], 1), np.stack([e[:-1], base + a, base + a + 1], 1)])); base += n1
        sai.update({f"terra{q}|p": np.vstack(P_), f"terra{q}|n": np.vstack(N_), f"terra{q}|c": np.vstack(C_), f"terra{q}|uv": np.vstack(U_), f"terra{q}|i": np.vstack(I_)}); q += 1
sai["blocos"] = q
# serra ao redor: da borda da grade para fora
bx = np.concatenate([np.arange(-R.MX, R.MX, 4), np.full(R.MZ // 2, R.MX), np.arange(R.MX, -R.MX, -4), np.full(R.MZ // 2, -R.MX)]).astype(float); bz = np.concatenate([np.full(R.MX // 2, -R.MZ), np.arange(-R.MZ, R.MZ, 4), np.full(R.MX // 2, R.MZ), np.arange(R.MZ, -R.MZ, -4)]).astype(float); fa = [1, 1.09, 1.22, 1.42, 1.7, 2.1, 2.7, 3.5, 4.6]; nn_ = len(bx); rr = np.random.default_rng(sem + 77); gr_ = R.ruido(rr, 6, (len(fa), nn_ + 40), 2) ; per = np.concatenate([gr_[:, :nn_ - 20], np.stack([gr_[:, nn_ - 20 + k] * (1 - k / 20) + gr_[:, k] * k / 20 for k in range(20)], 1)], 1); P_ = []
hb = chao(bx, bz); an = np.arctan2(bz, bx)
for r, f in enumerate(fa): t = r / (len(fa) - 1); alvo = 9 + 46 * np.sin(t * np.pi * .62) * (.75 + .25 * np.sin(an * 3 + sem)) * (1 - .45 * np.exp(-((an - np.arctan2(SOL[2], SOL[0])) / .5) ** 2)); y = hb * (1 - S(0, .3, t)) + (alvo + per[r] * (4 + 17 * t)) * S(0, .3, t); P_.append(np.stack([bx * f, y - (3 if r == 0 else 0) * 0, bz * f], 1))
P_ = np.array(P_); k = np.arange(len(fa) * nn_).reshape(len(fa), nn_); kn = np.roll(k, -1, 1); i = np.concatenate([np.stack([k[:-1], k[1:], kn[1:]], 2).reshape(-1, 3), np.stack([k[:-1], kn[1:], kn[:-1]], 2).reshape(-1, 3)]); p = P_.reshape(-1, 3); fn = np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]); 
if fn[:, 1].mean() < 0: i = i[:, ::-1]; fn = -fn
no = np.zeros_like(p); [np.add.at(no, i[:, c], fn) for c in range(3)]; no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-9; i = i[:, ::-1]
flc = np.stack([np.clip(.35 + per.ravel() * .5, 0, 1), np.clip(.65 - per.ravel() * .5, 0, 1), np.zeros(len(p)), np.zeros(len(p))], 1); sai.update({"serra|p": p, "serra|n": no, "serra|uv": np.stack([np.zeros(len(p)), np.ones(len(p))], 1), "serra|c": flc, "serra|i": i})
# mata da serra, só impostor
def na_serra(t, r): a = P_[r, t]; b = P_[r + 1, t]; c = P_[r, (t + 1) % nn_]; u, w_ = rng.random(2); return a + (b - a) * u + (c - a) * w_ * (1 if True else 0)
for r, n in ((0, 230), (1, 260), (2, 260), (3, 220), (4, 160)):
    for _ in range(n): x, y, z = na_serra(int(rng.integers(nn_)), r); bota(f"longe{int(rng.choice([0, 1, 3]))}", x, y - .5, z, rng.uniform(0, 6.28), rng.uniform(.9, 1.35), rng.uniform(.8, 1.05))
# água: grade de 2 m com fundura e margem no vértice
ax_ = np.arange(-R.MX, R.MX + 1, 2.0); az_ = np.arange(14, R.MZ - 6, 1.5); wx, wz = np.meshgrid(ax_, az_); f = R.AGUA - chao(wx, wz); molha = f > -.25; dm = distance_transform_edt(f > 0) * 1.6; k = np.arange(wx.size).reshape(wx.shape); q4 = molha[:-1, :-1] | molha[1:, 1:] | molha[1:, :-1] | molha[:-1, 1:]; a, b_, c, d = (z_[q4] for z_ in (k[:-1, :-1], k[:-1, 1:], k[1:, :-1], k[1:, 1:])); i = np.concatenate([np.stack([a, b_, d], 1), np.stack([a, d, c], 1)]); p = np.stack([wx, np.full_like(wx, R.AGUA), wz], 2).reshape(-1, 3); u, inv = np.unique(i, return_inverse=True)
sai.update({"agua|p": p[u], "agua|n": np.tile([0, 1., 0], (len(u), 1)), "agua|uv": p[u][:, [0, 2]], "agua|c": np.stack([np.clip(f / 2, 0, 1).ravel(), np.clip(dm / 6, 0, 1).ravel(), np.zeros(wx.size), np.ones(wx.size)], 1)[u], "agua|i": inv.reshape(-1, 3)})
# junta por quadra e material; ondas de luz das luminárias assadas no vértice dos prédios
def assa(M):
    for k, l in M.m.items():
        if k.split("#")[0] != "obra" or not M.luzes: continue
        for e in l:
            for q_, f_ in M.luzes: d_ = q_ - e[0]; r_ = np.linalg.norm(d_, axis=1); e[3][:, 1] += f_ * np.clip((d_ * e[1]).sum(1) / (r_ + 1e-6), 0, 1) * np.clip(1 - r_ / 6.5, 0, 1) ** 2 / (1 + .15 * r_ * r_)
NOM, FEITO = [], {}
def quadra(l, tag, cx, cz):
    for p, n, uv, u2, c, i in l:
        ce_ = p[i].mean(1); q_ = np.floor((ce_[:, 0] + 200) / cx).astype(int) * 100 + np.floor((ce_[:, 2] + 200) / cz).astype(int)
        q_[:] = np.bincount(q_ - q_.min()).argmax() + q_.min()   # peça inteira numa quadra só
        FEITO.setdefault((tag, int(q_[0])), []).append((p, n, uv, u2, c, i))
for M in PRED: assa(M)
for M in PRED:
    for k, l in M.m.items():
        nome = f"{M.nome}{PRED.index(M)}"
        if k == "obra" and M.nome in ("laboratorio", "galpao", "bunker", "bomba", "torre"): FEITO.setdefault((k + "@" + nome, 0), []).extend(l)
        elif k.endswith("#dentro"): FEITO.setdefault((k + "@" + nome, 0), []).extend(l)
        else: quadra(l, k, *((400, 400) if k in ("luz", "vidro", "tela") else (62, 90)))
for k, l in sol.m.items(): quadra(l, k, *((400, 400) if k in ("luz", "vidro", "tela") else (62, 90) if k in ("obra", "rocha") else (62, 60)))
for k, l in pedras.m.items(): quadra(l, k, *((48, 44) if k == "pedra" else (64, 60)))
for (t, q_), l in FEITO.items():
    b = np.cumsum([0] + [len(x[0]) for x in l]); n = f"m{len(NOM)}"; NOM.append([n, t]); sai.update({f"{n}|{a}": np.concatenate([x[j] for x in l]).astype(np.float32) for j, a in enumerate(("p", "n", "uv", "u2", "c"))}); sai[f"{n}|i"] = np.concatenate([x[5] + b[j] for j, x in enumerate(l)])
sai["malhas"] = NOM; cx = [c for M in PRED + [sol] for c in M.caixas]
sai["caixas"] = np.array([np.concatenate([c, h_, r.ravel()]) for c, h_, r in cx], np.float32); sai["oclusores"] = np.array([np.concatenate([c, h_, r.ravel()]) for M in PRED for c, h_, r in M.oclusores] + [np.concatenate([[x, 1.5 + float(chao(x, z)), z], [1.4, 1.4, 2.9], giro(a).ravel()]) for x, z, a, k in LUG if k.startswith("cont")], np.float32)
sai["cascos"] = np.vstack(cascos); sai["cascos_n"] = np.array([len(c) for c in cascos]); sai["troncos"] = np.array(troncos, np.float32)
LONGE = json.load(open(trab + "/longe.json")); LG = [LONGE[k] for k in ("fir_tree_01_0", "fir_tree_01_1", "fir_tree_01_2", "pine_tree_01_0")]; MM = []; IMP = []
def blocos(l, lado):
    q = np.floor((l[:, 0] + 200) / lado).astype(int) * 1000 + np.floor((l[:, 2] + 200) / lado).astype(int); return [l[q == u] for u in np.unique(q)]
def buffer(l, custom=None):
    c, s_, e = np.cos(l[:, 3]), np.sin(l[:, 3]), l[:, 4]; z0 = np.zeros(len(l)); k = l[:, 5]; q = np.random.default_rng(len(l)).uniform(-.05, .05, len(l)); return np.stack([c * e, z0, s_ * e, l[:, 0], z0, e, z0, l[:, 1], -s_ * e, z0, c * e, l[:, 2], k * (1 + q), k, k * (1 - q), np.ones(len(l))] + ([custom[:, a] for a in range(4)] if custom is not None else []), 1).astype(np.float32)
def grupo(malha, tipo, l, lado, custom=None):
    for b_ in blocos(np.concatenate([l, custom], 1) if custom is not None else l, lado): n = f"mm{len(MM)}"; MM.append([malha, tipo, n]); sai[n] = buffer(b_[:, :6], b_[:, 6:] if custom is not None else None).ravel()
for k, l in Pl.items():
    l = np.array(l, float)
    if k.startswith(("arvore", "longe")): r_ = int(k[-1]); IMP.append(np.concatenate([l, np.repeat([[r_, LG[r_][0], LG[r_][1], 0]], len(l), 0)], 1))
    if k.startswith("longe"): continue
    if k.startswith(("arvore", "jovem")):
        d_ = np.maximum(np.maximum(np.abs(l[:, 0]) - 56, 0), np.maximum(np.abs(l[:, 2]) - 40, 0)); grupo(k + "_0", k[:-1] + "0", l[d_ < 12], 34); grupo(k + "_1", k[:-1] + "1", l[d_ < 40], 46)
    else: grupo(k, "mato" if k.startswith(("mato", "flor")) else "arbusto", l, 30 if k.startswith(("mato", "flor")) else 90)
IMP = np.concatenate(IMP); grupo("longe", "longe", IMP[:, :6], 5000, IMP[:, 6:]); sai["mm"] = MM; print("MULTIMALHAS", len(MM), "impostores", len(IMP)); sai["bases"] = [[-46.5, float(chao(-46.5, -3)), -3], [46.5, float(chao(46.5, -3)), -3]]; sai["luzes"] = [[*map(float, q_)] for M in PRED for q_, f_ in M.luzes]
grava(f"{trab}/mapa_{sem}", sai); json.dump([[x, z, a, k] for x, z, a, k in LUG], open(f"{trab}/lugares_{sem}.json", "w"))
tri = {}; [tri.__setitem__(t.split("@")[0], tri.get(t.split("@")[0], 0) + len(sai[n + "|i"])) for n, t in NOM]; print("MALHAS", len(NOM), tri, "caixas", len(cx), "cascos", len(cascos), "troncos", len(troncos))
cor = np.where(obst[..., None], [40, 40, 40], np.where(and_[..., None], [120, 170, 90], [150, 90, 80])); cor = np.where((T < R.AGUA)[..., None], cor * .5 + [20, 60, 110], cor); im = Image.fromarray(cor.astype(np.uint8)).resize((1440, 1104)); from PIL import ImageDraw; dr = ImageDraw.Draw(im); q_ = lambda x, z: ((x + HX) * 12, (z + HZ) * 12)
for a, b in Lg: dr.line([q_(*PTS[a]), q_(*PTS[b])], fill=(250, 240, 120))
for x, z in PTS: a, b = q_(x, z); dr.ellipse([a - 3, b - 3, a + 3, b + 3], fill=(255, 60, 60))
im.save(f"{trab}/planta_{sem}.jpg")

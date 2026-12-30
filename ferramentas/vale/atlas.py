# atlas.py <bruto> <recursos/vale> <trabalho>: três atlas (kit, pedra, folha), impostores e as malhas das plantas.
import sys, os, json, glob, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from texturas import imp
from malha import Malha
bruto, sai, trab = sys.argv[1:]; os.makedirs(trab, exist_ok=True); P = bruto + "/pecas/"
lum = lambda a: (a @ np.array([.3, .59, .11]))[..., None]
def estante(tam, L, u=128):
    # empacota do maior para o menor na primeira vaga livre de uma grade de 128
    n = L // u; oc = np.zeros((n * 4, n), bool); pos = {}; alt = 0
    for k, (w, h) in sorted(tam.items(), key=lambda t: (-t[1][1] * t[1][0], -t[1][1], t[0])):
        a, b = h // u, w // u; y, x = next((y, x) for y in range(0, n * 4 - a + 1) for x in range(0, n - b + 1) if not oc[y:y + a, x:x + b].any()); oc[y:y + a, x:x + b] = True; pos[k] = (x * u, y * u); alt = max(alt, (y + a) * u)
    return pos, alt
def opaco(nome, lista, L, H, grade):
    tam = {n: (l, l) for n, l in lista.items()}; pos, alt = estante(tam, L); assert alt <= H, (nome, alt); C, N, O = (np.zeros((H, L, 3), np.float32) for _ in range(3)); N[:] = (.5, .5, 1); r = {}
    for n, l in lista.items():
        a = lambda t: np.asarray(Image.open(f"{P}{n}_{t}.jpg").convert("RGB").resize((l, l), Image.LANCZOS)).astype(np.float32) / 255
        c, no, o, ao = a("cor"), a("nor"), a("orm"), a("ao")[..., :1]; x, y = pos[n]; vazio = np.asarray(Image.open(f"{P}{n}_nor.jpg").convert("L").resize((l, l))) < 24
        if vazio.any(): _, (iy, ix) = distance_transform_edt(vazio, return_indices=True); c, no, o, ao = c[iy, ix], no[iy, ix], o[iy, ix], ao[iy, ix]
        C[y:y + l, x:x + l] = grade(n, c); N[y:y + l, x:x + l] = no; O[y:y + l, x:x + l] = np.dstack([ao[..., 0], o[..., 1], o[..., 2]]); d = np.load(f"{P}{n}.npz"); uv = (d["uv"] * l * .996 + l * .002 + [x, y]) / [L, H]; r[n] = (d["p"], d["n"], uv.astype(np.float32), d["i"])
    for t, im, q, k in (("cor", C, 90, 1), ("nor", N, 90, 1), ("orm", O, 88, 2)): Image.fromarray((im.clip(0, 1) * 255).astype(np.uint8)).resize((L // k, H // k), Image.LANCZOS).save(f"{sai}/{nome}_{t}.jpg", quality=q, subsampling=0); imp(f"{nome}_{t}.jpg")
    for n, v in r.items(): np.savez_compressed(f"{trab}/{nome}__{n}.npz", p=v[0], n=v[1], uv=v[2], i=v[3])
    print("ATLAS", nome, len(lista), "ocupa", alt, "de", H)
g, m = 256, 512
KIT = {"covered_car_0": 1024, "concrete_road_barrier_0": m, "concrete_road_barrier_02_0": m, "portable_generator_0": m, "old_military_compressor_0": m, "industrial_storage_cart_0": g, "Barrel_01_0": g, "Barrel_02_0": g, "barrel_03_0": g, "wooden_crate_01_0": g, "wooden_crate_02_0": g, "wooden_military_crate_0": g,
    "old_military_crate_0": g, "old_military_crate_1": g, "utility_box_01_0": g, "utility_box_02_0": g, "exterior_aircon_unit_0": g, "exterior_aircon_unit_1": g, "metal_jerrycan_green_0": g, "worn_metal_rack_0": g, "metal_office_desk_0": g, "metal_tool_chest_0": g, "vintage_radio_transceiver_0": g, "tool_cart_0": g,
    "old_tyre_0": g, "power_box_01_0": g // 2, "korean_fire_extinguisher_01_0": g // 2, "steel_frame_shelves_01_0": g // 2, "propane_tank_0": g // 2, "metal_jerrycan_0": g // 2, "cement_bag_0": g // 2, "metal_trash_can_0": g // 2}
opaco("kit", KIT, 2048, 2048, lambda n, c: c * (.8 if "wood" in n else .92))
PEDRA = {f"rock_moss_set_01_{k}": m for k in range(6)} | {f"rock_moss_set_02_{k}": m for k in (3, 4, 6)} | {"rock_face_01_0": 1024, "dead_tree_trunk_02_0": m, "tree_stump_01_0": m, "tree_stump_02_0": m}
def cinza(n, c):
    y = lum(c); s = .55 if "rock" in n else .7; c = y + (c - y) * s; return c * (.36 / max(.2, float(y[y > .08].mean())) if "rock" in n else .8) * np.array([1.0, .985, .95])
opaco("pedra", PEDRA, 2048, 2048, cinza)
# --- folhagem com recorte
def foto(cor, nor, fura=False):
    c = np.asarray(Image.open(cor).convert("RGBA")).astype(np.float32) / 255; n = np.asarray(Image.open(nor).convert("RGB")).astype(np.float32) / 255; a = c[..., 3]
    if fura: a = a * np.clip((c[..., :3].max(2) - .035) / .05, 0, 1)
    if "capturas" in nor:
        v = n * 2 - 1; ok = a > .5
        if v[..., 2][ok].mean() < 0: v[..., 2] *= -1
        v = v * np.where(v[..., 2:] < 0, -1, 1); n = v * .5 + .5
    return np.dstack([c[..., :3], a]), n
def encaixa(c, n, w, h):
    c = np.dstack([c[..., :3] * c[..., 3:], c[..., 3]]); im = np.dstack([np.asarray(Image.fromarray(c[..., k]).resize((w, h), Image.BOX if w < c.shape[1] else Image.BILINEAR)) for k in range(4)]); a = im[..., 3:]; im[..., :3] /= np.maximum(a, 1e-3)
    no = np.dstack([np.asarray(Image.fromarray((n[..., k] * np.maximum(c[..., 3], 1e-3))).resize((w, h), Image.BOX if w < c.shape[1] else Image.BILINEAR)) for k in range(3)]) / np.maximum(a, 1e-3); vazio = a[..., 0] < .12
    if vazio.any() and not vazio.all(): _, (iy, ix) = distance_transform_edt(vazio, return_indices=True); im[..., :3] = im[iy, ix, :3]; no = no[iy, ix]
    return im, no
J = {t: json.load(open(f"{bruto}/galhos/{t}_tree_01.json")) for t in ("fir", "pine")}; itens = {}; mundo = {}
for t, qs in (("fir", (1, 2, 7, 9, 10, 11, 14, 16)), ("pine", (0, 2, 6, 8, 9, 10))):
    for q in qs: itens[f"{t}{q}"] = (*foto(f"{bruto}/galhos/{t}_tree_01_{q}_cor.png", f"{bruto}/galhos/{t}_tree_01_{q}_nor.png"), 512, 256); mundo[f"{t}{q}"] = next(z for z in J[t]["quadros"] if z["n"] == q)
cp = lambda n, v="a0": (f"{bruto}/capturas/{n}_{v}_cor.png", f"{bruto}/capturas/{n}_{v}_nor.png")
for n, a, v, f, w, h in (("mato0", "grass_medium_01_0", "a0", 1, 512, 256), ("mato1", "grass_medium_01_1", "a0", 1, 512, 256), ("mato2", "grass_medium_02_4", "a0", 1, 256, 256), ("mato3", "grass_medium_01_4", "a0", 1, 256, 256), ("arbusto0", "searsia_lucida_0", "a0", 1, 512, 512), ("arbusto1", "searsia_lucida_3", "a0", 1, 512, 512),
    ("samam_l", "fern_02_1", "a0", 0, 512, 256), ("samam_c", "fern_02_1", "cima", 0, 512, 512), ("flor", "flower_heliophila_1", "a0", 1, 256, 256), ("ramo", "shrub_02_2", "a0", 0, 512, 512), ("ramo_c", "searsia_lucida_0", "cima", 1, 512, 512)): itens[n] = (*foto(*cp(a, v), bool(f)), w, h)
casca = np.asarray(Image.open(f"{bruto}/texturas/pine_bark_cor.jpg").convert("RGB").resize((256, 1024), Image.LANCZOS)).astype(np.float32) / 255; cn = np.asarray(Image.open(f"{bruto}/texturas/pine_bark_nor.jpg").convert("RGB").resize((256, 1024), Image.LANCZOS)).astype(np.float32) / 255
casca = lum(casca) + (casca - lum(casca)) * .55; itens["casca"] = (np.dstack([casca * .85, np.ones(casca.shape[:2], np.float32)]), cn, 256, 1024)
L = 2048; borda = 6; pos, alt = estante({k: (v[2], v[3]) for k, v in itens.items()}, L); H = 2048; assert alt <= H, alt; C = np.zeros((H, L, 4), np.float32); N = np.zeros((H, L, 3), np.float32); N[:] = (.5, .5, 1); UV = {}
tom = {"fir": (.50, .62, .44), "pine": (.62, .78, .56), "mato": (.95, .98, .72), "arbusto": (.50, .56, .42), "samam": (.62, .68, .52), "flor": (.9, .9, .85), "ramo": (.5, .56, .42)}
for k, (c, n, w, h) in itens.items():
    b = 0 if k == "casca" else borda; im, no = encaixa(c, n, w - 2 * b, h - 2 * b); x, y = pos[k]; f = next((np.array(v) for p, v in tom.items() if k.startswith(p)), np.ones(3)); y0 = lum(im[..., :3]); im[..., :3] = (y0 + (im[..., :3] - y0) * .9) * f * 1.25
    C[y + b:y + h - b, x + b:x + w - b] = im; N[y + b:y + h - b, x + b:x + w - b] = no; UV[k] = ((x + b) / L, (y + b) / H, (w - 2 * b) / L, (h - 2 * b) / H)
vz = C[..., 3] < .02; _, (iy, ix) = distance_transform_edt(vz, return_indices=True); C[..., :3] = C[iy, ix, :3]; N = N[iy, ix]
Image.fromarray((C.clip(0, 1) * 255).astype(np.uint8)).save(f"{sai}/folha_cor.png", optimize=True); imp("folha_cor.png", **{"process/fix_alpha_border": "false"}); Image.fromarray((N.clip(0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(f"{sai}/folha_nor.jpg", quality=90); imp("folha_nor.jpg"); print("ATLAS folha", len(itens), "ocupa", alt)
# --- impostores: 4 linhas de árvore x 8 ângulos + jovem
lin = [("fir_tree_01_0", 8), ("fir_tree_01_1", 8), ("fir_tree_01_2", 8), ("pine_tree_01_0", 8)]; W, Hh = 256, 512; C = np.zeros((2048, 2048, 4), np.float32); N = np.zeros((2048, 2048, 3), np.float32); N[:] = (.5, .5, 1); med = {}
for l, (a, q) in enumerate(lin):
    inf = json.load(open(f"{bruto}/capturas/{a[:-2]}.json"))[a[-1]]; med[a] = (inf["larg"] * 1.03, inf["alt"] * 1.03, inf["lo"][2], (inf["lo"][0] + inf["hi"][0]) / 2, (inf["lo"][1] + inf["hi"][1]) / 2)
    for k in range(8):
        im, no = encaixa(*foto(*cp(a, f"a{k}")), W - 8, Hh - 8); y0 = lum(im[..., :3]); f = np.array(tom[a[:4].strip("_") if a.startswith("pine") else "fir"]); im[..., :3] = (y0 + (im[..., :3] - y0) * .9) * f * 1.12; im[..., 3] = np.clip(im[..., 3] * 1.35, 0, 1); C[l * Hh + 4:(l + 1) * Hh - 4, k * W + 4:(k + 1) * W - 4] = im; N[l * Hh + 4:(l + 1) * Hh - 4, k * W + 4:(k + 1) * W - 4] = no
vz = C[..., 3] < .02; _, (iy, ix) = distance_transform_edt(vz, return_indices=True); C[..., :3] = C[iy, ix, :3]; N = N[iy, ix]
Image.fromarray((C.clip(0, 1) * 255).astype(np.uint8)).save(f"{sai}/longe_cor.png", optimize=True); imp("longe_cor.png", **{"process/fix_alpha_border": "false"}); Image.fromarray((N.clip(0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(f"{sai}/longe_nor.jpg", quality=88); imp("longe_nor.jpg")
# --- árvores próximas: tronco varrido no eixo medido e um cartão dobrado por galho de verdade
def cartao(M, q, base, u, lado, nor, comp, x0, y, eixo, cai=.12, dobra=.18, nx=2, ao=1.0, largura=1.0):
    U = UV[q["n"]]; xs = np.linspace(0, 1, nx + 1); p, n, uv, c = [], [], [], []; ex = comp - x0; cen = -y[0] / (y[1] - y[0])
    for t in xs:
        for s, v in ((y[0], 1.0), (0.0, 1 - cen), (y[1], 0.0)):
            w = base + u * (x0 + ex * t) + lado * s * largura - nor * abs(s) * dobra * 2 + np.array([0, -cai * comp * t * t, 0]); p.append(w); f = w - eixo(w[1] - .25 * comp); f = f / (np.linalg.norm(f) + 1e-6); k = nor * .55 + f * .75; n.append(k / np.linalg.norm(k)); uv.append((U[0] + U[2] * t, U[1] + U[3] * v)); c.append(ao * (.45 + .55 * min(1, t * 1.15)))
    i = [];
    for a in range(nx):
        for b in range(2): k = a * 3 + b; i += [[k, k + 4, k + 1], [k, k + 3, k + 4]]
    M.poe("folha", p, n, uv, i, (1, 1, 1), np.array(c), 1.0, 0.0); M.m["folha"][-1][3][:, 1] = np.repeat(xs, 3) * comp * .25
def tronco(M, eixo, raio, lados, aneis, topo):
    U = UV["casca"]; ys = np.concatenate([[-.6, 0, .35, 1.0], np.linspace(2.2, topo, aneis)]); a = np.linspace(0, 2 * np.pi, lados + 1); T = 4.0
    for y0, y1 in zip(ys[:-1], ys[1:]):
        k0 = np.floor(max(y0, 0) / T); cort = [y0] + [T * j for j in range(1, 9) if y0 + .05 < T * j < y1 - .05] + [y1]
        for b0, b1 in zip(cort[:-1], cort[1:]):
            j = np.floor((b0 + b1) / 2 / T); p, n, uv, c = [], [], [], []
            for yy in (b0, b1):
                r = raio(yy); ce = eixo(yy); d = np.stack([np.cos(a), np.full_like(a, .05), np.sin(a)], 1); rr = r * (1 + (.55 * np.exp(-max(yy, 0) / .35)) * (1 + .25 * np.sin(a * 3))); p.append(ce + d * rr[:, None] * [1, 0, 1]); n.append(d / np.linalg.norm(d, axis=1, keepdims=True)); uv.append(np.stack([U[0] + U[2] * (.02 + .96 * a / (2 * np.pi)), np.full(lados + 1, U[1] + U[3] * (1 - np.clip((yy - j * T) / T, .004, .996)))], 1)); c += [min(1, .55 + max(yy, 0) * .25)] * (lados + 1)
            k = np.arange(lados); q = lados + 1; i = np.concatenate([np.stack([k, k + q + 1, k + q], 1), np.stack([k, k + 1, k + q + 1], 1)]); M.poe("folha", np.vstack(p), np.vstack(n), np.vstack(uv), i, (.86, .84, .8), np.array(c), 0.0, 0.0)
rng = np.random.default_rng(5); PL = {}
def arvore(nome, t, no, minimo, leve):
    d = J[t][no]; E = np.array(d["eixo"]); ex = lambda y: np.array([np.interp(y, E[:, 0], E[:, 1]), y, np.interp(y, E[:, 0], E[:, 2])]); fino = np.interp(E[:, 0], [0, E[-1, 0]], [.27, .035]); ra = lambda y: float(np.interp(y, E[:, 0], np.minimum(E[:, 3] * 1.1 + .02, fino * 1.15)))
    M = Malha(); G = sorted(d["galhos"], key=lambda z: -z["tri"] * z["comp"]); G = G[:minimo]; tronco(M, ex, ra, 5 if leve else 9, 3 if leve else 8, E[-1, 0]); qs = [k for k in mundo if k.startswith(t)]; topo = max(z["base"][1] for z in G)
    for z in G:
        u, la, nn, b = (np.array(z[k]) for k in ("u", "lado", "nor", "base")); q = min(qs, key=lambda k: abs(mundo[k]["x"][1] - z["comp"]) + rng.random() * .9); w = mundo[q]; e = z["comp"] / w["x"][1]; la_ = max((z["larg"][1] - z["larg"][0]) / max(.2, (w["y"][1] - w["y"][0]) * e), .75); la_ = min(la_, 1.6) * (1.35 if leve else 1.12)
        y = np.array(w["y"]) * e; y = y if rng.random() < .5 else y; ao = .62 + .38 * (b[1] / topo); cartao(M, {"n": q}, b, u, la, nn, z["comp"] * (1.08 if leve else 1.03), w["x"][0] * e, y, ex, .02, .10, 1 if leve else 2, ao, la_)
        if not leve and z["alto"][1] - z["alto"][0] > .35: r = rng.choice([-1, 1]) * rng.uniform(.7, 1.1); cartao(M, {"n": rng.choice(qs)}, b, u, la * np.cos(r) + nn * np.sin(r), nn * np.cos(r) - la * np.sin(r), z["comp"] * .92, w["x"][0] * e, y * .85, ex, .02, .08, 1, ao * .92, 1.0)
    PL[nome] = M
for k, (t, no, a, b) in enumerate((("fir", "fir_tree_01_a_LOD0", 105, 60), ("fir", "fir_tree_01_b_LOD0", 74, 44), ("fir", "fir_tree_01_c_LOD0", 78, 44), ("pine", "pine_tree_01_a_LOD0", 56, 40))): arvore(f"arvore{k}_0", t, no, a, False); arvore(f"arvore{k}_1", t, no, b, True)
def jovem(nome, alt, sem, leve):
    r = np.random.default_rng(sem); M = Malha(); ex = lambda y: np.array([.05 * np.sin(y), y, .05 * np.cos(y * 1.3)]); tronco(M, ex, lambda y: .075 * alt / 5 * (1 - .9 * max(y, 0) / alt) + .008, 4 if leve else 6, 2 if leve else 4, alt); y = .25; k = 0; qs = [q for q in mundo if q.startswith("fir")]
    while y < alt * .97:
        f = 1 - y / alt; comp = (.25 + 1.75 * f ** .8) * alt / 5; n = (3 if leve else 5) if f > .15 else 3
        for j in range(n):
            a = k * 2.4 + j * 2 * np.pi / n + r.uniform(-.3, .3); inc = .55 * (1 - f) - .12 * f + r.uniform(-.1, .1); u = np.array([np.cos(a) * np.cos(inc), np.sin(inc), np.sin(a) * np.cos(inc)]); la = np.cross(u, [0, 1, 0]); la /= np.linalg.norm(la); nn = np.cross(la, u); q = r.choice(qs); w = mundo[q]; c = comp * r.uniform(.85, 1.12); e = c / w["x"][1]
            cartao(M, {"n": q}, ex(y), u, la, nn, c, w["x"][0] * e + .3 * c * 0, np.array(w["y"]) * e, ex, .14, .14, 1 if leve else 2, .55 + .45 * (y / alt), 1.55 if leve else 1.3)
        y += (.62 if leve else .36) * alt / 5 * (.55 + .5 * f); k += 1
    PL[nome] = M
for k, (h, s) in enumerate(((5.6, 3), (3.4, 8))): jovem(f"jovem{k}_0", h, s, False); jovem(f"jovem{k}_1", h, s, True)
def cruz(nome, peca, larg, alt, n, incl=0.0, topo=None, ao0=.6, vento=.3, curva=0.0):
    M = Malha(); U = UV[peca]
    for k in range(n):
        a = np.pi * k / n + .3; d = np.array([np.cos(a), 0, np.sin(a)]); f = np.array([-d[2], 0, d[0]]); o = f * incl * (k - (n - 1) / 2); p = [o - d * larg / 2 - [0, .03, 0], o + d * larg / 2 - [0, .03, 0], o + d * larg / 2 + [0, alt, 0] + f * curva, o - d * larg / 2 + [0, alt, 0] + f * curva]; no = np.array([[-d[0] * .4, 1, -d[2] * .4], [d[0] * .4, 1, d[2] * .4]] + [[d[0] * .4, 1, d[2] * .4], [-d[0] * .4, 1, -d[2] * .4]]); no /= np.linalg.norm(no, axis=1, keepdims=True)
        M.poe("folha", p, no, [(U[0], U[1] + U[3]), (U[0] + U[2], U[1] + U[3]), (U[0] + U[2], U[1]), (U[0], U[1])], [[0, 1, 2], [0, 2, 3]], (1, 1, 1), np.array([ao0, ao0, 1, 1]), 1.0, 0.0); M.m["folha"][-1][3][:, 1] = [0, 0, vento, vento]
    if topo:
        V = UV[topo]; r = larg * .5; g_ = np.linspace(-1, 1, 3); X, Z = np.meshgrid(g_, g_); X, Z = X.ravel(), Z.ravel(); d = np.hypot(X, Z); p = np.stack([X * r, alt * (.72 - .42 * np.minimum(d, 1.2) ** 2), Z * r], 1); no = np.stack([X * .5, np.ones(9), Z * .5], 1); no /= np.linalg.norm(no, axis=1, keepdims=True); i = []
        for a in range(2):
            for b in range(2): k = a * 3 + b; i += [[k, k + 1, k + 4], [k, k + 4, k + 3]]
        M.poe("folha", p, no, np.stack([V[0] + V[2] * (X + 1) / 2, V[1] + V[3] * (Z + 1) / 2], 1), i, (1, 1, 1), .95, 1.0, vento * .4)
    PL[nome] = M
cruz("mato0", "mato0", 1.15, .55, 3, .16, vento=.10, curva=.05); cruz("mato1", "mato1", 1.05, .55, 3, .14, vento=.10, curva=.04); cruz("mato2", "mato2", .62, .66, 3, .05, vento=.14); cruz("flor", "flor", .55, .42, 2, .05, vento=.1)
cruz("arbusto0", "arbusto0", 1.75, 1.75, 5, .10, "ramo_c", .4, .08); cruz("arbusto1", "arbusto1", 1.35, 1.25, 4, .08, "ramo_c", .4, .08); cruz("samambaia", "samam_l", 1.15, .52, 3, .08, "samam_c", .4, .06)
R = {}
for n, M in PL.items():
    p, no, uv, u2, c, i = M.fecha()["folha"]; R.update({f"{n}|p": p, f"{n}|n": no, f"{n}|uv": uv, f"{n}|u2": u2, f"{n}|c": c, f"{n}|i": i}); print(n, len(i), "tri", np.round(np.ptp(p, 0), 1))
np.savez_compressed(f"{trab}/plantas.npz", **R); json.dump(med, open(f"{trab}/longe.json", "w")); print(med)

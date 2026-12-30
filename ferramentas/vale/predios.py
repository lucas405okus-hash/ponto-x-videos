# Construções do posto, montadas peça por peça: base de concreto, estrutura de aço, chapa, esquadria,
# calha, telhado com beiral, dutos e luminárias. A cor sai da matriz "obra" (uma textura só para tudo).
import numpy as np
from malha import Malha, giro
REV, PERFIL, CONC, PISO, METAL, XADREZ, ONDA, PORTA = range(8)
BRANCO, GRAFITE, AMARELO, AZUL, LARANJA, ACO, VERDE = (.93, .95, .96), (.22, .24, .27), (.95, .62, .10), (.16, .36, .62), (.88, .36, .10), (.55, .58, .62), (.36, .46, .38)
def parede(M, a, b, y0, y1, esp, vaos=(), fora=REV, dentro=PERFIL, cf=(1, 1, 1), cd=(.8, .82, .84), esc=.5, passo=1.4, topo=True):
    # parede de a até b (x, z); o lado de fora fica à direita de quem vai de a para b; vaos = (u0, u1, v0, v1, tipo)
    a, b = np.array([a[0], 0, a[1]], float), np.array([b[0], 0, b[1]], float); L = np.linalg.norm(b - a); u = (b - a) / L; n = np.cross(u, [0, 1, 0]); U = sorted({0, L, *[v[k] for v in vaos for k in (0, 1)]}); V = sorted({y0, y1, *[v[k] for v in vaos for k in (2, 3)]}); up = np.array([0, 1., 0])
    R = np.stack([u, up, n * -1], 1); R = R if np.linalg.det(R) > 0 else np.stack([u, up, n], 1)
    for i in range(len(U) - 1):
        for j in range(len(V) - 1):
            cu, cv = (U[i] + U[i + 1]) / 2, (V[j] + V[j + 1]) / 2
            if any(v[0] < cu < v[1] and v[2] < cv < v[3] for v in vaos): continue
            o = a + u * U[i] + up * V[j]; du, dv = u * (U[i + 1] - U[i]), up * (V[j + 1] - V[j])
            M.quad("obra", o + n * esp / 2, du, dv, fora, cf, esc, passo, uvo=(U[i], V[j])); M.quad("obra", o + du - n * esp / 2, -du, dv, dentro, cd, esc, passo, uvo=(U[i], V[j]))
            c = o + du / 2 + dv / 2; M.caixas.append((c, np.array([(U[i + 1] - U[i]) / 2, (V[j + 1] - V[j]) / 2, esp / 2]), R))
    if topo: M.quad("obra", a + up * y1 + n * esp / 2, u * L, -n * esp, METAL, GRAFITE)
    for v in vaos:
        u0, u1, v0, v1, tipo = v; w = .09; p = esp / 2 + .035; cor = {"porta": AMARELO, "portao": GRAFITE, "janela": GRAFITE, "vidro": GRAFITE}[tipo]
        def barra(ua, ub, va, vb, e=p, c=cor):
            q = a + u * (ua + ub) / 2 + up * (va + vb) / 2; h = np.array([(ub - ua) / 2, (vb - va) / 2, e]); M.caixa(q - h, q + h, METAL, c, .012, R=R)
        barra(u0 - w, u0 + .03, v0, v1 + w); barra(u1 - .03, u1 + w, v0, v1 + w); barra(u0 + .03, u1 - .03, v1 - .03, v1 + w)
        if tipo in ("janela", "vidro"):
            barra(u0 - w, u1 + w, v0 - w, v0 + .03, p + .05); nm = max(1, round((u1 - u0) / 1.1))
            for k in range(1, nm): c = u0 + (u1 - u0) * k / nm; barra(c - .025, c + .025, v0, v1, .04)
            o = a + u * u0 + up * v0; M.quad("vidro", o, u * (u1 - u0), up * (v1 - v0), 0, (1, 1, 1), .25); M.quad("vidro", o + u * (u1 - u0), -u * (u1 - u0), up * (v1 - v0), 0, (1, 1, 1), .25)
            c = o + u * (u1 - u0) / 2 + up * (v1 - v0) / 2; M.caixas.append((c, np.array([(u1 - u0) / 2, (v1 - v0) / 2, .05]), R))
        if tipo == "portao":  # caixa da porta de enrolar, com um palmo de porta à mostra
            barra(u0 - .1, u1 + .1, v1 + .02, v1 + .42, esp / 2 + .22, ACO); o = a + u * u0 + up * (v1 - .35) + n * .03; M.quad("obra", o, u * (u1 - u0), up * .35, PORTA, (.8, .82, .85)); M.quad("obra", o + u * (u1 - u0), -u * (u1 - u0), up * .35, PORTA, (.7, .72, .75))
        if tipo == "porta": lumin(M, a + u * (u0 + u1) / 2 + up * (v1 + .33) + n * (esp / 2 + .09), n)
    return a, u, n, L
def lumin(M, p, n):
    M.caixa(p - .13, p + [.13, .07, .13], METAL, GRAFITE, .02); M.caixa(p + [-.09, -.17, -.09], p + [.09, -.125, .09], mat="luz", cor=(1, .82, .55)); M.luzes.append((p + n * .5 - [0, .3, 0], 1.0))
def base(M, x, z, alt=.07, sobra=.18, piso=PISO, fundo=.9):
    M.caixa((-x - sobra, -fundo, -z - sobra), (x + sobra, alt, z + sobra), CONC, (.92, .92, .92), .04, faces="xXzZ", colide=True); M.quad("obra", (-x - sobra + .04, alt, z + sobra - .04), (2 * (x + sobra) - .08, 0, 0), (0, 0, -2 * (z + sobra) + .08), piso, (.92, .92, .92), .4, 1.6)
def calha(M, a, b, desce=None):
    M.viga(a, b, .15, .13, METAL, ACO, .02)
    if desce is not None: M.tubo([desce, np.array(desce) * [1, 0, 1] + [0, .25, 0]], .045, METAL, ACO, 6)
def duto(M, pts, lado=.36, cor=(.75, .77, .8)):
    for a, b in zip(pts[:-1], pts[1:]):
        M.viga(a, b, lado, lado, METAL, cor, .02); d = np.array(b, float) - a; n = max(1, int(np.linalg.norm(d) / 1.2))
        for k in range(n + 1): c = a + d * k / n; e = d / np.linalg.norm(d) * .025; M.viga(c - e, c + e, lado + .06, lado + .06, METAL, (.6, .62, .65))
def aco(M, a, b, h=.2, cor=GRAFITE):
    # perfil I: duas mesas e a alma
    a, b = np.array(a, float), np.array(b, float); v = np.array([0, h / 2 - .01, 0]) if abs((b - a)[1]) < .5 * np.linalg.norm(b - a) else np.array([h / 2 - .01, 0, 0])
    M.viga(a + v, b + v, h * .8 if v[1] else .02, .02 if v[1] else h * .8, METAL, cor); M.viga(a - v, b - v, h * .8 if v[1] else .02, .02 if v[1] else h * .8, METAL, cor); M.viga(a, b, .015 if v[1] else h, h if v[1] else .015, METAL, cor)
def laboratorio(K, rng):
    # 13 x 8,4 m, telhado plano com platibanda, faixa azul, três entradas e divisória
    M = Malha(); x, z, h = 6.5, 4.2, 3.7; base(M, x, z); f = .07; J = lambda a, b: (a, b, 1.15, 2.45, "janela")
    parede(M, (-x, z), (x, z), f, h, .22, [(1.2, 3.4, 1.0, 2.5, "janela"), (5.0, 8.0, f, 2.7, "portao"), (9.6, 11.8, 1.0, 2.5, "janela")], cf=BRANCO)
    parede(M, (x, z), (x, -z), f, h, .22, [(1.0, 2.3, f, 2.45, "porta"), J(4.2, 7.2)], cf=BRANCO); parede(M, (x, -z), (-x, -z), f, h, .22, [J(1.2, 4.2), J(8.6, 11.6)], cf=BRANCO); parede(M, (-x, -z), (-x, z), f, h, .22, [(1.0, 2.3, f, 2.45, "porta"), J(4.2, 7.2)], cf=BRANCO)
    parede(M, (-1.9, -z + .1), (-1.9, 0.6), f, h - .25, .14, [(2.6, 3.9, f, 2.4, "porta")], dentro=REV, fora=REV, cd=BRANCO, cf=BRANCO, topo=False); parede(M, (2.4, -z + .1), (2.4, -.9), f, h - .25, .14, [], dentro=REV, fora=REV, cd=BRANCO, cf=BRANCO, topo=False)
    M.quad("obra", (-x, h - .25, -z), (2 * x, 0, 0), (0, 0, 2 * z), REV, (.8, .82, .84), .5, 1.4)                                   # forro
    M.caixa((-x - .16, h - .12, -z - .16), (x + .16, h + .42, z + .16), METAL, GRAFITE, .03, faces="xXzZ"); M.quad("obra", (-x - .1, h + .16, z + .1), (2 * x + .2, 0, 0), (0, 0, -2 * z - .2), CONC, (.62, .63, .65), .4); M.solido((-x - .1, h - .25, -z - .1), (x + .1, h + .16, z + .1))
    for s, o in ((1, z + .165), (-1, -z - .165)): M.caixa((-x - .17, h + .02, o - .015), (x + .17, h + .26, o + .015), METAL, AZUL)
    for sx in (-1, 1):
        M.caixa((sx * (x + .18) - .015, h + .02, -z - .17), (sx * (x + .18) + .015, h + .26, z + .17), METAL, AZUL)
        for sz in (-1, 1): M.caixa((sx * x - .16, f - .02, sz * z - .16), (sx * x + .16, h, sz * z + .16), METAL, ACO, .03); calha(M, (sx * (x - .3), h - .2, sz * (z + .24)), (sx * .6, h - .2, sz * (z + .24)), (sx * (x - .3), h - .2, sz * (z + .24)))
    M.caixa((-1.9, 2.95, z + .1), (2.1, 3.05, z + 1.6), METAL, GRAFITE, .02, colide=True)                                             # marquise
    for sx in (-1.75, 1.95): M.viga((sx, 3.0, z + 1.5), (sx, 3.65, z + .15), .05, .05, METAL, ACO)
    for p, w in (((-3.6, h + .16, -1.2), (1.5, .95, 1.1)), ((3.7, h + .16, 1.0), (1.2, .8, 1.2))):
        w = np.array(w); p = np.array(p); M.caixa(p - w * [.5, 0, .5] + [0, .12, 0], p + w * [.5, 1, .5] + [0, .12, 0], METAL, (.72, .75, .78), .04); M.caixa(p - w * [.44, 0, .44], p + w * [.44, .1, .44] + [0, .05, 0], METAL, GRAFITE)
        M.tubo([p + [0, w[1] + .1, 0], p + [0, w[1] + .2, 0]], .36, METAL, GRAFITE, 14, tampa=True)
        for k in range(5): M.caixa(p + [-w[0] * .42, .25 + k * .13, w[2] / 2], p + [w[0] * .42, .32 + k * .13, w[2] / 2 + .03], METAL, GRAFITE)
    duto(M, [np.array([-2.9, h + .55, -1.2]), np.array([1.0, h + .55, -1.2]), np.array([1.0, h + .55, -z - .4]), np.array([1.0, 1.9, -z - .4])]); M.tubo([(5.2, h + .1, -3.2), (5.2, h + 4.2, -3.2)], .035, METAL, ACO, 6)
    for k in range(4): M.viga((4.75, h + 2.2 + k * .5, -3.2), (5.65, h + 2.2 + k * .5, -3.2), .02, .02, METAL, ACO)
    for cx in (-4.3, .3, 4.5): M.caixa((cx - .6, h - .34, -.09), (cx + .6, h - .27, .09), mat="luz", cor=(.92, .97, 1.0)); M.luzes.append((np.array([cx, h - .7, 0]), 1.6))
    for (nome, p, a) in (("metal_office_desk_0", (-4.6, f, -3.1), 0), ("vintage_radio_transceiver_0", (-4.7, f + .77, -3.1), 0), ("worn_metal_rack_0", (-2.35, f, -2.9), -np.pi / 2), ("industrial_storage_cart_0", (.3, f, -3.4), .2), ("worn_metal_rack_0", (4.6, f, -3.75), 0), ("steel_frame_shelves_01_0", (3.2, f, -3.75), 0), ("tool_cart_0", (5.2, f, .2), 1.4), ("metal_office_desk_0", (-5.2, f, 2.9), np.pi / 2), ("korean_fire_extinguisher_01_0", (2.75, f, -.8), 0)): K(M, nome, p, a)
    K(M, "cargobox3", (3.6, f, 2.7), .1); K(M, "smallbox1", (3.4, f + .92, 2.7), .4); K(M, "exterior_aircon_unit_0", (-3.1, 2.75, -z - .3), np.pi); K(M, "utility_box_01_0", (-5.4, f, z + .42), 0); K(M, "power_box_01_0", (x + .16, 1.3, -.2), np.pi / 2)
    M.oclusores += [(np.array([sx * x, 1.9, sz * z / 1.0 * .0 + sz * 2.6]), np.array([.05, 1.7, 1.5]), np.eye(3)) for sx in (-1, 1) for sz in (-1,)] + [(np.array([0, h, 0]), np.array([x, .1, z]), np.eye(3))]
    return M
def galpao(K, rng, cor, lado):
    # 9 x 7 m, pórticos de aço, chapa trapezoidal, portões grandes nas duas pontas
    M = Malha(); x, z, h, c = 4.5, 3.5, 3.3, 4.7; base(M, x, z); f = .07
    parede(M, (-x, z), (x, z), f, h, .12, [(5.6, 6.9, f, 2.4, "porta"), (1.2, 3.8, 1.7, 2.5, "vidro")], PERFIL, PERFIL, cor); parede(M, (x, -z), (-x, -z), f, h, .12, [(1.2, 2.5, f, 2.4, "porta"), (5.0, 7.6, 1.7, 2.5, "vidro")], PERFIL, PERFIL, cor)
    for s in (-1, 1):
        a, b = ((x, z), (x, -z)) if s > 0 else ((-x, -z), (-x, z)); parede(M, a, b, f, h, .12, [(1.7, 5.3, f, 2.95, "portao")], PERFIL, PERFIL, cor, topo=False)
        n = np.array([s, 0, 0.])                                       # empena
        for d, e in ((.06, 1), (-.06, -1)):
            P = np.array([[s * x + n[0] * d, h, z], [s * x + n[0] * d, h, -z], [s * x + n[0] * d, c - .05, 0]]); i = [[0, 1, 2]] if e * s < 0 else [[0, 2, 1]]; M.poe("obra", P, np.repeat(n[None] * e, 3, 0), np.stack([P[:, 2], -P[:, 1]], 1) * .5, i, cor if e > 0 else (.75, .77, .8), 1, PERFIL)
        q = z + .55; ag = np.arctan2(c - h, z); L = q / np.cos(ag)
        o = np.array([-x - .45, h - (q - z) * np.tan(ag) + .07, s * q]); v = np.array([0, np.sin(ag) * L, -s * np.cos(ag) * L]); u = np.array([2 * x + .9, 0, 0]); 
        if s > 0: M.quad("obra", o, u, v, ONDA, (.95, .95, .95), .4, 2.2)
        else: M.quad("obra", o + u, -u, v, ONDA, (.95, .95, .95), .4, 2.2)
        d = np.array([0, -.07, 0])
        if s > 0: M.quad("obra", o + d + u, -u, v, ONDA, (.6, .62, .64), .4, 1.5)
        else: M.quad("obra", o + d, u, v, ONDA, (.6, .62, .64), .4, 1.5)
        for e in (0, 1): M.viga(o + u * e - [0, .05, 0], o + u * e + v - [0, .05, 0], .05, .22, METAL, cor)
        calha(M, (-x - .45, o[1] - .06, s * (q + .06)), (x + .45, o[1] - .06, s * (q + .06)), (s * (x - .1), o[1] - .1, s * (z + .14)))
        R = np.stack([[1, 0, 0], v / L * s * -1, np.cross([1, 0, 0], v / L * s * -1)], 1); M.caixas.append((o + u / 2 + v / 2, np.array([x + .45, L / 2, .06]), R))
    M.viga((-x - .45, c + .13, 0), (x + .45, c + .13, 0), .36, .06, METAL, ACO, .02)
    for px in (-x + .2, -1.5, 1.5, x - .2):
        for s in (-1, 1): aco(M, (px, f, s * (z - .2)), (px, h - .05, s * (z - .2)), .2); aco(M, (px, h - .1, s * (z - .15)), (px, c - .22, 0), .2); M.solido((px - .1, f, s * (z - .2) - .1), (px + .1, h, s * (z - .2) + .1))
    for s in (-1, 1):
        for t in (.35, .75): M.viga((-x, h + (c - h) * t - .12, s * z * (1 - t)), (x, h + (c - h) * t - .12, s * z * (1 - t)), .06, .1, METAL, GRAFITE)
        M.tubo([(s * 1.8, c + .1, 0), (s * 1.8, c + .55, 0)], .2, METAL, ACO, 10, raios=[.2, .2]); M.tubo([(s * 1.8, c + .55, 0), (s * 1.8, c + .75, 0)], .34, METAL, ACO, 10, raios=[.36, .04])
    for px in (-2.6, 2.6): M.caixa((px - .5, h + .15, -.08), (px + .5, h + .22, .08), mat="luz", cor=(1, .86, .62)); M.luzes.append((np.array([px, h - .2, 0]), 1.7))
    K(M, "cargobox5a", (-2.9, f, -2.2), np.pi / 2 + .05); K(M, "cargobox3", (2.3, f, -2.5), np.pi / 2); K(M, "cargobox1_a", (2.2, f, 2.3), np.pi / 2 - .08); K(M, "worn_metal_rack_0", (-.2, f, -3.05), 0); K(M, "metal_tool_chest_0", (-.2, f, 2.95), np.pi); K(M, "barrel3", (-3.9, f, 2.6), 0); K(M, "barrel2", (-3.3, f, 2.8), 1); K(M, "pellet", (-.3, f, .4) if lado else (.4, f, -.3), .3)
    K(M, "wooden_crate_01_0", (-.4, f + .17, .4) if lado else (.2, f + .17, -.3), .5); K(M, "exterior_aircon_unit_1", (-3.9, 2.55, z + .24), 0); K(M, "utility_box_02_0", (3.9, f - .1, z + .45), 0)
    M.oclusores += [(np.array([0, 1.0, s * z]), np.array([1.3 if s > 0 else 1.6, .75, .04]), np.eye(3)) for s in ()] + [(np.array([0, h + .2, 0]), np.array([x, .1, z]), np.eye(3))]
    return M
def abrigo(K, rng, cor):
    # abrigo da base: quatro pilares, telhado de uma água, fundo de chapa e placa da cor do time
    M = Malha(); x, z = 3.2, 2.2; M.caixa((-x - .3, -.8, -z - .3), (x + .3, .1, z + .3), CONC, (.9, .9, .9), .04, colide=True)
    for sx in (-1, 1):
        for sz in (-1, 1): aco(M, (sx * x, .1, sz * z), (sx * x, 2.75 + .2 * sz, sz * z), .16); M.solido((sx * x - .1, 0, sz * z - .1), (sx * x + .1, 2.8, sz * z + .1)); M.caixa((sx * x - .18, .1, sz * z - .18), (sx * x + .18, .13, sz * z + .18), METAL, ACO)
        M.viga((sx * x, 2.55, -z), (sx * x, 2.95, z), .08, .16, METAL, GRAFITE)
    parede(M, (x, -z), (-x, -z), .1, 2.5, .08, [], PERFIL, PERFIL, (.7, .73, .76)); o = np.array([-x - .4, 2.6, -z - .5]); u = np.array([2 * x + .8, 0, 0]); v = np.array([0, .5, 2 * z + 1.1])
    M.quad("obra", o + u, -u, v, ONDA, (.92, .93, .95), .4, 2); M.quad("obra", o - [0, .06, 0], u, v, ONDA, (.6, .62, .65), .4, 2); M.solido(o - [0, .1, 0], o + u + v)
    for e in (0, 1): M.viga(o + u * e, o + u * e + v, .05, .2, METAL, cor)
    M.viga(o + v - [0, .03, 0], o + v + u - [0, .03, 0], .05, .34, METAL, cor); M.viga(o, o + u, .05, .16, METAL, cor)
    M.caixa((-.6, 2.62, -.08), (.6, 2.69, .08), mat="luz", cor=(1, .9, .7)); M.luzes.append((np.array([0, 2.3, 0]), 1.4))
    K(M, "old_military_crate_0", (-2.2, .1, -1.6), 0); K(M, "old_military_crate_1", (-1.0, .1, -1.65), .1); K(M, "metal_office_desk_0", (1.4, .1, -1.6), 0); K(M, "vintage_radio_transceiver_0", (1.4, .87, -1.6), 0); K(M, "metal_jerrycan_green_0", (2.6, .1, -1.2), .4); K(M, "wooden_military_crate_0", (-2.5, .1, -.6), np.pi / 2)
    M.oclusores.append((np.array([0, 1.3, -z]), np.array([x, 1.15, .03]), np.eye(3))); return M
def bunker(K, rng):
    # abrigo do radar no planalto: concreto, duas portas desencontradas, cúpula e seteiras
    M = Malha(); x, z, h = 3.6, 2.8, 3.0; base(M, x, z, .07, .25, PISO, 1.6); f = .07
    parede(M, (-x, z), (x, z), f, h, .34, [(.9, 2.3, f, 2.35, "porta"), (4.2, 6.2, 1.35, 1.95, "janela")], CONC, CONC, (.86, .87, .86), (.8, .8, .8), .4); parede(M, (x, -z), (-x, -z), f, h, .34, [(.9, 2.3, f, 2.35, "porta"), (4.2, 6.2, 1.35, 1.95, "janela")], CONC, CONC, (.86, .87, .86), (.8, .8, .8), .4)
    for s in (-1, 1): a, b = ((x, z), (x, -z)) if s > 0 else ((-x, -z), (-x, z)); parede(M, a, b, f, h, .34, [(1.6, 4.0, 1.35, 1.95, "janela")], CONC, CONC, (.86, .87, .86), (.8, .8, .8), .4)
    M.caixa((-x - .5, h, -z - .5), (x + .5, h + .32, z + .5), CONC, (.8, .81, .8), .07, colide=True, esc=.4)
    for s in (-1, 1): M.caixa((-x - .3, h + .32, s * (z + .3) - .05), (x + .3, h + .42, s * (z + .3) + .05), METAL, ACO, .02)
    M.tubo([(0, h + .3, 0), (0, h + .95, 0)], 1.25, METAL, ACO, 20, tampa=True); K_ = 10; a = np.linspace(-.35, np.pi / 2, K_)   # cúpula
    P = np.stack([np.zeros(K_), np.sin(a) * 1.55 + h + 1.45, np.zeros(K_)], 1); M.tubo(P + np.linspace(0, 1e-3, K_)[:, None] * [0, 1, 0], 1.5, METAL, (1.5, 1.52, 1.55), 20, raios=np.cos(a) * 1.55 + 1e-3)
    M.caixa((-.55, h - .1, -.08), (.55, h - .03, .08), mat="luz", cor=(1, .86, .62)); M.luzes.append((np.array([0, h - .5, 0]), 1.5)); K(M, "metal_office_desk_0", (.4, f, 0), np.pi / 2); K(M, "vintage_radio_transceiver_0", (.4, f + .77, .1), np.pi / 2); K(M, "smallbox1", (-2.9, f, -2.0), .2); K(M, "worn_metal_rack_0", (3.0, f, 0), -np.pi / 2)
    M.oclusores.append((np.array([0, h, 0]), np.array([x, .15, z]), np.eye(3))); return M
def bomba(K, rng):
    # casa de bombas na margem: concreto e chapa, tubos grossos que descem para o rio
    M = Malha(); x, z, h = 2.8, 2.3, 2.9; base(M, x, z, .07, .2, PISO, 2.2); f = .07
    for (a, b, v) in (((-x, z), (x, z), [(1.0, 2.6, 1.2, 2.1, "janela")]), ((x, -z), (-x, -z), [(3.2, 4.8, 1.2, 2.1, "janela")]), ((x, z), (x, -z), [(1.5, 3.1, f, 2.35, "porta")]), ((-x, -z), (-x, z), [(1.5, 3.1, f, 2.35, "porta")])):
        parede(M, a, b, f, 1.1, .26, [(*q[:2], f, 1.1, "porta") for q in ()] or [(q[0], q[1], f, 1.1, "x") for q in ()], CONC, CONC) if False else parede(M, a, b, f, h, .2, v, PERFIL, CONC, VERDE, (.8, .8, .8))
    M.caixa((-x - .13, f - .02, -z - .13), (x + .13, .75, z + .13), CONC, (.8, .8, .8), .03, faces="zZ"); o = np.array([-x - .4, h + .62, -z - .4]); u = np.array([2 * x + .8, 0, 0]); v = np.array([0, -.5, 2 * z + .8])
    M.quad("obra", o + u, -u, v, ONDA, (.95, .9, .85), .4, 2); M.quad("obra", o - [0, .07, 0], u, v, ONDA, (.6, .6, .6), .4, 2); M.solido(o + v, o + u + [0, .02, 0])
    for s in (-1, 1): P = np.array([[s * x, h, z], [s * x, h, -z], [s * x, h + .55, -z]]); M.poe("obra", P, np.repeat([[s, 0, 0.]], 3, 0), P[:, [2, 1]] * .5, [[0, 2, 1]] if s > 0 else [[0, 1, 2]], VERDE, 1, PERFIL); M.viga(o + u * (s > 0), o + u * (s > 0) + v, .05, .2, METAL, GRAFITE)
    M.quad("obra", (x, h, -z - .1), (-2 * x, 0, 0), (0, .55, 0), PERFIL, VERDE); calha(M, o + v - [0, .05, 0], o + v + u - [0, .05, 0], (x + .1, h - .1, z + .3))
    for t in (-1.2, -.2): M.tubo([(t, .9, 0), (t, .9, z + .6), (t, .82, z + .85), (t, .55, z + 1.0), (t, -1.4, z + 1.0)], .2, METAL, (.45, .55, .62), 12); [M.tubo([(t, .9, q), (t, .9, q + .07)], .27, METAL, ACO, 12, tampa=True) for q in (z + .15, z + .5)]
    M.solido((-1.45, -.5, z + .2), (.05, 1.15, z + 1.2)); M.caixa((-.7, 2.45, -.08), (.3, 2.52, .08), mat="luz", cor=(1, .86, .62)); M.luzes.append((np.array([0, 2.2, 0]), 1.3)); K(M, "old_military_compressor_0", (1.4, f, -1.3), 2.6); K(M, "utility_box_01_0", (-1.6, f, -1.9), 0)
    M.oclusores.append((np.array([0, h + .3, 0]), np.array([x, .1, z]), np.eye(3))); return M
def torre(alt=19.0):
    # torre treliçada de rádio com três pernas de cantoneira
    M = Malha(); n = 13
    for k in range(n):
        y0, y1 = alt * k / n, alt * (k + 1) / n; r = lambda y: 1.25 * (1 - y / alt) + .22; cor = LARANJA if k % 4 < 2 else (.92, .92, .92)
        for q in range(4):
            a, b = q * np.pi / 2 + np.pi / 4, (q + 1) * np.pi / 2 + np.pi / 4; p = lambda t, y: np.array([np.cos(t) * r(y), y, np.sin(t) * r(y)]); M.viga(p(a, y0), p(a, y1), .08, .08, METAL, cor); M.viga(p(a, y0), p(b, y1), .035, .035, METAL, cor); M.viga(p(b, y0), p(a, y1), .035, .035, METAL, cor); M.viga(p(a, y1), p(b, y1), .045, .045, METAL, cor)
    for q in range(4): t = q * np.pi / 2 + np.pi / 4; c = np.array([np.cos(t), 0, np.sin(t)]) * 1.47; M.caixa(c - [.3, .7, .3], c + [.3, .14, .3], CONC, (.9, .9, .9), .04)
    for y, t in ((alt * .72, .3), (alt * .8, 2.4), (alt * .62, 4.2)):
        c = np.array([np.cos(t) * .75, y, np.sin(t) * .75]); d = np.array([np.cos(t), 0, np.sin(t)]); M.tubo([c, c + d * .12, c + d * .3], .5, METAL, (1.4, 1.42, 1.45), 14, raios=[.1, .42, .55]); M.tubo([c + d * .3, c + d * .301], .5, METAL, (1.2, 1.2, 1.25), 14, raios=[.55, .01])
    M.tubo([(0, alt - .3, 0), (0, alt + 3.2, 0)], .04, METAL, ACO, 5); M.caixa((-.09, alt + 3.1, -.09), (.09, alt + 3.3, .09), mat="luz", cor=(1, .15, .08)); M.solido((-1.1, 0, -1.1), (1.1, 6, 1.1)); return M
def tanque(raio=1.35, alt=3.6, cor=(1.25, 1.27, 1.3)):
    M = Malha(); a = np.linspace(0, np.pi / 2, 5); P = [(0, .3, 0), (0, .3 + alt, 0)] ; M.caixa((-raio - .25, -.8, -raio - .25), (raio + .25, .3, raio + .25), CONC, (.9, .9, .9), .05, colide=True); M.tubo(P, raio, METAL, cor, 22)
    M.tubo([(0, .3 + alt + np.sin(t) * .4 + 1e-3 * k, 0) for k, t in enumerate(a)], raio, METAL, cor, 22, raios=[np.cos(t) * raio + 1e-3 for t in a])
    for y in (.45, 1.5, 2.6, alt + .22): M.tubo([(0, y, 0), (0, y + .06, 0)], raio + .035, METAL, ACO, 22, tampa=True)
    M.tubo([(raio + .05, .7, 0), (raio + .55, .7, 0), (raio + .6, .65, 0), (raio + .6, -.3, 0)], .09, METAL, (.8, .3, .1), 8)
    for s in (-.22, .22): M.viga((s, .4, raio + .16), (s, alt + 1.1, raio + .16), .04, .04, METAL, AMARELO)
    for k in range(int(alt / .33) + 1): M.viga((-.22, .5 + k * .33, raio + .16), (.22, .5 + k * .33, raio + .16), .025, .025, METAL, AMARELO)
    for k in range(4): t = k * np.pi / 4; R = giro(t); M.caixas.append((np.array([0, .3 + alt / 2, 0]), np.array([raio * .97, alt / 2 + .2, raio * .4]), R))
    M.oclusores.append((np.array([0, .3 + alt / 2, 0]), np.array([raio * .68, alt / 2, raio * .68]), np.eye(3))); return M
def cerca(n, rng, caida=False):
    # alambrado: mourões de tubo e tela recortada, em vãos de 2,5 m
    M = Malha(); w = 2.5
    for k in range(n + 1): M.tubo([(k * w, -.5, 0), (k * w, 2.35, 0), (k * w, 2.6, .22)], .035, METAL, ACO, 6)
    for k in range(n):
        for y in (.12, 2.25): M.tubo([(k * w, y, 0), ((k + 1) * w, y, 0)], .02, METAL, ACO, 5)
        for s in (1, -1): o = np.array([k * w if s > 0 else (k + 1) * w, .1, 0]); M.quad("tela", o, (s * w, 0, 0), (0, 2.15, 0), 0, (1, 1, 1), 1.0)
    M.solido((0, 0, -.05), (n * w, 2.4, .05)); return M
def laje(x, z, alt=.05):
    M = Malha(); M.caixa((-x, -.35, -z), (x, alt, z), PISO, (.86, .86, .86), .03, faces="xXzZ"); M.quad("obra", (-x + .03, alt, z - .03), (2 * x - .06, 0, 0), (0, 0, -2 * z + .06), PISO, (.86, .86, .86), .3, 2.0); M.solido((-x, -.35, -z), (x, alt, z)); return M

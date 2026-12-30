"""Os seis personagens: monta(nome) devolve malhas na pose + materiais"""
import sys, os
from roupa import *; from cabeca import *; from cabeca import _r; from cores import *; from armas import arma
AQ = os.path.dirname(os.path.abspath(__file__)); HM = .250
def m_(cor, **k): return dict(cor=h(cor), **k)
def materiais(pele, blush, iris, cab, sobr, ex, cab2=None):
    M = dict(pele=dict(tex=pele_tex(pele, blush), som=(.86, .70, .74)), olho=dict(tex=olho_tex(*iris), cel=False, rim=0), cilio=m_("#1c1a26", cel=False, rim=0), linha=dict(cor=h(pele) * (.74, .52, .50), cel=False, rim=0), boca=dict(cor=h(pele) * (.55, .27, .28), cel=False, rim=0), sobr=m_(sobr, cel=False, rim=0), cabelo=dict(tex=cabelo_tex(*cab), som=(.66, .64, .82)), risco=dict(cor=h(cab[1]) * (.66, .64, .80), cel=False, rim=0), cabelo2=dict(tex=cabelo_tex(*(cab2 or cab)), som=(.62, .50, .70)))
    B = dict(led=m_("#2fe3ff", cel=False, rim=0), borracha=m_("#23252d"), dura=m_("#3b3f4c"), fivela=m_("#8b93a5", metal=.93), acento=m_("#ff8420"), arma=m_("#4a4f5e", metal=.95), arma2=m_("#262933"), preto=m_("#1f2129"), grafite=m_("#343845"), lente=m_("#2ec7e8", metal=.80))
    M.update(B); M.update(ex); return M
def poe_cabeca(c, r, extra, y0=-.020):
    z0 = c.zn + .020 * 1; o = A(0, c.o("neck_01")[1] - .022, c.Vq); c.Hq = o; ms = [r.pele()] + r.olhos() + r.sobrancelha(**r.sb) + r.boca(**r.bc) + extra; ms += [x for m in extra for x in getattr(m, "risco", [])]
    for m in ms:
        m.V = m.V * HM + o; m.osso = "head"
        if m.nome not in ("pele",) and m.cont: m.cont = .0011
        if m.nome == "pele": m.cont = .0012
        if m.nome == "rabo": w = np.zeros((len(m.V), len(c.nomes)), np.float32); a = S(m.V[:, 2], c.zn - .12, c.zn + .03); w[:, c.id["head"]] = a; w[:, c.id["spine_03"]] = 1 - a; m.w = w
        c.pecas.append(m)
    n0, hd = c.o("neck_01"), o + A(0, .05, .22) * HM; P = catmull([n0 + A(0, .020, -.06), n0 + A(0, .006, 0), hd], 14); t = np.linspace(0, 1, 14); q = tubo("pescoco", P, .056 - .008 * S(t, .2, .7), "pele", 28, A(0, 1, 0), 1.02, cont=.0012); q.uv = np.tile([.02, .97], (len(q.V), 1)); w = np.zeros((len(q.V), len(c.nomes)), np.float32); a = S((q.V[:, 2] - n0[2]) / (hd[2] - n0[2]), .3, 1); w[:, c.id["head"]] = a; w[:, c.id["neck_01"]] = 1 - a; q.w = w; c.pecas.append(q)
def novo(nome, alt, larg=.92): c = Corpo(f"{AQ}/corpos/{nome}.npz", (alt - HM) / .873, larg); c.Vq = alt - HM; return c
def rosto(sb={}, bc={}, **k): r = Rosto(**k); r.sb, r.bc = sb, bc; return r

P2 = np.pi / 2
def ang(a, b): return (a - b + np.pi) % (2 * np.pi) - np.pi
def luzes(c, mat="led", t=.30, l=0): anel_braco(c, "led", t, t + .035, .0275, mat, lado=l, cont=0, antes=False, sup=9)
def cartucheiras(c, xs, z, mat, aba, al, w=.062, h_=.105, t=.030):
    for x in xs: c.assenta(bolsa(w, h_, t, mat, aba, "fivela"), (x, -.4, z), (0, 1, 0), "spine_02", al, .004)
def coxa_tira(c, lado, mat, al, bolso=True, cor="grafite", aba="preto", off=.0235):
    zt = c.o("thigh_l")[2]
    for dz in (.17, .25): anel_perna(c, "tiracoxa", zt - dz - .013, zt - dz + .013, off, mat, lado)
    if bolso: c.assenta(bolsa(.085, .15, .038, cor, aba, "fivela"), (lado * .5, c.o("thigh_l")[1] - .01, zt - .20), (-lado, .12, 0), "thigh_l" if lado > 0 else "thigh_r", na(c, "tiracoxa", "calca"), .003)
def joelheira(c, mat, mat2, off=.030):
    k = c.al(c.o("thigh_l"), c.o("foot_l")); L = c.o("thigh_l")[2] - c.o("foot_l")[2]; tj = (c.o("thigh_l")[2] - c.o("calf_l")[2]) / L
    placa(c, "joelho", "thigh_l", "foot_l", tj - .085, tj + .080, off, mat, 0, 1.05, quina=2.6); placa(c, "joelho2", "thigh_l", "foot_l", tj - .045, tj + .035, off + .008, mat2, 0, .62, quina=2.4)
def segura(c, p, eixo, cima, esq=None, polo_d=(-.55, .15, -.35), polo_e=(.55, .1, -.45), g=48):
    """arma com o cano em 'eixo'; devolve (R, p) da arma"""
    e = nz(A(*eixo)); u = nz(A(*cima) - e * (A(*cima) @ e)); x = np.cross(-e, u); R = np.stack([x, -e, u], 1); p = A(*p); lat = np.cross(e, u); no = lambda *q: p + R @ A(*q); cm = lambda l: np.linalg.norm(c.pos("middle_01_" + l) - c.pos("hand_" + l)); ps = c.pos("spine_03")
    fr = nz(e * .80 + u * .16); f1 = c.leva("upperarm_r", "lowerarm_r", "hand_r", no(-.012, .040, -.045) - fr * cm("r") * .80 + lat * .020, ps + A(*polo_d)); c.orienta("r", fr, -lat); t1 = c.torcao; c.dedos("r", g, 20); f2 = t2 = 0
    if esq is not None: fl = nz(-lat * .55 + e * .75 + u * .1); f2 = c.leva("upperarm_l", "lowerarm_l", "hand_l", no(0, -esq, .018) - fl * cm("l") * .78 - u * .038, ps + A(*polo_e)); c.orienta("l", fl, u); t2 = c.torcao; c.dedos("l", 40)
    print("   braço falta %.3f %.3f torção %.0f %.0f" % (f1, f2, t1, t2)); return R, p
def mao_quadril(c):
    q = c.pos("pelvis"); c.leva("upperarm_l", "lowerarm_l", "hand_l", q + A(.205, .010, .115), q + A(.75, .25, .25)); c.orienta("l", A(-.45, -.75, -.45), A(-.8, .5, .1)); c.dedos("l", 16)
def mao_solta(c, l="l", x=.30, y=-.05, z=.80, g=24):
    s = 1 if l == "l" else -1; c.leva("upperarm_" + l, "lowerarm_" + l, "hand_" + l, A(s * x, y, z), A(s * .7, .5, 1.1)); c.orienta(l, A(s * .10, -.12, -1), A(-s, .15, 0)); c.dedos(l, g)
def pernas(c, abre=5, giro=12, peso=0, torce=0, cabeca=0, incl=0, tomba=0):
    for l, s in (("l", 1), ("r", -1)): c.roda("thigh_" + l, (0, 1, 0), -s * abre); c.roda("foot_" + l, (0, 0, 1), s * giro); c.roda("foot_" + l, (0, 1, 0), s * abre)
    if peso: c.roda("thigh_r", (0, 0, 1), -peso); c.roda("thigh_r", (1, 0, 0), peso * .6); c.roda("calf_r", (1, 0, 0), -peso * .9); c.roda("foot_r", (1, 0, 0), peso * .3)
    c.roda("spine_01", (1, 0, 0), 2); c.roda("spine_01", (0, 0, 1), torce); c.roda("neck_01", (0, 0, 1), (cabeca - torce) * .4); c.roda("head", (0, 0, 1), (cabeca - torce) * .6); c.roda("head", (1, 0, 0), incl); c.roda("head", (0, 1, 0), tomba)

def lince():
    c = novo("lince", 1.80); lf = ang(c.ap, P2); M = materiais("#fbe6da", "#f29a96", ("#0a5f86", "#19b3d6", "#a6f7ff"), ("#98a3bd", "#cfd8e8", "#e6ecf6", "#ffffff"), "#8f98ad", dict(calca=dict(tex=faixas((-.012, "#2f8fb0"), (9, "#2d303c"))), blusa=dict(tex=faixas((-.010, "#e9eef5"), (.010, "#2d303c"), (9, "#e9eef5"))), branco=m_("#e9eef5"), capa=dict(tex=faixas((.004, "#2a2e3a"), (.011, "#ff8420"), (9, "#2a2e3a"))), forro=m_("#17a3c4"), colete=m_("#444a5a"), bota=m_("#22242c"), sola=m_("#e9eef5")))
    calca(c, "calca", uvf=U((np.abs(lf) - .32) * .05)); blusa(c, "blusa", .009, -.005, solta=.6, uvf=U(np.where(c.wb > .4, np.abs(ang(c.ab, P2)) * .05 - .010, -.1))); v = colete(c, "colete", .021); gola(c, "gola", "branco", -.050, .080, (.092, .086), (.077, .075), 0, bico=.05); capa(c, "capa", "forro", .47); cinto(c, "borracha")
    c.assenta([caixa((0, 0, .004), (.15, .115, .012), .006, None, "grafite"), caixa((0, -.030, .011), (.11, .008, .006), .002, None, "led")], (0, -.4, c.z3 + .115), (0, 1, 0), "spine_03", [v]); cartucheiras(c, (-.072, .0, .072), c.z2 + .045, "preto", "grafite", [v]); coxa_tira(c, -1, "borracha", None); joelheira(c, "grafite", "branco")
    c.assenta([cil((0, 0, .006), .019, .014, "z", "fivela"), cil((0, 0, .013), .011, .006, "z", "led")], (-.085, -.4, c.zn - .045), (0, 1, 0), "spine_03", na(c, "capa")); anel_braco(c, "braceleira", .34, .80, .017, "grafite", sup=8); anel_braco(c, "led", .55, .585, .0235, "led", cont=0, sup=8)
    def pose(): pernas(c, 4, 11, 9, 5, -6, 0, 2); mao_solta(c, x=.275, y=-.02, z=.79); return segura(c, (-.285, -.240, 1.10), (-.07, -.10, 1), (0, 1, 0), None, (-.45, .30, -.45))
    return c, M, rosto(inclina=.004, sb=dict(ang=.008), bc=dict(sorri=.006, torto=.002)), cab_lince() + fones(mic=-1), pose, "longa", dict(bico="sola")
def falcao():
    c = novo("falcao", 1.78); M = materiais("#f9ddc8", "#ee9080", ("#8a3f08", "#ee9a1e", "#ffe27a"), ("#b18350", "#dcb27a", "#eecf9e", "#fff3d6"), "#8a6238", dict(calca=dict(tex=faixas((-.012, "#f07a2a"), (9, "#3b3f4d"))), blusa=m_("#1f222b"), jaqueta=dict(tex=faixas((0, "#f07a2a"), (.012, "#1f222b"), (9, "#32363f"))), pelo=m_("#f6ead8"), colete=m_("#3a3f4f"), bota=m_("#4a3024"), sola=m_("#f6ead8")))
    calca(c, "calca", uvf=U((np.abs(ang(c.ap, P2)) - .28) * .05)); tronco(c, "camisa", np.minimum(c.Z - c.zp - .03, c.zn - .015 - c.Z), .008, "blusa", 10); v = colete(c, "colete", .015, larg=.125); ma = np.where(c.wb > .5, .33 - c.braco, -1.) * .28; blusa(c, "jaqueta", .021, .085, .90, .85, lambda z: .046 + .050 * S(z, c.z2, c.zn - .03), "jaqueta", manga=.002, uvf=U(np.where(c.wb > .5, c.braco - .62, -.2) * .28))
    anel_braco(c, "punhoj", .82, .94, .024, "preto", sup=6); b = c.zp + .085; tronco(c, "barra", np.minimum(np.minimum(c.Z - b + .022, b + .022 - c.Z), np.where(c.Y < 0, c.X - .046, 1)), .029, "preto", 12); gola(c, "golab", "blusa", -.045, .082, (.076, .072), (.066, .064)); cinto(c, "borracha", .022, .020)
    y0 = c.o("neck_01")[1]; z = c.zn; P = catmull([A(.088, y0 - .128, z - .175), A(.094, y0 - .108, z - .085), A(.108, y0 - .010, z - .012), A(.075, y0 + .076, z + .018), A(0, y0 + .098, z + .026), A(-.075, y0 + .076, z + .018), A(-.108, y0 - .010, z - .012), A(-.094, y0 - .108, z - .085), A(-.088, y0 - .128, z - .175)], 70); t = np.linspace(-1, 1, 70); an = np.tile(np.arange(16), 70); g = tubo("golapelo", P, .036 * (.55 + .45 * (1 - np.abs(t) ** 3)) * (1 + .05 * np.sin(np.arange(70) * 1.9)), "pelo", 16, nz(P - A(0, y0, z - .03)), .62, cont=.0016); c.poe([g], "spine_03")
    cartucheiras(c, (-.036, .036), c.z2 + .055, "preto", "grafite", [v], .060); c.assenta([caixa((0, 0, .004), (.080, .030, .010), .004, None, "grafite"), caixa((0, 0, .009), (.055, .007, .006), .002, None, "led")], (0, -.4, c.z3 + .15), (0, 1, 0), "spine_03", [v]); coxa_tira(c, -1, "borracha", None); joelheira(c, "grafite", "acento"); 
    for s in (1,): c.assenta([caixa((0, 0, .003), (.050, .062, .006), .003, None, "preto"), caixa((0, .008, .006), (.030, .010, .005), .002, None, "led"), caixa((0, -.010, .006), (.030, .010, .005), .002, None, "pelo")], tuple(c.o("upperarm_l") * .60 + c.o("lowerarm_l") * .40), (-.72, .15, -.62), "upperarm_l", na(c, "jaqueta"), .001)
    def pose(): pernas(c, 7, 14, 8, 8, 6, 0, -2); return segura(c, (-.055, -.245, 1.165), (.66, -.50, -.50), (0, 0, 1), .25)
    return c, M, rosto(inclina=.010, abre=.95, sb=dict(ang=.014), bc=dict(sorri=.013, torto=.006)), cab_falcao() + fones(mic=-1), pose, "fuzil", dict(bico="grafite", luva="grafite")
def marreta():
    c = novo("marreta", 1.82, .95); M = materiais("#8d5a43", "#a8483f", ("#6d0712", "#e0232e", "#ff9a7a"), ("#14131a", "#262531", "#383645", "#8a90b4"), "#17151c", dict(calca=m_("#2d303b"), blusa=m_("#3b3f4b"), placa=dict(tex=faixas((.0055, "#ff6a1f"), (9, "#596073"))), chapa=m_("#596073"), colete=m_("#262933"), bota=m_("#1d1f26"), sola=m_("#596073"), acento=m_("#ff6a1f"), led=m_("#ff5a30", cel=False, rim=0)), ("#7a0c16", "#d81f2c", "#ff4a3c", "#ffb8a0"))
    calca(c, "calca"); blusa(c, "blusa", .011, -.005, solta=.7); v = colete(c, "colete", .024, larg=.155); capuz_baixo(c, "blusa", "acento", .046); cinto(c, "borracha", .029, .035, .024)
    pl = lambda *a_, **k_: chapa_(c, *a_, **k_)
    pl("ombreira", "upperarm_l", "lowerarm_l", -.24, .50, .046, P2, 1.25, 2.6, 1.3); pl("ombreira2", "upperarm_l", "lowerarm_l", .30, .74, .032, P2, 1.0, 2.6); pl("antebraco", "lowerarm_l", "hand_l", .10, .88, .030, P2 * .9, 1.5, 3.5); pl("coxote", "thigh_l", "calf_l", .24, .74, .034, .45, 1.05, 3.); pl("caneleira", "calf_l", "foot_l", .08, .60, .052, .0, 1.15, 3.); joelheira(c, "chapa", "acento", .036)
    f = np.minimum(np.minimum(c.Z - c.z3 - .015, c.zn - .070 - c.Z), .135 - .02 * S(c.Z, c.z3 + .08, c.zn - .08) - c.X); f = np.where(c.Y < .02, f, -1); m = c.casca("peitoral", np.minimum(f, .3 - c.wb), .043, "placa", 24, .016, None, .0018, uv=U(f * .9)); c.assenta([caixa((0, 0, .004), (.075, .040, .014), .007, None, "colete"), caixa((0, 0, .011), (.050, .012, .008), .003, None, "led")], (0, -.4, c.z3 + .10), (0, 1, 0), "spine_03", [m])
    cartucheiras(c, (-.105, -.035, .035, .105), c.z2 + .025, "preto", "chapa", [v], .060, .10, .036); coxa_tira(c, -1, "borracha", None, False)
    c.assenta([caixa((0, 0, .05), (.25, .33, .10), .022, None, "chapa"), caixa((0, .03, .105), (.17, .17, .03), .010, None, "colete"), caixa((0, .03, .120), (.12, .014, .008), .003, None, "led"), cil((.10, -.03, .11), .032, .20, "y", "acento"), cil((-.10, -.03, .11), .032, .20, "y", "acento")], (0, .4, c.z3 + .04), (0, -1, 0), "spine_03", [v], .004)
    def pose(): pernas(c, 9, 15, 5, -4, -3, 1, 2); return segura(c, (-.10, -.235, 1.075), (.68, -.58, -.24), (0, 0, 1), .24)
    return c, M, rosto(inclina=.013, abre=.90, larg=1.02, queixo=1.08, sb=dict(ang=.018, g=.015), bc=dict(sorri=.004, larg=.056)), cab_marreta() + fones(mic=-1), pose, "pesada", dict(bico="chapa")
def oculos_testa():
    ms = []; a = np.radians(np.linspace(0, 360, 73)); P = np.array([pc(x, 21 - 9 * np.cos(np.radians(x)) * -1, .155) for x in np.degrees(a)]); ms.append(tubo("tira", P, .030, "preto", 10, nz(P - CC), .35, False))
    for s in (1, -1):
        az = s * 23; o = pc(az, 31, .17); n = nz((o - CC) / CR ** 2); R0 = nz(np.cross(A(0, 0, 1), n)); Q = np.stack([R0, np.cross(n, R0), n], 1)
        for r, h_, dz, mt in ((.118, .075, .015, "acento"), (.100, .02, .056, "preto"), (.082, .012, .066, "lente")): q = cil((0, 0, dz), r, h_, "z", mt, 28); q.V = q.V @ Q.T + o; ms.append(q)
    ms.append(tubo("ponte", [pc(-8, 31, .20), pc(0, 31, .21), pc(8, 31, .20)], .022, "preto", 10)); return ms
def faisca():
    c = novo("faisca", 1.75); M = materiais("#fce4d8", "#f58f95", ("#0b6b3c", "#27c46d", "#c0ffb0"), ("#cf5f95", "#f283b4", "#ffa9cd", "#ffe9f4"), "#b9507f", dict(calca=dict(tex=faixas((-.012, "#1e3f8f"), (9, "#3a72d8"))), azul=m_("#3a72d8"), azul2=m_("#1e3f8f"), blusa=dict(tex=faixas((0, "#f4f0ea"), (.010, "#ff8420"), (.022, "#f4f0ea"), (.032, "#ff8420"), (9, "#f4f0ea"))), claro=m_("#f4f0ea"), colete=m_("#3a72d8"), bota=m_("#4a3024"), sola=m_("#ff8420"), couro=m_("#8a5230")))
    calca(c, "calca", .015, larga=1.25, uvf=U((np.abs(ang(c.ap, P2)) - .20) * .05)); blusa(c, "blusa", .011, .06, solta=.85, uvf=U(np.where(c.wb > .5, c.braco - .50, -.2) * .28)); capuz_baixo(c, "claro", "acento", .044)
    f = np.minimum(c.Z - c.zp - .02, np.where(c.Y < .0, c.z3 + .135 - c.Z, c.z3 + .02 - c.Z)); f = np.minimum(f, np.where(c.Z > c.z2, .115 - .02 * S(c.Z, c.z3, c.z3 + .13) - c.X + .10 * S(c.Z, c.z2 + .05, c.z2), 1)); pt = tronco(c, "peitilho", f, .022, "azul", 20)
    al = lambda q: np.minimum(.020 - np.abs(c.X - .088 + .012 * S(c.Z, c.z3, c.zn)), c.Z - np.where(c.Y < 0, c.z3 + .09, c.z3 - .02)); m = tronco(c, "alca", al(0), .024, "azul2", 14, .0014, .010, .6)
    for s in (1, -1): c.assenta([caixa((0, 0, .003), (.040, .034, .010), .003, None, "fivela")], (s * .086, -.4, c.z3 + .115), (0, 1, 0), "spine_03", [pt, m])
    c.assenta(bolsa(.125, .085, .016, "azul2", "azul2", None) + [caixa((-.028, .052, .012), (.010, .06, .010), .003, None, "acento"), caixa((.0, .055, .012), (.010, .07, .010), .003, None, "led"), caixa((.025, .050, .012), (.014, .05, .010), .003, None, "fivela")], (0, -.4, c.z3 + .045), (0, 1, 0), "spine_03", [pt], .002)
    k = cinto(c, "couro", .030, .045, .022); [c.assenta([setattr(b_, "V", b_.V - A(0, .022, 0)) or b_ for b_ in bolsa(.075, .095, .042, "couro", "couro", "fivela")], (s * .16, y, c.zp + .046), (-s * .16, -y, 0), "pelvis", [k], .004) for s, y in ((1, -.10), (-1, -.10), (1, .12), (-1, .12))]
    coxa_tira(c, 1, "couro", None, True, "acento", "preto", .033); joelheira(c, "acento", "preto", .041); anel_braco(c, "punhol", .72, .98, .014, "acento", sup=6)
    c.assenta([caixa((0, 0, .055), (.24, .30, .11), .020, None, "acento"), caixa((0, .05, .112), (.16, .10, .02), .008, None, "preto"), caixa((0, .05, .124), (.10, .012, .008), .003, None, "led"), cil((.14, .02, .05), .010, .44, "y", "fivela")], (0, .4, c.z3 + .05), (0, -1, 0), "spine_03", na(c, "blusa", "alca"), .004)
    def pose(): pernas(c, 5, 13, 12, 8, -5, 0, 5); mao_quadril(c); return segura(c, (-.285, -.255, 1.12), (-.16, -.18, 1), (0, 1, 0), None, (-.45, .25, -.45))
    return c, M, rosto(inclina=-.002, abre=1.05, sb=dict(ang=.004, arco=.016), bc=dict(sorri=.015, larg=.058)), cab_faisca() + oculos_testa() + fones(mic=-1), pose, "curta", dict(bico="acento", luva="acento", cinta="couro")
def chapa_(c, nome, a, b, t0, t1, off, an, ab, q=3., k=1., mat="placa", sup=16):
    t = c.al(c.o(a), c.o(b)); u = (t - (t0 + t1) / 2) / ((t1 - t0) / 2); r = (np.abs(u) ** q + np.abs(ang(c.volta(a, b), an) / ab) ** q) ** (1 / q); placa(c, nome, a, b, t0, t1, off, mat, an, ab, quina=q, uvf=U((1 - r) * .055 * k), cont=.0018, sup=sup)
def junta_rosto(ax, z):
    q = [np.where((z < .175) & (z > -.1), ax - .098 - .02 * (z - .1), 9), np.where((z > .62), ax, 9)]; return np.min(np.abs(q), 0)
def corpo_robo(c, k=1., gola_=True):
    f = np.minimum(c.zn + .02 - c.Z, c.Z - .10); f = np.minimum(f, .6 - c.wm); c.casca("malha", f, .003, "malha", 3, 0, None, .0012); P_ = lambda *a_, **k_: chapa_(c, *a_, **k_); L = lambda f, nome, off, mat="placa", s=20, e=.9: c.casca(nome, np.minimum(f, .35 - c.wb), off * k, mat, s, .012, None, .0018, uv=U(f * e))
    pe = np.minimum(np.minimum(c.Z - c.z3 - .010 - .10 * np.abs(c.X - .06) * (c.X < .06), c.zn - .045 - c.Z), .175 - c.X); L(np.where(c.Y < .015, np.minimum(pe, .02 - c.Y), -1), "peito", .020); L(np.where(c.Y > .0, np.minimum(np.minimum(np.minimum(c.Z - c.z2 - .02, c.zn - .02 - c.Z), .175 - c.X), c.Y - .015), -1), "dorso", .018)
    for i in range(3): h_ = .026; z0 = c.zp + .115 + i * .056 * k; L(np.where(c.Y < .03, np.minimum(np.minimum(h_ - np.abs(c.Z - z0 + .25 * c.X), .10 - c.X), .02 - c.Y), -1), "abd", .012, "placa2" if i % 2 else "placa", 10)
    g = np.minimum(np.minimum(c.zp + .058 - c.Z, c.Z - (c.zp - .055 + .55 * np.maximum(c.X - .03, 0))), 1); c.casca("bacia", g, .015 * k, "placa", 14, .010, None, .0018, uv=U(g * .9))
    P_("ombreira", "upperarm_l", "lowerarm_l", -.24, .36, .024 * k, P2, 1.45, 2.4, 1.2); P_("biceps", "upperarm_l", "lowerarm_l", .46, .86, .010 * k, P2 * .6, 2.0, 4., mat="placa2"); P_("antebraco", "lowerarm_l", "hand_l", .12, .92, .013 * k, P2, 2.4, 4.)
    P_("coxote", "thigh_l", "calf_l", .16, .82, .015 * k, .5, 1.75, 3.6); k < 1.2 and P_("coxote2", "thigh_l", "calf_l", .28, .80, .010 * k, np.pi - .4, .95, 3., mat="placa2"); P_("caneleira", "calf_l", "foot_l", .13, .92, .016 * k, 0, 1.7, 3.6); P_("panturrilha", "calf_l", "foot_l", .16, .70, .012 * k, np.pi, 1.1, 2.6, mat="placa2"); joelheira(c, "placa2", "acento", .020 * k)
    anel_braco(c, "led", .50, .535, .0215 * k, "led", cont=0, sup=9)
    for s, l in ((1, "l"), (-1, "r")):
        for o_, r_, h_ in (("lowerarm_", .036, .092), ("calf_", .042, .13)): p = c.o(o_ + l); e = A(1, 0, 0) if o_ == "calf_" else nz(np.cross(c.o("hand_" + l) - p, p - c.o("upperarm_" + l))); Q = tubo("junta", [p - e * h_ * k / 2, p - e * h_ * k * .42, p + e * h_ * k * .42, p + e * h_ * k / 2], np.array([.75, 1, 1, .75]) * r_ * k, "junta", 24); q2 = tubo("junta2", [p - e * h_ * k * .53, p + e * h_ * k * .53], r_ * k * .42, "acento", 18); w = np.zeros((len(Q.V), len(c.nomes)), np.float32); c.poe([Q, q2], o_ + l)
    if gola_: gola(c, "gola", "placa2", -.050, .050 * k, (.098 * k ** .6, .090 * k ** .6), (.080 * k ** .6, .078 * k ** .6), 0, esp=.012)
    c.assenta([cil((0, 0, .004), .038 * k, .020, "z", "placa2", 28), cil((0, 0, .013), .027 * k, .010, "z", "led", 28), cil((0, 0, .019), .011 * k, .006, "z", "branco", 20)], (0, -.4, c.z3 + .115 * k), (0, 1, 0), "spine_03", na(c, "peito", "malha"), .004)
    c.assenta([caixa((0, 0, .035 * k), (.15 * k, .22 * k, .07 * k), .016, None, "placa2"), caixa((0, .0, .074 * k), (.022, .15 * k, .010), .003, None, "led")], (0, .4, c.z3 + .08), (0, -1, 0), "spine_03", na(c, "dorso", "malha"), .004)
def orelhas(alt=.20, d=.375, mat="placa"):
    ms = []
    for s in (1, -1):
        c0 = A(s * d, .07, .44); ms += [cil(c0, .105, .09, "x", "placa2", 26), cil(c0 + A(s * .045, 0, 0), .080, .03, "x", mat, 26), cil(c0 + A(s * .062, 0, 0), .040, .012, "x", "led", 20)]
        P = catmull([c0 + A(s * .02, .02, .06), c0 + A(s * .06, .10, .06 + alt * .6), c0 + A(s * .07, .22, .06 + alt * 1.3)], 14); ms.append(tubo("antena", P, .034 * (1 - .75 * np.linspace(0, 1, 14)), mat, 10, A(1, 0, 0), .5))
    return ms
def cab_sentinela():   # cabelo moldado em placas, corte até a nuca
    ms = [touca(lambda a: 42 - 34 * S(abs(a), 40, 72) - 40 * S(abs(a), 80, 130))]
    for az in np.arange(98, 268, 27): ms.append(mecha([(180 + (az - 180) * .7, 76, .02), (az, 44, .06), (az, 6, .08), ("v", az, .36, .04), ("v", az, .20, -.08)], .17, .20, ponta=.25))
    for a0, a1, a2, e, w in ((-14, -40, -52, -8, .125), (10, 36, 50, -8, .125), (-5, -14, -20, 4, .105), (4, 10, 14, -6, .105)): ms.append(mecha([(a0, 80, .04), (a1, 56, .10), ((a1 + a2) / 2, 28, .12), (a2, e, .09)], w, .24))
    for s in (1, -1): ms.append(mecha([(s * 34, 74, .03), (s * 66, 42, .09), (s * 70, 4, .10), ("v", s * 64, .30, .05), ("v", s * 56, .10, -.03)], .085, .28))
    for m in ms: m.risco = []
    return ms + orelhas()
def cab_colosso():   # placas para trás e coroa dourada
    ms = [touca(lambda a: 36 - 30 * S(abs(a), 46, 76) - 40 * S(abs(a), 80, 130))]
    for i, az in enumerate((-60, -36, -12, 12, 36, 60)): ms.append(mecha([(az, 33 - abs(az) * .30, .02), (az * 1.02, 54, .13), (az * 1.2, 80, .15), (180 - az * .9 if az else 180, 58, .16), (180 - az * .75, 30, .30 + .06 * (i % 2))], .115, .30, raiz=.75))
    for az in np.arange(96, 270, 28): r = _r(az); ms.append(mecha([(az, 44, .02), (az, 12, .07), ("v", az, .36, .05), ("v", az + r * 6, .10, .0), ("v", az + r * 8, -.12, .10)], .13, .24))
    for s in (1, -1): ms.append(mecha([(s * 50, 56, .03), (s * 70, 30, .09), (s * 73, 0, .09), ("v", s * 66, .28, .05), ("v", s * 58, .06, .0)], .070, .32))
    for m in ms: m.risco = []
    a = np.radians(np.linspace(-74, 74, 49)); P = np.array([pc(x, 26 - 8 * np.cos(np.radians(x)) , .10) for x in np.degrees(a)]); ms.append(tubo("coroa", P, .030, "ouro", 10, nz(P - CC), .4))
    for az, L_ in ((0, .20), (22, .13), (-22, .13)): p = pc(az, 18, .12); n = nz((p - CC) * (1, 1, 0)); ms.append(tubo("ponta", [p - A(0, 0, .055), p + n * .012, p + n * .02 + A(0, 0, L_ * .5), p + n * .0 + A(0, 0, L_)], [.004, .036, .022, .002], "ouro", 8, n, .45))
    return ms + orelhas(.34, mat="ouro")
def sentinela():
    c = novo("sentinela", 1.86); M = materiais("#eef1f6", "#ffb488", ("#8a1f00", "#ff6a14", "#ffd9a0"), ("#aeb6c6", "#eef1f6", "#ffffff", "#ffffff"), "#565d6e", dict(malha=m_("#2a2d38"), placa=dict(tex=faixas((.0045, "#ff7a1e"), (.0062, "#50586a"), (9, "#eef1f6")), metal=.975), placa2=m_("#3c4252"), junta=m_("#79839a", metal=.93), branco=m_("#ffffff", cel=False), bota=m_("#3c4252"), branca2=m_("#eef1f6"), sola=m_("#ff7a1e"), luva=m_("#2a2d38"), led=m_("#ff6a14", cel=False, rim=0), acento=m_("#ff7a1e")))
    M["pele"] = dict(tex=pele_tex("#eef1f6", "#ffb488", forca=.0, juntas=[junta_rosto]), som=(.70, .73, .86)); M["olho"]["tex"] = olho_tex("#8a1f00", "#ff6a14", "#ffd9a0", "#e3e9f4"); M["linha"] = m_("#8d96a8", cel=False, rim=0); M["boca"] = m_("#59606f", cel=False, rim=0)
    corpo_robo(c)
    def pose(): pernas(c, 6, 13, 9, 7, 5, 0, -3); return segura(c, (-.075, -.245, 1.24), (.64, -.60, -.40), (0, 0, 1), .25)
    return c, M, rosto(inclina=.006, abre=.92, sb=dict(ang=.012), bc=dict(sorri=.0, larg=.044)), cab_sentinela(), pose, "fuzil", dict(bico="branca2", cinta="borracha", luva="luva")
def colosso():
    c = novo("colosso", 2.20, .97); M = materiais("#cfc6bd", "#d9a441", ("#7a4300", "#ffb21f", "#fff0b0"), ("#15161c", "#2a2c37", "#3d404e", "#6a6f88"), "#c98f1e", dict(malha=m_("#1d1f27"), placa=dict(tex=faixas((.0085, "#f0b030"), (9, "#343846")), metal=.985), placa2=m_("#454a5a"), junta=m_("#d99a22", metal=.93), ouro=m_("#f0b030", metal=.93), branco=m_("#fff6d8", cel=False), bota=m_("#343846"), sola=m_("#f0b030"), luva=m_("#23252e"), led=m_("#ffc533", cel=False, rim=0), acento=m_("#f0b030")))
    M["pele"] = dict(tex=pele_tex("#ece3d8", "#d9a441", forca=.0, juntas=[junta_rosto]), som=(.66, .64, .76)); M["olho"]["tex"] = olho_tex("#7a4300", "#ffb21f", "#fff0b0", "#f3e9d6"); M["linha"] = m_("#8a7c70", cel=False, rim=0); M["boca"] = m_("#4d4038", cel=False, rim=0)
    corpo_robo(c, 1.45); chapa_(c, "ombreira3", "upperarm_l", "lowerarm_l", -.20, .56, .064, P2, 1.25, 2.4, 1.3)
    for s, l in ((1, "l"), (-1, "r")):   # canhões
        p = c.o("upperarm_" + l) + A(s * .030, .100, .135); d = nz(A(s * .10, -1, .16)); q = lambda t: p + d * t; ms = [tubo("canhao", [q(.17), q(.16), q(-.10), q(-.12)][::-1], [.050, .072, .072, .055], "placa2", 24), tubo("canhao", [q(.15), q(.30), q(.31)], [.046, .046, .040], "junta", 24), tubo("canhao", [q(.29), q(.295), q(.365), q(.37)], [.050, .060, .060, .050], "placa2", 24), tubo("canhaol", [q(.366), q(.374)], .038, "led", 24), tubo("canhao", [q(.02), q(.05)], .0765, "ouro", 24), tubo("canhao", [p + A(0, 0, -.13), p], .036, "junta", 16), caixa(p + A(0, .02, -.085), (.12, .15, .05), .012, None, "placa2")]; c.poe(ms, "clavicle_" + l)
    def pose():
        pernas(c, 8, 15, 5, 4, -4, 3, 0)
        for l in "lr": mao_solta(c, l, .47, -.10, 1.00, 52)
        return None
    return c, M, rosto(inclina=.012, abre=.82, larg=1.0, queixo=1.06, sb=dict(ang=.018, g=.013), bc=dict(sorri=-.004, larg=.050)), cab_colosso(), pose, None, dict(bico="placa2", cinta="ouro", luva="luva")
def comum(c, luva="preto", cinta="borracha", bico=None, led=None): luvas(c, luva); bota(c, "bota", "sola", cinta, bico=bico, led=led)
def monta(nome, pose=True):
    c, M, r, cab, f, tipo, k = globals()[nome](); M.setdefault("couro", m_("#8a5230")); poe_cabeca(c, r, cab); comum(c, **k); G = f() if pose else None; ms = c.prontas()
    if tipo and G:
        for m in arma(tipo)[0]: m.V = m.V @ G[0].T + G[1]; m.N = m.N @ G[0].T if m.N is not None else None; m.nome = "arma"; m.cont = .0012; ms.append(m)
    z = min(m.V[:, 2].min() for m in ms if m.nome == "sola")
    for m in ms: m.V[:, 2] -= z
    return c, M, ms

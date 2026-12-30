"""blender -b -P personagens.py -- <nome> <pasta>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
nome, pasta = sys.argv[sys.argv.index("--") + 1:][:2]; os.makedirs(pasta, exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()
S = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)

F = {  # corpo, rosto e equipamento de cada um (todos originais)
 "lince": dict(titulo="Lince", papel="Atiradora", macro=dict(gender=0., age=.60, muscle=.56, weight=.42, height=.68, proportions=.95, cupsize=.45, firmness=.7), raca=(.05, .75, .2), pele=("callharvey3d_midtoned_female", "middleage_caucasian_female"), cabelo=("elvs_french_braid_variation", "braid01", "ponytail01"), sobr=("eyebrow010", "eyebrow001"), tom=(.95, .86, .82),
   alvos={"chin/chin-width-decr": .55, "chin/chin-triangle": .3, "*cheek/cheek-bones-incr": .5, "nose/nose-scale-horiz-decr": .35, "mouth/mouth-upperlip-volume-incr": .5, "mouth/mouth-lowerlip-volume-incr": .5, "*eyes/eye-scale-incr": .3, "neck/neck-scale-horiz-decr": .35}, uni=("#4a4f45", "#33382f", "#5d6154", "#23271f"), col="#3a3f36", dur="#30352e", ac="#d9822b", capuz=True, leve=True),
 "falcao": dict(titulo="Falcão", papel="Assalto", macro=dict(gender=1., age=.62, muscle=.82, weight=.52, height=.58, proportions=.8), raca=(0, .8, .2), pele=("middleage_caucasian_male", "young_caucasian_male"), cabelo=("short02", "short01"), sobr=("eyebrow005", "eyebrow001"),
   alvos={"chin/chin-width-incr": .5, "chin/chin-prominent-incr": .3, "chin/chin-bones-incr": .4, "*cheek/cheek-bones-incr": .3}, uni=("#8b7b5f", "#6d5f48", "#a08f70", "#4d4434"), col="#6f624b", dur="#5c523f", ac="#c8691f", capacete=True, oculos="#7a4a12", tom=(.86, .75, .68)),
 "marreta": dict(titulo="Marreta", papel="Pesado", macro=dict(gender=1., age=.66, muscle=1., weight=.72, height=.66, proportions=.6), raca=(0, .05, .95), pele=("young_african_male", "middleage_african_male"), cabelo=None, sobr=("eyebrow007", "eyebrow001"),
   alvos={"chin/chin-width-incr": .7, "neck/neck-scale-horiz-incr": .5, "nose/nose-scale-horiz-incr": .3}, uni=("#3b3f45", "#2a2d32", "#4a4f56", "#1d1f23"), col="#33373d", dur="#4c5259", ac="#e0a11e", pesado=True, fone=True),
 "faisca": dict(titulo="Faísca", papel="Engenheira", macro=dict(gender=0., age=.62, muscle=.6, weight=.48, height=.64, proportions=.8, cupsize=.35, firmness=.7), raca=(.95, .05, 0), pele=("young_asian_female", "middleage_asian_female"), cabelo=("rehmanpolanski_hair_bun_brown", "braid01", "short04"), sobr=("eyebrow010", "eyebrow001"),
   tom=(.86, .74, .66), alvos={"*cheek/cheek-volume-incr": .2, "mouth/mouth-upperlip-volume-incr": .4, "mouth/mouth-lowerlip-volume-incr": .4, "*eyes/eye-scale-incr": .3, "chin/chin-width-decr": .3, "neck/neck-scale-horiz-decr": .3}, uni=("#46525b",), col="#2c343b", dur="#d07a2a", ac="#d07a2a", testa=True, fone=True, ferramentas=True),
 "sentinela": dict(titulo="Sentinela", papel="Androide inimigo", macro=dict(gender=1., age=.45, muscle=.7, weight=.4, height=.68, proportions=.9), raca=(0, 1, 0), robo=True, dur="#96652a", dur2="#26292b", ac="#ff5a1f", visor="#ff4a16"),
 "colosso": dict(titulo="Colosso", papel="Chefe", macro=dict(gender=1., age=.55, muscle=1., weight=.85, height=.95, proportions=.35), raca=(0, 1, 0), robo=True, chefe=True, dur="#3c4a3f", dur2="#191b1c", ac="#ffb01f", visor="#ffae1a"),
}[nome]

p = Pessoa(nome, F["macro"], F.get("alvos", {}), F.get("pele", ("young_caucasian_male",)), F.get("cabelo") if not F.get("robo") else None, F.get("sobr"), raca=F["raca"], tom=F.get("tom"))
v = p.v; X, Y, Z = np.abs(v[:, 0]), v[:, 1], v[:, 2]; alt = Z.max(); O = p.osso; bx = lambda b: O(b)
cabeca, maos, pes = p.de("head"), p.de("hand", "thumb", "index", "middle", "ring", "pinky"), p.de("foot", "ball"); neck = p.de("neck")
tronco = p.de("spine", "clavicle", "pelvis"); zp, zs2, zs3, zn = O("pelvis")[2], O("spine_02")[2], O("spine_03")[2], O("neck_01")[2]
ombro = abs(O("upperarm_l")[0]); joelho = O("calf_l"); tornozelo = O("foot_l"); cot = O("lowerarm_l"); pulso = O("hand_l")
ao_longo = lambda a, b: ((np.c_[X, Y, Z] - a) @ (b - a)) / ((b - a) @ (b - a))
braco = ao_longo(O("upperarm_l"), cot); antebraco = ao_longo(cot, pulso); coxa = ao_longo(O("thigh_l"), joelho); canela = ao_longo(joelho, tornozelo)
mb, mab, mcx, mcn = p.de("upperarm"), p.de("lowerarm"), p.de("thigh"), p.de("calf"); clav = p.de("clavicle")
olho = p.eyes if hasattr(p, "eyes") else None
if olho: ec = np.array([olho.matrix_world @ q.co for q in olho.data.vertices]); zo, yo = ec[:, 2].mean(), ec[:, 1].min()
else: zo, yo = alt - .115, Y[cabeca].min() + .03
arma = None
cr = v[cabeca & (Z > zo + .03)]; CC = np.array([0, (cr[:, 1].min() + cr[:, 1].max()) / 2, zo + .012]); RR = np.array([np.ptp(cr[:, 0]) / 2, np.ptp(cr[:, 1]) / 2, alt - zo - .012])   # crânio

if not F.get("robo"):
    uni = tecido("uniforme", F["uni"], vinco=1.15); esc_ = tecido("luva", ("#1c1d1f",), rug=.7, vinco=.5); lona = tecido("lona", (F["col"],), rug=.92, trama=600, vinco=.35); dura = pintura("dura", F["dur"], 0, .55, .45, "#8a8576"); borr = pintura("borracha", "#141516", 0, .75, .1); metal = pintura("ferragem", "#2b2d30", .8, .38, .6); ac = pintura("destaque", F["ac"], 0, .5, .4)
    pesado, leve = F.get("pesado"), F.get("leve")
    # uniforme: camisa e calça com folga e dobras
    camisa = (tronco & (Z > zp - .02) | clav | mb | mab & (antebraco < .9)) & ~cabeca | neck & (Z < zn + .025) & (Y > -9)
    calca = (p.de("pelvis", "thigh") | mcn & (Z > tornozelo[2] + .10) | p.de("spine_01")) & (Z < zp + .09)
    f = .007 + .007 * S(antebraco, .1, .8) * mab + .004 * mb; o1 = p.casca("camisa", camisa, f, .003, uni, suave=5, sub=1, duro=False)
    f = .008 + .012 * mcx * S(coxa, .2, .9) + .016 * mcn * S(1 - np.abs(canela - .45) * 2, 0, 1); o2 = p.casca("calca", calca, f, .003, uni, suave=6, sub=1, duro=False)
    for o, k in ((o1, .017), (o2, .022)):   # dobras do pano
        t = bpy.data.textures.new("dobra", "CLOUDS"); t.noise_scale = .06; t.noise_depth = 2; m = o.modifiers.new("dobra", "DISPLACE"); m.texture = t; m.strength = k; m.mid_level = .5; o.modifiers.move(len(o.modifiers) - 1, 2)
    luva = maos | mab & (antebraco > .84); p.casca("luvas", luva, .0028, .0015, esc_, suave=1, sub=1, duro=False)
    # botas: juntam os dedos do pé num volume só
    sb = pes | mcn & (Z < tornozelo[2] + .16)
    b = p.casca("botas", sb, .011 + .004 * (Z < .05), 0, borr, suave=5, duro=False, fecha=True); p.funde(b, .006, 5, pintura("solado", "#0c0c0d", 0, .85, .1))
    p.casca("cano", mcn & (Z > tornozelo[2] + .07) & (Z < tornozelo[2] + .17), .019, .004, esc_, suave=6, sub=1, duro=False)
    # colete tático
    esp = .034 if pesado else (.018 if leve else .026)
    cz = tronco | clav | p.de("spine"); abre = .150 + .05 * S(Z, zs3, zn)
    sel = cz & (Z > zs2 - .05) & (Z < zn + .005) & (X < ombro * .86) & ~((X < .062 + .02 * (Y > 0)) & (Z > zn - .055)) & ~mb & ~((Z > zs3 + .10) & (X > ombro * .72))
    colete = p.casca("colete", sel, .020, esp * .6, lona, suave=16, sub=1, quina=.004)
    arv = p.bvh(colete, o1, o2)
    for y0, lado, d in ((-1, "frente", (0, 1, 0)), (1, "costas", (0, -1, 0))):
        zc = (zs3 + zn) / 2 - .035; L, A = (.30, .33) if pesado else ((.22, .25) if leve else (.25, .29))
        p.peca("placa_" + lado, [("cx", (0, 0, 0), (L, A * .80, esp)), ("cx", (0, A * .44, 0), (L * .72, A * .14, esp * .9)), ("cx", (0, -.02, esp * .55), (L * .84, A * .5, .008))] + [("cx", (0, -A * .33 + i * .038, esp * .62), (L * .92, .020, .006)) for i in range(3)], (0, y0 * .3, zc), d, "spine_03", lona, arv, fundo=.010, seg=3, quina=.010, curva=.92)
    arv = p.bvh(colete, o1, o2, *[o for o in p.partes if "placa" in o.name]); zb = zs2 + .015
    carr = lambda w, h, t: [("cx", (0, 0, t / 2), (w, h, t)), ("cx", (0, h * .36, t * .62), (w * 1.05, h * .34, t * .95)), ("cx", (0, h * .30, t * 1.12), (w * .3, h * .16, .006))]
    for i in range(3): p.peca(f"carregador{i}", carr(.070, .125, .034), ((i - 1) * .078, -.4, zb), (0, 1, 0), "spine_02", lona, arv, fundo=.004, quina=.006, seg=3, curva=.8)
    for s in (1, -1): p.peca(f"bolso{s}", carr(.085, .105, .045), (s * .165, -.32, zb - .01), (-s * .45, 1, 0), "spine_02", lona, arv, fundo=.006, quina=.007, seg=3)
    p.peca("radio", [("cx", (0, 0, .018), (.052, .098, .032)), ("cil", (.016, .10, .018), .004, .13, "y"), ("cil", (-.012, .056, .018), .007, .02, "y")], (.105, -.4, zs3 + .075), (0, 1, 0), "spine_03", metal, arv, quina=.004)
    p.peca("emblema", [("cx", (0, 0, .003), (.070, .026, .004))], (-.075, -.4, zs3 + .085), (0, 1, 0), "spine_03", ac, arv, quina=.0015)
    if pesado or F.get("ferramentas"):
        p.peca("mochila", [("cx", (0, 0, .055), (.27, .36, .11)), ("cx", (0, -.05, .125), (.21, .20, .05)), ("cx", (0, .155, .07), (.25, .07, .13))], (0, .4, zs3 - .01), (0, -1, 0), "spine_03", lona, arv, fundo=.004, quina=.018, seg=4, curva=.5)
        for s in (1, -1): p.peca(f"cilindro{s}", [("cil", (0, 0, .03), .034, .20, "y"), ("cil", (0, .115, .03), .016, .03, "y")], (s * .12, .4, zs3 - .09), (0, -1, 0), "spine_03", ac if s > 0 else metal, p.bvh(*[o for o in p.partes if "mochila" in o.name]), quina=.004)
    else:
        for s in (1, -1): p.peca(f"tras{s}", carr(.115, .15, .055), (s * .068, .4, zs2 + .02), (0, -1, 0), "spine_02", lona, arv, fundo=.004, quina=.009, seg=3)
    # cinto, coldre e bolsos
    cint = p.casca("cinto", tronco & (Z > zp + .015) & (Z < zp + .072) | p.de("thigh") & (Z > zp + .02) & (Z < zp + .06), .024, .007, borr, suave=8, quina=.002)
    arv = p.bvh(cint, o2); p.peca("fivela", [("cx", (0, 0, .004), (.060, .042, .010)), ("cx", (0, 0, .008), (.034, .022, .010))], (0, -.4, zp + .045), (0, 1, 0), "pelvis", metal, arv, quina=.003)
    for s, y, k in ((1, -.10, .085), (1, .10, .10), (-1, .11, .09)): p.peca(f"cinto{s}{y}", carr(k, .10, .045), (s * .4, y * .5, zp + .02), (-s, -y * 3, 0), "pelvis", lona, arv, fundo=.004, quina=.007, seg=3)
    p.peca("coldre", [("cx", (0, -.02, .020), (.070, .17, .038)), ("cx", (0, .09, .022), (.036, .08, .030)), ("cx", (.006, .125, .024), (.032, .05, .028))], (-.4, -.01, O("thigh_r")[2] - .17), (1, 0, 0), "thigh_r", dura, arv, fundo=.002, quina=.008, seg=3)
    for k, zz in enumerate((.12, .22)): p.casca(f"cinta{k}", mcx & (v[:, 0] < 0) & (np.abs(Z - (O("thigh_r")[2] - zz)) < .018), .026, .003, borr, suave=4, quina=.001)
    for s in (1, -1): p.peca(f"cargo{s}", [("cx", (0, 0, .012), (.135, .165, .024)), ("cx", (0, .058, .026), (.140, .050, .010))], (s * .45, O("thigh_l")[1] + .01, O("thigh_l")[2] - .235 * alt / 1.8), (-s, 0, 0), "thigh_l" if s > 0 else "thigh_r", uni, p.bvh(o2), fundo=.003, quina=.007, seg=3, curva=.9)
    M_ = (O("upperarm_l") * .62 + cot * .38); p.peca("divisa", [("cx", (0, 0, .002), (.055, .070, .003))], (M_[0], M_[1], M_[2]), (-.8, 0, -.6), "upperarm_l", ac, p.bvh(o1), quina=.001, curva=1.0)
    # joelheiras e cotoveleiras
    for l, s in (("l", 1), ("r", -1)):
        lad = np.sign(v[:, 0]) == s
        k = (mcx | mcn) & lad & (np.abs(Z - joelho[2] - .005) < .085) & (Y < joelho[1] - .012); p.casca("joelho_" + l, k, .030, .012, dura, suave=10, sub=1, quina=.004)
        k = (mcx | mcn) & lad & (np.abs(Z - joelho[2] - .005) < .050) & (Y < joelho[1] - .028); p.casca("joelho2_" + l, k, .041, .007, borr, suave=8, sub=1, quina=.003)
        k = (mb | mab) & lad & (np.abs(np.where(mb, (braco - 1) * .28, antebraco * .25)) < .055) & (Y > cot[1] + .004); p.casca("cotovelo_" + l, k, .018, .009, dura, suave=6, sub=1, quina=.003)
    if pesado or F.get("capacete"):
        g = .034 if pesado else .024
        for l, s in (("l", 1), ("r", -1)):
            k = mb & (np.sign(v[:, 0]) == s) & (braco > -.12) & (braco < .52) & (np.einsum("ij,j->i", np.c_[X, Y, Z] - O("upperarm_l"), np.array([.75, 0, .66])) > -.018); p.casca("ombro_" + l, k, g, .010, dura, suave=9, sub=1, quina=.004)
    if pesado:
        for l, s in (("l", 1), ("r", -1)):
            lad = np.sign(v[:, 0]) == s; p.casca("coxa_" + l, mcx & lad & (coxa > .24) & (coxa < .70) & (p.nv[:, 1] < -.15), .030, .012, dura, suave=12, sub=1, quina=.004); p.casca("canela_" + l, mcn & lad & (canela > .2) & (canela < .72) & (p.nv[:, 1] < .05), .030, .010, dura, suave=12, sub=1, quina=.004); p.casca("braco_" + l, mab & lad & (antebraco > .22) & (antebraco < .8), .018, .008, dura, suave=8, sub=1, quina=.004)
    # cabeça
    nariz = yo - .02
    if F.get("capuz"): p.casca("lenco", (neck | cabeca | p.de("spine_03", "clavicle")) & (Z > zn - .045) & (Z < zo - .098 + .03 * S(Y, yo + .05, yo + .16)) & (X < .115), .013 + .008 * S(-Y, -yo - .1, -yo + .05), .004, tecido("lenco", ("#5b5647", "#46412f", "#6d6753"), 14, vinco=2.0), suave=8, sub=1, duro=False)
    if F.get("capacete"):
        g = lambda a: zo + .036 - .040 * min(max((abs(a) - 48) / 25, 0), 1) + .016 * math.exp(-((abs(a) - 92) / 16) ** 2) - .030 * min(max((abs(a) - 115) / 30, 0), 1)
        cap = p.faixa("capacete", CC + (0, .004, -.004), RR + (.017, .019, .024), -180, 180, g, CC[2] + (RR[2] + .02), .010, dura, n=96, m=22, quina=.003); p.faixa("aba", CC + (0, .004, -.004), RR + (.0285, .0305, .034), -180, 180, g, lambda a: g(a) + .010, .003, borr, n=96, m=4); av = p.bvh(cap)
        for q in (-1, 1): p.faixa(f"nervura{q}", CC + (0, .004, -.004), RR + (.027, .029, .034), 90 + q * 78, 90 + q * 78 + 24, zo + .075, zo + .092, .004, dura, n=12, m=4, quina=.0015)
        p.peca("suporte", [("cx", (0, 0, .004), (.050, .052, .012)), ("cx", (0, -.006, .014), (.030, .034, .014))], (0, -.4, zo + .092), (0, 1, 0), "head", metal, av, quina=.003)
        for s in (1, -1): p.peca(f"trilho{s}", [("cx", (0, 0, .004), (.115, .020, .010))] + [("cx", (-.045 + i * .018, 0, .010), (.008, .022, .006)) for i in range(6)], (s * .4, yo + .115, zo + .052), (-s, 0, 0), "head", metal, av, quina=.0015)
        p.peca("bateria", [("cx", (0, 0, .012), (.078, .046, .026))], (0, .4, zo + .045), (0, -1, 0), "head", lona, av, quina=.007, seg=3)
        for o in p.partes:
            if o.name.lower().find("short") >= 0 or o is getattr(p, "hair", None): o.hide_render = True
    if F.get("capacete") or F.get("fone"):
        for s in (1, -1):
            c = v[cabeca & (np.abs(Z - (zo - .012)) < .03)]; xm = c[:, 0].max() if s > 0 else c[:, 0].min(); o = solido(nome + f"_fone{s}", [("cil", (0, 0, 0), .036, .034, "x"), ("cil", (s * .02, 0, 0), .026, .012, "x"), ("cx", (s * .012, 0, .035), (.012, .016, .05))], borr, .006, 3); o.location = (xm + s * .006, yo + .098, zo - .022); p.prende(o, "head")
        o = solido(nome + "_mic", [("cil", (0, 0, 0), .003, .085, "y"), ("cil", (0, -.045, 0), .0065, .014, "y")], borr, .001, 2); o.location = (c[:, 0].max() - .002, yo + .055, zo - .060); o.rotation_euler = (.25, 0, -.35); p.prende(o, "head")
    if F.get("fone") and not F.get("capacete"): p.casca("arco", cabeca & (np.abs(Y - (yo + .098)) < .014) & (Z > zo + .01), .012, .005, borr, suave=6, sub=1, quina=.002)
    if F.get("oculos") or F.get("testa"):
        te = bool(F.get("testa")); zc = zo + (.070 if te else -.001); yf = v[cabeca & (np.abs(Z - zc) < .012) & (X < .02)][:, 1].min(); xs = np.abs(v[cabeca & (np.abs(Z - zc) < .02) & (np.abs(Y - (yf + .06)) < .02)][:, 0]).max(); fo = .020 if te else .006
        C2 = np.array([0, yf + .088, zc]); R2 = np.array([xs + .010 + fo, .088 + .014 + fo, 1]); L = lambda a: zc - (.024 if not te else .017) + .013 * math.exp(-(a / 9) ** 2) * (not te); H = lambda a: zc + (.021 if not te else .016) - .004 * (abs(a) / 70) ** 2
        p.faixa("lente", C2, R2 + (.002, .002, 0), -66, 66, L, H, .0022, vidro("viseira", F.get("oculos") or "#0f6a7a", .05), n=48, m=8, cil=True, quina=.0008)
        p.faixa("aro_cima", C2, R2 + (.0005, .0005, 0), -70, 70, lambda a: H(a) - .001, lambda a: H(a) + .006, .006, borr, n=48, m=4, cil=True); p.faixa("aro_baixo", C2, R2 + (.0005, .0005, 0), -70, 70, lambda a: L(a) - .006, lambda a: L(a) + .001, .006, borr, n=48, m=4, cil=True)
        e_ = .030 if F.get("capacete") else (.022 if te else .008); p.faixa("elastico", np.array([0, CC[1], zc]), np.array([RR[0] + e_, RR[1] + e_, 1]), 62, 298, zc - .010, zc + .010, .003, borr, n=60, m=4, cil=True, quina=.0008)
    p.esconde((camisa | calca | luva | sb) & ~cabeca & ~(neck & (Z > zn)))
    arma = fuzil(cor={"lince": "#3b3f36", "falcao": "#6b6049", "marreta": "#2a2c2e", "faisca": "#34383d"}[nome], acento=F["ac"], pesado=bool(pesado))
else:
    # androide: malha de borracha por baixo, placas de metal por cima, sem rosto
    ch = F.get("chefe"); bor = pintura("malha", "#17181b", .1, .62, .0, nervura=38); pl = pintura("placa", F["dur"], .12, .48, .9, "#8d9194", linhas=7 if not ch else 4.5); es = pintura("placa2", F["dur2"], .7, .36, .6, linhas=11); ac = luz("led", F["ac"], 4); vis = luz("visor", F["visor"], 4.5); me = pintura("pistao", "#8f9498", 1., .22, .1); k = 1.7 if ch else 1.
    for i in range(len(p.c.data.materials)): p.c.data.materials[i] = bor
    for a in ("eyes", "eyebrows", "eyelashes", "teeth"):
        if hasattr(p, a): p.partes.remove(getattr(p, a)); bpy.data.objects.remove(getattr(p, a))
    lado = lambda s: np.sign(v[:, 0]) == s
    cb = v[cabeca & (Z > zo - .11)]; ce = np.array([0, (cb[:, 1].min() + cb[:, 1].max()) / 2 + .004, (cb[:, 2].min() + cb[:, 2].max()) / 2]); er = np.array([np.ptp(cb[:, 0]) * .47, np.ptp(cb[:, 1]) * .46, np.ptp(cb[:, 2]) * .56]); ov = lambda q=.95: (q, ce, er)
    base = p.casca("fibra", (tronco | mb | mab | mcx | mcn | neck | clav) & (Z > .12), .004, .002, bor, suave=4, sub=1, duro=False)
    c0 = np.array([0, CC[1] + .002, zo + .004]); r0 = np.array([RR[0] + .006, RR[1] + .004, alt - zo + .006]); r1 = r0 + .007; zb = zo - .115 * alt / 1.9; q_ = np.array([r1[0], r1[1], .20])
    p.faixa("cranio", c0, r0, -180, 180, zb, c0[2] + r0[2], .004, es, n=80, m=26); p.faixa("fronte", c0, r1, -76, 76, lambda a: zo + .017 + .010 * (abs(a) / 76) ** 2, lambda a: c0[2] + r1[2] * (.93 - .25 * (abs(a) / 76) ** 2), .006, pl, n=60, m=16, quina=.003)
    [p.faixa(f"crista{q}", c0, r1 + .006, q * 30 - 6, q * 30 + 6, zo + .046, c0[2] + r1[2] * .80, .005, es, n=8, m=14, quina=.002) for q in (1, -1)]; p.faixa("topo", c0, r1, 100, 260, zo - .02, c0[2] + r1[2] * .90, .006, pl, n=60, m=16, quina=.003)
    p.faixa("face", c0, r0 + .004, -58, 58, zo - .052, zo + .034, .003, bor, n=60, m=10, quina=.001)
    olhos_ = [(-15, -.004, .019), (15, .010, .010), (19, -.016, .010)] if not ch else [(0, .004, .023), (-27, -.010, .012), (27, -.010, .012), (-22, .020, .008), (22, .020, .008)]
    for i, (az, dz_, rl) in enumerate(olhos_):
        a = math.radians(az); t = (zo + dz_ - c0[2]) / r0[2]; q = math.sqrt(1 - t * t); R_ = r0 + .006; po = Vector((R_[0] * q * math.sin(a), c0[1] - R_[1] * q * math.cos(a), zo + dz_)); rot = (math.pi / 2, 0, a)
        for nm, f_, mt in (("aro", [("cil", (0, 0, .002), rl * 1.35, .012, "z")], es), ("lente", [("cil", (0, 0, .0065), rl, .008, "z")], vis)):
            o = solido(nome + f"_{nm}{i}", f_, mt, .0015, 2); o.location = po; o.rotation_euler = rot; p.prende(o, "head")
    p.faixa("mascara", c0, q_, -66, 66, lambda a: zb - .004 + .055 * (abs(a) / 66) ** 2.2, lambda a: zo - .040 + .010 * math.exp(-(a / 14) ** 2) + .012 * (abs(a) / 66), .008, pl, n=56, m=12, quina=.003); [p.faixa(f"grelha{s}{i}", c0, q_ + .008, s * 40 - 11, s * 40 + 11, zb + .036 + i * .011, zb + .041 + i * .011, .003, es, n=10, m=3, quina=.0008) for i in range(3) for s in (1, -1)]
    for s in (1, -1):
        o = solido(nome + f"_ouvido{s}", [("cil", (0, 0, 0), .034, .030, "x"), ("cil", (s * .014, 0, 0), .022, .016, "x"), ("cx", (0, .018, .035), (.012, .016, .075))], es, .004, 3); o.location = (s * (r1[0] + .008), c0[1] + .008, zo - .008); p.prende(o, "head")
        o = solido(nome + f"_ledc{s}", [("cil", (0, 0, 0), .010, .006, "x")], ac, .001, 2); o.location = (s * (r1[0] + .031), c0[1] + .008, zo - .008); p.prende(o, "head")
        for q in (.028, -.004): o = solido(nome + f"_pistao{s}{q}", [("cil", (0, 0, 0), .0075, .13 * alt / 1.9, "z"), ("cil", (0, 0, -.02), .012, .05, "z")], me, .001, 2); o.location = (s * .050, c0[1] + .01 + q, zb + .005); o.rotation_euler = (.12, s * -.15, 0); p.prende(o, "neck_01")
    peit = (tronco | clav) & (Z > zs3 - .035) & (Z < zn - .012) & (X < ombro * 1.02) & ~mb
    p.casca("peito", peit & (Y < .03), .020 * k, .012 * k, pl, suave=16, sub=1, quina=.004); p.casca("dorso", peit & (Y > -.01), .017 * k, .010 * k, es, suave=18, sub=1, quina=.004)
    for i in range(3): p.casca(f"abd{i}", tronco & (np.abs(Z - (zp + (.10 + i * .058) * alt / 1.8)) < .027 * alt / 1.8) & (X < .15 * alt / 1.8) & (Y < .03), .014 * k, .007 * k, es if i % 2 else pl, suave=8, sub=1, quina=.003)
    p.casca("bacia", (p.de("pelvis") | mcx) & (Z > zp - .075) & (Z < zp + .055) & ((X < .055) | (Z > zp - .01)), .017 * k, .008 * k, pl, suave=10, sub=1, quina=.003); p.casca("gola", (neck | p.de("spine_03")) & (Z > zn - .02) & (Z < zn + .035) & (X < .1), .018 * k, .008, es, suave=10, sub=1, quina=.003)
    for l, s in (("l", 1), ("r", -1)):
        L = lado(s); C = lambda n, sel, d, e, m, su=12: p.casca(n + "_" + l, sel & L, d * k, e * k, m, suave=su, sub=1, quina=.003)
        C("ombro", mb & (braco > -.15) & (braco < .42) & (np.einsum("ij,j->i", np.c_[X, Y, Z] - O("upperarm_l"), np.array([.75, 0, .66])) > -.030), .026, .012, pl); C("biceps", mb & (braco > .46) & (braco < .84), .012, .007, es); C("antebraco", mab & (antebraco > .16) & (antebraco < .86), .016, .008, pl); C("punho", mab & (antebraco > .87), .012, .006, es, 5)
        C("coxa", mcx & (coxa > .24) & (coxa < .80) & (p.nv[:, 1] < .25), .018, .010, pl); C("coxa2", mcx & (coxa > .34) & (coxa < .78) & (p.nv[:, 1] > .45), .014, .007, es); C("joelho", (mcx | mcn) & (np.abs(Z - joelho[2]) < .080 * alt / 1.8) & (p.nv[:, 1] < -.1), .024, .012, es, 8)
        C("canela", mcn & (canela > .17) & (canela < .84), .018, .009, pl); C("led", mcn & (np.abs(canela - .40) < .034), .028, .002, ac, 10); C("ledb", mab & (np.abs(antebraco - .45) < .045), .0245, .002, ac, 10)
    b = p.casca("pes", pes | mcn & (Z < tornozelo[2] + .07), .014 * k, 0, es, suave=5, duro=False, fecha=True); p.funde(b, .008, 7, pl)
    p.casca("maos", maos, .0035 * k, .002, es, suave=2, sub=1, duro=False)
    arv = p.bvh(*[o for o in p.partes if any(x in o.name for x in ("peito", "dorso", "fibra"))])
    p.peca("nucleo", [("cil", (0, 0, .006), .040 * k ** .5, .016, "z"), ("cil", (0, 0, .012), .046 * k ** .5, .006, "z")], (0, -.4, zs3 + .055), (0, 1, 0), "spine_03", es, arv, quina=.003); p.peca("nucleo2", [("cil", (0, 0, .015), .027 * k ** .5, .010, "z")], (0, -.4, zs3 + .055), (0, 1, 0), "spine_03", ac, arv, quina=.001)
    for s in (1, -1):
        p.peca(f"tubo{s}", [("cil", (0, 0, .03), .024 * k, .24 * k, "y"), ("cil", (0, .13 * k, .03), .017 * k, .03, "y")], (s * .075 * k, .5, zs3 + .02), (0, -1, 0), "spine_03", me, arv, quina=.003); p.peca(f"grade{s}", [("cx", (0, -.02 + i * .013, .006), (.06, .006, .012)) for i in range(5)], (s * .085, -.4, zs3 + .0), (0, 1, 0), "spine_03", es, arv, quina=.001, seg=1)
    p.peca("reator", [("cx", (0, 0, .05), (.17 * k, .26 * k, .09 * k)), ("cx", (0, .02, .10 * k), (.10 * k, .16 * k, .03))], (0, .5, zs3 + .01), (0, -1, 0), "spine_03", pl, arv, quina=.012, seg=3); p.peca("reator2", [("cx", (0, i * .03 * k, .125 * k), (.07 * k, .010, .008)) for i in range(-1, 3)], (0, .5, zs3 + .01), (0, -1, 0), "spine_03", ac, arv, quina=.001, seg=1)
    if ch:
        for s in (1, -1):
            p.peca(f"canhao{s}", [("cx", (0, 0, .07), (.13, .13, .14)), ("cil", (0, 0, .20), .035, .16, "z"), ("cil", (0, 0, .285), .046, .03, "z")], (s * ombro * .92, O("upperarm_l")[1], O("upperarm_l")[2] + .02), (0, .55, -1), "clavicle_" + ("l" if s > 0 else "r"), es, p.bvh(*[o for o in p.partes if "ombro" in o.name or "fibra" in o.name]), quina=.008, seg=3)
    arma = fuzil(cor="#3a3d41" if not ch else "#2a1614", acento="#ff3b1f" if not ch else "#ffb01f", pesado=bool(ch)); p.esconde(~cabeca & ~maos & ~pes | cabeca)

tri = sum(len(o.data.polygons) for o in p.partes) + len(p.c.data.polygons); print("PECAS", len(p.partes), "faces base", tri)
bpy.ops.wm.save_as_mainfile(filepath=f"{pasta}/{nome}_t.blend")
em_guarda(p, arma, alt=.02, **{"lince": dict(olha=-14, peso=10, torce=8, cano=(.50, -.55, -.75)), "falcao": dict(olha=10, peso=6), "marreta": dict(olha=0, torce=-6, peso=4, cano=(.72, -.62, -.40)), "faisca": dict(olha=-8, peso=12, torce=10, cano=(.55, -.62, -.62)), "sentinela": dict(olha=8, peso=5, cano=(.60, -.72, -.36)), "colosso": dict(olha=4, peso=3, cano=(.66, -.66, -.40))}[nome])
estudio(alt); q = float(os.environ.get("ESCALA", 1)); W, H = int(900 * q), int(1350 * q)
foto(f"{pasta}/{nome}_corpo.png", (0, 0, alt * .51), (-1.35, -4.9, alt * .62), 84 * 1.9 / alt, W, H)
foto(f"{pasta}/{nome}_rosto.png", (0, 0, zo - .045), (-.42, -1.35, zo + .02), 70, W, int(W * .95), 5.6)
if os.environ.get("COSTAS", "1") == "1": foto(f"{pasta}/{nome}_costas.png", (0, 0, alt * .51), (1.9, 3.9, alt * .66), 76 * 1.9 / alt, int(W * .7), int(H * .7))
print("PRONTO", nome)

# Peças do cenário e gente: blender -b -P cenario.py -- cenario <saida> [hdr]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
arg = sys.argv[sys.argv.index('--')+1:]; SAI = arg[1]; todos = []; rnd = random.Random(7)
def peca(nome, f, ang=35, ao=0):
    m = Malha(); f(m); o = m.objeto(nome, ang, False); todos.append(o)
    if ao: oclusao([o], ao, 24)
    return o
def mureta(m):
    q = [(.28,0),(.28,.08),(.16,.30),(.10,.80),(.085,.82),(-.085,.82),(-.10,.80),(-.16,.30),(-.28,.08),(-.28,0)]; n = 9; vs = []; fs = []
    for i in range(n):
        z = -1.5+3*i/(n-1); k = .97 if i in (0, n-1) else 1; vs += [(x*k, y*k, z) for x, y in q]
    for i in range(n-1): fs += [(i*10+j, i*10+j+1, i*10+11+j, i*10+10+j) for j in range(9)]
    m.soma(vs, fs+[tuple(range(10)), tuple(range((n-1)*10, n*10))[::-1]], 'concreto')
    for z in (-.9, .9): m.caixa((0,.05,z), (.285,.05,.16), 'preto', .01)
    for s in (-1, 1): m.caixa((s*.125, .62, 0), (.012,.05,.09), 'laranja', .005)
peca('mureta', mureta, 30, .6)
def poste(m):
    m.torno((0,0,0), [(0,.19),(.05,.19),(.06,.12),(.5,.11),(4,.085),(8.2,.06)], 'poste', 14, 'y'); m.tubo([(0,8.1,0),(-.15,8.5,0),(-.6,8.75,0),(-1.5,8.85,0)], .04, 'poste', 10); m.caixa((-1.75,8.84,0), (.36,.05,.14), 'poste', .04, rot=(0,0,-.04), seg=3); m.caixa((-1.78,8.785,0), (.27,.012,.105), 'lampada', .008, rot=(0,0,-.04))
    m.caixa((0,1.2,.1), (.07,.14,.04), 'poste', .01)
peca('poste', poste)
def fiacao(m): # vão de 34 m
    m.torno((0,0,0), [(0,.16),(9.6,.11),(9.6,.001)], 'concreto', 10, 'y'); m.caixa((0,9.1,0), (1.1,.055,.06), 'madeira', .01); m.caixa((0,8.2,0), (.7,.045,.05), 'madeira', .01); m.torno((.34,7.2,0), [(-.45,.001),(-.45,.24),(.45,.24),(.5,.1),(.5,.001)], 'poste', 16, 'y')
    for i in range(5): m.caixa((.34, 6.85+i*.17, 0), (.27,.02,.27), 'poste', .01)
    for o, h, f in ((-1,9.25,1.1),(-.4,9.25,1.15),(.4,9.25,1.05),(1,9.25,1.2),(-.5,8.3,1.5),(.1,8.3,1.7),(.5,8.3,1.55),(.0,7.6,2.0)):
        if h > 8: m.torno((o,h-.05,0), [(-.08,.03),(0,.045),(.05,.02),(.06,.001)], 'branco', 8, 'y')
        m.tubo([(o, h-4*f*t*(1-t), 34*t) for t in [i/10 for i in range(11)]], .014 if h > 8 else .022, 'preto', 4)
peca('fiacao', fiacao)
def cone(m): m.caixa((0,.02,0), (.2,.02,.2), 'preto', .012); m.torno((0,0,0), [(.04,.15),(.24,.105)], 'laranja', 20, 'y'); m.torno((0,0,0), [(.24,.105),(.40,.075)], 'branco', 20, 'y'); m.torno((0,0,0), [(.40,.075),(.70,.022),(.71,.001)], 'laranja', 20, 'y')
peca('cone', cone)
def container(m):
    L, H, W = 6.05, 1.3, 1.22
    for s in (-1, 1): # lateral corrugada de verdade
        vs, fs, k = [], [], 0
        for i in range(44):
            z0 = -L+.12+i*(2*L-.24)/44; d = (2*L-.24)/44
            for a, x in ((0,0),(.3,0),(.45,-.035),(.85,-.035)): vs += [(s*(W-.02+x), .14, z0+a*d), (s*(W-.02+x), 2*H-.1, z0+a*d)]
        n = len(vs)//2; fs = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n-1)]; m.soma(vs, fs, 'container')
        for y in (.07, 2*H-.05): m.caixa((s*(W-.04), y, 0), (.06,.07,L), 'container', .01)
        for z in (-L+.06, L-.06): m.caixa((s*(W-.06), H, z), (.07,H,.07), 'container', .012)
    m.caixa((0,2*H-.06,0), (W-.05,.02,L-.05), 'container', .005); m.caixa((0,H,-L+.07), (W-.1,H-.1,.02), 'container', .005)
    for x in (-.6, .6): m.caixa((x,H,L-.06), (.56,H-.14,.025), 'container', .01); m.tubo([(x+.2,.15,L), (x+.2,2*H-.15,L)], .018, 'aluminio', 6); m.tubo([(x-.2,.15,L), (x-.2,2*H-.15,L)], .018, 'aluminio', 6); m.caixa((x,1.05,L+.01), (.2,.018,.015), 'aluminio')
peca('container', container, 30)
def guindaste(m):
    for z in (-7, 7):
        for x in (20, 31): m.caixa((x,16,z), (.55,16,.55), 'guindaste', .06); m.caixa((x,.8,z), (.9,.8,1.6), 'guindaste', .1)
        m.caixa((25.5,31,z), (6,.8,.5), 'guindaste', .06); m.caixa((25.5,11,z), (5.6,.5,.4), 'guindaste', .05); m.tubo([(20,12,z),(31,30,z)], .22, 'guindaste')
    for x in (20, 31): m.caixa((x,31,0), (.5,.7,7), 'guindaste', .05); m.caixa((x,11,0), (.4,.5,7), 'guindaste', .05)
    for z in (-1.6, 1.6): m.caixa((6,33,z), (27,.55,.28), 'guindaste', .04); m.tubo([(-20,33.5,z),(20,44,0),(33,33.5,z)], .14, 'guindaste')
    for i in range(-12, 20): m.tubo([(i*1.66,33.3,-1.6),(i*1.66+.83,33.3,1.6)], .06, 'guindaste', 5)
    m.caixa((20,38.5,0), (.5,5.5,.5), 'guindaste', .05); m.caixa((9,31.6,0), (1.4,1.1,1.3), 'branco', .1); m.caixa((9,31.5,0), (1.42,.5,1.1), 'vidro', .05)
    for i in range(-18, 30, 6): m.caixa((i,32.3,0), (.5,.1,.35), 'lampada', .03)
peca('guindaste', guindaste)
def viaduto(m):
    m.caixa((0,9.6,0), (75,.55,6.6), 'concreto', .05); m.caixa((0,8.6,-4), (75,.75,.45), 'concreto', .05); m.caixa((0,8.6,4), (75,.75,.45), 'concreto', .05); m.caixa((0,8.6,0), (75,.75,.45), 'concreto', .05)
    for s in (-1, 1):
        m.caixa((0,10.5,s*6.45), (75,.5,.12), 'concreto', .03)
        for i in range(-37, 38): m.tubo([(i*2,10.9,s*6.45),(i*2,11.5,s*6.45)], .025, 'poste', 5)
        m.tubo([(-75,11.5,s*6.45),(75,11.5,s*6.45)], .03, 'poste', 5)
    for x in (-34,-13,13,34): m.caixa((x,7.5,0), (1.3,.45,5.6), 'concreto', .1); m.torno((x,0,-3.2), [(0,.75),(7.2,.75)], 'concreto', 20, 'y'); m.torno((x,0,3.2), [(0,.75),(7.2,.75)], 'concreto', 20, 'y')
    m.caixa((0,9.7,-6.75), (6.2,1.5,.06), 'placaverde', .03)
CORES['placaverde'] = (.01,.16,.06,0,.5); peca('viaduto', viaduto)
def refletor(m):
    m.caixa((0,.55,0), (.5,.45,.9), 'laranja', .05); m.torno((.5,.3,-.5), [(-.1,.001),(-.1,.28),(.1,.28),(.1,.001)], 'borracha', 20); m.torno((-.5,.3,-.5), [(-.1,.001),(-.1,.28),(.1,.28),(.1,.001)], 'borracha', 20); m.tubo([(0,1,0),(0,5.4,0)], .05, 'poste')
    for x in (-.45, .45):
        for y in (5.1, 5.6): m.caixa((x,y,.12), (.32,.2,.07), 'poste', .03); m.caixa((x,y,.2), (.28,.16,.01), 'lampada', .006)
peca('refletor', refletor)
def pneus(m):
    for i in range(5): dx, dz = rnd.uniform(-.03,.03), rnd.uniform(-.03,.03); m.torno((dx, .11+i*.215, dz), [(-.1,.19),(-.105,.28),(-.085,.335),(-.04,.345),(.04,.345),(.085,.335),(.105,.28),(.1,.19),(.06,.2),(-.06,.2),(-.1,.19)], 'borracha', 26, 'y')
peca('pneus', pneus, 40, .3)
# --- prédios com janelas embutidas: frente em x=0 olhando para -x, comprimento em z ---
def predio(nome, w, nz, and_, prof, tipo):
    def f(m):
        pe, h0, cz = 3.1, 3.9, w/nz; H = h0+and_*pe
        m.caixa((prof/2+.28, H/2, 0), (prof/2, H/2, w/2-.02), 'parede', .01)
        def face(org, ax, n, c): # vidro recuado + pilares + faixas
            q = lambda u, y, d: tuple(org[k]+ax[k]*u+(0,1,0)[k]*y+nor[k]*d for k in range(3)); nor = (-1,0,0) if ax[2] else (0,0,-1 if org[2] < 0 else 1)
            m.soma([q(0,h0,-.0), q(n*c,h0,0), q(n*c,H,0), q(0,H,0)], [(0,1,2,3)], 'janela', [(0,0),(n,0),(n,and_),(0,and_)])
            def bx(u0, u1, y0, y1, d, mt, r=.02):
                a, b_ = q(u0,y0,0), q(u1,y1,d); m.caixa([(a[k]+b_[k])/2 for k in range(3)], [max(.01, abs(a[k]-b_[k])/2) for k in range(3)], mt, r, seg=1)
            pil = .55 if tipo != 'vidro' else .12
            for i in range(n+1): bx(max(0, i*c-pil/2), min(n*c, i*c+pil/2), h0, H, .28, 'parede')
            for k in range(and_): y = h0+k*pe; bx(0, n*c, y, y+(.95 if tipo != 'vidro' else .3), .28, 'parede'); bx(0, n*c, y+2.65, y+pe, .28, 'parede'); tipo != 'vidro' and bx(0, n*c, y+.93, y+1.0, .36, 'moldura')
            if tipo != 'vidro':
                for k in range(and_):
                    for i in range(n): u = i*c+c/2; y = h0+k*pe; bx(u-.025, u+.025, y+1, y+2.65, .05, 'moldura', 0); bx(i*c+pil/2, (i+1)*c-pil/2, y+1.95, y+1.99, .05, 'moldura', 0); rnd.random() < .16 and (bx(u-.42, u+.42, y+.28, y+.86, .62, 'branco', .03))
        face((.02,0,-w/2), (0,0,1), nz, cz); nx = max(2, round(prof/cz)); face((.3,0,-w/2+.27), (1,0,0), nx, prof/nx); face((.3,0,w/2-.27), (1,0,0), nx, prof/nx)
        # térreo
        np = max(1, round(w/5)); lp = w/np
        for i in range(np):
            z = -w/2+lp*(i+.5); k = rnd.random(); m.caixa((.12,3.55,z), (.14,.35,lp/2), 'moldura', .02)
            for s in (-1, 1): m.caixa((.1,1.75,z+s*lp/2*.96), (.18,1.75,lp*.05), 'parede', .02)
            if k < .72:
                vs = []; nr = 26; u = lp*.44
                for j in range(nr): y = .05+j*3.1/nr; vs += [(.12,y,z-u),(.12,y,z+u),(.05,y+.06,z-u),(.05,y+.06,z+u)]
                m.soma(vs, [(2*j,2*j+1,2*j+3,2*j+2) for j in range(2*nr-1)], 'portao', [((v[2]+w/2)/3, v[1]/3) for v in vs]); m.caixa((.06,.05,z), (.05,.05,u), 'aluminio')
            else: m.soma([(.14,.5,z-lp*.43),(.14,.5,z+lp*.43),(.14,3.2,z+lp*.43),(.14,3.2,z-lp*.43)], [(0,1,2,3)], 'vitrine', [(0,0),(1,0),(1,1),(0,1)]); m.caixa((.12,.25,z), (.12,.27,lp*.44), 'parede', .01)
            if rnd.random() < .45: m.caixa((-.45,3.2,z), (.62,.02,lp*.42), 'toldo', .01, rot=(0,0,.28)); m.caixa((-1.05,2.94,z), (.01,.12,lp*.42), 'toldo', .005)
        m.caixa((prof/2+.28, H+.35, 0), (prof/2+.1,.08,w/2+.1), 'moldura', .03)
        for s in (-1, 1): m.caixa((prof/2+.28, H+.17, s*(w/2-.08)), (prof/2,.2,.08), 'parede', .01)
        m.caixa((.3,H+.17,0), (.08,.2,w/2), 'parede', .01)
        for i in range(2): z = rnd.uniform(-w*.35,w*.35); m.torno((prof*.35+i*2.2,H+.2,z), [(0,.001),(0,.62),(.95,.78),(.97,.82),(1.0,.82),(1.12,.3),(1.13,.001)], 'caixadagua', 20, 'y')
        m.caixa((prof*.6,H+1.3,w*.2), (1.6,1.3,1.8), 'parede', .03); x, z = prof*.25, -w*.3; m.tubo([(x,H,z),(x,H+4.2,z)], .03, 'poste', 5)
        for i in range(5): m.tubo([(x-.5+i*.05,H+3+i*.25,z),(x+.5-i*.05,H+3+i*.25,z)], .012, 'poste', 4)
    return peca(nome, f)
CORES['vitrine'] = (.9,.7,.4,0,.3)
predio('predio1', 14, 5, 2, 12, 'alv'); predio('predio2', 18, 6, 4, 14, 'alv'); predio('predio3', 12, 4, 7, 13, 'alv'); predio('predio4', 20, 7, 1, 15, 'alv'); predio('predio5', 16, 6, 9, 15, 'vidro'); predio('predio6', 15, 5, 5, 12, 'alv')
# --- acampamento e estrada de terra ---
CORES.update(folha=(.08,.16,.04,0,.8), rocha=(.3,.22,.17,0,.95), tronco=(.12,.08,.05,0,.95), lona=(.5,.5,.5,0,.8))
def roda_r(m, x, y, z, r=.36, w=.11): m.torno((x,y,z), [(-w,.001),(-w,r*.6),(-w*1.0,r*.9),(-w*.7,r),(w*.7,r),(w,r*.9),(w,r*.62)], 'borracha', 22); m.torno((x,y,z), [(w*.9,r*.62),(w*.6,r*.5),(w*.75,r*.2),(w*.8,.001)], 'aluminio', 16); m.torno((x,y,z), [(-w*.9,r*.62),(-w*.6,r*.5),(-w*.8,.001)], 'aluminio', 12)
def carreta(m): # fechada, traseira em -z com rampa aberta
    L, W, H = 3.9, 1.22, 1.25; y0 = .62
    m.caixa((0,y0,0), (W,.07,L), 'aluminio', .02); m.caixa((0,y0+2*H,0), (W,.05,L), 'container', .04, seg=3); m.caixa((0,y0+H,L-.03), (W,H,.05), 'container', .04, seg=3); m.caixa((0,y0+H*.9,L+.12), (W*.8,H*.75,.14), 'container', .12, seg=4)
    for s in (-1, 1):
        m.caixa((s*(W-.03),y0+H,0), (.035,H,L), 'container', .012); m.caixa((s*W,y0+.12,0), (.02,.1,L), 'aluminio', .008); m.caixa((s*W,y0+2*H-.06,0), (.02,.05,L), 'aluminio', .008)
        for z in (-L+.04, L-.04): m.caixa((s*(W-.01),y0+H,z), (.04,H,.05), 'aluminio', .015)
        for i in range(7): m.caixa((s*(W+.004),y0+H,-L+.9+i*.95), (.004,H-.18,.008), 'aluminio', 0)
        for z in (-.95, -.15): roda_r(m, s*(W+.02), .36, z)
        m.caixa((s*(W+.05),.80,-.55), (.15,.02,.95), 'aluminio', .015); m.caixa((s*.9,y0+2*H-.3,-L-.01), (.07,.045,.02), 'lanterna', .01)
        m.caixa((s*.75,y0+2*H-.1,-1), (.05,.02,1.6), 'lampada', .01)
    m.caixa((W+.012,y0+H*.93,1.7), (.012,H*.8,.42), 'branco', .01); m.caixa((W+.03,y0+H*.9,1.38), (.015,.06,.02), 'cromo', .008); m.caixa((W+.25,.32,1.7), (.22,.02,.4), 'aluminio', .01)
    m.caixa((0,.33,-L-1.15), (W-.04,.035,1.2), 'aluminio', .012, rot=(0,-.265,0)); [m.caixa((0,.375+(i-4)*-.0665*-1*.0+(.245*(1.0-i/4.5))*-.0,-L-.2-i*.24), (W-.1,.006,.02), 'preto', 0) for i in range(0)]
    m.tubo([(0,.55,L),(0,.5,L+1.5)], .06, 'aluminio'); m.tubo([(-.8,.55,L),(0,.5,L+1.2)], .045, 'aluminio'); m.tubo([(.8,.55,L),(0,.5,L+1.2)], .045, 'aluminio'); m.tubo([(0,.5,L+.9),(0,.03,L+.9)], .035, 'aluminio'); m.caixa((0,.02,L+.9), (.12,.02,.12), 'aluminio')
    for i, (x, z) in enumerate(((-.8,2.9),(-.8,2.2),(.85,3.1))): m.caixa((x,y0+.5,z), (.25,.42,.3), ('vermelho','preto','vermelho')[i], .03)
    vs = [(W,y0+2*H-.1,-1.6),(W+2.5,y0+2*H-.5,-1.6),(W+2.5,y0+2*H-.5,1.1),(W,y0+2*H-.1,1.1)]; m.soma(vs, [(0,1,2,3)], 'toldo'); m.soma([(x,y-.02,z) for x,y,z in vs], [(3,2,1,0)], 'toldo'); m.caixa((W+2.5,y0+2*H-.56,-.25), (.015,.09,1.35), 'branco', .005)
    for z in (-1.55, 1.05): m.tubo([(W+2.45,0,z),(W+2.45,y0+2*H-.5,z)], .022, 'aluminio')
peca('carreta', carreta, 35)
def reboque(m):
    for s in (-1, 1):
        m.caixa((s*.68,.52,0), (.24,.025,2.4), 'aluminio', .008); m.caixa((s*1.0,.47,0), (.05,.07,2.45), 'poste', .01); m.caixa((s*1.12,.78,-.3), (.13,.015,.85), 'poste', .01); m.caixa((s*.68,.26,-2.95), (.2,.02,.6), 'aluminio', .008, rot=(0,-.42,0))
        for z in (-.7, .1): roda_r(m, s*1.12, .33, z, .33, .1)
    for i in range(7): m.caixa((0,.44,-2.2+i*.73), (1.0,.04,.04), 'poste', .008)
    m.tubo([(-.95,.47,2.4),(0,.47,3.7)], .05, 'poste'); m.tubo([(.95,.47,2.4),(0,.47,3.7)], .05, 'poste'); m.tubo([(0,.5,3.3),(0,.03,3.3)], .03, 'aluminio'); m.caixa((0,.62,2.7), (.2,.14,.14), 'vermelho', .03)
peca('reboque', reboque)
def tenda(m):
    k = 1.55; h = 2.15; n = 6; vs = []; fs = []
    for i in range(n+1):
        for j in range(n+1): a, b = i/n*2-1, j/n*2-1; r = max(abs(a), abs(b)); vs.append((a*k, h+.75*(1-r)**.85-.05*(1-max(abs(abs(a)-1), abs(abs(b)-1)))*(r > .9), b*k))
    fs = [(i*(n+1)+j, (i+1)*(n+1)+j, (i+1)*(n+1)+j+1, i*(n+1)+j+1) for i in range(n) for j in range(n)]; m.soma(vs, fs, 'lona'); m.soma([(x,y-.015,z) for x,y,z in vs], [f[::-1] for f in fs], 'lona')
    for s in (-1, 1): m.caixa((0,h-.12,s*k), (k,.13,.008), 'lona', 0); m.caixa((s*k,h-.12,0), (.008,.13,k), 'lona', 0)
    for x in (-1, 1):
        for z in (-1, 1): m.caixa((x*(k-.04),h/2,z*(k-.04)), (.022,h/2,.022), 'branco', .004); m.caixa((x*(k-.04),.01,z*(k-.04)), (.07,.01,.07), 'aluminio')
    m.caixa((0,h+.02,0), (.5,.02,.05), 'lampada', .01)
peca('tenda', tenda, 30)
def garrafa(m, x, y, z, mt='folha'): m.torno((x,y,z), [(0,.001),(0,.032),(.15,.032),(.19,.013),(.25,.013),(.25,.001)], mt, 10, 'y')
def mesa(m):
    m.caixa((0,.72,0), (.75,.02,.38), 'branco', .012)
    for s in (-1, 1): m.tubo([(s*.6,.71,-.32),(s*.66,0,-.34)], .014, 'aluminio', 6); m.tubo([(s*.6,.71,.32),(s*.66,0,.34)], .014, 'aluminio', 6)
    m.caixa((-.35,.90,0), (.24,.16,.17), 'vermelho', .03); m.caixa((-.35,1.07,0), (.25,.02,.18), 'branco', .015)
    for i, (x, z) in enumerate(((.1,.1),(.2,-.12),(.42,.05),(.55,-.2),(.3,.24))): garrafa(m, x, .74, z, ('tronco','folha','tronco')[i%3])
    m.caixa((.58,.78,.2), (.1,.04,.07), 'preto', .01); m.caixa((1.15,.2,.1), (.3,.2,.2), 'caixadagua', .03); m.caixa((1.15,.42,.1), (.31,.025,.21), 'branco', .015)
peca('mesa', mesa)
def cadeira(m):
    m.caixa((0,.42,0), (.25,.012,.22), 'lona', .008, rot=(0,.08,0)); m.caixa((0,.72,-.25), (.25,.26,.012), 'lona', .008, rot=(0,-.2,0))
    for s in (-1, 1): m.tubo([(s*.25,0,.22),(s*.25,.42,-.2)], .011, 'preto', 6); m.tubo([(s*.25,0,-.25),(s*.25,.6,.2)], .011, 'preto', 6); m.tubo([(s*.26,.6,.2),(s*.26,.62,-.2)], .016, 'preto', 6); m.tubo([(s*.24,.4,-.19),(s*.24,.97,-.31)], .011, 'preto', 6)
peca('cadeira', cadeira)
def lanche(m): # janela aberta para +x
    L, W = 2.2, 1.05; m.caixa((0,.5,0), (W,.06,L), 'aluminio', .02); m.caixa((0,2.75,0), (W+.03,.06,L+.03), 'container', .05, seg=3); m.caixa((-W+.03,1.6,0), (.04,1.15,L), 'container', .02)
    for s in (-1, 1): m.caixa((0,1.6,s*(L-.03)), (W,1.15,.04), 'container', .02); m.caixa((W-.03,1.6,s*(L-.25)), (.04,1.15,.25), 'container', .02); roda_r(m, s*(W+.0), .33, -.3, .33, .1); m.caixa((.0,2.6,s*.9), (.08,.02,.5), 'lampada', .01)
    m.caixa((W-.03,1.0,0), (.04,.45,L-.45), 'container', .02); m.caixa((W-.03,2.6,0), (.04,.15,L-.45), 'container', .02); m.caixa((W+.18,1.47,0), (.24,.02,L-.4), 'aluminio', .012)
    m.caixa((-.6,1.1,0), (.3,.5,L-.3), 'aluminio', .02); m.caixa((-.9,2.0,-.8), (.06,.28,.55), 'branco', .01); m.caixa((-.6,1.66,.8), (.25,.06,.4), 'preto', .01)
    for i in range(8):
        z = -L+.5+i*.457+.0; m.soma([(W,2.72,z-.23),(W+1.0,2.42,z-.23),(W+1.0,2.42,z+.23),(W,2.72,z+.23)], [(0,1,2,3),(3,2,1,0)], 'toldo' if i%2 else 'branco')
    for i in range(5): garrafa(m, W+.15, 1.49, -1.2+i*.17, 'vermelho' if i%2 else 'laranja')
    m.tubo([(0,.5,L),(0,.5,L+.9)], .05, 'poste')
    for z in (-1.1, .2, 1.3): m.torno((W+.95,0,z), [(0,.17),(.02,.17),(.03,.03),(.68,.03),(.69,.17),(.73,.17),(.74,.001)], 'vermelho', 16, 'y')
peca('lanche', lanche)
def churras(m): m.caixa((0,.78,0), (.42,.13,.24), 'preto', .03); m.caixa((0,.92,0), (.40,.01,.22), 'aluminio', .004); [m.tubo([(a*.36,.7,b*.2),(a*.42,0,b*.25)], .015, 'preto', 6) for a in (-1,1) for b in (-1,1)]; m.caixa((0,.905,0), (.36,.006,.18), 'brasa', 0); [m.caixa((-.25+i*.13,.955,0), (.035,.022,.13), 'tronco', .015) for i in range(5)]
CORES['brasa'] = (1,.3,.05,0,.5); peca('churras', churras)
def latao(m): m.torno((0,0,0), [(0,.27),(.28,.285),(.30,.275),(.58,.285),(.60,.275),(.86,.285),(.86,.262),(.55,.262),(.55,.001)], 'tronco', 22, 'y'); m.torno((0,.6,0), [(0,.25),(.02,.001)], 'brasa', 12, 'y'); [m.tubo([(math.cos(a)*.15,.5,math.sin(a)*.15),(math.cos(a+1.8)*.24,1.02,math.sin(a+1.8)*.24)], .03, 'tronco', 6) for a in (0,2,4.1)]
peca('latao', latao)
def gerador(m): m.caixa((0,.3,0), (.34,.2,.24), 'vermelho', .03); m.caixa((0,.53,0), (.25,.05,.17), 'preto', .02); [m.tubo([(-.38,.05,s*.27),(-.38,.58,s*.27),(.38,.58,s*.27),(.38,.05,s*.27),(-.38,.05,s*.27)], .016, 'poste', 6) for s in (-1,1)]; m.caixa((.35,.32,0), (.01,.1,.12), 'aluminio', .004)
peca('gerador', gerador)
def folha(m, p, d, c, w, queda, mt='folha', n=4): # lâmina curva
    d = Vector(d).normalized(); l = Vector((-d.z, 0, d.x)).normalized() if abs(d.y) < .99 else Vector((1,0,0)); vs = []; q = Vector(p)
    for i in range(n+1): t = i/n; e = l*(w*(1-t)**.7*(.35+.65*min(1, t*4))); vs += [tuple(q+e), tuple(q-e)]; q = q + (d*(c/n)); d = (d + Vector((0,-queda/n,0))).normalized()
    m.soma(vs, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)], mt)
def cana(m):
    for k in range(5):
        x, z = rnd.uniform(-.8,.8), rnd.uniform(-.9,.9); h = rnd.uniform(1.9,2.7); dx, dz = rnd.uniform(-.15,.15), rnd.uniform(-.15,.15); m.tubo([(x,0,z),(x+dx,h,z+dz)], .022, 'folha', 3)
        for i in range(6): a = rnd.uniform(0, 6.28); f = .3+.7*i/6; folha(m, (x+dx*f,h*f,z+dz*f), (math.cos(a)*.6,1.1,math.sin(a)*.6), rnd.uniform(1.0,1.7), .075, 1.7, 'folha', 3)
peca('cana', cana, 80)
def capim(m):
    for i in range(13): a = rnd.uniform(0,6.28); r = rnd.uniform(0,.25); folha(m, (math.cos(a)*r,0,math.sin(a)*r), (math.cos(a)*.35,1,math.sin(a)*.35), rnd.uniform(.35,.8), .022, .8, 'folha', 2)
peca('capim', capim, 80)
def arvore(sem):
    R_ = random.Random(sem)
    def f(m):
        def galho(p, d, c, r, nv):
            pts = [tuple(p)]; q = Vector(p); d = Vector(d).normalized()
            for i in range(4): d = (d + Vector((R_.uniform(-.35,.35), R_.uniform(-.1,.22), R_.uniform(-.35,.35)))).normalized(); q = q + d*(c/4); pts.append(tuple(q))
            m.tubo(pts, [r*(1-.14*i) for i in range(5)], 'tronco', 7 if nv < 2 else 5)
            if nv < 3:
                for k in range(3 if nv else 4): a = R_.uniform(0,6.28); b = Vector(pts[R_.randint(2,4)]); galho(b, d*.5+Vector((math.cos(a),R_.uniform(.15,.7),math.sin(a))), c*.62, r*.5, nv+1)
            if nv >= 2:
                for k in range(18): b = Vector(pts[R_.randint(1,4)])+Vector((R_.gauss(0,.32),R_.gauss(.1,.2),R_.gauss(0,.32))); a = R_.uniform(0,6.28); folha(m, b, (math.cos(a),R_.uniform(-.2,.8),math.sin(a)), R_.uniform(.3,.5), .13, .5, 'folha', 1)
        galho((0,0,0), (.1,1,.05), 2.1, .17, 0)
    return f
peca('arvore1', arvore(3), 80); peca('arvore2', arvore(8), 80)
def cerca(m):
    for z in (-5,-2.5,0,2.5): h = rnd.uniform(1.25,1.4); m.tubo([(rnd.uniform(-.04,.04),0,z),(rnd.uniform(-.06,.06),h,z)], .055, 'tronco', 7)
    for y in (.35,.65,.95,1.2): m.tubo([(0,y,-5),(0,y-.03,0),(0,y,5)], .006, 'aluminio', 3)
peca('cerca', cerca)
def defensa(m):
    q = [(0,.45),(.045,.50),(.045,.56),(0,.61),(0,.65),(.045,.70),(.045,.76),(0,.81)]; n = len(q); m.soma([(-x,y,z) for z in (-2,2) for x,y in q], [(i,i+1,n+i+1,n+i) for i in range(n-1)], 'aluminio'); m.soma([(-x+.006,y,z) for z in (-2,2) for x,y in q], [(n+i,n+i+1,i+1,i) for i in range(n-1)], 'aluminio')
    for z in (-1, 1): m.caixa((.09,.4,z), (.05,.42,.035), 'poste', .006)
    m.caixa((-.05,.63,0), (.006,.03,.03), 'laranja', .002)
peca('defensa', defensa)
def rocha(sem):
    def f(m):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=4, radius=1)
        for v in b.verts: p = v.co.copy(); k = 1+.38*noise.noise(p*1.1+Vector((sem,0,0)))+.16*noise.noise(p*3+Vector((0,sem,0)))+.05*noise.noise(p*9); w = p*k; w.y = round(w.y*5)/5*.55+w.y*.45 if abs(p.y) < .9 else w.y; w.y = max(w.y, -.25); v.co = w
        m.bm(b, 'rocha')
    return f
from mathutils import noise
peca('rocha1', rocha(1.7), 32, .5); peca('rocha2', rocha(5.3), 32, .5)
def morro(m):
    n = 26; vs = []
    for i in range(n+1):
        for j in range(n+1): a, b = i/n*2-1, j/n*2-1; r = min(1, math.hypot(a, b)); vs.append((a*120, 34*(1-r*r)**1.6*(.75+.5*noise.noise(Vector((a*2.2,b*2.2,3))))+(-2 if r >= .98 else 0), b*120))
    m.soma(vs, [(i*(n+1)+j, i*(n+1)+j+1, (i+1)*(n+1)+j+1, (i+1)*(n+1)+j) for i in range(n) for j in range(n)], 'mato')
CORES['mato'] = (.1,.11,.06,0,1); peca('morro', morro, 60)
def placa_r(m): m.tubo([(0,0,0),(0,2.9,0)], .04, 'madeira'); m.caixa((0,2.5,-.05), (.75,.38,.012), 'placaverde', .01); m.caixa((0,2.5,-.045), (.78,.41,.006), 'branco', .01)
peca('placa_r', placa_r)
# --- objetos Poly Haven ---
for n in ('tambor', 'ferramentas', 'caixas'):
    a = f'/tmp/ph/obj/{n}/m.gltf'
    if os.path.exists(a):
        antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=a); ob = [o for o in set(bpy.data.objects)-antes if o.type == 'MESH']; ob = ob[:1] if n == 'tambor' else ob
        ativa(*ob); len(ob) > 1 and bpy.ops.object.join(); o = bpy.context.object; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.name = n; t = sum(len(p.vertices)-2 for p in o.data.polygons)
        if t > 4000: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = 4000/t; aplica(o)
        todos.append(o)
for im in bpy.data.images:
    if im.size[0] > 512: im.scale(512, 512)
# --- peças que se soltam na batida ---
def painel(m, w, l, arco, mat='pintura'):
    vs = []; fs = []; n = 8
    for i in range(n+1):
        for k in range(n+1): a, b = i/n*2-1, k/n*2-1; vs.append((a*w, arco*(1-a*a*.6-b*b*.4)+.02*math.sin(a*4+b*3)+.05*max(0, b)**3, b*l))
    fs = [(i*(n+1)+k, i*(n+1)+k+1, (i+1)*(n+1)+k+1, (i+1)*(n+1)+k) for i in range(n) for k in range(n)]; m.soma(vs, fs, mat); m.soma([(x, y-.018, z) for x, y, z in vs], [f[::-1] for f in fs], 'preto')
peca('solta_capo', lambda m: painel(m, .62, .55, .06)); peca('solta_porta', lambda m: (painel(m, .33, .55, .05), m.caixa((.1,.07,-.4), (.014,.014,.07), 'cromo', .01)))
peca('solta_choque', lambda m: (m.tubo([(-.85,0,-.16),(-.78,.02,.02),(-.3,0,.06),(.35,.05,.03),(.8,.16,-.05),(.86,.2,-.2)], .055, 'cromo', 10)))
peca('solta_caco', lambda m: m.caixa((0,0,0), (.09,.008,.14), 'pintura', .006, rot=(.3,.2,.1)))
# --- gente: corpo humano CC0 do MPFB, posado, com roupa por região. Cor: R camisa, G calça, B pele, preto cabelo/sapato ---
import importlib, traceback
from mathutils import noise
def mp(mod, n):
    for a in list(sys.modules):
        if a.endswith(mod): return getattr(importlib.import_module(a), n)
    raise RuntimeError('sem ' + mod)
POSES = {'baixo': ((.24,-1,-.05),(.12,-1,.28)), 'alto': ((.5,.85,.15),(-.08,1,.2)), 'celular': ((.28,-.85,.42),(-.42,.55,.8)), 'cruz': ((.3,-.95,.28),(-.95,.16,.5)), 'bolso': ((.42,-.9,-.25),(-.2,-.9,.3)), 'boca': ((.4,-.45,.75),(-.5,.8,-.05)), 'aponta': ((.35,.02,.95),(.08,.1,1)), 'cintura': ((.75,-.75,-.25),(-.75,-.5,.35))}
def pessoa(nome, pose, fem=0., raca=(.3,.4,.3), peso=.5, musc=.55, alt=.5, idade=.5, cab=0, manga=True, tri=2600, rig=False):
    HS, TS = mp('mpfb.services.humanservice', 'HumanService'), mp('mpfb.services.targetservice', 'TargetService')
    d = TS.get_default_macro_info_dict(); d.update(gender=1.-fem, age=idade, muscle=musc, weight=peso, height=alt, proportions=.6); d['race'] = dict(asian=raca[0], caucasian=raca[1], african=raca[2])
    o = HS.create_human(macro_detail_dict=d); r = HS.add_builtin_rig(o, 'game_engine'); ativa(o); TS.bake_targets(o); nomes = [g.name for g in o.vertex_groups]; me = o.data
    def centro(g): k = nomes.index(g); q = [v.co.copy() for v in me.vertices for x in v.groups if x.group == k]; return sum(q, Vector())/len(q)
    olho = {s: centro(f'joint-{s}-eye') for s in 'lr'}
    for m in list(o.modifiers):
        if m.type == 'MASK': bpy.ops.object.modifier_apply(modifier=m.name)
    me = o.data; pb = r.pose.bones; rb = r.data.bones
    dom = [max(((x.weight, nomes[x.group]) for x in v.groups if nomes[x.group] in rb), default=(0, 'head'))[1] for v in me.vertices]; rep = [v.co.copy() for v in me.vertices]
    def mira(osso, dr):
        bpy.context.view_layer.update(); p = pb[osso]; M = p.matrix.copy(); q = M.col[1].xyz.normalized().rotation_difference(P(dr).normalized()); N = (q.to_matrix() @ M.to_3x3()).to_4x4(); N.translation = M.translation; p.matrix = N
    for s, l, c in () if rig else ((1, 'l', pose[0]), (-1, 'r', pose[1])):
        u, f = POSES[c]; k = .06 if c == 'cruz' and s < 0 else 0; mira('upperarm_'+l, (s*u[0], u[1], u[2]+k)); mira('lowerarm_'+l, (s*f[0], f[1]+k*2, f[2])); c != 'cruz' and mira('hand_'+l, (s*f[0]*.6, f[1], f[2])); mira('thigh_'+l, (s*.06, -1, .03)); mira('calf_'+l, (s*.035, -1, -.05)); mira('foot_'+l, (s*.3, -.62, 1))
    bpy.context.view_layer.update(); ossos = [b.name for b in rb]
    if rig: [o.modifiers.remove(m) for m in list(o.modifiers)]
    else: aplica(o)
    me = o.data
    zp = [v.z for v, n in zip(rep, dom) if n == 'pelvis']
    ez = (olho['l'].z+olho['r'].z)/2; ey = (olho['l'].y+olho['r'].y)/2; quad = max(rb_z for rb_z in [v.z for v, n in zip(rep, dom) if n == 'pelvis']); nk = [v for v, n in zip(rep, dom) if n.startswith('neck')]; nz = min(v.z for v in nk)
    ua = {}
    for s in 'lr': q = [abs(v.x) for v, n in zip(rep, dom) if n == 'upperarm_'+s]; ua[s] = (min(q), max(q))
    def regiao(i):
        n, v = dom[i], rep[i]
        if n.startswith(('foot', 'ball')): return 'K'
        if n.startswith(('thigh', 'calf')): return 'G'
        if n == 'pelvis': return 'R' if v.z > quad-.07 else 'G'
        if n.startswith(('spine', 'clavicle')): return 'B' if v.z > nz+.035 else 'R'
        if n.startswith('upperarm'): a, b = ua[n[-1]]; return 'R' if manga or (abs(v.x)-a)/(b-a) < .6 else 'B'
        if n.startswith('lowerarm'): return 'R' if manga else 'B'
        return 'B'
    reg = [regiao(i) for i in range(len(rep))]; viz = [[] for _ in rep]
    for e in me.edges: a, b = e.vertices; viz[a].append(b); viz[b].append(a)
    co = [v.co.copy() for v in me.vertices]; pano = [i for i, g in enumerate(reg) if g in 'RGK']
    for it in range(14): # tecido não marca o corpo: alisa e depois afasta
        nv = {i: co[i].lerp(sum((co[j] for j in viz[i]), Vector())/len(viz[i]), .55) for i in pano if viz[i] and (reg[i] != 'K' or it < 9)}
        for i, v in nv.items(): co[i] = v
    for v, c in zip(me.vertices, co): v.co = c
    me.update(); nn = [v.normal.copy() for v in me.vertices]; cor = []
    for i, v in enumerate(me.vertices):
        g, p0 = reg[i], rep[i]; c = {'R': (1,0,0), 'G': (0,1,0), 'B': (0,0,1), 'K': (0,0,0)}[g]
        if g in 'RG': z = v.co; dobra = noise.noise(Vector((z.x*9, z.y*9, z.z*22)))*.007+noise.noise(z*5)*.008; v.co += nn[i]*((.02+.016*max(0, 1-(p0.z-(quad-.07))/.10) if g == 'R' else .017+.022*max(0, min(1, (.42-p0.z)/.34)))+dobra)
        elif g == 'K': v.co += nn[i]*.014; v.co.z = max(v.co.z, .004)
        elif dom[i] == 'head':
            tr = p0.y-ey # para trás é +y
            if p0.z > ez+.058 or (tr > .075 and p0.z > ez-.035-(.03 if fem > .5 else 0)) or (tr > .05 and p0.z > ez+.02): v.co += nn[i]*((.012 if cab == 1 else .016 if cab == 0 else .024)+.006*noise.noise(p0*60)); c = (1,0,0) if cab == 1 and p0.z > ez+.045 else (0,0,0)
            elif tr < .03 and any(abs(p0.x-e.x) < .021 and .015 < p0.z-e.z < .025 for e in olho.values()): c = (0,.3,1)
            elif tr < .02 and abs(p0.x) < .024 and abs(p0.z-(ez-.068)) < .009: c = (.3,0,1)
        cor.append(c)
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(cor): a.data[i].color = (*c, 1)
    if not rig: bpy.data.objects.remove(r)
    for x in [x for x in me.color_attributes if x.name != 'Col']: me.color_attributes.remove(x)
    me.color_attributes.active_color = me.color_attributes['Col']; me.materials.clear(); me.materials.append(material('gente'))
    for p in me.polygons: p.material_index = 0
    for k in list(me.attributes):
        if k.name.startswith('.') or k.name in ('Col', 'position', 'UVMap') or k.is_required: continue
        if k.data_type not in ('FLOAT2',): me.attributes.remove(k)
    n = sum(len(p.vertices)-2 for p in me.polygons); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = min(1, tri/n); aplica(o); me = o.data
    x = Malha(); J = lambda v: (v.x, v.z, -v.y)
    for e in olho.values():
        c = J(e); x.torno(c, [(-.0135,.001),(-.008,.011),(0,.0137),(.008,.0110),(.0118,.0062)], 'olho', 12, 'z'); x.torno(c, [(.0116,.0066),(.0134,.001)], 'preto', 10, 'z')
    t = J((olho['l']+olho['r'])/2)
    if cab == 1: x.caixa((0,t[1]+.062,t[2]+.055), (.07,.005,.055), 'preto', .005, rot=(0,.16,0))
    if cab == 2: x.tubo([(0,t[1]+.05,t[2]-.16),(0,t[1]-.02,t[2]-.195),(0,t[1]-.16,t[2]-.19),(0,t[1]-.30,t[2]-.175)], [.045,.055,.05,.015], 'preto', 12)
    for s, c in ((1, pose[0]), (-1, pose[1])):
        if c == 'celular':
            ms = [v.co for v, n in zip(me.vertices, range(10**9)) if v.co.x*s > -.05 and v.co.z > 1.2 and v.co.y < -.28]
            if ms: h = J(sum(ms, Vector())/len(ms)); x.caixa((h[0],h[1]+.05,h[2]+.03), (.037,.076,.005), 'preto', .004); x.caixa((h[0],h[1]+.05,h[2]+.0235), (.033,.071,.0015), 'tela', 0)
    e = x.objeto('x', 60, False); e.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); 
    if rig:
        e.vertex_groups.new(name='head').add(list(range(len(e.data.vertices))), 1, 'REPLACE'); [o.vertex_groups.remove(g) for g in list(o.vertex_groups) if g.name not in ossos]
    ativa(o, e); bpy.ops.object.join(); suaviza(o, 70); o.name = nome; o.data.name = nome
    if rig:
        o.parent = r; o.matrix_parent_inverse.identity(); a = o.modifiers.new('arm', 'ARMATURE'); a.object = r; r.name = 'esqueleto'; r.data.name = 'esqueleto'; print('OSSOS', nome, ossos, tuple(r.scale), tuple(r.location), flush=True); ativa(o, r); exporta(f'{SAI}/{nome}.glb', [o, r]); bpy.data.objects.remove(o); bpy.data.objects.remove(r); return
    todos.append(o); print('GENTE', nome, len(o.data.polygons), flush=True)
CORES['tela'] = (.6,.8,1,0,.3); CORES['olho'] = (.7,.68,.64,0,.2)
B_, N_, A_, M_ = (.1,.8,.1), (.05,.1,.85), (.9,.05,.05), (.25,.4,.35)
for a in [dict(nome='gente1', pose=('baixo','bolso'), raca=M_, cab=0), dict(nome='gente2', pose=('celular','baixo'), fem=1., raca=B_, peso=.45, cab=2, manga=False), dict(nome='gente3', pose=('alto','alto'), raca=N_, cab=1, manga=False, musc=.65), dict(nome='gente4', pose=('cruz','cruz'), raca=M_, peso=.72, alt=.6, cab=1, idade=.6), dict(nome='gente5', pose=('alto','cintura'), fem=1., raca=N_, cab=2, manga=False), dict(nome='gente6', pose=('bolso','celular'), raca=A_, alt=.45), dict(nome='gente7', pose=('boca','boca'), fem=1., raca=M_, cab=0), dict(nome='gente8', pose=('aponta','bolso'), raca=B_, peso=.65, cab=1, manga=False, idade=.7),
          dict(nome='lanterneiro', pose=('alto','alto'), fem=1., raca=M_, peso=.42, musc=.6, cab=2, manga=False, tri=9000), dict(nome='piloto_h', pose=('cruz','cruz'), raca=M_, peso=.6, alt=.6, cab=0, tri=9000), dict(nome='piloto_m', pose=('cintura','cintura'), fem=1., raca=M_, cab=2, tri=9000), dict(nome='jogador_h', pose=('baixo','baixo'), raca=M_, alt=.58, cab=0, tri=8000, rig=True), dict(nome='jogador_b', pose=('baixo','baixo'), raca=M_, peso=.7, alt=.55, cab=1, tri=6500, manga=False, idade=.6, rig=True), dict(nome='jogador_m', pose=('baixo','baixo'), fem=1., raca=M_, cab=2, tri=8000, manga=False, rig=True)]:
    try: pessoa(**a)
    except Exception: traceback.print_exc()
exporta(f'{SAI}/cenario.glb', todos)
# foto de conferência
def por(n, x, z, yaw=0):
    o = bpy.data.objects.get(n)
    if o: d = o.copy(); d.hide_render = False; bpy.context.collection.objects.link(d); d.location = P((x,0,z)); d.rotation_euler = (0,0,yaw)
for i, a in enumerate(['gente1','gente2','gente3','gente4','gente5','gente6','gente7','gente8','lanterneiro','piloto_h','piloto_m']): por(a, -4.5+i*.9, 0)
for o in todos: o.hide_render = True
bpy.ops.mesh.primitive_plane_add(size=300); bpy.context.object.data.materials.append(material('concreto')); HDR = arg[2] if len(arg) > 2 and os.path.exists(arg[2]) else None
foto(f'{SAI}/c_gente.png', (0,1.3,8.2), (0,1.0,0), 36, 40, res=(1400,560)); foto(f'{SAI}/c_rosto.png', (-4.0,1.6,2.0), (-3.6,1.5,0), 50, 40)
for i in range(1, 7): por(f'predio{i}', 9, 40+i*17, 0)
por('poste', -2, 42); por('container', -9, 50); por('mureta', 3, 42); por('fiacao', 6, 44); por('refletor', 0, 44); por('cone', 1, 40); por('pneus', 2, 40); por('tambor', 0, 41.5); por('ferramentas', -1, 41); por('viaduto', 0, 165); por('guindaste', -36, 90)
foto(f'{SAI}/c_rua.png', (-6,3.5,30), (4,5,70), 24, 40)
for i, (n, x, z, y) in enumerate((('carreta',0,-60,.5),('reboque',-5,-58,.3),('tenda',5.5,-58,0),('mesa',5.5,-57.5,0),('cadeira',4.6,-55.5,.4),('lanche',11,-60,-1.3),('churras',7.8,-56,0),('latao',2.9,-54,0),('gerador',-2.5,-54.5,.4),('cana',-11,-62,0),('cana',-12.6,-61,1),('capim',-7.5,-55,0),('arvore1',17,-68,0),('arvore2',-16,-70,0),('cerca',-9,-66,1.5),('defensa',-9,-54,1.5),('rocha1',15,-57,0),('placa_r',8.8,-63,0),('morro',60,-320,0))): por(n, x, z, y)
foto(f'{SAI}/c_acampa.png', (1,3.2,-43), (1,1.2,-60), 26, 48, hdr=HDR, res=(1400,700))

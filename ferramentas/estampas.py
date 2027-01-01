# Troca cor e estampa das camisetas do pacote CC0. Camisa fica com alfa 0,6 para o jogo poder tingir.
import os, sys, glob, colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]; S = sys.argv[2]; FT = sys.argv[3]; os.makedirs(S, exist_ok=True)
REG = {'male_casualsuit04': (lambda x,y: y<.405, (.558,.168), .37, 0), 'male_casualsuit02': (lambda x,y: (y<.41)|(x>.735), (.558,.167), .39, 0),
       'female_casualsuit01': (lambda x,y: (y<.42)|((x>.735)&(y>.55)), (.808,.233), .5, -90), 'female_casualsuit02': (lambda x,y: (y<.42)|((x>.735)&(y>.55)), (.808,.233), .5, -90), 'female_sportsuit01': (lambda x,y: (y<.42)|((x>.735)&(y>.55)), (.808,.233), .5, -90)}
# pessoa: peça, cor da camisa, cor do debrum, estampa, cor da estampa
E = {'p_eu_h': ('male_casualsuit04', (215,213,208), (150,148,144), ['FORA','DA CIDADE'], (24,24,26)), 'p_eu_m': ('female_casualsuit01', (215,213,208), (150,148,144), ['FORA','DA CIDADE'], (24,24,26)),
 'p_baiana': ('female_casualsuit02', (196,150,52), (120,82,24), ['BAIANA','VELOZ'], (50,24,14)), 'p_turbina': ('female_sportsuit01', (92,24,34), (30,30,32), [], 0), 'p_caipira': ('male_casualsuit02', (88,92,70), (60,62,48), ['AGRO','PEÇAS'], (214,204,170)),
 'p_neide': ('female_casualsuit01', (200,186,160), (150,40,30), ['LANCHE','DA NEIDE'], (150,36,26)), 'p_cida': ('female_sportsuit01', (28,28,31), (190,190,186), [], 0),
  'p_fumaca': ('male_casualsuit04', (58,60,62), (34,34,36), ['QUEIMA','PNEU'], (196,190,176)), 'p_faisca': ('male_casualsuit04', (168,78,34), (60,30,18), ['IRMÃOS','FAÍSCA'], (28,20,16)),
 'g1': ('male_casualsuit04', (40,42,46), (30,30,32), ['V8'], (190,186,176)), 'g2': ('female_casualsuit01', (126,62,52), (90,44,38), ['201 M'], (226,214,190)), 'g3': ('male_casualsuit02', (64,78,92), (44,54,66), ['RETÍFICA','MORAES'], (206,206,198)),
 'g5': ('female_casualsuit02', (188,186,180), (120,120,116), ['PÉ EMBAIXO'], (36,36,40)), 'g6': ('male_casualsuit04', (150,142,124), (104,98,84), ['DIESEL'], (52,40,30)), 'g8': ('male_casualsuit04', (74,26,26), (50,18,18), ['OFICINA','DO TIÃO'], (222,210,180))}
for nome, (peca, cor, deb, txt, ct) in E.items():
    im = Image.open(glob.glob(f'{D}/clothes/{peca}/*diffuse*.png')[0]).convert('RGBA'); a = np.asarray(im).astype(np.float32).copy(); h, w = a.shape[:2]; f, c, dx, rot = REG[peca]; yy, xx = np.mgrid[0:h, 0:w]; r = f(xx/w, yy/h)
    if txt or nome in ('p_turbina','p_cida'): # apaga o logotipo copiando o tecido das costas
        cx = .79 if rot else c[0]
        if 'sport' not in peca: x0, x1, y0, y1 = int((cx-.075)*w), int((cx+.075)*w), int((c[1]-.085)*h), int((c[1]+.085)*h); s = int(dx*w); a[y0:y1, x0:x1] = a[y0:y1, x0-s:x1-s]
    R, G, B = a[...,0], a[...,1], a[...,2]; mx, mn = a[...,:3].max(-1), a[...,:3].min(-1); sat = (mx-mn)/np.maximum(mx, 1)
    azul = r & (B > R*1.5) & (sat > .5); lar = r & (R > B*1.6) & (sat > .5); mar = azul & (B < 118) & (R < 45)
    lum = a[...,:3].mean(-1); m = lum[azul & ~mar].mean(); k = np.clip((lum/m-1)*1.5+1, .5, 1.4)
    for mask, cc, kk in ((azul & ~mar, cor, k), (mar, deb, np.ones_like(k)*.9), (lar, deb, np.ones_like(k))): a[mask, :3] = np.array(cc, np.float32)*kk[mask, None]
    resto = r & ~azul & ~lar & (a[...,3] > 128); a[azul | lar, 3] = 153
    if txt:
        t = Image.new('L', (900, 520)); d = ImageDraw.Draw(t); tam = 210 if len(txt) > 1 else 300
        while max(d.textlength(l, font=ImageFont.truetype(FT, tam)) for l in txt) > 860: tam -= 8
        for i, l in enumerate(txt): d.text((450, 260+(i-(len(txt)-1)/2)*tam*.95), l, font=ImageFont.truetype(FT, tam), fill=255, anchor='mm')
        lg = .165 if rot else .20; t = t.resize((int(lg*w), int(lg*w*520/900)), Image.LANCZOS).rotate(rot, expand=True); q = np.asarray(t).astype(np.float32)/255; ph, pw = q.shape; x0, y0 = int(c[0]*w-pw/2), int((c[1]+(.0 if rot else .01))*h-ph/2)
        g = np.random.default_rng(3).random((ph//6+1, pw//6+1)).repeat(6, 0).repeat(6, 1)[:ph, :pw]; q = q*(.72+.28*(g > .12)) # desgaste de lavagem
        z = a[y0:y0+ph, x0:x0+pw]; z[..., :3] = z[..., :3]*(1-q[..., None])+np.array(ct, np.float32)*q[..., None]; z[..., 3] = np.where(q > .4, 208 if nome[:4] == 'p_eu' else 255, z[..., 3])
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{S}/{nome}.png'); print('ESTAMPA', nome, im.size)
# camiseta branca sem logotipo
im = Image.open(glob.glob(f'{D}/clothes/male_casualsuit06/*diffuse*.png')[0]).convert('RGBA'); a = np.asarray(im).copy(); h, w = a.shape[:2]
for x0, x1, y0, y1 in ((.17,.29,.12,.185), (.42,.64,.10,.205), (.735,.76,.14,.18)): Y, X = slice(int(y0*h), int(y1*h)), slice(int(x0*w), int(x1*w)); a[Y, X, :3] = np.median(a[int(y1*h):int((y1+.02)*h), X, :3].reshape(-1, 3), 0)
yy, xx = np.mgrid[0:h, 0:w]; r = ((yy/h < .41) | (xx/w > .765)) & (a[...,3] > 128)
for n, c in (('p_eu_n', (205,203,198)), ('g7', (58,70,62))): b = a.copy(); b[r, :3] = np.clip(a[r, :3]/np.median(a[r, :3], 0)*np.array(c), 0, 255); b[r, 3] = 153; Image.fromarray(b).save(f'{S}/{n}.png')

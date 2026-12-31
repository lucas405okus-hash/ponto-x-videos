# Texturas 2D: cortina com a silhueta (pente em 10 alturas) e reflexo embacado do espelho
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
W,H=640,600; rng=np.random.default_rng(3)
x=np.linspace(0,1,W)[None]; y=np.linspace(0,1,H)[:,None]
dobra=.82+.13*np.sin(x*62+1.5*np.sin(x*17))+.05*np.sin(x*147)
luz=np.exp(-((x-.5)/.62)**2-((y-.42)/.75)**2)
base=np.stack([250*np.ones((H,W)),176*np.ones((H,W)),88*np.ones((H,W))],-1)*(dobra*(.55+.5*luz))[...,None]
for k in range(20):
    u=k/19; m=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(m); S=lambda *p:[v*2 for v in p]
    d.ellipse(S(232,150,372,318),fill=255); d.ellipse(S(222,218,246,262),fill=255); d.ellipse(S(358,218,382,262),fill=255)
    d.rectangle(S(272,290,332,350),fill=255); d.ellipse(S(158,326,446,520),fill=255); d.rectangle(S(158,420,446,600),fill=255)
    for a,b in (((276,158),(262,108)),((300,152),(306,98)),((326,158),(350,112))): d.line(S(*a,*b),fill=255,width=10)
    px,py=382+112*u,150+205*u                       # pente desce
    cot=(490+25*u,420+45*u); om=(420,380)
    d.line(S(*om,*cot),fill=255,width=100,joint='curve'); d.line(S(*cot,px+26,py+22),fill=255,width=70)
    for q in (om,cot): d.ellipse(S(q[0]-25,q[1]-25,q[0]+25,q[1]+25),fill=255)
    d.ellipse(S(px+6,py+2,px+50,py+44),fill=255)
    d.rectangle(S(px-66,py-4,px+28,py+18),fill=255)
    for i in range(9): d.rectangle(S(px-64+i*10,py+16,px-59+i*10,py+44),fill=255)
    a=np.asarray(m.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6)))[...,None]/255.
    Image.fromarray(np.clip(base*(1-a*.91),0,255).astype(np.uint8)).save(f'/tmp/sil{k}.png')
# espelho: so manchas, sem rosto
m=Image.new('RGB',(512,640),(150,175,176)); d=ImageDraw.Draw(m)
d.ellipse((165,170,350,420),fill=(196,140,112)); d.ellipse((70,420,445,760),fill=(96,116,160))
for i in range(90,430,42): d.rectangle((i,460,i+18,640),fill=(196,200,205))
m=np.asarray(m.filter(ImageFilter.GaussianBlur(26))).astype(float)
n=np.asarray(Image.fromarray((rng.random((10,8))*255).astype(np.uint8)).resize((512,640),Image.BICUBIC)).astype(float)/255
f=np.clip(.30+.45*(n-.5)+.25*np.linspace(0,1,640)[:,None],0,.8)[...,None]
Image.fromarray((m*(1-f)+np.array([205,218,220])*f).astype(np.uint8)).save('/tmp/espelho.png')

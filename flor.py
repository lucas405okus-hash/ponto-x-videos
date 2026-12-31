# estampa florida (chita miuda) em imagem repetivel
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
rng=np.random.default_rng(4); N=1024
def faz(fundo,cores,arq,n=58):
    im=Image.new('RGB',(N,N),fundo); d=ImageDraw.Draw(im); P=[]
    for _ in range(6000):
        p=rng.random(2)*N
        if all(np.hypot(*((p-q+N/2)%N-N/2))>104 for q in P): P.append(p)
        if len(P)>=n: break
    for p in P:
        R=rng.uniform(26,42); c=cores[rng.integers(len(cores))]; a0=rng.random()*6.3
        for ox in (-N,0,N):
            for oy in (-N,0,N):
                x,y=p+[ox,oy]
                if not(-120<x<N+120 and -120<y<N+120): continue
                for k in range(3):
                    a=a0+k*2.1+.5; q=[(x+np.cos(a+s*.32*np.sin(t*np.pi))*R*(.6+1.15*t),y+np.sin(a+s*.32*np.sin(t*np.pi))*R*(.6+1.15*t)) for s,ts in((1,np.linspace(0,1,9)),(-1,np.linspace(1,0,9))) for t in ts]; d.polygon(q,fill=(74,112,62))
                for k in range(5):
                    a=a0+k*2*np.pi/5; r=R*.46; cx,cy=x+np.cos(a)*R*.52,y+np.sin(a)*R*.52; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=tuple(int(v*f) for v,f in zip(c,(1,1,1)))); r*=.55; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=tuple(int(min(255,v*1.16+10)) for v in c))
                r=R*.24; d.ellipse((x-r,y-r,x+r,y+r),fill=(236,186,70))
    im.filter(ImageFilter.GaussianBlur(.8)).save(arq,quality=92)
faz((226,214,190),[(190,58,62),(206,110,120),(196,92,46)],'/tmp/avental.jpg'); faz((62,84,112),[(222,176,120),(214,120,110),(230,214,190)],'/tmp/vestido.jpg')

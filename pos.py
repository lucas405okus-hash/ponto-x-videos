# acabamento: nevoa dourada, brilho, vinheta, grao
import sys,glob,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
p,o=sys.argv[1],sys.argv[2]; a=(np.asarray(Image.open(f'{o}/{p}_cru.png').convert('RGB'))/255.)**2.2; h,w,_=a.shape; k=h/1920
s_=p; q=p[0]=='q'; r=p[0]=='r' and p[1:].isdigit(); f=glob.glob(f'{o}/nev_0{p[1:]}.png' if q else f'{o}/nev_00{p[1:]}.png' if r else f'{o}/{p}_nevoa_*.png'); p='close' if q else 'chegou' if r else p; sd=int(s_[1:]) if q or r else 0
HZ=dict(close=((.34,.17,.055),.22),portao=((.34,.17,.055),.42),chegou=((.36,.19,.07),.40),abraco=((.34,.18,.06),.25),noite=((.03,.05,.13),.45),chuva=((.20,.24,.29),.75),manha=((.62,.65,.66),1.),fim=((.34,.16,.10),.45))[p]
if f:
    m=np.asarray(Image.open(f[0])).astype(float); m=m/(65535. if m.max()>255 or 'I' in Image.open(f[0]).mode else 255.); m=m if m.ndim==2 else m[...,0]; m=np.clip(m,0,1)**2.2
    if p=='manha': m=1-np.exp(-m*16/6.8); a=a+(np.array([.60,.63,.64])-a)*(m*.86)[...,None]
    else: a=a+(1-a)*(m[...,None]*np.array(HZ[0])*HZ[1])
l=a.max(-1,keepdims=True); b=a*np.clip((l-.55)/.45,0,1); g=sum(np.stack([G(b[...,c],s*k) for c in range(3)],-1)*q for s,q in((8,.10),(36,.09),(120,.10))); a=1-(1-np.clip(a,0,1))*(1-np.clip(g*[1.1,.92,.7],0,1))
y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; a*=(1-.30*np.clip((x*x*.7+y*y*.8)-.25,0,1)**1.3)[...,None]
a=np.clip(a,0,1)**(1/2.2); a=a+np.array([.010,.0,-.006])*(a-.3); a=a+.55*(a-.42)*a*(1-a); a+=np.random.default_rng(sd).normal(size=(h,w,1))*.010*(1-a.mean(-1,keepdims=True))
Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(f'{o}/{'zeca_chegou_'+s_ if r else 'zeca_'+s_}.png')

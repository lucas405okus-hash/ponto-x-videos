# acabamento: nevoa dourada, brilho, vinheta, grao
import sys,glob,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
import os
p,o=sys.argv[1],sys.argv[2]; shot,pose=p.split('_'); cru=Image.open(f'{o}/{p}_cru.png'); alfa=cru.getchannel('A') if cru.mode=='RGBA' else None; a=np.asarray(cru.convert('RGB'))/255.
if os.path.exists(f'{o}/{p}.box'):     # cola o retangulo renderizado sobre a pose base, com borda suave
    b=np.asarray(Image.open(f'{o}/{shot}_m0_cru.png').convert('RGB'))/255.; H_,W_=b.shape[:2]; x0,y0,x1,y1=[float(v) for v in open(f'{o}/{p}.box').read().split()]; y,x=np.mgrid[0:H_,0:W_]; f=max(4,int(W_*.018))
    m=np.clip(np.minimum.reduce([x-x0*W_,x1*W_-x,y-y0*H_,y1*H_-y])/f,0,1)[...,None]; a=b+(a-b)*m
a=a**2.2; h,w,_=a.shape; k=h/1920
f=[] if alfa else glob.glob(f'{o}/{shot}_nevoa_*.png'); sd=0
HZ=dict(close=((.34,.17,.055),.14),calado=((.34,.17,.055),.14),boteco=((.34,.17,.055),.16),vazio=((.34,.17,.055),.16),mao=((.34,.17,.055),.14),dedura=((.34,.17,.055),.12))[shot]
if f:
    m=np.asarray(Image.open(f[0])).astype(float); m=m/(65535. if m.max()>255 or 'I' in Image.open(f[0]).mode else 255.); m=m if m.ndim==2 else m[...,0]; m=np.clip(m,0,1)**2.2
    a=a+(1-a)*(m[...,None]*np.array(HZ[0])*HZ[1])
l=a.max(-1,keepdims=True); b=a*np.clip((l-.55)/.45,0,1); g=sum(np.stack([G(b[...,c],s*k) for c in range(3)],-1)*q for s,q in((8,.10),(36,.09),(120,.10))); a=1-(1-np.clip(a,0,1))*(1-np.clip(g*[1.1,.92,.7],0,1))
y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; a*=(1-.30*np.clip((x*x*.7+y*y*.8)-.25,0,1)**1.3)[...,None]
a=np.clip(a,0,1)**(1/2.2); a=a+np.array([.010,.0,-.006])*(a-.3); a=a+.55*(a-.42)*a*(1-a); a+=np.random.default_rng(sd).normal(size=(h,w,1))*.010*(1-a.mean(-1,keepdims=True))
im=Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8'))
if alfa: im.putalpha(alfa)
os.makedirs(f'{o}/ep1',exist_ok=True); im.save(f'{o}/ep1/{p}.png')

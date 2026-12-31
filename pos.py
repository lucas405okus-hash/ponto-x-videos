# acabamento: nevoa dourada, brilho, vinheta, grao
import sys,glob,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
p,o=sys.argv[1],sys.argv[2]; a=(np.asarray(Image.open(f'{o}/{p}_cru.png').convert('RGB'))/255.)**2.2; h,w,_=a.shape; k=h/1920
q=p[0]=='q'; f=glob.glob(f'{o}/nev_0{p[1:]}.png' if q else f'{o}/{p}_nevoa_*.png'); p='close' if q else p; s_=sys.argv[1]; sd=int(s_[1:]) if q else 0
if f: m=np.asarray(Image.open(f[0]).convert('L'))/255.; m=np.clip(m,0,1)**2.2; a=a+(1-a)*(m[...,None]*np.array([.34,.17,.055])*(.22 if p=='close' else .42))
l=a.max(-1,keepdims=True); b=a*np.clip((l-.55)/.45,0,1); g=sum(np.stack([G(b[...,c],s*k) for c in range(3)],-1)*q for s,q in((8,.10),(36,.09),(120,.10))); a=1-(1-np.clip(a,0,1))*(1-np.clip(g*[1.1,.92,.7],0,1))
y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; a*=(1-.30*np.clip((x*x*.7+y*y*.8)-.25,0,1)**1.3)[...,None]
a=np.clip(a,0,1)**(1/2.2); a=a+np.array([.010,.0,-.006])*(a-.3); a=a+.55*(a-.42)*a*(1-a); a+=np.random.default_rng(sd).normal(size=(h,w,1))*.010*(1-a.mean(-1,keepdims=True))
Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(f'{o}/zeca_{s_}.png')

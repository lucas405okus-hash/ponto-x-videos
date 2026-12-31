# acabamento: nevoa, brilho, vinheta, grao. uso: pos.py pasta  (trata todos os *_cru.png)
import sys,glob,os,re,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
o=sys.argv[1]
for f in sorted(glob.glob(f'{o}/*_cru.png')):
    nome=os.path.basename(f)[:-8]; p=nome.split('_')[0][:2]
    a=(np.asarray(Image.open(f).convert('RGB'))/255.)**2.2; h,w,_=a.shape; k=h/1920
    n=glob.glob(f'{o}/{re.sub(r"_[a-z][0-9][0-9]$","",nome)}_nevoa_*.png')
    cor,forca=((.34,.17,.055),.20) if p=='p3' else ((0,0,0),0) if p=='p4' else ((.03,.05,.13),.45)
    if n and forca:
        m=np.asarray(Image.open(n[0])).astype(float); m=m/(65535. if m.max()>255 else 255.); m=m if m.ndim==2 else m[...,0]; a=a+(1-a)*(np.clip(m,0,1)[...,None]**2.2*np.array(cor)*forca)
    l=a.max(-1,keepdims=True); b=a*np.clip((l-.55)/.45,0,1); g=sum(np.stack([G(b[...,c],s*k) for c in range(3)],-1)*q for s,q in((8,.10),(36,.09),(120,.10))); a=1-(1-np.clip(a,0,1))*(1-np.clip(g*[1.1,.92,.7],0,1))
    y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; a*=(1-.30*np.clip((x*x*.7+y*y*.8)-.25,0,1)**1.3)[...,None]
    a=np.clip(a,0,1)**(1/2.2); a=a+np.array([.010,.0,-.006])*(a-.3); a=a+.55*(a-.42)*a*(1-a); a+=np.random.default_rng(1).normal(size=(h,w,1))*.008*(1-a.mean(-1,keepdims=True))
    Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(f'{o}/{nome}.png'); os.remove(f)

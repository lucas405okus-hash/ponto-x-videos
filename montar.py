# Montagem: camera 2,5D sobre os quadros do Blender, clima em 2D, legendas. uso: montar.py pasta_cenas pasta_teste saida.mp4 audio [ini fim]
import cv2,numpy as np,sys,os,glob,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from roteiro import *
P,TT,OUT,AUD=sys.argv[1:5]; W,H,FPS=1080,1920,24; rng=np.random.default_rng(2); cv2.setNumThreads(2)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32); f32=np.float32
ler=lambda p:cv2.imread(p)[...,::-1].astype(f32)/255.
def grande(a): return a if a.shape[0]==H else cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Cena:
    def __init__(s,n):
        s.n=n; base={'ouve':'close'}.get(n,n); s.im=grande(ler(f'{P}/zeca_{base}.png')); g=glob.glob(f'{P}/{base}_nevoa_*.png'); m=cv2.imread(g[0],-1); m=m.astype(f32)/(65535. if m.dtype==np.uint16 else 255.); m=m if m.ndim==2 else m[...,0]
        z=np.clip(m,0,1)**2.2*16+(1.5 if base in('close','portao') else 0.); z=np.maximum(cv2.resize(z,(W,H)),.35); inv=1/z; inv=cv2.dilate(inv,np.ones((9,9))); s.inv=cv2.GaussianBlur(inv,(0,0),7); s.foco=np.median(s.inv[H//3:2*H//3,W//3:2*W//3]); s.z=z
        s.am=1./max(np.percentile(np.abs(s.inv-s.foco),97),1e-4)
CAMS={ # dx0,dx1,dy0,dy1 (px de paralaxe), zoom0,zoom1, centro zoom, respiracao (cx,cy,rx,ry,amp px)
'portao':(-16,18,4,-6,1.035,1.10,(.58,.55),(.62,.62,.13,.10,2.6)),'close':(-10,12,0,-5,1.03,1.09,(.5,.42),(.45,.80,.33,.18,3.2)),'noite':(14,-14,3,-3,1.035,1.10,(.5,.5),(.5,.62,.14,.10,2.6)),'chuva':(-12,14,-4,4,1.09,1.035,(.5,.5),(.5,.62,.16,.10,2.6)),
'manha':(-18,16,-8,2,1.03,1.085,(.5,.5),(.5,.55,.15,.12,2.6)),'ouve':(-8,10,2,-4,1.03,1.11,(.5,.42),(.45,.80,.33,.18,3.0)),'chegou':(22,-10,2,-2,1.03,1.09,(.62,.5),(.6,.55,.1,.08,1.5)),'abraco':(-14,14,3,-6,1.03,1.12,(.55,.48),(.6,.78,.25,.15,3.0)),'fim':(0,0,0,0,1.03,1.10,(.5,.5),(.5,.5,.1,.1,0))}
def quadro(c,im,t,d,T):
    a=CAMS[c.n]; e=t/d; e=.65*e+.35*ss(0,1,e); L=lambda i,j:a[i]+(a[j]-a[i])*e; z=L(4,5); cx,cy=a[6][0]*W,a[6][1]*H
    mx=1.2*np.sin(T*.9)+.7*np.sin(T*1.7+1); my=1.0*np.sin(T*1.1+2)+.6*np.sin(T*2.3)
    X=(XX-cx)/z+cx; Y=(YY-cy)/z+cy; q=cv2.remap(c.inv,X.astype(f32),Y.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); k=np.clip((q-c.foco)*c.am,-1.3,1.3)
    X=X+k*L(0,1)+mx; Y=Y+k*L(2,3)+my
    bx,by,rx,ry,am=a[7]
    if am: g=np.exp(-((X/W-bx)/rx)**2-((Y/H-by)/ry)**2); r=np.sin(2*np.pi*T/3.1); Y=Y+g*am*r; X=X-(X/W-bx)/rx*g*am*.7*r
    return cv2.remap(im,X.astype(f32),Y.astype(f32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def ponto(r,blur):
    n=int(r*2+blur*3)|1; k=np.zeros((n,n),f32); cv2.circle(k,(n//2,n//2),max(1,int(r)),1,-1,cv2.LINE_AA); return cv2.GaussianBlur(k,(0,0),blur)
def soma(im,k,x,y,c,modo='tela'):
    h,w=k.shape; x0,y0=int(x-w/2),int(y-h/2); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+h)
    if X1<=X0 or Y1<=Y0: return
    a=k[Y0-y0:Y1-y0,X0-x0:X1-x0,None]; s=im[Y0:Y1,X0:X1]
    if modo=='tela': s+=(1-s)*a*np.array(c,f32)
    else: s+=(np.array(c,f32)-s)*a
POE=[(rng.random()*W,rng.random()*H,rng.uniform(.4,1),rng.random()*6.3,rng.uniform(5,16),ponto(r,b)*al) for r,b,al in [(1.5,1.2,.55)]*26+[(3,2.2,.34)]*16+[(9,4,.12)]*8+[(16,6,.07)]*4]
def poeira(im,T,f=1.,c=(1.,.80,.48)):
    for x,y,v,p,vel,k in POE: soma(im,k*f*(.55+.45*np.sin(T*1.3*v+p)),(x+vel*T*1.2+14*np.sin(T*.6+p))%(W+80)-40,(y-vel*T*.8+10*np.sin(T*.8*v+p))%(H+80)-40,c)
def chuva(im,T,z):
    fr=int(T*FPS); r=np.random.default_rng(fr)
    for n,L,gw,al,bl in ((300,50,1,.26,.55),(130,105,2,.32,.9),(22,210,5,.24,2.8)):
        m=np.zeros((H,W),f32)
        for _ in range(n): x,y=r.integers(-60,W+60),r.integers(-200,H); l=int(L*r.uniform(.6,1.3)); cv2.line(m,(int(x),int(y)),(int(x-l*.075),int(y+l)),float(r.uniform(.4,1)),gw,cv2.LINE_AA)
        m=cv2.GaussianBlur(m,(0,0),bl)[...,None]*al; im+=(1-im)*m*np.array([.80,.88,1.],f32)
    m=np.zeros((H,W),f32)  # respingos no chao, vida de 5 quadros
    for a in range(5):
        r=np.random.default_rng(1000+fr-a)
        for _ in range(26):
            y=H*(.735+.265*r.random()**.8); x=r.random()*W; s=(y/H-.62)*3.0; R=(3+a*5)*s
            cv2.ellipse(m,(int(x),int(y)),(max(1,int(R)),max(1,int(R*.34))),0,0,360,.55*(1-a/5),1,cv2.LINE_AA)
            if a<3: [cv2.circle(m,(int(x+(j-1)*4*s*(a+1)),int(y-(10+4*(j==1))*s*np.sin((a+1)/4*np.pi))),1,.8,-1,cv2.LINE_AA) for j in range(3)]
    im+=(1-im)*cv2.GaussianBlur(m,(0,0),.7)[...,None]*.62
def ruido(w,h,s): r=np.random.default_rng(s); return cv2.resize(r.random((h,w)).astype(f32),(W*2,H),interpolation=cv2.INTER_CUBIC)
NV=.5*ruido(6,8,1)+.3*ruido(14,18,2)+.2*ruido(30,40,3)
FOL=[(rng.random()*W,rng.random(),rng.uniform(.10,.19),rng.random()*6.3,rng.uniform(9,24)) for _ in range(9)]
def folha(im,x,y,s,a,b,c,al=.95,bl=.8):
    t=np.linspace(0,1,12); u=np.concatenate([t,t[::-1]]); v=np.concatenate([np.sin(t*np.pi)**.8,-np.sin(t[::-1]*np.pi)**.8])*.36*abs(np.cos(b)); px=(u-.5)*2*s; py=v*2*s; q=np.stack([x+px*np.cos(a)-py*np.sin(a),y+px*np.sin(a)+py*np.cos(a)],-1)
    x0,y0=(q.min(0)-6).astype(int); w,h=(q.max(0)-q.min(0)+14).astype(int); m=np.zeros((h,w),f32); cv2.fillPoly(m,[((q-[x0,y0])*16).astype(np.int32)],1,cv2.LINE_AA,4); soma(im,cv2.GaussianBlur(m,(0,0),bl)*al,x0+w/2,y0+h/2,c,'n')
def clima(c,im,t,T):
    n=c.n
    if n=='chuva': chuva(im,T,c.z)
    elif n=='manha':
        s=int(T*22)%W; m=NV[:,s:s+W]; d=np.clip(c.z/9,0.05,1); a=np.clip((.10+.95*(m-.28))*(.18+.55*d),0,.62)[...,None]; im+=(np.array([.80,.82,.83],f32)-im)*a
        for x,y,v,p,sz in FOL: yy=((y+t*v)%1.15-.07)*H; folha(im,x+90*np.sin(t*1.4+p)+t*46,yy,sz,p+t*1.7*np.cos(p),t*2.6+p,(.42+.12*np.sin(p),.22,.07),.92,.9+sz*.05)
    elif n=='noite':
        for i in range(7): p=i*1.9; soma(im,ponto(1.6,1.6)*.8*max(0,np.sin(T*1.6+p*3)),W*(.12+.12*i)+60*np.sin(T*.5+p),H*(.36+.09*np.sin(i*2.2))+40*np.sin(T*.7+p*2),(1,.92,.45))
        poeira(im,T,.35,(1,.72,.4)); im*=1+.018*np.sin(T*13)*np.sin(T*5.3)
    else: poeira(im,T,{'portao':1.,'abraco':1.05,'fim':.8}.get(n,.9))
FONTE=lambda s,b='Bold':ImageFont.truetype(glob.glob(f'/usr/share/fonts/**/Inter-{b}.otf',recursive=True)[0],s)
def texto(L,y,s=63,b='Bold'):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); so=Image.new('L',(W,H),0); ds=ImageDraw.Draw(so); f=FONTE(s,b)
    while max(f.getlength(l) for l in L)>890: s-=1; f=FONTE(s,b)
    for i,l in enumerate(L):
        for q,kw in((ds,dict(fill=255,stroke_width=3)),(d,dict(fill=(255,253,247,255)))): q.text((W/2,y+i*s*1.24),l,font=f,anchor='mm',**kw)
    a=np.asarray(im).astype(f32)/255; k=np.asarray(so).astype(f32)/255; sh=np.clip(cv2.GaussianBlur(k,(0,0),5)*.65+cv2.GaussianBlur(k,(0,0),22)*.75,0,.80); ys=np.where(sh.max(1)>.003)[0]; y0,y1=ys[0],ys[-1]+1
    return y0,y1,a[y0:y1,:,3:4],a[y0:y1,:,:3],sh[y0:y1,:,None]
def leg(im,tx,al): y0,y1,a,c,sh=tx; r=im[y0:y1]; r*=1-sh*al; r+=(c-r)*a*al
import json,wave
DU={}
for k in FALAS: w=wave.open(f'{P}/voz/{k}.wav'); DU[k]=w.getnframes()/w.getframerate()
LEG=[(t-.12,t+DU[k]+.35,texto(L,1405 if len(L)==2 else 1446)) for k,(t,L) in FALAS.items()]
FIM=texto(['E você, quem esperaria','por você no portão?'],405,72)
CS={n:Cena(n) for n,_,_ in CENAS if os.path.exists(f"{P}/zeca_{ {'ouve':'close'}.get(n,n)}.png")}
TESTE=sorted(glob.glob(f'{TT}/zeca_q*.png')); cache={}
def qt(i):
    i=int(np.clip(i,0,len(TESTE)-1))
    if i not in cache: cache.clear(); a=grande(ler(TESTE[i])); cache[i]=np.clip(a+.35*(a-cv2.GaussianBlur(a,(0,0),1.6)),0,1)
    return cache[i]
RAB=[]
def fonte(c,t):
    if c.n=='ouve' and TESTE: return qt((t-.45)*FPS)
    if c.n=='close' and TESTE: return pisca(c,(t-.75)*FPS)
    if c.n=='chegou' and RAB: return rabo(c,t)
    return c.im
def pisca(c,q):
    q=int(round(q)); 
    if q<6 or q>21: return c.im
    a=qt(q)  # so a regiao dos olhos, alinhada ao quadro parado
    if not hasattr(c,'mk'): c.mk=cv2.GaussianBlur(((((XX/W-.42)/.36)**2+((YY/H-.455)/.125)**2)<1).astype(f32),(0,0),28)[...,None]
    g=lambda v:cv2.cvtColor((cv2.resize(v,(270,480))*255).astype(np.uint8),cv2.COLOR_RGB2GRAY); M=np.eye(2,3,dtype=f32); mk=np.full((480,270),255,np.uint8); mk[int(480*.36):int(480*.53),int(270*.14):int(270*.72)]=0; mk[:int(480*.2)]=0
    try: _,M=cv2.findTransformECC(g(c.im),g(a),M,cv2.MOTION_EUCLIDEAN,(3,40,1e-4),mk,5)
    except cv2.error: pass
    M=M.copy(); M[:,2]*=4; a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT); return c.im+(a-c.im)*c.mk
def rabo(c,t):
    n=len(RAB); v=(t*2.3*n)%n; return RAB[int(v)]
for p in sorted(glob.glob(f'{P}/zeca_chegou_r*.png')): RAB.append(grande(ler(p)))
if RAB and 'chegou' in CS:
    md=np.mean(RAB,0); dv=cv2.GaussianBlur(np.max([np.abs(r-md).max(-1) for r in RAB],0),(0,0),6); c=CS['chegou']
    mk=(dv>.05).astype(np.uint8); mk[int(H*.60):]=0; nb,lb,st,_=cv2.connectedComponentsWithStats(cv2.dilate(mk,np.ones((25,25)))); j=1+int(np.argmax(st[1:,4])); m=cv2.GaussianBlur((lb==j).astype(f32),(0,0),12)[...,None]; print('rabo em',st[j]); RAB=[c.im+(r-c.im)*m for r in RAB]
FUS={'noite':.5,'chuva':.5,'manha':.5,'ouve':.6,'fim':.6}
def cena(i,T): n,a,b=CENAS[i]; c=CS[n]; t=T-a; im=quadro(c,fonte(c,max(t,0)),np.clip(t,-.3,b-a+.3)+0.,b-a,T).copy(); clima(c,im,max(t,0),T); return im
def gerar(T):
    i=max(k for k,(_,a,_) in enumerate(CENAS) if T>=a-1e-6); im=cena(i,T)
    for j in (i,i+1):
        if j<len(CENAS) and j>0:
            n,a,_=CENAS[j]; f=FUS.get(n,0)
            if f and abs(T-a)<f/2: o=cena(i-1 if j==i else i+1,T); w=ss(a-f/2,a+f/2,T); im=o*(1-w)+im*w if j==i else im*(1-w)+o*w
    if T<.5: im*=ss(-.05,.5,T)
    if T>DUR-.55: im*=1-.92*ss(DUR-.55,DUR,T)
    im+=np.random.default_rng(int(T*FPS)).normal(size=(H//2,W//2,1)).astype(f32).repeat(2,0).repeat(2,1)*.008
    for a,b,tx in LEG:
        if a<T<b: leg(im,tx,ss(a,a+.16,T)*(1-ss(b-.18,b,T)))
    a=CENAS[-1][1]+.25
    if T>a: leg(im,FIM,ss(a,a+.45,T)*(1-ss(DUR-.4,DUR,T)))
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if OUT.endswith('.png'):   # folha de conferencia: tempos em argv[5:]
        ts=[float(x) for x in sys.argv[5:]]; fs=[cv2.resize(gerar(t),(360,640),interpolation=cv2.INTER_AREA) for t in ts]; n=6; fs+= [fs[0]*0]*((-len(fs))%n); Image.fromarray(np.concatenate([np.concatenate(fs[i:i+n],1) for i in range(0,len(fs),n)],0)).save(OUT); sys.exit()
    a,b=(float(sys.argv[5]),float(sys.argv[6])) if len(sys.argv)>6 else (0,DUR); p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',OUT],stdin=subprocess.PIPE)
    for k in range(round(a*FPS),round(b*FPS)): p.stdin.write(gerar(k/FPS).tobytes())
    p.stdin.close(); p.wait()

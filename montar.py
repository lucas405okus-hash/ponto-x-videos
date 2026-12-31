# Montagem ep2: quadros do Blender (luz acesa/apagada + poses recortadas), camera 2,5D, legendas. uso: montar.py pasta audio saida.mp4 | pasta folha.png t1 t2 ...
import cv2,numpy as np,sys,os,glob,json,wave,subprocess,re
from PIL import Image,ImageDraw,ImageFont
from roteiro import *
P=sys.argv[1]; W,H,FPS=1080,1920,24; rng=np.random.default_rng(2); cv2.setNumThreads(2); f32=np.float32
YY,XX=np.mgrid[0:H,0:W].astype(f32)
def ler(p): a=cv2.imread(p)[...,::-1]; return cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4) if a.shape[0]!=H else a.copy()
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Estado:
    def __init__(s,n):
        s.base=ler(f'{P}/{n}.png'); s.g={}; ref=ler(f'{P}/{n}_ref.png') if os.path.exists(f'{P}/{n}_ref.png') else s.base
        for j in glob.glob(f'{P}/{n}_[a-z].json'):
            g=j[-6]; x0,y0,x1,y1=json.load(open(j)); X0,X1,Y0,Y1=int(x0*W),int(np.ceil(x1*W)),int((1-y1)*H),int(np.ceil((1-y0)*H))
            m=np.zeros((Y1-Y0,X1-X0),f32); e=int(.012*W); l,r,t,b=(0 if X0<=0 else e),(0 if X1>=W else e),(0 if Y0<=0 else e),(0 if Y1>=H else e); m[t:m.shape[0]-b,l:m.shape[1]-r]=1; m=cv2.GaussianBlur(m,(0,0),e*.45)[...,None]
            ps={int(f[-6:-4]):f for f in glob.glob(f'{P}/{n}_{g}[0-9][0-9].png')}
            D={k:(ler(f)[Y0:Y1,X0:X1].astype(np.int16)-(s.base if g=='w' else ref)[Y0:Y1,X0:X1]).astype(np.int16) for k,f in ps.items()}
            s.g[g]=(X0,Y0,X1,Y1,m,D)
    def quadro(s,poses):
        im=s.base.astype(f32)
        for g,k in poses.items():
            if g not in s.g: continue
            X0,Y0,X1,Y1,m,D=s.g[g]; ks=sorted(D); n=ks[-1]; k=float(np.clip(round(float(k)),0,n))
            a=max(i for i in ks if i<=k); b=min(i for i in ks if i>=k); w=(k-a)/(b-a) if b>a else 0
            d=D[a].astype(f32) if w<1e-3 else D[a]*(1-w)+D[b]*f32(w); im[Y0:Y1,X0:X1]+=d*m
        return np.clip(im/255.,0,1)
class Cena:
    def __init__(s,n):
        s.n=n; nomes=sorted({os.path.basename(f)[:-4] for f in glob.glob(f'{P}/{n}.png')+[f for f in glob.glob(f'{P}/{n}_*.png') if not f.endswith('_ref.png')] if '_nevoa' not in f and not re.search(r'_[a-z]\d\d\.png$',f)}) 
        s.e={x[len(n)+1:]:Estado(x) for x in nomes}
        m=cv2.imread(sorted(glob.glob(f'{P}/{n}_nevoa_*.png')+glob.glob(f'{P}/{n}_*_nevoa_*.png'))[-1],-1); m=m.astype(f32)/(65535. if m.dtype==np.uint16 else 255.); m=m if m.ndim==2 else m[...,0]
        z=np.maximum(cv2.resize(np.clip(m,0,1)**2.2*16,(W,H)),.35); inv=cv2.dilate(1/z,np.ones((9,9))); s.inv=cv2.GaussianBlur(inv,(0,0),7); s.foco=np.median(s.inv[H//3:2*H//3,W//3:2*W//3]); s.am=1./max(np.percentile(np.abs(s.inv-s.foco),97),1e-4)
CAMS={ # dx0,dx1,dy0,dy1, zoom0,zoom1, centro, respiracao (cx,cy,rx,ry,amp)
 'p1':(-9,9,0,-4,1.03,1.085,(.45,.45),(.72,.55,.16,.12,2.6)),'p2':(-10,12,2,-4,1.025,1.11,(.5,.45),(.55,.55,.14,.12,2.4)),'p3':(8,-10,4,-6,1.03,1.09,(.5,.55),(.5,.5,.1,.1,0)),
 'p4':(-12,12,0,0,1.03,1.085,(.45,.4),(.4,.75,.3,.15,2.4)),'p5':(-10,10,6,-4,1.02,1.10,(.6,.6),(.5,.5,.1,.1,0)),'p6':(10,-10,0,-4,1.03,1.085,(.45,.5),(.45,.6,.16,.1,2.2)),
 'p7':(-12,8,6,-4,1.03,1.09,(.5,.45),(.5,.5,.1,.1,0)),'p8':(0,0,0,0,1.0,1.07,(.5,.4),(.5,.5,.1,.1,0)),'p9':(14,-10,2,-2,1.02,1.08,(.55,.55),(.65,.6,.14,.12,2.4)),'p9x':(-6,6,0,-3,1.04,1.09,(.45,.45),(.5,.5,.1,.1,0))}
def move(c,im,t,d,T):
    a=CAMS[c.n]; e=t/d; e=.65*e+.35*ss(0,1,e); L=lambda i,j:a[i]+(a[j]-a[i])*e; z=L(4,5); cx,cy=a[6][0]*W,a[6][1]*H; q=0 if c.n=='p8' else 1
    mx=q*(1.2*np.sin(T*.9)+.7*np.sin(T*1.7+1)); my=q*(1.0*np.sin(T*1.1+2)+.6*np.sin(T*2.3))
    X=(XX-cx)/z+cx; Y=(YY-cy)/z+cy; k=np.clip((cv2.remap(c.inv,X.astype(f32),Y.astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-c.foco)*c.am,-1.3,1.3)
    X=X+k*L(0,1)+mx; Y=Y+k*L(2,3)+my; bx,by,rx,ry,am=a[7]
    if am: g=np.exp(-((X/W-bx)/rx)**2-((Y/H-by)/ry)**2); Y=Y+g*am*np.sin(2*np.pi*T/3.1)
    return cv2.remap(im.astype(f32),X.astype(f32),Y.astype(f32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def rabo(n,t):
    """pose do rabo: cruza o interruptor (meio) exatamente em cada TEC"""
    if n in('p9','p9x'): v=np.sin(2*np.pi*(t+(1.5 if n=='p9' else 0))/.7)
    else:
        ts=[x for x,_ in LUZ[n]]+[CENAS[[c[0] for c in CENAS].index(n)][2]-CENAS[[c[0] for c in CENAS].index(n)][1]+.3]
        k=max(i for i,x in enumerate(ts[:-1]) if t>=x); v=(-1)**k*np.sin(np.pi*(t-ts[k])/(ts[k+1]-ts[k]))*(.55 if n=='p6' and k==0 else 1.)
    return round((v+1)/2*7)
def poses(n,t):
    d={}
    if n in('p1','p6','p9','p9x'): d['r']=rabo(n,t)
    if n=='p1': a,b=CHINELO; d['f']=1+6*(t-a)/(b-a) if a<=t<=b else 0
    if n=='p4': d['c']=(t/.34)%3 if t>.5 else 0
    if n=='p6': d['m']=(t-.7)*7%3 if t>.7 else 0
    if n=='p8': d['s']=19*ss(.55,2.7,t)
    if n=='p9': d['m']=ss(.9,1.25,t)+ss(1.6,2.0,t)+ss(2.7,3.2,t); d['w']=np.clip((t+.1)*7,0,31)
    return d
def fonte(c,t):
    n=c.n; ps=poses(n,t)
    if n=='p3':
        a=ss(1.05,1.25,t); x=c.e['fecha'].quadro(ps)
        return x if a<=0 else x*(1-a)+c.e['abre'].quadro(ps)*a
    if n not in LUZ: return c.e[''].quadro(ps)
    def est(i):
        tk,on=LUZ[n][i]; nome='on' if on else 'off'
        if n=='p5': nome=('a_' if tk<2.8 else 'b_')+nome
        return c.e[nome].quadro(ps)
    i=max(k for k,(x,_) in enumerate(LUZ[n]) if t>=x); w=ss(0,.07,t-LUZ[n][i][0])
    return est(i) if i==0 or w>=1 else est(i-1)*(1-w)+est(i)*w
def ponto(r,blur):
    n=int(r*2+blur*3)|1; k=np.zeros((n,n),f32); cv2.circle(k,(n//2,n//2),max(1,int(r)),1,-1,cv2.LINE_AA); return cv2.GaussianBlur(k,(0,0),blur)
def soma(im,k,x,y,c):
    h,w=k.shape; x0,y0=int(x-w/2),int(y-h/2); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+h)
    if X1>X0 and Y1>Y0: s=im[Y0:Y1,X0:X1]; s+=(1-s)*k[Y0-y0:Y1-y0,X0-x0:X1-x0,None]*np.array(c,f32)
POE=[(rng.random()*W,rng.random()*H,rng.uniform(.4,1),rng.random()*6.3,rng.uniform(5,16),ponto(r,b)*al) for r,b,al in [(1.5,1.2,.55)]*26+[(3,2.2,.34)]*16+[(9,4,.12)]*8+[(16,6,.07)]*4]
def clima(n,im,T):
    if n in('p3','p4'):
        for x,y,v,p,vel,k in POE: soma(im,k*(.8 if n=='p3' else .35)*(.55+.45*np.sin(T*1.3*v+p)),(x+vel*T*1.2+14*np.sin(T*.6+p))%(W+80)-40,(y-vel*T*.8+10*np.sin(T*.8*v+p))%(H+80)-40,(1.,.80,.48))
    elif n in('p2','p5','p9'):
        for i in range(6): p=i*1.9; soma(im,ponto(1.6,1.6)*.8*max(0,np.sin(T*1.6+p*3)),W*(.10+.15*i)+60*np.sin(T*.5+p),H*(.30+.09*np.sin(i*2.2))+40*np.sin(T*.7+p*2),(1,.92,.45))
FONTE=lambda s:ImageFont.truetype(glob.glob('/usr/share/fonts/**/Inter-Bold.otf',recursive=True)[0],s)
def texto(L,y,s=60):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); so=Image.new('L',(W,H),0); ds=ImageDraw.Draw(so); f=FONTE(s)
    while max(f.getlength(l) for l in L)>800: s-=1; f=FONTE(s)
    for i,l in enumerate(L):
        for q,kw in((ds,dict(fill=255,stroke_width=3)),(d,dict(fill=(255,253,247,255)))): q.text((W/2,y+i*s*1.24),l,font=f,anchor='mm',**kw)
    a=np.asarray(im).astype(f32)/255; k=np.asarray(so).astype(f32)/255; sh=np.clip(cv2.GaussianBlur(k,(0,0),5)*.65+cv2.GaussianBlur(k,(0,0),22)*.75,0,.80); ys=np.where(sh.max(1)>.003)[0]; y0,y1=ys[0],ys[-1]+1
    return y0,y1,a[y0:y1,:,3:4],a[y0:y1,:,:3],sh[y0:y1,:,None]
def leg(im,tx,al): y0,y1,a,c,sh=tx; r=im[y0:y1]; r*=1-sh*al; r+=(c-r)*a*al
def dur(k): w=wave.open(f'{P}/voz/{k}.wav'); return w.getnframes()/w.getframerate()
LEG=[(t-.12,t+dur(k)+.3,texto(L,1405 if len(L)==2 else 1450)) for k,(t,L) in FALAS.items()]
FIM=texto(['Quem leva a fama','na sua rua?'],1430,76)
CS={n:Cena(n) for n,_,_ in CENAS}
ESCURECE={'p3':.5,'p5':.5,'p9x':.8}   # passagem de tempo: apaga e acende
def gerar(T):
    n,a,b=max((c for c in CENAS if T>=c[1]-1e-6),key=lambda c:c[1]); c=CS[n]; t=T-a
    im=move(c,fonte(c,t),t,b-a,T); clima(n,im,T)
    for m,f in ESCURECE.items():
        x=[v for k,v,_ in CENAS if k==m][0]
        if abs(T-x)<f/2: im*=abs(T-x)/(f/2)
    if T>DUR-.45: im*=1-.9*ss(DUR-.45,DUR,T)
    im+=np.random.default_rng(int(T*FPS)).normal(size=(H//2,W//2,1)).astype(f32).repeat(2,0).repeat(2,1)*.006
    for x,y,tx in LEG:
        if x<T<y: leg(im,tx,ss(x,x+.14,T)*(1-ss(y-.16,y,T)))
    if T>39.3: leg(im,FIM,ss(39.3,39.7,T)*(1-ss(DUR-.3,DUR,T)))
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if sys.argv[2].endswith('.png'):   # folha de conferencia
    fs=[cv2.resize(gerar(float(x)),(360,640),interpolation=cv2.INTER_AREA) for x in sys.argv[3:]]; fs+=[fs[0]*0]*((-len(fs))%6)
    Image.fromarray(np.concatenate([np.concatenate(fs[i:i+6],1) for i in range(0,len(fs),6)],0)).save(sys.argv[2]); sys.exit()
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',sys.argv[2],'-c:v','libx264','-preset','slow','-crf','20','-maxrate','4M','-bufsize','8M','-pix_fmt','yuv420p',
  '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-shortest','-movflags','+faststart',sys.argv[3]],stdin=subprocess.PIPE)
for k in range(round(DUR*FPS)): p.stdin.write(gerar(k/FPS).tobytes())
p.stdin.close(); p.wait()

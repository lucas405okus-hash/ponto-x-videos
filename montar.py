# Montagem do Juca: poses do Blender trocadas pelo volume da voz, camera 2,5D, camadas e legendas.
# uso: montar.py pasta_quadros pasta_voz audio.wav saida.mp4   (saida .png: folha de conferencia nos tempos dados)
import cv2,numpy as np,sys,glob,subprocess
from PIL import Image,ImageDraw,ImageFont
from roteiro import *
P,VZ,AUD,OUT=sys.argv[1:5]; W,H,FPS=1080,1920,24; f32=np.float32; rng=np.random.default_rng(2); cv2.setNumThreads(2)
YY,XX=np.mgrid[0:H,0:W].astype(f32)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
IM={}
def q(n):
    if n not in IM: IM[n]=np.asarray(Image.open(f'{P}/{n}.png').convert('RGBA' if n in('mao_mao','vazio_pol') else 'RGB').resize((W,H),Image.LANCZOS)).astype(f32)/255
    return IM[n]
PROF={}
def prof(c):
    if c not in PROF:
        m=cv2.imread(glob.glob(f'{P}/{c}_nevoa_*.png')[0],-1); m=m.astype(f32)/(65535. if m.dtype==np.uint16 else 255.); m=m if m.ndim==2 else m[...,0]
        inv=1/np.maximum(cv2.resize(np.clip(m,0,1)**2.2*3+1,(W,H)),.35); inv=cv2.GaussianBlur(cv2.dilate(inv,np.ones((9,9))),(0,0),7); f=np.median(inv[H//4:H//2,W//3:2*W//3])
        PROF[c]=np.clip((inv-f)/max(np.percentile(np.abs(inv-f),97),1e-4),-1.3,1.3)
    return PROF[c]
# ---------- voz: volume por quadro ----------
N=int(DUR*FPS)+1; BOCA=np.zeros(N,int); TRECHOS=[]
for k,(t0,leg_) in FALAS.items():
    sr,x=voz(VZ,k); h=sr/100; e=np.array([np.sqrt(np.mean(x[int(i*h):int((i+1)*h)]**2)) for i in range(int(len(x)/h))]); ref=np.percentile(e,90)
    for fr in range(int(t0*FPS)//2*2,int((t0+len(x)/sr)*FPS)+2,2):     # troca a cada 2 quadros
        a,b=int((fr/FPS-t0)*100),int(((fr+2)/FPS-t0)*100); v=e[max(a,0):max(b,0)]; v=(v.mean()/ref) if len(v) else 0; BOCA[fr:fr+2]=0 if v<.16 else 1 if v<.62 else 2
    # legendas: corta nas maiores pausas
    quieto=e<ref*.07; gaps=[]; i=20
    while i<len(e)-20:
        if quieto[i]:
            j=i
            while quieto[j]: j+=1
            gaps.append((j-i,(i+j)/200)); i=j
        i+=1
    cortes=[c+PAUSA.get(k,0)*(n+.5) for n,c in enumerate(CORTES[k])] if k in CORTES else sorted(c for _,c in sorted(gaps,reverse=True)[:len(leg_)-1]); assert len(cortes)==len(leg_)-1,(k,gaps)
    lim=[0]+cortes+[len(x)/sr]; print('fala',k,round(len(x)/sr,2),[round(float(c),2) for c in cortes])
    for n,l in enumerate(leg_): TRECHOS.append((t0+lim[n]-(.1 if n==0 else 0),t0+lim[n+1]+(.3 if n==len(leg_)-1 else 0),l.split('|')))
FONTE=lambda s:ImageFont.truetype(glob.glob('/usr/share/fonts/**/Inter-ExtraBold.otf',recursive=True)[0],s)
def texto(L,y,s=64):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); so=Image.new('L',(W,H),0); ds=ImageDraw.Draw(so); f=FONTE(s)
    while max(f.getlength(l) for l in L)>800: s-=1; f=FONTE(s)
    for i,l in enumerate(L):
        ds.text((W/2,y+i*s*1.25),l,font=f,anchor='mm',fill=255,stroke_width=4); d.text((W/2,y+i*s*1.25),l,font=f,anchor='mm',fill=(255,253,245,255),stroke_width=3,stroke_fill=(35,20,10,255))
    a=np.asarray(im).astype(f32)/255; k=np.asarray(so).astype(f32)/255; sh=np.clip(cv2.GaussianBlur(k,(0,0),6)*.6+cv2.GaussianBlur(k,(0,0),22)*.6,0,.7); ys=np.where(sh.max(1)>.003)[0]; y0,y1=ys[0],ys[-1]+1
    return y0,y1,a[y0:y1,:,3:4],a[y0:y1,:,:3],sh[y0:y1,:,None]
def leg(im,tx,al): y0,y1,a,c,sh=tx; r=im[y0:y1]; r*=1-sh*al; r+=(c-r)*a*al
LEG=[(a,b,texto(L,1420 if len(L)==2 else 1460)) for a,b,L in TRECHOS]; TF=texto(FIM[1],330,72)
def sobre(base,c,dx=0,dy=0,ang=0,pivo=(0,0)):
    M=cv2.getRotationMatrix2D(pivo,ang,1); M[:,2]+=(dx,dy); c=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR); return base*(1-c[...,3:])+c[...,:3]*c[...,3:]
# ---------- penas caindo ----------
def pluma(cor,ponta):
    im=Image.new('RGBA',(360,360)); d=ImageDraw.Draw(im); r=np.random.default_rng(int(cor[0])+7)
    for i in range(230):
        s=r.random(); x=50+250*s; y=180+26*np.sin(s*2.6); l=62*np.sin(np.pi*min(.94,s*.9+.05))**.7*r.uniform(.75,1.1); lado=r.choice([-1,1]); c=np.array(cor)*(1-s**3)+np.array(ponta)*s**3; c=tuple(int(v*r.uniform(.75,1.2)) for v in c)
        d.line([(x,y),(x+l*.75,y+lado*l*.55)],fill=c+(235,),width=4)
    d.line([(20+280*s,180+26*np.sin(max(s*1.1-.1,0)*2.6)) for s in np.linspace(0,1,24)],fill=(225,220,170,255),width=4)
    return np.asarray(im).astype(f32)/255
PL=[pluma((62,140,30),(215,185,40)),pluma((40,110,40),(200,60,30))]
PENAS=[(0,.00,470,640,70,215,.9,0),(1,.30,660,520,-50,175,.7,2),(0,.75,560,420,30,190,.55,4)]
def caem(im,t):
    for k,(i,atraso,x,y,vx,vy,esc,fase) in enumerate(PENAS):
        u=t-atraso
        if u<0: continue
        yy=min(y+vy*u,1340+k*40); parou=yy>=1340+k*40; up=u if not parou else (1340+k*40-y)/vy
        xx=x+vx*up+85*np.sin(up*2.6+fase); ang=-20+38*np.sin(up*2.6+fase+1.4)
        M=cv2.getRotationMatrix2D((180,180),ang,esc*.8); M[:,2]+=(xx-180,yy-180); c=cv2.warpAffine(PL[i],M,(W,H),flags=cv2.INTER_LINEAR); c=cv2.GaussianBlur(c,(0,0),1.1); a=c[...,3:]; im=im*(1-a)+c[...,:3]*np.array([1,.9,.76],f32)*a
    return im
# ---------- quadro ----------
def pose(c,T,fr):
    if c=='vazio':
        t=max(T-QUEDA,0); ang=11*np.exp(-t/1.3)*np.sin(2*np.pi*1.25*t+.5); return caem(sobre(q('vazio_m0'),q('vazio_pol'),ang=ang,pivo=(545,1225)),t)
    m=int(BOCA[fr]); base=q(f'{c}_m0'); im=q(f'{c}_m{m}') if m else base
    olho=None
    if c=='calado' and OLHA[0]<T<OLHA[1]: olho='olha'
    if any(a<T<b for a,b in SOB) and c in('close','dedura'): olho='sob'
    if any(0<=T-p<.125 for p in PISCA): olho='pisca'
    if c=='dedura' and VIRA[0]<T<VIRA[1]: return q('dedura_vira')
    if olho and c!='mao': im=np.clip(im+q(f'{c}_{olho}')-base,0,1)
    if c=='mao':
        u=ss(MAO,MAO+.55,T); im=sobre(im,q('mao_mao'),dx=(1-u)*560+4*np.sin(T*3.1),dy=(1-u)*120+5*np.sin(T*2.2))
    return im
def camera(im,c,z0,z1,centro,e,T):
    z=z0+(z1-z0)*e; cx,cy=centro[0]*W,centro[1]*H; X=(XX-cx)/z+cx; Y=(YY-cy)/z+cy; k=cv2.remap(prof(c),X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    X=X+k*(-9+18*e)+1.0*np.sin(T*.9)+.6*np.sin(T*1.7+1); Y=Y+k*(3-6*e)+.9*np.sin(T*1.1+2)
    return cv2.remap(im.astype(f32),X.astype(f32),Y.astype(f32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def ponto(r,b):
    n=int(r*2+b*6)|1; k=np.zeros((n,n),f32); cv2.circle(k,(n//2,n//2),max(1,int(r)),1,-1,cv2.LINE_AA); return cv2.GaussianBlur(k,(0,0),b)
POE=[(rng.random()*W,rng.random()*H,rng.uniform(.4,1),rng.random()*6.3,rng.uniform(5,16),ponto(r,b)*al) for r,b,al in [(1.5,1.2,.4)]*22+[(3,2.2,.25)]*12+[(10,5,.08)]*6]
def poeira(im,T):
    for x,y,v,p,vel,k in POE:
        h,w=k.shape; x0=int((x+vel*T*1.2+14*np.sin(T*.6+p))%W-w/2); y0=int((y-vel*T*.8)%H-h/2); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+w),min(H,y0+h)
        if X1>X0 and Y1>Y0: s=im[Y0:Y1,X0:X1]; s+=(1-s)*k[Y0-y0:Y1-y0,X0-x0:X1-x0,None]*(.55+.45*np.sin(T*1.3*v+p))*np.array([1,.8,.48],f32)
def gerar(T):
    fr=int(round(T*FPS)); c,a,b,z0,z1,ct=[x for x in CENAS if T>=x[1]-1e-6][-1]; e=(T-a)/(b-a)
    im=camera(pose(c,T,fr),c,z0,z1,ct,e,T)
    if c=='vazio' and T-QUEDA<.3:   # tranco da queda
        am=18*(1-(T-QUEDA)/.3); im=np.roll(im,(int(am*np.sin(T*95)),int(am*.5*np.cos(T*80))),(0,1))
    poeira(im,T)
    if T<.25: im*=ss(-.15,.25,T)
    if T>DUR-.4: im*=1-.9*ss(DUR-.4,DUR,T)
    im+=np.random.default_rng(fr).normal(size=(H//2,W//2,1)).astype(f32).repeat(2,0).repeat(2,1)*.006
    for a_,b_,tx in LEG:
        if a_<=T<b_: leg(im,tx,ss(a_-.04,a_+.08,T))
    if T>FIM[0]: leg(im,TF,ss(FIM[0],FIM[0]+.4,T))
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
if OUT.endswith('.png'):
    ts=[float(x) for x in sys.argv[5:]]; fs=[cv2.resize(gerar(t),(360,640),interpolation=cv2.INTER_AREA) for t in ts]; n=6; fs+=[fs[0]*0]*((-len(fs))%n); Image.fromarray(np.concatenate([np.concatenate(fs[i:i+n],1) for i in range(0,len(fs),n)],0)).save(OUT); sys.exit()
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',AUD,'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for k in range(round(DUR*FPS)): p.stdin.write(gerar(k/FPS).tobytes())
p.stdin.close(); p.wait()

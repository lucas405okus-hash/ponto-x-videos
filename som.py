# Trilha original e sons por sintese + mixagem com a voz. uso: som.py voz_dir saida.wav
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from roteiro import *
SR=48000; N=int(DUR*SR); rng=np.random.default_rng(11)
def filt(x,f,t='low',o=2): return sosfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0)
def poe(B,x,t,g=1.,pan=0.):
    i=max(0,int(t*SR))
    if i>=len(B): return
    x=x[:len(B)-i]; a=(pan+1)*np.pi/4; B[i:i+len(x),0]+=x*g*np.cos(a)*1.414; B[i:i+len(x),1]+=x*g*np.sin(a)*1.414
hz=lambda m:440*2**((m-69)/12)
def piano(m,d=3.5,v=.6):
    f=hz(m); t=np.arange(int(d*SR))/SR; x=np.zeros_like(t)
    for k in range(1,11):
        fk=f*k*np.sqrt(1+.00035*k*k)
        if fk>9000: break
        x+=np.sin(2*np.pi*fk*t+rng.random()*6)*(k**-1.55)*np.exp(-t*(.75+.42*k)*(f/260)**.45)*(v**(.18*k))
        x+=.5*np.sin(2*np.pi*fk*1.0011*t)*(k**-1.6)*np.exp(-t*(.6+.40*k)*(f/260)**.45)*(v**(.18*k))
    x*=1-np.exp(-t/.004); h=filt(rng.normal(size=len(t))*np.exp(-t/.012),900)*.12; fim=np.clip((d-t)/.4,0,1); return (x*.22+h)*fim*v
def cordas(ms,d,v,at=1.2):
    t=np.arange(int((d+1.6)*SR))/SR; o=np.zeros((len(t),2)); env=np.clip(t/at,0,1)**1.5*np.clip((d+1.6-t)/1.6,0,1)**1.5
    for m in ms:
        for j in range(5):
            f=hz(m)*(1+rng.normal()*.0022); vib=.0028*np.sin(2*np.pi*(4.8+rng.random()*.7)*t+rng.random()*6)*np.clip(t/1.5,0,1); ph=2*np.pi*np.cumsum(f*(1+vib))/SR+rng.random()*6; x=sum(np.sin(k*ph)/k**1.35 for k in range(1,9) if k*f<7000); p=(j-2)/2.6; o[:,0]+=x*(1-p)*.5; o[:,1]+=x*(1+p)*.5
    return filt(o,2600)*env[:,None]*v*.045
L=int(2.6*SR); ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR/.62)[:,None]; ir=filt(filt(ir,4200),180,'high'); ir[:int(.018*SR)]=0; ir/=np.sqrt((ir**2).sum(0))
def rev(x,g): return x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
T=np.arange(N)/SR; ini={n:a for n,a,_ in CENAS}; fim={n:b for n,_,b in CENAS}
def jan(a,b,fi=.3,fo=.3): return np.clip((T-a+fi/2)/fi,0,1)*np.clip((b+fo/2-T)/fo,0,1)
ru=lambda:np.stack([rng.normal(size=N) for _ in(0,1)],1); tn=lambda d:np.arange(int(d*SR))/SR
# ---------- trilha: pizzicato e marimba, humor carinhoso; para no p8 e volta no p9 ----------
MUS=np.zeros((N+SR*4,2))
def pizz(m,v):
    t=tn(.5); f=hz(m); x=sum(np.sin(2*np.pi*f*k*t+rng.random())*k**-1.4*np.exp(-t*(7+4*k)) for k in range(1,9) if f*k<9000); return x*(1-np.exp(-t/.003))*v*.5
def marimba(m,v):
    t=tn(1.1); f=hz(m); return (np.sin(2*np.pi*f*t)*np.exp(-t/.28)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t/.06)+.1*np.sin(2*np.pi*f*9.2*t)*np.exp(-t/.02))*(1-np.exp(-t/.002))*v*.35
BT=60/104; AC=[(48,[64,67,72]),(45,[64,69,72]),(41,[65,69,72]),(43,[65,67,71])]
MEL=[[76,None,79,76,None,72,74,None],[76,None,72,None,69,None,None,None],[77,None,81,77,None,74,72,None],[74,None,71,None,67,None,71,74]]
def compassos(t0,t1,melodia=True):
    k=0
    while t0+k*BT*.5<t1-.1:
        t=t0+k*BT*.5; c=(k//8)%4; bx,ac=AC[c]; j=k%8
        if j in(0,4): poe(MUS,pizz(bx+(7 if j==4 else 0),.9),t,1.,-.15)
        if j in(2,6): [poe(MUS,pizz(m,.34),t+.012*i,1.,.3) for i,m in enumerate(ac)]
        if melodia and MEL[c][j]: poe(MUS,marimba(MEL[c][j],.55),t+rng.normal()*.005,1.,.1)
        k+=1
compassos(.3,ini['p8']-.05)
compassos(ini['p9x']+.15,DUR-1.6)
for i,m in enumerate((60,64,67,72,76)): poe(MUS,marimba(m,.6),DUR-1.55+i*.07,1.,(i-2)*.15)
MUS=rev(MUS,.22)[:N]; MUS*=(1-jan(ini['p8']+.05,ini['p9x']+.05,.1,.1))[:,None]; MUS/=np.abs(MUS).max()
# ---------- ambiente ----------
AMB=np.zeros((N,2)); br=filt(filt(ru(),600),90,'high'); br/=br.std(); AMB+=br*.006
gr=np.zeros((N,2))
for f,per,p,ds in ((4150,.62,-.6,.0),(4480,.71,.5,.2),(3900,.93,.1,.4)):
    e=np.zeros(N)
    for k in np.arange(ds,DUR,per):
        for j in range(3): i=int((k+j*.052)*SR); n=int(.034*SR); w=np.hanning(n)[:max(0,min(n,N-i))]; e[i:i+len(w)]+=w
    x=np.sin(2*np.pi*f*T)*e; gr[:,0]+=x*(1-p)/2; gr[:,1]+=x*(1+p)/2
AMB+=gr*(.040*jan(0,fim['p2'])+.045*jan(ini['p5'],fim['p8'])+.035*jan(ini['p9x'],DUR))[:,None]
for t0 in (ini['p3']+.1,ini['p3']+1.9,ini['p3']+3.0):
    for k in range(3): t=tn(.09); poe(AMB,np.sin(2*np.pi*(3000*t+7000*t*t*(1 if k%2 else -1)*.6))*np.hanning(len(t)),t0+k*.13,.022,rng.uniform(-.7,.7))
def passo(t,g,p):
    n=int(.22*SR); x=np.arange(n)/SR; r=rng.normal(size=n); s=filt(filt(r*np.exp(-x/.045)*np.clip(x/.012,0,1),2600),350,'high')*.8+filt(r*np.exp(-x/.010),900)*2.2; poe(AMB,s/np.abs(s).max(),t,g,p); y=filt(rng.normal(size=n)*np.exp(-x/.006),3800); poe(AMB,y/np.abs(y).max(),t+.135,g*.75,p)
def batida(t,g,p): n=int(.16*SR); x=np.arange(n)/SR; s=np.sin(2*np.pi*(105*x-120*x*x))*np.exp(-x/.035)+filt(rng.normal(size=n)*np.exp(-x/.015),700)*1.0; poe(AMB,s,t,g,p)
def tec(t,on,g=1.):
    x=tn(.16); c=filt(rng.normal(size=len(x))*np.exp(-x/.0028),1500,'high')*1.3+np.sin(2*np.pi*(2350 if on else 1750)*x)*np.exp(-x/.008)*.8+np.sin(2*np.pi*(190 if on else 150)*x)*np.exp(-x/.022)*.9
    y=filt(rng.normal(size=len(x))*np.exp(-x/.0018),900,'high')*.5; c[int(.022*SR):]+=y[:-int(.022*SR)]; poe(AMB,c/np.abs(c).max(),t,.34*g,-.25)
for n,L_ in LUZ.items():
    for k,(t,on) in enumerate(L_):
        if k==0: continue
        tec(ini[n]+t,on,dict(p5=.8).get(n,1.))
        if n in('p1','p6'): batida(ini[n]+t-.012,.10,-.3)
def sopro(t,d,g):
    x=tn(d); y=filt(filt(rng.normal(size=len(x)),2600),500,'high')*np.sin(np.pi*x/d)**2*(1+.8*np.sin(2*np.pi*19*x)); y/=np.abs(y).max()
    for k in range(8): a,b=int(k*len(y)/8),int((k+1)*len(y)/8); poe(AMB,y[a:b],t+a/SR,g,.7-k*.2)
a,b=CHINELO; sopro(a-.05,b-a+.1,.16); passo(b+.12,.14,-.8)                       # chinelo passa e cai longe
for i,t in enumerate((.25,.72)): passo(ini['p5']+t,.20+.05*i,-.35)
for t in (3.1,3.5,3.9): passo(ini['p5']+t,.24,-.2)
def pedra(t,g,f):
    x=tn(.09); y=(np.sin(2*np.pi*f*x)+.6*np.sin(2*np.pi*f*1.63*x))*np.exp(-x/.012)+filt(rng.normal(size=len(x))*np.exp(-x/.005),2000,'high'); poe(FUNDO,y/np.abs(y).max(),t,g,.35)
FUNDO=np.zeros((N,2))
for t,g,f in ((1.55,.20,2100),(1.82,.13,1600),(2.02,.09,1350),(2.55,.05,800),(2.66,.035,700)): pedra(ini['p5']+t,g,f)
AMB+=rev(FUNDO,.9)
for t in (.1,.55): passo(ini['p6']+t,.22,.45)
for k in range(9): x=tn(.11); poe(AMB,filt(filt(rng.normal(size=len(x)),3500),800,'high')*np.hanning(len(x)),ini['p6']+.85+k*.33,.05,.15)   # coca a orelha
x=tn(.07); poe(AMB,(np.sin(2*np.pi*(520*x-2500*x*x))+rng.normal(size=len(x))*.4)*np.exp(-x/.015),ini['p3']+1.1,.14,0)                      # tampa abre
for k in range(8): x=tn(.13); y=filt(rng.normal(size=len(x)),2500,'high')*np.hanning(len(x))*(.5+.5*np.sign(np.sin(2*np.pi*95*x))); poe(AMB,y/np.abs(y).max(),ini['p4']+.55+k*.34,.035,.2)   # pente
x=tn(.12); poe(AMB,filt(rng.normal(size=len(x))*np.exp(-x/.03),1800),ini['p7']+.45,.08,-.3)                                                  # pote no portao
for k in range(1,11): batida(ini['p9x']+.175+(k-1)*.7,.17 if k<9 else .10,.3)                                                                 # tum, tum, tum
for k in range(5): passo(ini['p9x']+.45+k*.55,.075,-.65)
AMB=rev(AMB,.08)
# ---------- voz ----------
VOZ=np.zeros((N,2)); gate=np.zeros(N)
for n,(t,_) in FALAS.items():
    sr,x=wavfile.read(f'{sys.argv[1]}/{n}.wav'); x=x/32768.; x=resample_poly(x,SR,sr); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); x=filt(x,75,'high')
    x=x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.13; x=np.tanh(x*1.4)/1.4; b=np.zeros((len(x)+SR,2)); b[:len(x)]=x[:,None]
    if n=='1': b=rev(filt(filt(b,1300,'low',3),140,'high'),.20)*1.25                      # de dentro de casa, abafada
    if n=='7':                                                                           # na rua: eco curto
        b=filt(b,200,'high'); e=b.copy()
        for d,g in ((.085,.24),(.17,.11)): k=int(d*SR); e[k:]+=filt(b,3000)[:-k]*g
        b=rev(e,.08)
    i=int(t*SR); m=min(len(b),N-i); VOZ[i:i+m]+=b[:m]; gate[max(0,i-int(.18*SR)):i+len(x)+int(.15*SR)]=1
VOZ=rev(VOZ,.03); k=int(.22*SR); w=np.hanning(k); w/=w.sum(); du=fftconvolve(gate,w,'same').clip(0,1)
mix=VOZ+MUS*(.20*(1-.5*du))[:,None]+AMB*(1-.3*du)[:,None]
mix*=(np.clip(T/.1,0,1)*np.clip((DUR-T)/.7,0,1))[:,None]; mix=np.tanh(mix*1.15)/1.15; print('pico',np.abs(mix).max()); wavfile.write(sys.argv[2],SR,(mix*.9/np.abs(mix).max()).astype(np.float32))

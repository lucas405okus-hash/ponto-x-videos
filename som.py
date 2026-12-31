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
MUS=np.zeros((N+SR*4,2)); 
AC=[(0,'D',[50,57,62,66,69,76]),(3.7,'Bm',[47,54,62,66,69,74]),(7.4,'G',[43,55,59,62,66,74]),(11.1,'D/F#',[42,57,62,66,69,73]),(CENAS[3][1],'Em',[40,55,59,62,67,74]),(CENAS[4][1],'Bm',[47,54,59,62,66,73])]
esc=lambda t0,t1,ns,pas,v:[(t0+i*pas,ns[p%len(ns)]) for i,p in enumerate([1,3,4,5,4,3,2,4]*8) if t0+i*pas<t1-.05]
fimac=[a[0] for a in AC[1:]]+[CENAS[5][1]]
for (t,n,ns),e in zip(AC,fimac):
    poe(MUS,piano(ns[0],5,.55),t,.9,-.2)
    for tt,m in esc(t+.0,e,ns,.462,.4): poe(MUS,piano(m,3.4,.36+.10*rng.random()),tt+rng.normal()*.006,.8,(m-62)/40)
    if t>3: i=int(t*SR); x=cordas([ns[0]+12,ns[2],ns[3]],e-t,.55); MUS[i:i+len(x)]+=x[:len(MUS)-i]
for t,m,v in ((1.8,78,.42),(2.7,76,.38),(5.2,74,.42),(8.5,71,.4),(9.4,74,.42),(12.5,73,.4),(13.4,69,.4),(CENAS[3][1]+1.6,71,.35),(CENAS[4][1]+1.7,73,.33)): poe(MUS,piano(m,4,v),t,1.,.25)
# cena 6: quase silencio, uma nota; sobe
t6,t7,t8,t9=[CENAS[i][1] for i in (5,6,7,8)]
for t,m,v in ((t6+.1,69,.40),(t6+1.55,74,.42),(t6+2.5,76,.46),(t6+3.4,78,.5),(t6+4.1,81,.5)): poe(MUS,piano(m,4.5,v),t,1.,.1)
def cam(ns,t,e,v,at=1.): i=int(t*SR); x=cordas(ns,e-t,v,at); x=x[:len(MUS)-i]; MUS[i:i+len(x)]+=x
cam([57,62,64],t6+1.4,t7,.45,2.4); 
OP=[(t7,[43,55,59,62,67,74],t7+1.8),(t7+1.8,[45,57,61,64,69,76],t8),(t8,[38,57,62,66,69,78],t8+2.7),(t8+2.7,[43,59,62,67,71,78],t8+4.8),(t8+4.8,[45,57,61,64,69,73],t9),(t9,[38,57,62,66,69,74],DUR)]
for t,ns,e in OP:
    q=1. if t>=t8-.01 else .75; poe(MUS,piano(ns[0],5.5,.7*q+.05),t,1.,-.2); poe(MUS,piano(ns[0]+12,5,.5*q),t,.8,-.1)
    if t<t9:
        for tt,m in esc(t,e,ns,.231*(1 if t>=t8-.01 else 2),.4): poe(MUS,piano(m,3,.36*q+.12*rng.random()),tt,.72,(m-62)/40)
    else: [poe(MUS,piano(m,5,.46),t+.05*k,1.,(m-62)/40) for k,m in enumerate(ns)]
    cam([ns[0]+12,ns[2],ns[3],ns[4]],t,e,.85 if t>=t8-.01 else .6,.7)
for t,m,v in ((t8+.05,78,.62),(t8+.95,81,.6),(t8+1.8,83,.55),(t8+2.7,81,.6),(t8+3.6,78,.55),(t8+4.8,76,.6),(t8+5.7,73,.5),(t9+.05,74,.62),(t9+1.1,81,.4)): poe(MUS,piano(m,4.5,v),t,1.1,.2); cam([m],t,t+1.1,.5,.25) if t>=t8 else 0
L=int(2.6*SR); ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR/.62)[:,None]; ir=filt(filt(ir,4200),180,'high'); ir[:int(.018*SR)]=0; ir/=np.sqrt((ir**2).sum(0))
def rev(x,g): return x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
MUS=rev(MUS,.42)[:N]; MUS/=np.abs(MUS).max()
# ---------- ambiente ----------
AMB=np.zeros((N,2)); T=np.arange(N)/SR
def jan(a,b,fi=.5,fo=.5): return np.clip((T-a+fi/2)/fi,0,1)*np.clip((b+fo/2-T)/fo,0,1)
ru=lambda:np.stack([rng.normal(size=N) for _ in(0,1)],1)
br=filt(filt(ru(),700),90,'high'); br/=br.std(); AMB+=br*(.010*(1+.5*np.sin(T*.7)))[:,None]
gr=np.zeros((N,2))
for f,per,p,ds in ((4150,.62,-.6,.0),(4480,.71,.5,.2),(3900,.93,.1,.4)):
    e=np.zeros(N); 
    for k in np.arange(ds,DUR,per): 
        for j in range(3): i=int((k+j*.052)*SR); n=int(.034*SR); w=np.hanning(n)[:max(0,min(n,N-i))]; e[i:i+len(w)]+=w
    x=np.sin(2*np.pi*f*T)*e; gr[:,0]+=x*(1-p)/2; gr[:,1]+=x*(1+p)/2
c=CENAS; AMB+=gr*(.055*jan(c[2][1],c[2][2])+.012*jan(0,c[1][2])+.012*jan(t6,DUR)+.02*jan(t9,DUR))[:,None]
ch=filt(filt(ru(),8500),900,'high'); ch/=ch.std(); gt=np.zeros((N,2))
for _ in range(900): i=rng.random()*3.9; f=rng.uniform(900,3200); n=int(.03*SR); t=np.arange(n)/SR; poe(gt,np.sin(2*np.pi*f*t*(1+2*t))*np.exp(-t/.006),c[3][1]-.2+i,rng.uniform(.1,.6)**2,rng.uniform(-.9,.9))
AMB+=(ch*.032+gt*.12)*jan(c[3][1]-.1,c[3][2]+.1,.7,.8)[:,None]
vt=ru(); a=filt(vt,420); a=filt(a,150,'high'); a/=a.std(); AMB+=a*(.050*(.6+.4*np.sin(T*1.9+1)+.2*np.sin(T*4.1))*jan(c[4][1],c[4][2],.8,.8))[:,None]
def ave(t0,g,p):
    for k in range(rng.integers(2,5)): n=int(.09*SR); t=np.arange(n)/SR; poe(AMB,np.sin(2*np.pi*(3000*t+rng.uniform(4000,12000)*t*t*(1 if k%2 else -1)*.6))*np.hanning(n),t0+k*.13,g,p)
for t0,g,p in ((c[4][1]+.6,.03,.6),(c[4][1]+2.6,.022,-.5),(t7+1.,.02,.5),(t8+2.9,.03,-.6),(t8+5.2,.025,.5),(t9+.7,.025,.3),(2.3,.018,-.5)): ave(t0,g,p)
def passo(t,g,p):
    n=int(.22*SR); x=np.arange(n)/SR; r=rng.normal(size=n); s=filt(filt(r*np.exp(-x/.045)*np.clip(x/.012,0,1),2600),350,'high')*.8+filt(r*np.exp(-x/.010),900)*2.2; poe(AMB,s/np.abs(s).max(),t,g,p); y=filt(rng.normal(size=n)*np.exp(-x/.006),3800); poe(AMB,y/np.abs(y).max(),t+.135,g*.75,p)
for i in range(4): passo(t6+.55+i*.62,.055+.022*i,.5-.1*i)
passo(t6+3.55,.13,.2); passo(t6+4.2,.15,.1); passo(t7+.15,.24,-.2); passo(t7+.80,.26,-.05)
def batida(t,g,p): n=int(.16*SR); x=np.arange(n)/SR; s=np.sin(2*np.pi*(105*x-120*x*x))*np.exp(-x/.035)+filt(rng.normal(size=n)*np.exp(-x/.015),700)*1.0; poe(AMB,s,t,g,p)
for t in np.arange(t7+1.3,c[6][2],.25): batida(t,.05,.35)
for t in np.arange(t8+.3,c[7][2]-.4,.27): batida(t,.05*(1 if t<t8+3 else .75),.3)
for k in range(9):
    n=int(.5*SR); x=np.arange(n)/SR; f=rng.uniform(4200,7800); poe(AMB,(np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*1.47*x))*np.exp(-x/.07),t8+2.75+k*.055+rng.random()*.05,.016,-.3)
AMB=rev(AMB,.10)
# ---------- voz ----------
VOZ=np.zeros((N,2)); gate=np.zeros(N)
for n,(t,_) in FALAS.items():
    sr,x=wavfile.read(f'{sys.argv[1]}/{n}.wav'); x=x/32768.; x=resample_poly(x,SR,sr); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); x=filt(x,75,'high'); x=x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.13; x=np.tanh(x*1.4)/1.4; poe(VOZ,x,t,1/1.0,0); i=int(t*SR); gate[max(0,i-int(.18*SR)):i+len(x)+int(.15*SR)]=1
VOZ=rev(VOZ,.045); k=int(.22*SR); w=np.hanning(k); w/=w.sum(); du=fftconvolve(gate,w,'same').clip(0,1)
sobe=np.interp(T,[0,t6-.1,t6+.3,t7,t8,t8+.3,DUR],[.8,.8,.62,.8,1,1.12,1.12])
mix=VOZ+MUS*(.34*sobe*(1-.52*du))[:,None]+AMB*(1-.35*du)[:,None]
mix*=(np.clip(T/.35,0,1)*np.clip((DUR-T)/1.1,0,1))[:,None]; mix=np.tanh(mix*1.15)/1.15; print('pico',np.abs(mix).max(),'saltos',int((np.abs(np.diff(mix[:,0]))>.35).sum())); wavfile.write(sys.argv[2],SR,(mix*.9/np.abs(mix).max()).astype(np.float32))

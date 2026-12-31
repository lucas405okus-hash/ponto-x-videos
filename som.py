# Samba de boteco por sintese, ambiente de bar, efeitos e voz. uso: som.py pasta_voz saida.wav
import numpy as np,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from roteiro import *
SR=48000; N=int(DUR*SR); rng=np.random.default_rng(11); T=np.arange(N)/SR
def filt(x,f,t='low',o=2): return sosfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0)
def poe(B,x,t,g=1.,pan=0.):
    i=max(0,int(t*SR))
    if i<len(B): x=x[:len(B)-i]; a=(pan+1)*np.pi/4; B[i:i+len(x),0]+=x*g*np.cos(a)*1.414; B[i:i+len(x),1]+=x*g*np.sin(a)*1.414
hz=lambda m:440*2**((m-69)/12); tt=lambda d:np.arange(int(d*SR))/SR; ru=lambda d:rng.normal(size=int(d*SR))
def corda(m,d=.5,br=1.):   # cavaquinho / violao
    t=tt(d); f=hz(m); x=sum(np.sin(2*np.pi*f*k*t+rng.random()*6)*k**-(1.6-.5*br)*np.exp(-t*(3+2.2*k)) for k in range(1,12) if f*k<9000); return x*np.clip(t/.002,0,1)*np.clip((d-t)/.05,0,1)
def surdo(ab): t=tt(.45); return np.sin(2*np.pi*(78*t+12*(1-np.exp(-t*30))/30*6))*np.exp(-t/(.17 if ab else .05))
def chia(d,dec,a,b): t=tt(d); return filt(ru(d),[a,b],'bandpass')*np.exp(-t/dec)*np.clip(t/.002,0,1)
def tamb(): t=tt(.07); return (np.sin(2*np.pi*720*t)+.6*chia(.07,.01,2000,7000))*np.exp(-t/.015)
# ---------- musica: 2/4 a 96 bpm ----------
MUS=np.zeros((N,2)); B=60/96; S=B/4
AC=[(48,[64,67,72,76]),(45,[61,67,69,76]),(50,[62,65,69,74]),(43,[62,65,71,74])]
cala=[(QUEDA-.05,8.9),(VIRA[0]-.5,29.7)]      # a musica para na queda e antes da delacao
for c in range(int(DUR/(2*B))+1):
    t0=c*2*B; baixo,ac=AC[c%4]
    for i in range(8):
        t=t0+i*S
        if any(a<t<b for a,b in cala) or t>DUR-.6: continue
        poe(MUS,chia(.09,.025 if i%4!=3 else .05,6000,11000),t+(.012 if i%2 else 0),.10*(1.5 if i%4 in(0,3) else .8),.35)          # pandeiro
        if i in(0,3,4,6,7) if c%2==0 else i in(1,3,4,6): 
            for k,m in enumerate(ac): poe(MUS,corda(m,.30,1.1),t+k*.008+rng.normal()*.003,.055,-.35)
        if i in(0,4): poe(MUS,surdo(i==4),t,.34 if i==4 else .18)
        if i in(0,3,4): poe(MUS,corda(baixo+(7 if i==4 else 0),.45,.4),t,.26 if i!=3 else .16,-.05)
        if i in(2,5,6) and c%2: poe(MUS,tamb(),t,.05,-.5)
fim=29.7
for k,(t,ms) in enumerate(((fim,[48,60,64,67,72,76]),(DUR-1.1,[48,64,72,79]))):
    for j,m in enumerate(ms): poe(MUS,corda(m,1.4,1.1),t+j*.025,.12,(j-3)/6)
# ---------- ambiente ----------
AMB=np.zeros((N,2))
for p,f in ((-.6,(180,600)),(.6,(260,900)),(.1,(400,1300))):   # conversa ao fundo, sem palavras
    x=filt(rng.normal(size=N),f,'bandpass'); e=np.abs(filt(rng.normal(size=N),3.5)); e/=e.std()*2; poe(AMB,x*e/x.std(),0,.0065,p)
poe(AMB,filt(rng.normal(size=N),120),0,.02)
def copo(t,g,p):
    x=tt(.5); f=rng.uniform(2100,3200); poe(AMB,(np.sin(2*np.pi*f*x)+.6*np.sin(2*np.pi*f*1.58*x)+.3*np.sin(2*np.pi*f*2.31*x))*np.exp(-x/.09),t,g,p)
for t,g,p in ((.15,.04,.6),(3.55,.05,-.5),(7.0,.022,.7),(11.5,.04,.5),(16.2,.03,-.6),(19.9,.05,.4),(24.3,.025,-.4),(29.5,.035,.6),(32.3,.03,-.5)): copo(t,g,p); copo(t+.045,g*.5,p)
def asas(t,n,g):
    for i in range(n): x=tt(.11); poe(AMB,filt(ru(.11),[250,2600],'bandpass')*np.sin(np.pi*x/.11)**2,t+i*.095+rng.random()*.015,g*(1-.05*i),rng.uniform(-.3,.3))
def grito(t,g,f0,d):   # guincho de papagaio
    x=tt(d); f=f0*(1+.35*np.sin(np.pi*x/d)); ph=2*np.pi*np.cumsum(f)/SR; poe(AMB,sum(np.sin(k*ph)/k for k in (1,2,3,4))*(1+.6*np.sin(2*np.pi*75*x))*np.sin(np.pi*x/d)**.6,t,g,0)
x=tt(.3); poe(AMB,filt(ru(.3),[500,4000],'bandpass')*(x/.3)**2,QUEDA-.3,.09)     # escorregao
grito(QUEDA-.12,.09,950,.28); asas(QUEDA,9,.20)
x=tt(.4); poe(AMB,np.sin(2*np.pi*(95*x-60*x*x))*np.exp(-x/.09)+filt(ru(.4),600)*np.exp(-x/.03),QUEDA+.75,.42); copo(QUEDA+.82,.09,.2); copo(QUEDA+.9,.06,-.2)
for i,m in enumerate((74,71,67)): poe(AMB,corda(m,.3),QUEDA+i*.09+.02,.07)
asas(11.45,3,.10)
x=tt(.25); poe(AMB,filt(ru(.25),[700,3000],'bandpass')*np.sin(np.pi*x/.25)**2,MAO,.07,.6); poe(AMB,corda(88,.9,1.3),MAO+.5,.10,.4); poe(AMB,corda(95,.9,1.3),MAO+.58,.07,.4)
asas(VIRA[0],2,.07); asas(VIRA[1]-.05,2,.06)
for i in range(5): poe(AMB,chia(.08,.03,2500,8000),VIRA[0]+.25+i*.1,.05,-.7)   # planta mexendo
poe(AMB,corda(36,.9,.3),VIRA[0],.22); poe(AMB,surdo(True),26.45,.3)
grito(32.45,.045,1100,.16); grito(32.68,.04,1250,.2)
L=int(.5*SR); ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR/.11)[:,None]; ir=filt(filt(ir,4500),250,'high'); ir/=np.sqrt((ir**2).sum(0))
rev=lambda x,g: x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
MUS=rev(MUS,.25); AMB=rev(AMB,.2)
# ---------- voz ----------
VOZ_=np.zeros((N,2)); gate=np.zeros(N)
for n,(t,_) in FALAS.items():
    sr,x=voz(sys.argv[1],n); x=resample_poly(x,SR,sr); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); x=filt(x,100,'high'); x=x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.14; x=np.tanh(x*1.5)/1.5
    poe(VOZ_,x,t,.8 if n=='3' else 1.); gate[max(0,int((t-.15)*SR)):int(t*SR)+len(x)+int(.15*SR)]=1
VOZ_=rev(VOZ_,.05); w=np.hanning(int(.2*SR)); du=fftconvolve(gate,w/w.sum(),'same').clip(0,1)
mix=VOZ_+MUS*(.62*(1-.55*du))[:,None]+AMB*(1-.3*du)[:,None]
mix*=(np.clip(T/.1,0,1)*np.clip((DUR-T)/.5,0,1))[:,None]; mix=np.tanh(mix*1.1)/1.1
wavfile.write(sys.argv[2],SR,(mix*.9/np.abs(mix).max()).astype(np.float32))

# Mao da Dona Cida (SDF) pousada na cabeca do Zeca, no espaco da cabeca
import numpy as np
from zeca import *
def grad(P,e=.01):
    s=cranio(lado(P)); return s,nrm(np.stack([cranio(lado(P+V(*(e*(k==j) for k in range(3)))))-s for j in range(3)],-1))
def assenta(P,alt):
    P=np.array(P,F)
    for _ in range(25): s,g=grad(P); P=P-g*(s-alt)[:,None]
    return P
def mao():
    pun=V(-.98,.62,1.28); dire=nrm(V(.74,-.62,-.10)); late=nrm(np.cross(V(0,0,1),dire)); late=late if late[0]<0 else -late
    base=pun+dire*.90; Ds=[]
    for k,(o,l,r,ab) in enumerate(((-.31,.70,.088,-.13),(-.10,.80,.092,-.02),(.115,.74,.088,.07),(.315,.58,.077,.17))):
        a=base+late*o+dire*(.05-.55*o*o); d=nrm(dire+late*ab); t=np.array([0,.50,.80,1.])[:,None]; Ds.append((assenta(a+d*t*l,np.array([.22,.215,.16,.125])),r))
    a=pun+dire*.30-late*.30; P=np.stack([a,a+dire*.32-late*.22,a+dire*.62-late*.30]); P[1:]=assenta(P[1:],np.array([.20,.13])); Ds.append((P,.105))
    nos=[D_[0][0] for D_ in Ds[:4]]
    def f(p):
        h=cap(p,pun-late*.16,nos[0],.155,.115)
        for k in range(1,4): h=smin(h,cap(p,pun+late*(-.16+.105*k)+V(0,0,-.02),nos[k],.155,.115),.16)
        h=smin(h,cap(p,pun-dire*1.3+V(0,0,.05),pun,.235,.190),.18)
        for k in range(4): h=smin(h,np.linalg.norm(p-nos[k]-V(0,0,.012),axis=-1)-.105,.07)
        for k,(P,r) in enumerate(Ds):
            g=None
            for j in range(len(P)-1):
                c=cap(p,P[j],P[j+1],r*(1-.09*j),r*(1-.09*(j+1))); g=c if g is None else smin(g,c,.035)
                if j: g=smin(g,np.linalg.norm(p-P[j],axis=-1)-r*(1.10-.07*j),.03)
            h=smin(h,g,.075 if k<4 else .14)
        for k in range(3): m=(nos[k]+nos[k+1])/2; h=smin(h,cap(p,pun+late*(-.12+.10*k)+V(0,0,.145),m+V(0,0,.085)-dire*.12,.018,.014),.05)
        fr=.010*np.sin((p@dire)*46+3*r1(p))*np.exp(-(np.min([np.linalg.norm(p-P[j],axis=-1) for P,_ in Ds for j in (1,2) if j<len(P)],0)/.075)**2)
        return h+fr+.006*r3(p*1.3)
    U_=[]
    for P,r in Ds:
        t=nrm(P[-1]-P[-2]); g=grad(P[-1:],.02)[1][0]; g=nrm(g-t*(g@t)); U_.append((P[-1]+t*r*.2,t,np.cross(t,g),g,r*(1-.09*(len(P)-1))))
    return f,U_,pun,dire,late
def malha_mao():
    f,U_,pun,dire,late=mao(); v,t,n=malha(f,(-2.35,-1.25,.2),(.75,1.75,1.75),.014)
    c=np.tile(V(.46,.225,.135),(len(v),1)); c=mix(c,V(.36,.13,.075),np.clip(.35+.35*r2(v),0,1)); c=mix(c,V(.27,.115,.06),.75*ss(1.25,1.9,np.abs(r3(v*.9))))
    Q=[];I=[]
    for o,T,b,g,r in U_:
        a=np.linspace(-1,1,15); X,Y=np.meshgrid(a,a,indexing='ij'); k=1/np.maximum(1,(np.abs(X)**2.6+np.abs(Y)**2.6)**(1/2.6)); X,Y=X*k,Y*k
        P=o+T*(Y[...,None]*r*.80)+b*(X[...,None]*r*.70)+g*((r*(.97-.38*X**2-.16*Y**2))[...,None]); J=np.arange(225).reshape(15,15)+len(Q)*225; Q.append(P.reshape(-1,3)); I.append(np.stack([J[:-1,:-1],J[1:,:-1],J[1:,1:],J[:-1,1:]],-1).reshape(-1,4))
    a=np.linspace(0,2*np.pi,48,endpoint=False); s=np.linspace(0,1,26); C=pun-dire*(.36+1.6*s)[:,None]+V(0,0,.03); rr=(.238+.03*ss(0,.06,s)+.10*s+.012*np.sin(s*60))[:,None]; u=nrm(np.cross(dire,V(0,0,1))); w=np.cross(u,dire)
    M=C[:,None]+(u*np.cos(a)[None,:,None]+w*np.sin(a)[None,:,None])*(rr*(1+.05*np.sin(3*a+s[:,None]*9)))[...,None]; J=np.arange(26*48).reshape(26,48); mq=np.stack([J[:-1],J[1:],np.roll(J,-1,1)[1:],np.roll(J,-1,1)[:-1]],-1).reshape(-1,4)
    return v,t,c.astype(F),np.concatenate(Q).astype(F),np.concatenate(I).astype(np.int32),M.reshape(-1,3).astype(F),mq.astype(np.int32),f

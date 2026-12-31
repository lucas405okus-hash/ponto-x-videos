# Movimento do Zeca (so numpy): piscar, orelhas, sobrancelha. Pesos vem prontos da raiz de cada fio.
import numpy as np
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def gira(V,k,a): # Rodrigues, V (...,3), a (...)
    c=np.cos(a)[...,None]; s=np.sin(a)[...,None]; return V*c+np.cross(np.broadcast_to(k,V.shape),V)*s+k*(V@k)[...,None]*(1-c)
class Mov:
    def __init__(m,D,P,pref):
        m.EC,m.EA,m.EU,m.EV,m.ER=[np.asarray(D[k],float) for k in('EC','EA','EU','EV','ER')]
        P=np.asarray(P,float); m.sg=np.where(P[:,0]>=0,1.,-1.); q=P.copy(); q[:,0]=abs(q[:,0]); d=q-m.EC; r=np.linalg.norm(d,axis=1)
        u,v,w=d@m.EU,d@m.EV,d@m.EA; m.th=np.arctan2(v,w); m.we=ss(1.95*m.ER,1.35*m.ER,r)*(w>-.05)
        uu=u*m.ER/np.maximum(r,1e-6)*1.0; u2=np.clip(1-(uu/.262)**2,0,1); base=-.17*uu-.015
        rw=np.sqrt(np.clip(m.ER**2-uu**2,.01,None)); an=lambda v:np.arcsin(np.clip(v/rw,-.95,.95))
        m.tu=an(base+.172*u2**.6*(1-.75*uu)); m.tl=an(base-.160*u2**.7)
        m.wo=np.asarray(D[pref+'o'],float); m.lo=np.asarray(D[pref+'l'],float)
        x=q[:,0]; m.wb=np.exp(-((x-.20)/.24)**2-((q[:,2]-.56)/.20)**2)*ss(-.2,-.5,q[:,1])
    def __call__(m,X,pisca,oe,od,sob):
        """X (N,3) ou (N,K,3); oe/od = angulo (rad) das orelhas; sob = subida da sobrancelha"""
        s3=X.ndim==3; f=(lambda a:a[:,None]) if s3 else (lambda a:a)
        Y=np.array(X,float); sg=f(m.sg); Y[...,0]*=sg
        if pisca>0:
            TM,TB=1.45,-1.35; tc=m.tu+(m.tl+.10-m.tu)*pisca; tl=m.tl+.06*pisca; t=m.th
            n=np.where(t>=m.tu,TM-(TM-t)*(TM-tc)/(TM-m.tu),np.where(t<=m.tl,TB+(t-TB)*(tl-TB)/(m.tl-TB),tl+(t-m.tl)*(tc-tl)/np.maximum(m.tu-m.tl,.02)))
            n=np.where((t>TM)|(t<TB),t,n); a=-(n-t)*m.we; Y=m.EC+gira(Y-m.EC,m.EU,f(a)*np.ones(Y.shape[:-1])*m_sinal(m))
        Y[...,2]+=f(m.wb)*sob; Y[...,0]-=f(m.wb)*sob*.25; Y[...,0]*=sg
        for s,ang in((1,oe),(-1,od)):
            i=(m.lo==s)&(m.wo>0)
            if ang and i.any():
                b=np.array([.60*s,.12,.50]); k=np.array([.94,.30*s,.0]); k/=np.linalg.norm(k); w=m.wo[i]*ang; Z=Y[i]-b; Y[i]=b+gira(Z,k,(w[:,None] if s3 else w)*np.ones(Z.shape[:-1]))
        return Y
def m_sinal(m): # sentido: girar em torno de EU por +a leva EA para EV ou -EV?
    return -1. if np.cross(m.EU,m.EA)@m.EV>0 else 1.
def pose(f): # 72 quadros, 24 qps
    t=f/24.; b=lambda c,l:np.clip(1-abs(t-c)/l,0,1)
    p=max(ss(0,1,b(.55,.17)),ss(0,1,b(2.35,.15))); lev=ss(.9,1.25,t)-.35*ss(1.35,1.7,t)
    inc=ss(1.0,1.75,t); osc=np.sin(t*2.1)
    return dict(pisca=p,oe=-.42*lev,od=-.30*lev,sob=.055*ss(1.0,1.5,t)-.02*p,rot=(2.5-3.5*inc+.5*osc,9+-15*inc,10-3*inc+.6*osc))

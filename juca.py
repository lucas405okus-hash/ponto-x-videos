# Louro Juca e o boteco: so geometria, em numpy. 1 = 10 cm, ave de frente para -Y, poleiro no eixo X.
# Saida: npz com pecas "nome|material" -> v, f, c (cor por vertice), u (uv)
import numpy as np, sys
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates, gaussian_filter
from skimage.measure import marching_cubes
rng=np.random.default_rng(11); PI=np.pi
V=lambda *a: np.array(a,float)
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def smin(a,b,k): h=np.clip(k-np.abs(a-b),0,None)/k; return np.minimum(a,b)-h*h*k*.25
def ell(p,c,r): q=p-c; r=V(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(p,a,b,ra,rb): d=b-a; q=p-a; h=np.clip(q@d/(d@d),0,1); return np.linalg.norm(q-h[...,None]*d,axis=-1)-(ra+(rb-ra)*h)
def rot(yaw=0,pitch=0,roll=0):
    a,b,c=np.radians([yaw,pitch,roll]); Z=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); X=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]); Y=np.array([[np.cos(c),0,np.sin(c)],[0,1,0],[-np.sin(c),0,np.cos(c)]]); return Z@X@Y
M={}
def peca(n,v,f,c=(1,1,1),u=None):
    v=np.asarray(v,np.float32).reshape(-1,3); c=np.broadcast_to(np.asarray(c,np.float32),v.shape)
    M.setdefault(n,[]).append((v,np.asarray(f,np.int32),c,np.zeros((len(v),2),np.float32) if u is None else np.asarray(u,np.float32).reshape(-1,2)))
def grade(n,m,fecha=False):
    I=np.arange(n*m).reshape(n,m); J=np.roll(I,-1,1) if fecha else I[:,1:]; I0=I if fecha else I[:,:-1]
    return np.stack([I0[:-1],J[:-1],J[1:],I0[1:]],-1).reshape(-1,4)
def spl(P,t):
    P=np.array(P,float); n=len(P)-1; x=np.clip(t*n,0,n-1e-6); i=x.astype(int); f=(x-i)[:,None]; g=lambda j:P[np.clip(j,0,n)]
    a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
def tubo(n,pts,r,c=(1,1,1),m=12,k=30,pontas=True):
    P=spl(pts,np.linspace(0,1,k)); r=np.interp(np.linspace(0,1,k),np.linspace(0,1,len(np.atleast_1d(r))),np.atleast_1d(r))
    if pontas: r=r.copy(); r[0]*=.05; r[-1]*=.05
    T=nrm(np.gradient(P,axis=0)); up=np.where(np.abs(T[:,2:])>.9,[[1,0,0]],[[0,0,1]]); N=nrm(np.cross(T,up)); B=np.cross(T,N); a=np.linspace(0,2*PI,m,endpoint=False)
    v=P[:,None]+(N[:,None]*np.cos(a)[None,:,None]+B[:,None]*np.sin(a)[None,:,None])*r[:,None,None]
    peca(n,v,grade(k,m,True),c)
def torno(n,prof,pos,c=(1,1,1),m=48,faces=0,fz=(0,0)):
    pr=np.array(prof,float); a=np.linspace(0,2*PI,m,endpoint=False); r=pr[:,:1]*np.ones((1,m))
    if faces: k=(pr[:,1:]>fz[0])&(pr[:,1:]<fz[1]); r=r*(1-.07*k*(1-np.abs(np.cos(a*faces/2))**.3))
    v=np.stack([r*np.cos(a),r*np.sin(a),np.repeat(pr[:,1:],m,1)],-1)+pos; peca(n,v,grade(len(pr),m,True),c)
def bloco(n,c0,tam,cor=(1,1,1),R=None,r=.04):
    # caixa com cantos arredondados
    k=9; t=np.linspace(-1,1,k); U,W=np.meshgrid(t,t,indexing='ij'); h=V(*tam)/2
    for ax in range(3):
        for s in (-1,1):
            q=np.zeros((k,k,3)); q[...,ax]=s; q[...,(ax+1)%3]=U; q[...,(ax+2)%3]=W; q=q*h
            inn=np.clip(q,-(h-r),h-r); q=inn+nrm(q-inn)*r
            uv=np.stack([q[...,(ax+1)%3],q[...,(ax+2)%3]],-1)
            if R is not None: q=q@R.T
            peca(n,q+c0,grade(k,k) if s>0 else grade(k,k)[:,::-1],cor,uv)

# ===================== AVE =====================
H=V(0,-.28,3.12); RH=rot(17,6,13)          # cabeca virada e inclinada: cara de quem vai contar
W_=lambda q: H+np.asarray(q)@RH.T; L_=lambda p:(p-H)@RH
AZC=np.radians(40); CAMD=V(np.sin(AZC),-np.cos(AZC),0)
EYE={s:V(.535*s,-.50,.13) for s in (1,-1)}; ER=.228
def sdf(p):
    q=L_(p)
    h=ell(q,V(0,0,0),(.80,.84,.80))
    h=smin(h,ell(q,V(0,-.28,-.28),(.74,.62,.56)),.3)                       # bochechas
    for s in (1,-1): h=smin(h,cap(q,V(.22*s,-.70,.40),V(.66*s,-.36,.40),.14,.12),.18)
    b=ell(p,V(0,.10,1.38),(.93,.92,1.12)); b=smin(b,cap(p,V(0,.05,1.6),V(0,-.16,2.45),.82,.64),.35)
    for s in (1,-1): b=smin(b,ell((p-V(.76*s,.28,1.55))@rot(0,24,0),V(0,0,0),(.27,.60,1.02)),.10)
    h=smin(h,smin(b,cap(p,V(0,-.14,2.3),H+V(0,.05,-.25),.66,.60),.3),.35)
    for s in (1,-1): h=-smin(-h,np.linalg.norm(q-EYE[s],axis=-1)-ER*1.12,.07)
    return h
VOX=.032; LO=V(-1.6,-1.7,.0); HI=V(1.6,1.5,4.45)
ax=[np.arange(a,b,VOX) for a,b in zip(LO,HI)]
G=np.stack([sdf(np.stack(np.meshgrid(ax[0][i:i+1],ax[1],ax[2],indexing='ij'),-1)[0]) for i in range(len(ax[0]))])
GR=np.gradient(G,VOX)
def amostra(a,p): return map_coordinates(a,((p-LO)/VOX).T,order=1,mode='nearest')
def normal(p): return nrm(np.stack([amostra(g,p) for g in GR],-1))
bv,bt,_,_=marching_cubes(G,0.); bv=bv*VOX+LO; bt=bt[:,::-1]

# ---- cores (linear)
VERDE,VERDE2,VERDE_E=V(.030,.165,.018),V(.105,.30,.022),V(.008,.055,.012)
AMAR,AZUL,VERM,CINZA=V(.82,.50,.012),V(.018,.23,.36),V(.55,.018,.006),V(.34,.33,.27)
ruido3=gaussian_filter(np.random.default_rng(2).normal(size=(40,40,40)),1.2); ruido3/=ruido3.std()
def ruido(p,k): return map_coordinates(ruido3,((p*k*6)%40).T,order=1,mode='grid-wrap')
def mix(a,b,f): return a+(b-a)*np.asarray(f)[...,None]
def cor_ave(p):
    q=L_(p); n=len(p); r=ruido(p,1.6); r2=ruido(p,3.5)
    c=mix(VERDE,VERDE2,np.clip(.35+.3*r+.55*ss(-.1,-.8,p[:,1])*ss(2.7,1.4,p[:,2]),0,1))
    cab=ss(2.45,2.75,p[:,2])
    qa=np.stack([np.abs(q[:,0]),q[:,1],q[:,2]],-1)
    dy=np.minimum(np.linalg.norm((qa-V(.55,-.48,-.08))/V(.50,.55,.52),axis=1),np.linalg.norm((qa-V(.0,-.66,-.60))/V(.55,.45,.36),axis=1))
    dy=np.minimum(dy,np.linalg.norm((qa-V(0,-.42,.70))/V(.50,.46,.34),axis=1))
    c=mix(c,AMAR*(1+.12*r2[:,None]),cab*ss(1.16,.86,dy+.14*r2))
    da=np.linalg.norm((qa-V(0,-.84,.36))/V(.40,.40,.30),axis=1); c=mix(c,AZUL,cab*ss(1.15,.80,da+.14*r2))
    asa=ss(.72,.92,np.abs(p[:,0]))*ss(2.55,2.3,p[:,2])
    c=mix(c,VERDE*.8+VERDE_E*.2,asa*.6)
    om=np.linalg.norm((p*np.array([1,1,1])-np.stack([np.sign(p[:,0])*.93,np.full(n,-.02),np.full(n,2.05)],-1))/V(.34,.30,.24),axis=1)
    c=mix(c,VERM,ss(1.2,.8,om+.15*r2)); c=mix(c,AMAR,ss(.5,.2,np.abs(om-1.25))*.5*(p[:,2]>2.1))
    return c

# ---- pena: cartao curvo com borda irregular
NU,NV=10,7
def penas(nome,B,d,n,L,W,cor,lift,gruda=True,raque=1.,escuro=None):
    N=len(B); s=np.linspace(0,1,NU)[None,:,None]; a=np.linspace(-1,1,NV)[None,None,:]
    L=np.broadcast_to(L,N)[:,None,None]; W=np.broadcast_to(W,N)[:,None,None]; lift=np.broadcast_to(lift,N)[:,None,None]
    d=nrm(d-(d*n).sum(-1,keepdims=True)*n); lado=np.cross(n,d)
    se=s*(1-.20*a*a); hw=W/2*np.sqrt(np.clip(1-((se-.42)/.60)**2,0,1))
    jit=1+rng.normal(size=(N,NU,NV))*.13*(np.abs(a)>.9); tip=rng.normal(size=(N,1,NV))*.035*(s**6)
    x=se*L*(1+tip); y=a*hw*jit
    P=B[:,None,None]+d[:,None,None]*x[...,None]+lado[:,None,None]*y[...,None]
    h=.008+lift*x-.16*np.abs(y)*np.abs(a)+.018*np.exp(-(a/.25)**2)*(1-s)
    if gruda:
        Pf=P.reshape(-1,3); h=np.broadcast_to(h,x.shape).reshape(-1)
        for _ in range(2): Pf=Pf-normal(Pf)*(amostra(G,Pf)-h)[:,None]
        P=Pf.reshape(N,NU,NV,3)
    else: P=P+n[:,None,None]*(h-.008)[...,None]
    sh=(.62+.50*ss(0,.65,se))*np.ones((N,NU,NV))
    if escuro is not None: sh=sh*(1-np.broadcast_to(escuro,N)[:,None,None]*ss(.62,.93,s*(.8+.25*np.abs(a))))
    C=cor[:,None,None] if cor.ndim==2 else cor
    C=C*sh[...,None]*rng.uniform(.82,1.2,(N,1,1,1))
    u=np.stack([(x-np.abs(y)*.9)*raque*np.ones((N,NU,NV)),a*np.ones((N,NU,NV))],-1)
    F=(grade(NU,NV)[None]+np.arange(N)[:,None,None]*NU*NV).reshape(-1,4)
    peca(nome,P,F,C.reshape(-1,3),u)

def espalha(dist,peso=None):
    a,b,c=bv[bt[:,0]],bv[bt[:,1]],bv[bt[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1); dm=dist((a+b+c)/3); w=ar/dm**2
    N=int((ar/dm**2).sum()*1.5); i=rng.choice(len(bt),N,p=w/w.sum()); r=np.sqrt(rng.random(N))[:,None]; t=rng.random(N)[:,None]
    p=a[i]*(1-r)+b[i]*r*(1-t)+c[i]*r*t; d=dist(p); T=cKDTree(p); vivo=np.ones(N,bool); viz=T.query_ball_point(p,d*.72)
    for k in range(N):
        if vivo[k]: vivo[viz[k]]=False; vivo[k]=True
    return p[vivo]
def reg(p): return ss(2.35,2.85,p[:,2])          # 1 = cabeca
def fluxo(p):
    q=L_(p); dc=nrm(q-V(0,-1.25,.05)); dc[:,2]-=.25; dc=dc@RH.T
    db=np.tile(V(0,.30,-1),(len(p),1)); db[:,0]=-.12*np.sign(p[:,0]); k=reg(p)[:,None]
    return nrm(db*(1-k)+dc*k)
def longe_rosto(p,olho=1.50):
    q=L_(p); ok=np.ones(len(p),bool)
    for s in (1,-1): ok&=np.linalg.norm(q-EYE[s],axis=1)>ER*olho
    ok&=np.linalg.norm((q-V(0,-.82,-.08))/V(.24,.30,.36),axis=1)>1
    return ok
def fora_olho(P):
    q=L_(P)
    for s in (1,-1):
        d=q-EYE[s]; l=np.linalg.norm(d,axis=1,keepdims=True); q=np.where((l<ER*1.36),EYE[s]+d/np.maximum(l,1e-6)*ER*1.36,q)
    return W_(q)
def cabeca_dist(p):
    q=L_(p); rosto=ss(-.25,-.7,q[:,1])*reg(p)
    return (.080*(1-reg(p))+.064*reg(p)-.018*rosto)
p=espalha(cabeca_dist); p=p[longe_rosto(p)&(p[:,2]>.33)]
# despenado: falhas e penas arrepiadas
FALHAS=[V(.70,-.55,1.75),W_(V(.35,.25,.76)),V(.95,.35,1.2)]
df=np.min([np.linalg.norm(p-f,axis=1) for f in FALHAS],axis=0); p=p[~((df<.24)&(rng.random(len(p))<.6))]
n=normal(p); N=len(p); k=reg(p); q=L_(p); d=nrm(fluxo(p)+rng.normal(size=(N,3))*.13)
baixo=ss(2.4,1.0,p[:,2])
L=(.27+.12*baixo)*(1-k)+.20*k; L*=1-.32*ss(-.3,-.8,q[:,1])*k; L*=rng.uniform(.8,1.2,N); Wd=L*(.52+.04*k)
lift=np.full(N,.07)+rng.random(N)*.05; arr=rng.random(N)<.022; lift=np.where(arr,rng.uniform(.22,.42,N),lift); d=np.where(arr[:,None],nrm(d+rng.normal(size=(N,3))*.5),d)
c=cor_ave(p); velho=(rng.random(N)<.05)&(k>.5); c=np.where(velho[:,None],mix(c,CINZA,.3),c)
verde=(c[:,1]>c[:,0]*2)&(c[:,1]>c[:,2]*2)
borda=np.where(verde,np.where((p[:,2]>2.0)&(q[:,1]>-.35),.80,.45),.10)
i0=len(M.get('pena',[])); penas('pena',p-n*.004,d,n,L,Wd,c,lift,escuro=np.minimum(borda*1.15,.88))
v_,f_,c_,u_=M['pena'][-1]; M['pena'][-1]=(fora_olho(v_).astype(np.float32),f_,c_,u_)
# pele por baixo (verde escuro / amarelo), para nao abrir buraco
peca('pele',bv,bt,cor_ave(bv)*.55)

# ---- penugem fina na cabeca e nas falhas
def fios(nome,X,C,r): M.setdefault(nome,[]).append((X.astype(np.float32),np.asarray(C,np.float32),r))
def penugem(n_,p,L,cores,lev):
    n=normal(p); d=nrm(fluxo(p)+rng.normal(size=(len(p),3))*.35); d=nrm(d-(d*n).sum(-1,keepdims=True)*n); t=np.linspace(0,1,5)[None,:,None]
    X=p[:,None]+n[:,None]*.012+nrm(d+n*lev)[:,None]*t*L[:,None,None]+n[:,None]*(t*t*L[:,None,None]*.25)+rng.normal(size=(len(p),5,3))*.006*t
    X=fora_olho(X.reshape(-1,3)).reshape(X.shape); fios(n_,X,cores,.0016)
i=rng.integers(0,len(bt),60000); a,b,c_=bv[bt[i,0]],bv[bt[i,1]],bv[bt[i,2]]; pp=(a+b+c_)/3+rng.normal(size=(60000,3))*.008
pp=pp[longe_rosto(pp,1.22)&(reg(pp)>.4)]; penugem('penugem',pp,rng.uniform(.04,.13,len(pp)),cor_ave(pp)*rng.uniform(.8,1.5,(len(pp),1)),.35)
i=rng.integers(0,len(bt),9000); pp=(bv[bt[i,0]]+bv[bt[i,1]]+bv[bt[i,2]])/3+rng.normal(size=(9000,3))*.01
pp=pp[(reg(pp)<=.4)&(pp[:,2]>.35)]; pp=pp+normal(pp)*.012; penugem('penugem',pp,rng.uniform(.05,.12,len(pp)),cor_ave(pp)*rng.uniform(.9,1.5,(len(pp),1)),.3)
for f in FALHAS:
    pp=f+rng.normal(size=(1100,3))*.10
    for _ in range(3): pp=pp-normal(pp)*amostra(G,pp)[:,None]
    penugem('penugem',pp,rng.uniform(.06,.14,len(pp)),mix(cor_ave(pp),CINZA*.8,.3+.6*rng.random(len(pp))),.7)

# ---- penas longas: asa e cauda
def longas(base,dire,fora,L,W,c,escuro=.3):
    base=np.array(base,float); N=len(base); penas('pena',base,nrm(np.array(dire,float)),nrm(np.array(fora,float)),np.array(L),np.array(W),np.array(c,float),.02,False,escuro=escuro,raque=1.)
for s in (1,-1):
    k=np.arange(7); base=np.stack([s*(.99-.035*k),.02+.10*k,1.75-.09*k],-1)
    cs=np.array([VERDE*.9,VERDE*.8,VERM*.8,VERM*.7,VERDE_E*1.3,V(.008,.03,.10),V(.006,.02,.09)])
    longas(base,np.tile((-s*.13,.42,-1),(7,1))+rng.normal(size=(7,3))*.03,np.tile((s,-.1,.05),(7,1))+0,.95+.13*k,.30-.010*k,cs,.45)
k=np.linspace(-1,1,9); base=np.stack([.30*k,.62-.05*k*k+.012*np.arange(9),np.full(9,.80)],-1)
cau=np.where((np.abs(k)>.6)[:,None],VERDE*.8+VERM*.25,VERDE2*.8+AMAR*.06)
longas(base,np.stack([.16*k,np.full(9,.40),np.full(9,-1)],-1),np.stack([.2*k,np.ones(9),np.full(9,.4)],-1),2.25-.45*np.abs(k)+rng.normal(size=9)*.08,np.full(9,.34),cau,.15)

# ---- crista: tres penas de barbas soltas, uma torta
def barbas(pts,w,cor,N=750):
    s=rng.uniform(.0,1,N); P=spl(pts,s); T=nrm(spl(pts,np.minimum(s+.04,1))-spl(pts,np.maximum(s-.04,0))); lado=nrm(np.cross(T,V(*(V(1,0,.1)@RH.T))))*rng.choice([-1,1],N)[:,None]
    l=(w*np.sqrt(np.clip(1-((s-.45)/.57)**2,0,1))*rng.uniform(.7,1.15,N))[:,None,None]; t=np.linspace(0,1,5)[None,:,None]
    X=P[:,None]+(lado*.75+T*.9)[:,None]*t*l+rng.normal(size=(N,5,3))*.004*t; fios('penugem',X,cor*rng.uniform(.7,1.4,(N,1)),.0022)
    X=spl(pts,np.linspace(0,1,5))[None]+rng.normal(size=(8,1,3))*.004; fios('penugem',X,np.tile(cor*1.5,(8,1)),.006)
for pts,w,cor in (([(0,-.10,.74),(.00,.02,1.05),(.02,.22,1.24),(.03,.46,1.28)],.13,VERDE2),
                  ([(-.08,.02,.74),(-.18,.18,.95),(-.26,.40,1.02),(-.30,.58,.98)],.11,VERDE),
                  ([(.06,-.18,.75),(.09,-.22,1.08),(.15,-.20,1.32),(.40,-.34,1.34),(.60,-.52,1.16)],.13,AMAR*.8+VERDE2*.3)):
    barbas(W_(np.array(pts)),w*1.45,cor*.55)

# ---- sobrancelhas de velho: fios, a do lado da camera bem arqueada
for s,pts in ((1,[(.19,-.86,.37),(.42,-.80,.58),(.66,-.56,.60),(.84,-.24,.48)]),(-1,[(-.19,-.86,.38),(-.42,-.80,.41),(-.66,-.57,.39),(-.82,-.28,.33)])):
    m_=900; t=rng.random(m_); C=spl(pts,t); T=nrm(spl(pts,np.minimum(t+.05,1))-spl(pts,np.maximum(t-.05,0)))
    B=C+rng.normal(size=(m_,3))*.020; nl=nrm(B*V(1,1,.4)); d=nrm(T+nl*.35+V(0,0,.25)+rng.normal(size=(m_,3))*.16)
    l=(rng.uniform(.09,.19,m_)*(1+.5*(t>.75)))[:,None,None]; u=np.linspace(0,1,5)[None,:,None]
    X=(B+nl*.035)[:,None]+d[:,None]*u*l+V(0,0,-.35)*u*u*l
    cor=mix(np.tile(V(.006,.022,.022),(m_,1)),V(.66,.66,.60),(rng.random(m_)<.17)*.95); fios('penugem',W_(X),cor,.0030)

# ---- olhos
def direcoes(n=140,m=200):
    th=np.linspace(0,PI,n); f=np.linspace(0,2*PI,m,endpoint=False); TH,FI=np.meshgrid(th,f,indexing='ij'); return TH,FI
camq=CAMD@RH
for s in (1,-1):
    e=EYE[s]; fr=nrm(V(.70*s,-.70,.05)); g=nrm(fr*.45+nrm(camq+V(0,0,.05))*.55)
    u=nrm(np.cross(g,V(0,0,1))); v=np.cross(u,g)
    TH,FI=direcoes(); dloc=np.sin(TH)[...,None]*(np.cos(FI)[...,None]*u+np.sin(FI)[...,None]*v)+np.cos(TH)[...,None]*g
    th=TH.ravel(); fi=FI.ravel(); est=map_coordinates(ruido3,np.stack([(fi*14)%40,th*5,th*0]),order=1,mode='grid-wrap')
    c=np.zeros((len(th),3))+V(.035,.016,.008)
    iris=mix(np.tile(V(.80,.27,.005),(len(th),1)),V(.42,.028,.002),np.clip(ss(.40,.74,th)+.22*est,0,1))
    c=np.where((th<.76)[:,None],iris*np.clip(1+.28*est,.5,1.6)[:,None],c); c=np.where(((th>=.74)&(th<.86))[:,None],V(.015,.004,.002),c)
    c=mix(c,V(.001,.001,.001),ss(.445,.40,th))
    r=np.where(TH<.76,ER*(1-.07*np.cos(TH*PI/1.52)),ER)
    peca('olho',W_(e+dloc*r[...,None]),grade(*TH.shape,True),c)
    rc=ER*(1.012+.075*np.exp(-(TH/.55)**4)); peca('cornea',W_(e+dloc*rc[...,None]),grade(*TH.shape,True))
    # palpebras: casca de esfera cortada
    def lid(cima,corte,incl,raio):
        uu=np.linspace(-1.25,1.25,60); tt=np.linspace(0,1,14)
        e0=np.arcsin(np.clip(corte,-1,1))+incl*uu*s - cima*.10*uu*uu
        el=e0[:,None]+(cima*1.45-e0[:,None])*tt[None]
        D=(np.cos(el)*np.sin(uu)[:,None])[...,None]*u+np.sin(el)[...,None]*v+(np.cos(el)*np.cos(uu)[:,None])[...,None]*g
        rr=ER*raio*(1+.018*np.sin(tt*16)[None]*np.ones((60,1)))
        peca('palpebra',W_(e+D*rr[...,None]),grade(60,14) if cima>0 else grade(60,14)[:,::-1],mix(np.tile(V(.19,.17,.14),(840,1)),V(.11,.12,.08),np.tile(tt,60)))
        tubo('borda',W_(e+D[:,0]*ER*(raio+.005)),[.008,.018,.018,.008],V(.045,.035,.028),8,60)
    lid(1,.43 if s>0 else .33,.13,1.10); lid(-1,-.60,-.04,1.075)
    # anel de pele pelada e enrugada
    a=np.linspace(0,2*PI,90); A=1.12
    ring=e+ER*1.17*(np.sin(A)*(np.cos(a)[:,None]*u*1.06+np.sin(a)[:,None]*v*.97)+np.cos(A)*g)
    tubo('anel',W_(ring),[.052]*3,V(.40,.37,.31),14,160,False)

# ---- bico
def mandibula(n_,pts,w,ht,hb,cor,k=70,m=64):
    t=np.linspace(0,1,k); P=spl(pts,t); T=nrm(np.gradient(P,axis=0)); X=V(1,0,0); U=nrm(np.cross(X,T)); U*=np.sign(U[0,2]); a=np.linspace(0,2*PI,m,endpoint=False)
    prof=lambda x:np.interp(t,np.linspace(0,1,len(x)),x); w,ht,hb=prof(w),prof(ht),prof(hb)
    ca,sa=np.cos(a),np.sin(a); sx=np.sign(ca)*np.abs(ca)**.9; sy=np.where(sa>0,np.abs(sa)**.85,-np.abs(sa)**.7)
    P=V(0,-.66,.05)+(P-V(0,-.66,.05))*.94; w,ht,hb=w*.94,ht*.94,hb*.94
    v=P[:,None]+X*(w[:,None]*sx[None])[...,None]+U[:,None]*(np.where(sa[None]>0,ht[:,None],hb[:,None])*sy[None])[...,None]
    peca(n_,W_(v),grade(k,m,True),cor(t,sa).reshape(-1,3),np.stack(np.broadcast_arrays(t[:,None],(a/(2*PI))[None]),-1))
def cor_bico(t,sa):
    c=mix(V(.22,.19,.14),V(.035,.030,.028),ss(.12,.42,t))[:,None]*np.ones((1,len(sa),1))
    c=mix(c,V(.006,.005,.005),ss(.55,.95,t)[:,None]*np.ones((1,len(sa))))
    return mix(c,V(.30,.24,.15),(np.exp(-((t-.30)/.16)**2)[:,None]*np.clip(-sa,0,1)[None])*.7+np.exp(-((t-.36)/.2)**2)[:,None]*np.exp(-((np.abs(sa)[None]-.5)/.2)**2)*.45)
mandibula('bico',[(0,-.64,.06),(0,-1.00,.14),(0,-1.30,.01),(0,-1.40,-.28),(0,-1.30,-.53),(0,-1.16,-.62)],
          [.31,.30,.23,.15,.08,.006],[.30,.27,.21,.14,.075,.006],[.25,.20,.11,.06,.035,.004],cor_bico)
mandibula('bico',[(0,-.58,-.40),(0,-.82,-.65),(0,-1.02,-.69),(0,-1.13,-.58)],[.33,.27,.17,.085],[.08,.06,.05,.03],[.27,.21,.12,.04],lambda t,sa:cor_bico(t*.5+.35,sa))
tubo('lingua',W_([(0,-.60,-.40),(0,-.85,-.55),(0,-1.00,-.58)]),[.12,.10,.065],V(.10,.055,.06),16,24,False)
for s in (1,-1):
    peca_c=W_(V(.135*s,-.845,.305)); TH,FI=direcoes(16,24)
    dd=np.stack([np.sin(TH)*np.cos(FI),np.sin(TH)*np.sin(FI)*.55,np.cos(TH)*.7],-1); peca('narina',peca_c+dd*.048,grade(16,24,True),V(.004,.003,.003))
    tubo('cera',W_(V(.135*s,-.845,.305)+.058*np.stack([np.cos(np.linspace(0,2*PI,30)),-.15*np.ones(30)*0,.75*np.sin(np.linspace(0,2*PI,30))],-1)),[.018]*3,V(.25,.21,.16),10,40,False)

# ---- pes (dois dedos a frente, dois atras) no poleiro
PY,PZ,PR=.05,-.21,.21
PE=V(.20,.175,.15)
for s in (1,-1):
    cx=.43*s
    tubo('pe',[(cx*.85,PY+.10,.70),(cx*.95,PY+.07,.32),(cx,PY,.07)],[.17,.12,.14],PE,18,30,False)
    for dx,sent,fim in ((-.09,1,128),(.11,1,112),(-.11,-1,105),(.09,-1,125)):
        rt=.088; th=np.radians(np.linspace(0,fim,7)); R=PR+rt*.80
        pts=np.stack([cx+dx*np.linspace(.2,1.45,7),PY-sent*np.sin(th)*R,PZ+np.cos(th)*R],-1)
        k=np.linspace(0,1,50); r=np.interp(k,[0,.5,1],[.098,.080,.055])*(1+.07*np.sin(k*26)**2)
        tubo('pe',pts,r,PE,16,50,False)
        t2=np.radians(np.linspace(fim-3,fim+38,6)); R2=np.linspace(R,PR+.012,6)
        tubo('unha',np.stack([np.full(6,cx+dx*1.47),PY-sent*np.sin(t2)*R2,PZ+np.cos(t2)*R2],-1),[.05,.035,.004],V(.010,.008,.007),10,20,False)

# ===================== BOTECO =====================
# poleiro: madeira roliça, poste e base
tubo('poleiro',[(-1.65,PY,PZ),(-.5,PY,PZ),(.6,PY,PZ),(1.65,PY,PZ)],[PR]*4,(1,1,1),32,60,False)
for x in (-1.65,1.65): torno('latao',[(0,-.03),(PR*1.12,-.03),(PR*1.12,.03),(0,.03)],V(0,0,0)); v,f,c,u=M['latao'].pop(); M['latao'].append((v[:,[2,0,1]]+V(x,PY,PZ).astype(np.float32),f,c,u))
TOPO=-2.25
tubo('poleiro',[(0,PY,PZ-.15),(0,PY,-1.2),(0,PY,TOPO+.15)],[.14,.14,.14],(1,1,1),24,20,False)
torno('poleiro',[(0,0),(.95,0),(.95,.10),(.88,.17),(.25,.22),(.17,.34),(0,.34)],V(0,PY,TOPO))
# tudo a partir daqui no referencial do balcao (x = direita da camera, y = fundo)
RB=rot(32); B_=lambda x,y,z: RB@V(x,y,z)
bloco('formica',B_(0,1.6,TOPO-.20),(34,7.6,.38),R=RB)
bloco('cromo',B_(0,-2.22,TOPO-.21),(34,.10,.44),R=RB,r=.04)
for x in np.arange(-16,16,1.05): bloco('madeira',B_(x,-1.85,TOPO-5.2),(1.0,.25,9.6),V(1,1,1)*rng.uniform(.7,1.15),R=RB)
bloco('piso',B_(0,0,-12.6),(60,60,.3),R=RB)
bloco('azulejo',B_(0,15.6,1),(60,.4,30),R=RB,r=.02)
# estufa de salgados
EX,EY=-3.7,3.9
def em(x,y,z): return B_(EX+x,EY+y,TOPO+z)
bloco('inox',em(0,0,.22),(4.6,2.2,.44),R=RB,r=.08)
for x in (-2.25,2.25):
    for y in (-1.05,1.05): bloco('inox',em(x,y,1.55),(.11,.11,2.3),R=RB,r=.03)
for y in (-1.05,1.05): bloco('inox',em(0,y,2.68),(4.62,.13,.13),R=RB,r=.03)
for x in (-2.25,2.25): bloco('inox',em(x,0,2.68),(.13,2.2,.13),R=RB,r=.03)
bloco('inox',em(0,0,1.52),(4.45,2.0,.07),R=RB,r=.02); bloco('lampada',em(0,.55,2.55),(4.0,.14,.10),R=RB,r=.04)
for y,z,w,h in ((-1.05,1.55,4.45,2.2),):
    g_=[em(sx*w/2,y,z+sz*h/2) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]; peca('vidro',g_,[[0,1,2,3]])
def massa(n_,c0,raio,forma,cor,ruga=.03):
    TH,FI=direcoes(24,32); d=np.stack([np.sin(TH)*np.cos(FI),np.sin(TH)*np.sin(FI),np.cos(TH)],-1); v=d*raio
    if forma=='coxinha': k=np.clip(d[...,2],0,1)[...,None]; v=v*np.concatenate([1-.72*k**1.3,1-.72*k**1.3,1+.45*k**2],-1)
    v=v+d*(ruido((v.reshape(-1,3)+c0),2.5).reshape(TH.shape)*ruga)[...,None]
    peca(n_,v@RB.T+c0,grade(24,32,True),cor*np.clip(1+.22*ruido(v.reshape(-1,3)+c0,4),.5,1.5)[:,None])
for i,x in enumerate(np.linspace(-1.75,1.75,6)):
    massa('salgado',em(x,-.35,.82),.34,'coxinha',V(.52,.22,.035)); massa('salgado',em(x+.2,.35,.82),.34,'coxinha',V(.46,.18,.028))
    massa('salgado',em(x,-.3+.1*(i%2),1.70),V(.40,.34,.15),'',V(.66,.36,.07),.025)
# copo americano com cafe
CP=B_(1.55,.35,TOPO)
torno('copo',[(0,.05),(.33,.03),(.355,.0),(.37,.04),(.44,.66),(.47,.90),(.485,.93),(.47,.95),(.445,.93),(.41,.62),(.345,.10),(0,.09)],CP,m=192,faces=18,fz=(.03,.66))
torno('cafe',[(0,.095),(.335,.11),(.39,.50),(0,.50)],CP)
# banquinho
BQ=B_(-2.1,-3.8,0)
torno('assento',[(0,-4.35),(1.25,-4.4),(1.38,-4.22),(1.30,-4.02),(0,-3.95)],V(BQ[0],BQ[1],0))
for a in (.6,2.2,3.8,5.3): tubo('madeira',[(BQ[0]+.9*np.cos(a),BQ[1]+.9*np.sin(a),-4.3),(BQ[0]+1.25*np.cos(a),BQ[1]+1.25*np.sin(a),-12.4)],[.17,.17],(1,1,1),12,6,False)
# prateleiras com garrafas e potes sem rotulo
CORES=[V(.10,.035,.005),V(.012,.09,.02),V(.35,.20,.04),V(.5,.55,.55),V(.16,.012,.008)]
for z,x0,x1 in ((1.9,-13,10),(5.6,-13,10)):
    bloco('madeira',B_((x0+x1)/2,14.7,z),(x1-x0,1.4,.25),R=RB)
    x=x0+.6
    while x<x1-.5:
        h=rng.uniform(1.6,2.8); r=rng.uniform(.30,.48); c=CORES[rng.integers(len(CORES))]
        torno('garrafa',[(0,0),(r,0),(r*1.02,h*.55),(r*.35,h*.75),(r*.3,h),(r*.36,h*1.02),(0,h*1.02)],B_(x,14.6,z+.13),c,24); x+=r*2+rng.uniform(.15,.7)
# lampadas penduradas
for x,y,z in ((-6.5,11,5.0),(-1.2,12.5,6.1),(4.8,10,4.4),(9,13,6.0),(-11,13,6.5)):
    massa('bulbo',B_(x,y,z),.30,'',V(1,1,1),0); tubo('fio',[B_(x,y,z+.3),B_(x,y,z+6)],[.03,.03],V(.01,.01,.01),6,4,False)

# ---------- salva ----------
D={'olhos':np.array([W_(EYE[s]) for s in (1,-1)]),'H':H,'camd':CAMD,'PY':np.array([PY])}
for n_,l in M.items():
    if len(l[0])==3:
        D['X:'+n_]=np.concatenate([a[0] for a in l]); D['C:'+n_]=np.concatenate([a[1] for a in l]); D['R:'+n_]=np.concatenate([np.full(len(a[0]),a[2]) for a in l]); continue
    off=0; F={3:[],4:[]}
    for v,f,c,u in l: F[f.shape[1]].append(f+off); off+=len(v)
    for i,k in enumerate(('v','c','u')): D[f'{k}:{n_}']=np.concatenate([a[[0,2,3][i]] for a in l])
    for k,x in F.items():
        if x: D[f'f{k}:{n_}']=np.concatenate(x)
np.savez(sys.argv[1],**D); print('JUCA ok',{n_:int(sum(len(a[0]) for a in l)) for n_,l in M.items()})

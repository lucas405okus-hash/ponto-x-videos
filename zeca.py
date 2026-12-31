# Zeca: malha por campos de distancia (SDF) e pelo penteado fio a fio, tudo em numpy.
# Unidade de modelagem: 1 = 10 cm. Frente do cao = -Y. Cabeca no espaco proprio.
import numpy as np, sys, os
PE=os.environ.get('POSE')=='pe'; MOL=os.environ.get('MOLHADO')=='1'
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
F=np.float32
def V(*a): return np.array(a,F)
def nrm(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def smin(a,b,k): h=np.clip(k-np.abs(a-b),0,None)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r):
    q=p-V(*c); r=V(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1)
    return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(p,a,b,ra,rb):
    a=V(*a); d=V(*b)-a; q=p-a; h=np.clip(q@d/(d@d),0,1); return np.linalg.norm(q-h[...,None]*d,axis=-1)-(ra+(rb-ra)*h)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def gau(p,c,r): return np.exp(-(((p-V(*c))/V(*np.broadcast_to(r,3)))**2).sum(-1))
def lado(p): q=p.copy(); q[...,0]=np.abs(q[...,0]); return q

# ---------- olho ----------
EC=V(.44,-.70,.10); ER=.285
EA=nrm(V(.26,-.96,.04)); EU=nrm(np.cross(V(0,0,1),EA))*1.0
if EU[0]<0: EU=-EU
EV=nrm(np.cross(EU,EA)); EV=EV if EV[2]>0 else -EV
def abertura(q,fecha=0.):
    d=q-EC; u=d@EU; v=d@EV; w=d@EA
    u2=np.clip(1-(u/.262)**2,0,1); base=-.17*u-.015
    up=base+.172*(1-fecha)*u2**.60*(1-.75*u); lo=base-.160*u2**.7
    o=np.maximum(v-up,lo-v); o=np.maximum(o,(np.abs(u)-.262))
    return o*.85,w
# ---------- orelhas ----------
def spl(P,t):
    P=np.array(P,float); n=len(P)-1; x=np.clip(t*n,0,n-1e-6); i=x.astype(int); f=(x-i)[:,None]
    g=lambda j:P[np.clip(j,0,n)]
    a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
    return .5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
ORE={1:dict(P=[(.52,.10,.42),(.74,.13,.80),(.93,.06,1.06),(1.05,-.22,1.09),(1.12,-.47,.86),(1.13,-.58,.56)],W=(.80,.48,-.36),W2=(.9,.25,-.1),w=[.34,.42,.44,.40,.27,.05],c=.30),
    -1:dict(P=[(.55,.10,.42),(.80,.14,.66),(1.05,.05,.66),(1.22,-.10,.36),(1.27,-.20,.0),(1.22,-.27,-.34)],W=(.62,.75,-.25),W2=(.55,.83,0),w=[.32,.40,.45,.45,.34,.07],c=.22)}
def folha(s,nt=140,nw=70):
    o=ORE[s]; t=np.linspace(0,1,nt); C=spl(o['P'],t); T=nrm(np.gradient(C,axis=0))
    W=nrm(np.array(o['W'])*(1-t[:,None])+np.array(o['W2'])*t[:,None]); W=nrm(W-(W*T).sum(-1,keepdims=True)*T); N=np.cross(W,T)
    w=np.interp(t,np.linspace(0,1,len(o['w'])),o['w']); w=np.convolve(np.pad(w,8,'edge'),np.ones(17)/17,'valid'); w[-1]*=.5
    a=np.linspace(-1,1,nw)
    P=C[:,None]+W[:,None]*(a[None,:,None]*w[:,None,None])+N[:,None]*(o['c']*(a**2)[None,:,None]*w[:,None,None])
    P+=N[:,None]*(.02*np.sin(a*3+t[:,None]*7))[...,None]
    Ts=np.broadcast_to(T[:,None],P.shape); Ns=np.broadcast_to(N[:,None],P.shape)
    e=np.stack(np.broadcast_arrays(t[:,None],np.abs(a)[None]),-1)
    M=V(s,1,1)
    return (P*M).reshape(-1,3).astype(F),(Ts*M).reshape(-1,3).astype(F),(Ns*M).reshape(-1,3).astype(F),e.reshape(-1,2).astype(F)
OR={s:folha(s) for s in (1,-1)}; OK_={s:cKDTree(OR[s][0]) for s in (1,-1)}
def orelha(p,s):
    d=np.full(p.shape[:-1],9.,F); m=p[...,0]*s>.2
    if m.any(): dd,i=OK_[s].query(p[m],workers=-1); d[m]=dd-(.05-.022*OR[s][3][i,0])
    return d
# ---------- cabeca ----------
def sobr(q,a,b): # faixa inclinada da sobrancelha: ponta interna alta
    x=q[:,0]; z=q[:,2]-(.60-.55*(x-.18)); return np.exp(-((x-.33)/a)**2-(z/b)**2)*ss(-.2,-.5,q[:,1])
def cranio(q):
    h=ell(q,(0,.05,.03),(.90,.95,.80))
    h=smin(h,ell(q,(.50,-.30,-.36),(.46,.56,.44)),.35)          # bochecha
    h=smin(h,cap(q,(.20,-.70,.52),(.62,-.50,.30),.17,.13),.24)           # sobrancelha
    h=smin(h,cap(q,(0,-.62,-.02),(0,-1.36,-.22),.36,.235),.26)   # ponte do focinho
    h=smin(h,ell(q,(.20,-1.28,-.40),(.285,.40,.255)),.16)        # beicos
    h=smin(h,ell(q,(.36,-.92,-.42),(.28,.42,.26)),.22)
    h=smin(h,cap(q,(0,-.45,-.62),(0,-1.26,-.665),.36,.185),.10)  # queixo
    h=smax(h,-cap(q,(0,-.82,.34),(0,-.30,.86),.10,.10),.22)     # sulco da testa
    return h
def boca_z(q): # altura da linha da boca (sorriso leve, comissura sobe um pouco)
    y=q[...,1]; x=np.abs(q[...,0]); return -.580+.15*ss(-1.15,-.70,y)-.035*np.sin(np.clip(x/.4,0,1)*np.pi)
def boca(q):
    dz=q[...,2]-boca_z(q); y=q[...,1]
    return np.sqrt(dz**2+.0)*1.0+2.*np.clip(y+.78,0,None)
def sdf_cabeca(p):
    q=lado(p); h=cranio(q)
    h=smin(h,np.linalg.norm(q-EC,axis=-1)-(ER+.062),.10)
    # palpebra superior com dobra
    h=smin(h,cap(q,EC+EA*.17+EV*.285-EU*.17,EC+EA*.11+EV*.165+EU*.27,.055,.055),.07)
    h=smin(h,cap(q,EC+EA*.19-EV*.25-EU*.12,EC+EA*.14-EV*.235+EU*.17,.045,.04),.09)  # bolsa
    h=smax(h,-(boca(q)-.002),.045)
    h=smax(h,-cap(q,(0,-1.72,-.33),(0,-1.66,-.56),.012,.012),.06)  # filtro
    for s in (1,-1): h=smin(h,orelha(p,s),.13)
    o,w=abertura(q); h=smax(h,-np.maximum(o,-w),.035)
    h=np.maximum(h,-(np.linalg.norm(q-EC,axis=-1)-ER-.003))
    return h
def sdf_nariz(p):
    q=lado(p)
    h=ell(q,(0,-1.56,-.155),(.215,.17,.145))
    h=smin(h,ell(q,(.115,-1.60,-.185),(.115,.13,.105)),.07)
    h=smin(h,ell(q,(0,-1.62,-.27),(.075,.09,.09)),.07)
    h=smax(h,-cap(q,(.088,-1.80,-.185),(.075,-1.60,-.165),.040,.03),.035)
    h=smax(h,-cap(q,(.10,-1.76,-.19),(.20,-1.62,-.225),.020,.012),.03)
    h=smax(h,-cap(q,(0,-1.80,-.20),(0,-1.74,-.38),.008,.008),.03)
    return h
# ---------- corpo sentado (chao z=0) ----------
RABO=[(0,1.9,.55),(.7,2.35,.36),(1.5,2.3,.32),(2.1,1.7,.34),(2.25,1.0,.42)]
if PE: RABO=[(0,3.35,3.35),(0,3.85,3.95),(0,3.95,4.65),(0,3.65,5.25),(0,3.30,5.55)]
def sdf_corpo(p):
    q=lado(p)
    if PE:
        h=ell(q,(0,-.05,2.95),(1.0,1.0,1.12)); h=smin(h,cap(q,(0,.0,3.5),(0,-.25,4.8),.90,.76),.4)
        h=smin(h,cap(q,(0,.3,3.05),(0,2.75,3.10),.93,.78),.5); h=smin(h,ell(q,(.62,-.30,2.75),(.45,.55,.80)),.3)
        pat=lambda cx,cy:np.minimum.reduce([ell(q,(cx+dx,cy+dy,.17),(.10,.21,.165)) for dx,dy in((-.20,.05),(-.07,-.05),(.07,-.05),(.20,.05))])
        h=smin(h,cap(q,(.60,-.36,2.4),(.54,-.44,1.25),.40,.285),.22); h=smin(h,cap(q,(.54,-.44,1.25),(.54,-.50,.35),.27,.225),.08)
        h=smin(h,smin(ell(q,(.54,-.66,.24),(.30,.33,.23)),pat(.54,-.94),.035),.10)
        h=smin(h,ell(q,(.52,2.75,2.55),(.48,.72,.95)),.3); h=smin(h,cap(q,(.60,2.55,2.0),(.58,2.95,1.10),.38,.20),.2); h=smin(h,cap(q,(.58,2.95,1.10),(.58,2.75,.32),.19,.20),.08)
        h=smin(h,smin(ell(q,(.58,2.58,.24),(.28,.33,.22)),pat(.58,2.30),.035),.10)
        for i in range(len(RABO)-1): h=smin(h,cap(p,RABO[i],RABO[i+1],.22-.035*i,.185-.035*i),.10)
        return smax(h,-p[...,2]+.012,.03)
    h=ell(q,(0,-.05,2.95),(1.02,1.0,1.30))
    h=smin(h,cap(q,(0,.0,3.5),(0,-.25,4.8),.90,.76),.4)
    h=smin(h,cap(q,(0,.35,2.9),(0,1.35,1.25),.93,.98),.5)
    h=smin(h,ell(q,(.92,1.05,1.05),(.52,1.05,.98)),.25)
    h=smin(h,ell(q,(.62,-.30,2.75),(.45,.55,.80)),.3)
    h=smin(h,cap(q,(.60,-.36,2.4),(.54,-.44,1.25),.40,.285),.22)
    h=smin(h,cap(q,(.54,-.44,1.25),(.54,-.50,.35),.27,.225),.08)
    pat=lambda cx,cy,k:np.minimum.reduce([ell(q,(cx+dx,cy+dy,.17),(.10,.21,.165)) for dx,dy in((-.20,.05),(-.07,-.05),(.07,-.05),(.20,.05))])
    f=smin(ell(q,(.54,-.66,.24),(.30,.33,.23)),pat(.54,-.94,0),.035); h=smin(h,f,.10)
    h=smin(h,cap(q,(1.08,1.0,.30),(1.16,-.05,.23),.28,.22),.18)
    f=smin(ell(q,(1.18,-.15,.21),(.28,.33,.21)),pat(1.20,-.44,0),.035); h=smin(h,f,.10)
    for i in range(len(RABO)-1): h=smin(h,cap(p,RABO[i],RABO[i+1],.24-.035*i,.205-.035*i),.10)
    return smax(h,-p[...,2]+.012,.03)
# ---------- malha ----------
def malha(f,lo,hi,v):
    ax=[np.arange(a,b,v,F) for a,b in zip(lo,hi)]; n=[len(a) for a in ax]; g=np.empty(n,F)
    Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    for i in range(0,n[0],24):
        xs=ax[0][i:i+24]; p=np.empty((len(xs),n[1],n[2],3),F); p[...,0]=xs[:,None,None]; p[...,1]=Y; p[...,2]=Z
        g[i:i+24]=f(p.reshape(-1,3)).reshape(len(xs),n[1],n[2])
    v_,t,_,_=marching_cubes(g,0.); G=np.stack([map_coordinates(d,v_.T,order=1) for d in np.gradient(g)],-1)
    return (v_*v+np.array(lo)).astype(F),t[:,::-1].astype(np.int32),nrm(G).astype(F)
# ---------- pelo ----------
rng=np.random.default_rng(7)
class Ruido:
    def __init__(s,k,seed=0): s.g=np.random.default_rng(seed).normal(size=(32,32,32)).astype(F); s.k=k
    def __call__(s,p): return map_coordinates(s.g,((p*s.k)%32).T,order=1,mode='grid-wrap')
def raizes(v,t,n,peso,N):
    a=v[t[:,0]];b=v[t[:,1]];c=v[t[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    w=ar*peso(v[t].mean(1)); i=rng.choice(len(t),N,p=(w/w.sum()).astype(float)/(w/w.sum()).astype(float).sum())
    r=np.sqrt(rng.random(N)); s=rng.random(N); B=np.stack([1-r,r*(1-s),r*s],1).astype(F)[...,None]
    return (v[t[i]]*B).sum(1),nrm((n[t[i]]*B).sum(1))
def fios(p,n,d,L,lev,curva,grav,tufo,ptufo,K=7,frizz=.05):
    """p raiz, n normal, d penteado tangente, L comprimento, lev levantamento 0..1"""
    if MOL: tufo,ptufo,lev,grav,frizz=70,np.minimum(ptufo*1.75,.97),lev*.35,grav+.45*ss(.08,.3,L),.02
    N=len(p); t=np.linspace(0,1,K,dtype=F)[None,:,None]
    d=nrm(d-(d*n).sum(-1,keepdims=True)*n); L=L[:,None,None]; lev=np.broadcast_to(lev,N)[:,None]
    j=rng.normal(size=(N,3)).astype(F)*.16
    d0=nrm(d*(1-lev)+n*(lev+.12)+j); d1=nrm(d+n*lev*.35+j*.8+V(0,0,-1)*np.broadcast_to(grav,N)[:,None])
    X=p[:,None]+L*(d0[:,None]*(t-curva*t*t*.5)+d1[:,None]*(curva*t*t*.5))
    # tufos: a ponta converge para um fio-guia vizinho
    g=rng.choice(N,max(2,int(N/tufo)),replace=False); _,i=cKDTree(p[g]).query(p,workers=-1); G=X[g[i]]
    f=np.broadcast_to(ptufo,N)[:,None,None]*rng.uniform(.35,1,(N,1,1)).astype(F); w=f*t**1.4
    off=p-p[g[i]]; X=X*(1-w)+(G+off[:,None]*.25)*w
    fr=rng.normal(size=(N,K,3)).astype(F); fr=np.cumsum(fr,1)*frizz/K**.5; X+=fr*L*t
    sol=rng.random(N)<.035; X[sol]=p[sol][:,None]+(X[sol]-p[sol][:,None])*1.25+n[sol][:,None]*(L[sol]*.38*t)   # fios soltos
    global TUFO; TUFO=np.random.default_rng(5).normal(size=len(g)).astype(F)[i]
    return X.astype(F)
CAR=V(.36,.125,.028); CLA=V(.56,.27,.085); ESC=V(.13,.043,.013); BRA=V(.82,.71,.55); CIN=V(.50,.44,.38)
def mix(a,b,f): return a+(b-a)*np.asarray(f)[...,None]
r1,r2,r3=Ruido(1.3,1),Ruido(3.5,2),Ruido(9,3)
def zona_cabeca(p):
    q=lado(p); o,w=abertura(q); re=np.linalg.norm(q-EC,axis=-1)
    olho=np.where(re<.52,np.maximum(o,0),9.); nariz=sdf_nariz(p)
    m=boca(q); lab=np.where((q[...,1]<-.62),m,9.)
    ds=np.stack([OK_[s].query(p,workers=-1)[0] for s in (1,-1)],-1); ore=ds.min(-1); qual=ds.argmin(-1)
    return q,olho,nariz,lab,ore,qual
def comp_cabeca(p,z):
    q,olho,nariz,lab,ore,_=z; y=q[:,1]; zz=q[:,2]
    L=.065+.125*ss(-1.35,-.55,y)+.09*ss(-.6,.3,y)                      # focinho -> nuca
    L+=.16*gau(q,(.75,-.05,-.45),(.4,.45,.45))                         # bochecha
    L+=.10*gau(q,(0,-.1,.85),(.25,.5,.3))                              # topete
    L+=.09*sobr(q,.22,.075)                         # sobrancelha
    L+=.05*gau(q,(0,-1.2,-.85),(.25,.4,.15))
    L+=.25*ss(.2,.9,y)*ss(.3,-.5,zz)
    L=np.where(ore<.09,.15,L)
    L*=.22+.78*ss(.012,.24,olho); L*=.35+.65*ss(.0,.16,nariz); L*=.32+.68*ss(.0,.09,lab)
    return L*(1+.18*r2(p)).clip(.6,1.4)
def cabeca_pelo(v,t,n,N):
    def peso(c):
        z=zona_cabeca(c); L=comp_cabeca(c,z); q=z[0]
        w=1/(L+.035); w[(z[1]<.017)|(z[2]<.012)|(z[3]<.015)]=0
        w[(np.linalg.norm(q-EC,axis=-1)<ER+.012)]=0
        w[(c[:,2]<-.55)&(c[:,1]>.35)]*=.6
        return w
    p,no=raizes(v,t,n,peso,N); z=zona_cabeca(p); q,olho,nariz,lab,ore,qual=z; sg=np.sign(p[:,:1]); L=comp_cabeca(p,z)
    d=nrm(q-V(0,-1.75,-.05))                                            # foge do nariz
    d[:,2]+=-.75*ss(.05,-.5,q[:,2])*ss(-1.5,-.9,q[:,1]); d[:,0]+=.35*ss(-1.6,-1.1,q[:,1])*ss(-.1,-.4,q[:,2])
    e=nrm(q-EC-EA*.1); k=np.exp(-(np.clip(olho,0,2)/.16)**2)[:,None]; d=d*(1-k)+e*1.2*k
    b=sobr(q,.24,.09)[:,None]; d=d*(1-b)+V(.85,.15,.10)*b*1.3
    f=nrm(np.stack([r1(p),r1(p+9),r1(p+17)],-1)); d=d+f*.22
    d=nrm(d); d[:,0]*=sg[:,0]; d[:,0]+=.02
    # orelhas: segue ate a ponta
    eo=ore<.10; dentro=np.zeros(len(p),bool); borda=np.zeros(len(p),F); to=np.zeros(len(p),F)
    for k_,s in enumerate((1,-1)):
        m=eo&(qual==k_)
        if m.any():
            _,i=OK_[s].query(p[m]); d[m]=nrm(OR[s][1][i]+rng.normal(size=(m.sum(),3))*.12); dentro[m]=(no[m]*OR[s][2][i]).sum(-1)*(1)>.25; borda[m]=OR[s][3][i,1]; to[m]=OR[s][3][i,0]
    L=np.where(eo&dentro,L*.7,L); L=np.where(eo&(borda>.85),L*1.25,L)*rng.uniform(.62,1.12,len(p)).astype(F)
    lev=.24+.12*gau(q,(0,-.1,.85),(.3,.5,.3)); lev=np.where(eo,.12,lev); lev=np.where(nariz<.25,.30,lev)
    X=fios(p,no,d.astype(F),L,lev.astype(F),1.1,.12*ss(.1,.3,L),26,np.where(L<.09,.25,.55).astype(F))
    # ---- cor
    c=mix(CAR,CLA,np.clip(.30+.30*r2(p)+.25*r1(p),0,1)); c=mix(c,ESC,.55*gau(q,(0,.15,.8),(.45,.8,.35)))
    c=mix(c,CLA,.7*gau(q,(.8,-.2,-.5),(.4,.5,.35)))
    c=mix(c,ESC,np.where(eo,.45+.45*to,0).clip(0,1)); c=mix(c,CLA,np.where(eo&dentro,.6,0))
    c=mix(c,ESC*.55,.8*np.exp(-(np.clip(olho,0,3)/.045)**2))
    g=.90*ss(-.62,-1.42,q[:,1]+.10*r2(p)+.30*np.abs(q[:,0]))                               # focinho grisalho
    g=np.maximum(g,ss(-.35,-.70,q[:,2])*ss(.0,-.7,q[:,1])*.88)
    g=np.maximum(g,.88*sobr(q,.23,.075)); g=np.maximum(g,.62*gau(q,(.44,-.9,-.26),(.32,.3,.12)))
    g=np.maximum(g,.75*gau(q,(0,-.75,.30),(.085,.5,.45)))
    g=np.maximum(g,.17*ss(.3,-.5,q[:,1])+.22*gau(q,(.75,-.5,-.35),(.35,.4,.35)))
    u=rng.random(len(p)); br=u<g; c=np.where(br[:,None],mix(BRA,CIN,rng.random(len(p))**2.2*.75),c)
    pin=np.zeros(len(p)); 
    for a in PINTAS: pin=np.maximum(pin,np.exp(-(((q-a)**2).sum(-1))/.030**2))
    c=mix(c,ESC,.9*pin)
    c=c*(rng.uniform(.70,1.25,len(p))*np.exp(.20*TUFO))[:,None].astype(F); return X,c.clip(.01,.92).astype(F),np.where(L<.1,.00075,.00100).astype(F)
def corpo_pelo(v,t,n,N,passos=None):
    K=cKDTree(np.concatenate([np.linspace(RABO[i],RABO[i+1],30) for i in range(4)])); TR=np.repeat([np.subtract(RABO[i+1],RABO[i]) for i in range(4)],30,0)
    def comp(p):
        q=lado(p); z=q[:,2]; y=q[:,1]
        L=.29+.07*ss(1.,3.,z)+.24*gau(q,(0,-1.0,3.2),(.7,.7,1.0))+.20*ss(3.6,4.6,z)
        L=np.where((z<2.2)&(y<.1),.10+.10*ss(.9,2.2,z)+.10*ss(-.25,.0,y),L); L=np.where(z<.42,np.minimum(L,.075),L)
        L=np.where(K.query(p)[0]<.34,.50,L); return (L*(1+.15*r2(p)).clip(.6,1.4)).astype(F)
    def peso(c): w=1/(comp(c)+.05); w[c[:,2]<.03]=0; w[(c[:,2]>5.0)&(c[:,1]<1.5)]=0; return w
    p,no=raizes(v,t,n,peso,N); q=lado(p); L=comp(p)*rng.uniform(.6,1.12,N).astype(F); z=q[:,2]; y=q[:,1]
    d=np.tile(V(0,.45,-1),(N,1)); fr=ss(.2,-.6,y); d[:,1]=.55*(1-fr); d[:,0]=.18*np.sign(p[:,0])*fr
    co=gau(q,(1.1,1.,1.),(.7,1.2,1.1))[:,None]; d=d*(1-co)+np.stack([p[:,0]*0,np.full(N,.4),np.full(N,-.9)],-1)*co
    d=np.where((z<.42)[:,None],V(0,-.8,-.5),d)
    if PE: tr=(ss(.3,1.2,y)*(z>1.6))[:,None]; d=d*(1-tr)+V(0,1.,-.55)*tr
    dk,i=K.query(p); ra=dk<.34; d=np.where(ra[:,None],nrm(TR[i])+V(0,0,-.15),d)
    d=d+nrm(np.stack([r1(p),r1(p+9),r1(p+17)],-1))*.28
    X=fios(p,no,d.astype(F),L,np.where(z<.42,.12,np.where(ra,.4,.22)).astype(F),1.15,.15,30,np.where(L<.12,.3,.65).astype(F))
    X[...,2]=np.maximum(X[...,2],.01)
    c=mix(CAR,CLA,np.clip(.25+.35*r2(p)+.3*r1(p),0,1)); c=mix(c,ESC,.6*ss(.1,1.,y)*ss(1.5,3.2,z+y*.6))
    g=ss(.95,.45,np.abs(p[:,0])*1.25+.12*r2(p))*ss(-.35,-.75,y)*ss(1.7,2.1,z)*ss(4.9,4.3,z*.98)
    g=np.maximum(g,ss(.95,.45,z+.15*r2(p))*((y<1.2)|PE)*(~ra)); g=np.maximum(g,.9*ra*(ss(4.9,5.3,z) if PE else ss(1.2,.8,y)*(p[:,0]>1.6)))
    g=np.maximum(g,.05); br=rng.random(N)<g; c=np.where(br[:,None],mix(BRA,CIN,rng.random(N)**3*.22),c)*(rng.uniform(.70,1.25,N)*np.exp(.22*TUFO))[:,None]
    return X,c.clip(.01,.92).astype(F),np.where(L<.12,.0011,.0016).astype(F)
PINTAS=[V(.33+.02*k-.02*l,-1.42+.085*k,-.31-.055*l) for l in range(4) for k in range(4)]
def bigodes():
    P=[];q=[]
    for s in (1,-1):
        for lin in range(4):
            for k in range(5):
                a=V(.34+.02*k-.02*lin,-1.46+.085*k,-.30-.055*lin); L=rng.uniform(.55,1.0)*(.7+.12*k)
                d=nrm(V(.9,.05+.12*k,.10-.16*lin)+rng.normal(size=3)*.10); t=np.linspace(0,1,9)[:,None]
                X=a+d*L*t+V(.0,.25,-.30)*L*t*t; P.append(X*V(s,1,1))
        for k in range(4):
            a=V(.30+.05*k,-.93,.52); P.append((a+nrm(V(.3+.2*k,-.75,.6))*rng.uniform(.3,.5)*np.linspace(0,1,9)[:,None]+V(.1,.1,-.1)*np.linspace(0,1,9)[:,None]**2)*V(s,1,1))
    return np.array(P,F)
# ---------- lenco ----------
def lenco():
    """rolo em volta do pescoco + bico triangular apoiado no peito"""
    nu,nv=360,40; u=np.linspace(0,2*np.pi,nu,endpoint=False); a=np.linspace(0,2*np.pi,nv,endpoint=False); U,A=np.meshgrid(u,a,indexing='ij')
    c=V(0,-.20,4.22); R=np.stack([.98+0*u,.98+0*u],-1); e=np.stack([np.sin(U)*.97,-np.cos(U)*.99,-.36*np.cos(U)],-1)
    rad=nrm(e*V(1,1,0)); r=.155+.022*np.sin(5*U+2*A)+.018*np.sin(11*U-3*A)+.03*np.cos(U)
    dob=.018*np.sin(4*A+9*np.sin(U*2))+.012*np.sin(7*A+U*6)
    P=c+e+rad*((r+dob)*.72*np.cos(A))[...,None]+V(0,0,1)*((r+dob)*1.25*np.sin(A))[...,None]
    I=np.arange(nu*nv).reshape(nu,nv); q=np.stack([I,np.roll(I,-1,0),np.roll(np.roll(I,-1,0),-1,1),np.roll(I,-1,1)],-1).reshape(-1,4)
    uv=np.stack([U/(2*np.pi)*7,A/(2*np.pi)*1.0],-1).reshape(-1,2)
    # bico
    m,k=150,130; s=np.linspace(-1,1,m); t=np.linspace(0,1,k); S,T=np.meshgrid(s,t,indexing='ij')
    larg=(1-T**1.15)**.85
    x=np.sin(S*1.15)*1.04*larg+.03*np.sin(T*5); z=3.95+.42*S**2*(1-T)-T*1.42-.05*np.sin(np.pi*T)
    y=np.full_like(x,-2.6); pt=np.stack([x,y,z],-1).reshape(-1,3).astype(F)
    for _ in range(40): pt[:,1]+=(sdf_corpo(pt)-.20)*.8
    Y=pt[:,1].reshape(m,k); 
    from scipy.ndimage import gaussian_filter
    Y=gaussian_filter(np.minimum(Y,Y[m//2].reshape(1,-1)+.55*np.abs(S)*larg),6,mode='nearest')
    pr=.045*np.sin(S*5.2*(1-.2*T)+1.5*np.sin(T*3)+.6)*(.5+.6*T)*(1-.5*T**3)+.012*np.sin(S*13+T*9)+.035*np.sin(T*7+S*3)*(1-T)
    Q=np.stack([x,Y-pr-.03,z],-1).reshape(-1,3); J=np.arange(m*k).reshape(m,k)
    q2=np.stack([J[:-1,:-1],J[1:,:-1],J[1:,1:],J[:-1,1:]],-1).reshape(-1,4)
    # no lateral: duas pontas curtas
    return P.reshape(-1,3).astype(F),q.astype(np.int32),uv.astype(F),Q.astype(F),q2.astype(np.int32),np.stack([S*larg*1.6,T*2],-1).reshape(-1,2).astype(F)
def olho_malha():
    """globo com iris concava e cornea; eixo local +Z = olhar. raio 1"""
    n=128; th=np.concatenate([np.linspace(0,.80,60),np.linspace(.83,np.pi,60)]); f=np.linspace(0,2*np.pi,n,endpoint=False)
    TI=.93
    r=np.sin(th); z=np.cos(th).copy(); i=th<TI; zi=np.cos(TI)
    z[i]=zi-.02-.16*(1-(r[i]/np.sin(TI))**2)                      # iris concava
    ic=np.stack([np.outer(r,np.cos(f)),np.outer(r,np.sin(f)),np.repeat(z[:,None],n,1)],-1).reshape(-1,3)
    zc=np.cos(th)*1.012; s=np.exp(-(th/.52)**4); zc=zc+.085*s
    co=np.stack([np.outer(r*1.012,np.cos(f)),np.outer(r*1.012,np.sin(f)),np.repeat(zc[:,None],n,1)],-1).reshape(-1,3)
    I=np.arange(len(th)*n).reshape(-1,n); q=np.stack([I[:-1],I[1:],np.roll(I,-1,1)[1:],np.roll(I,-1,1)[:-1]],-1).reshape(-1,4)
    return ic.astype(F),co.astype(F),q.astype(np.int32)
def lagrima():
    """fio d'agua na palpebra de baixo"""
    u=np.linspace(-.235,.235,60); u2=np.clip(1-(u/.262)**2,0,1); v=-.17*u-.015-.160*u2**.7+.004
    w=np.sqrt(np.clip((ER+.008)**2-u*u-v*v,0,None)); C=EC+EU*u[:,None]+EV*v[:,None]+EA*w[:,None]; T=nrm(np.gradient(C,axis=0))
    N=nrm(C-EC); B=np.cross(T,N); a=np.linspace(0,2*np.pi,12,endpoint=False); r=.013*np.sin(np.linspace(.15,np.pi-.15,60))
    P=(C[:,None]+(N[:,None]*np.cos(a)[None,:,None]+B[:,None]*np.sin(a)[None,:,None])*r[:,None,None]).reshape(-1,3)
    I=np.arange(720).reshape(60,12); q=np.stack([I[:-1],I[1:],np.roll(I,-1,1)[1:],np.roll(I,-1,1)[:-1]],-1).reshape(-1,4)
    return P.astype(F),q.astype(np.int32)
def pele(p,z=None):
    """cor da pele por vertice (cabeca)"""
    q,olho,nariz,lab,ore,_=zona_cabeca(p); c=np.tile(CAR*.55,(len(p),1)); c=mix(c,V(.38,.27,.21),ss(-.7,-1.2,q[:,1]))
    esc=np.maximum(np.exp(-(np.clip(olho,0,3)/.036)**2),np.maximum(np.exp(-(np.clip(nariz,0,3)/.035)**2),np.exp(-(lab/.028)**2)))
    c=mix(c,V(.050,.028,.022),np.clip(esc*1.15,0,1)); c=mix(c,V(.42,.17,.13),np.where(ore<.05,.45,0)*(1-esc)); return c.astype(F)
def peso_orelha(P):
    w=np.zeros(len(P),F); l=np.zeros(len(P),F); m=9*np.ones(len(P))
    for s in (1,-1):
        d,i=OK_[s].query(P,workers=-1); k=(d<m)&(P[:,0]*s>0); m[k]=d[k]; l[k]=s; w[k]=(ss(.30,.03,d)*ss(.05,.42,OR[s][3][i,0]))[k]
    return w,l
if MOL: CAR,CLA,ESC,BRA,CIN=CAR*.55,CLA*.45,ESC*.6,BRA*.55,CIN*.5
def tudo(q=1.,nc=420000,nb=420000):
    D={}
    D['cv'],D['ct'],D['cn']=malha(sdf_cabeca,(-1.55,-1.75,-1.2),(1.55,1.15,1.32),.0145/q)
    D['nv'],D['nt'],_=malha(sdf_nariz,(-.35,-1.85,-.45),(.35,-1.3,.08),.0065/q)
    D['bv'],D['bt'],D['bn']=malha(sdf_corpo,(-1.7,-1.45,-.02),((1.7,4.4,5.9) if PE else (2.6,2.75,5.45)),.03/q)
    pes=lambda P:peso_orelha(P)
    D['cc']=pele(D['cv']); D['cvo'],D['cvl']=pes(D['cv']); D['hX'],D['hC'],D['hR']=cabeca_pelo(D['cv'],D['ct'],D['cn'],nc)
    if os.environ.get("MAO") in ("1","2"):
        import mao; D['mv'],D['mt'],D['mc'],D['uv'],D['uq'],D['sv'],D['sq'],fm=mao.malha_mao(); X=D['hX']; k=ss(-.02,.16,fm(X[:,0]*(V(-1,1,1) if os.environ["MAO"]=="2" else 1)))*.92+.08; D['hX']=(X[:,:1]+(X-X[:,:1])*k[:,None,None]).astype(F)
    D['hXo'],D['hXl']=pes(D['hX'][:,0])
    D['bX'],D['bC'],D['bR']=corpo_pelo(D['bv'],D['bt'],D['bn'],nb); D['wX']=bigodes()
    D['lv'],D['lq'],D['lu'],D['kv'],D['kq'],D['ku']=lenco(); D['ov'],D['ko'],D['oq']=olho_malha(); D['tv'],D['tq']=lagrima()
    D['EC'],D['EA'],D['EU'],D['EV'],D['ER']=EC,EA,EU,EV,F(ER); return D
if __name__=='__main__':
    import time; t0=time.time()
    if len(sys.argv)==2:   # pe e chinelo da Dona Cida (calcanhar em y negativo... ela olha para o Zeca, +Y)
        def pe(p):
            h=ell(p,(0,-.62,.46),(.31,.36,.33)); h=smin(h,cap(p,(0,-.35,.42),(0,.95,.33),.30,.27),.2); h=smin(h,cap(p,(0,-.50,.75),(0,-.42,2.6),.27,.40),.28); h=smin(h,cap(p,(0,-.80,.75),(0,-.72,1.5),.10,.10),.16)
            for s_ in(-1,1): h=smin(h,ell(p,(.27*s_,-.40,.98),(.10,.13,.13)),.10)
            return smax(h,-(p[:,2]-.17),.05)+.006*r3(p*1.2)
        def sola(p): x=p[:,0]/(.42+.10*ss(.2,1.,p[:,1])); y=(p[:,1]-.12)/1.28; h=((np.abs(x)**3+np.abs(y)**3)**(1/3)-1)*.42; return smax(h,np.abs(p[:,2]-.11)-.085,.05)
        def tira(p): return smax(smax(np.abs(pe(p)-.05)-.028,np.abs(p[:,1]-.62)-.30,.05),-(p[:,2]-.10),.05)
        pv,pt,_=malha(pe,(-.8,-1.3,.05),(.8,1.4,2.7),.03); sv,st,_=malha(sola,(-.8,-1.4,-.05),(.8,1.6,.3),.025); tv,tt,_=malha(tira,(-.8,.1,.0),(.8,1.2,1.),.022)
        c=mix(np.tile(V(.42,.20,.12),(len(pv),1)),V(.40,.14,.085),ss(.75,.35,pv[:,2])*.7); np.savez(sys.argv[1],pv=pv,pt=pt,pc=c.astype(F),sv=sv,st=st,tv=tv,tt=tt); sys.exit()
    D=tudo(float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])); np.savez(sys.argv[1],**D)
    print('ZECA',round(time.time()-t0),'s',{k:v.shape for k,v in D.items() if k in('cv','bv','nv','hX','bX')})

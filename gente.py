# Pessoas sem rosto do ep2: sapato gasto, perna, cabeca de costas, tronco e mao (mao.py). uso: gente.py saida.npz
import sys,numpy as np
from zeca import *
import mao
D={}
def guarda(n,f,lo,hi,v,cor):
    p,t,_=malha(f,lo,hi,v); D[n+'v']=p; D[n+'t']=t; D[n+'c']=cor(p).astype(F)
def sap(p):   # bico em +Y, chao z=0
    h=ell(p,(0,.55,.33),(.46,.72,.34)); h=smin(h,ell(p,(0,-.45,.46),(.40,.55,.46)),.45)
    h=smax(h,-ell(p,(0,-.30,.95),(.27,.55,.34)),.06); h=smax(h,-(p[:,2]-.20),.03)
    h=smin(h,cap(p,(-.36,.02,.66),(.36,.02,.66),.055,.055),.03)
    return h+.008*r2(p*1.5)
guarda('s',sap,(-.7,-1.15,.1),(.7,1.4,1.1),.022,lambda p:mix(mix(np.tile(V(.085,.028,.012),(len(p),1)),V(.27,.13,.06),ss(.2,1.3,r2(p*1.2))),V(.33,.19,.10),ss(.8,1.25,p[:,1])*.8))
def sola(p): h=(((np.abs(p[:,0])/(.47))**3+(np.abs(p[:,1]-.14)/1.14)**3)**(1/3)-1)*.45; h=smax(h,np.abs(p[:,2]-.11)-.10,.04); return smin(h,smax(ell(p,(0,-.55,.08),(.40,.42,.3)),np.abs(p[:,2]-.06)-.09,.03),.03)
guarda('l',sola,(-.7,-1.2,-.1),(.7,1.5,.35),.025,lambda p:np.tile(V(.035,.022,.015),(len(p),1)))
guarda('p',lambda p:smin(cap(p,(0,-.40,.55),(0,-.42,1.3),.25,.22),cap(p,(0,-.42,1.3),(0,-.36,3.6),.22,.40),.2),(-.6,-1.,.3),(.6,.3,4.),.03,lambda p:np.tile(V(.40,.20,.12),(len(p),1))*(1+.1*r2(p))[:,None])
# Seu Arlindo: cabeca olhando para +Y (nos so vemos a nuca)
def cab(p):
    q=lado(p); h=ell(p,(0,0,.05),(.80,.92,.96)); h=smin(h,ell(p,(0,.25,-.45),(.62,.70,.55)),.3); h=smin(h,cap(p,(0,-.1,-.5),(0,-.18,-1.6),.46,.52),.2)
    h=smin(h,smax(ell(q,(.82,.0,-.08),(.13,.23,.33)),-ell(q,(.95,.04,-.08),(.08,.12,.2)),.04),.06)
    return h+.01*r2(p*1.4)*ss(-.6,-1.1,p[:,2])
pl=lambda p:mix(mix(np.tile(V(.50,.24,.14),(len(p),1)),V(.45,.17,.11),ss(0,1.4,r2(p))),V(.33,.15,.09),ss(1.3,2.,np.abs(r3(p)))*.8)
guarda('c',cab,(-1.2,-1.15,-1.75),(1.2,1.15,1.15),.024,pl)
def tronco(p): q=lado(p); h=ell(p,(0,-.2,-2.75),(1.55,.85,1.25)); h=smin(h,ell(q,(1.35,-.2,-2.55),(.75,.68,.70)),.4); h=smin(h,cap(p,(0,-.2,-2.6),(0,-.2,-6.),1.45,1.35),.6); h=smax(h,-ell(p,(0,-.18,-1.45),(.55,.55,.30)),.08); return h+.02*r2(p*.9)
guarda('t',tronco,(-2.6,-2.0,-6.2),(2.6,1.5,-1.0),.045,lambda p:np.where((np.sin(p[:,0]*14)>.15)[:,None],V(.045,.11,.28),V(.66,.64,.56)))
D['mv'],D['mt'],D['mc'],D['uv'],D['uq'],_,_,_=mao.malha_mao()
np.savez(sys.argv[1],**D); print('GENTE ok')

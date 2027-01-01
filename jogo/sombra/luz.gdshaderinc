// Luz dos postes calculada na conta (sem custo por lâmpada): g_lamp = (distância do poste, espaçamento, altura)
global uniform vec3 g_lampc; global uniform vec3 g_lamp; global uniform float g_gar; global uniform float g_molhado;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*ns(p);p=p*2.03+7.1;a*=.5;}return s;}
vec3 lampada(vec3 h,float mole){ // mancha da lâmpada vista no reflexo
  if(g_gar>.5){float dx=abs(abs(h.x)-1.7),dz=abs(h.z);return vec3(3.0,3.2,3.5)*smoothstep(.24+mole,.10,dx)*smoothstep(3.3+mole,3.0,dz);}
  float dz=(fract(h.z/g_lamp.y+.5)-.5)*g_lamp.y,dx=abs(h.x)-g_lamp.x+1.78;return g_lampc*6.*exp(-(dx*dx*1.1+dz*dz*1.6)/(1.+mole*4.));}
vec3 brilho(vec3 P,vec3 R,float mole){ // reflexo das lâmpadas na direção R
  if(R.y<.015)return vec3(0.);float t=(g_lamp.z-P.y)/R.y;if(t<0.)return vec3(0.);return lampada(P+R*t,mole)*exp(-t*(g_gar>.5?.02:.024));}
vec3 difusa(vec3 P,vec3 N){vec3 c=vec3(0.);
  for(int i=0;i<4;i++){float s=(i&1)==0?1.:-1.;vec3 L;
    if(g_gar>.5)L=vec3(s*1.7,g_lamp.z,i>1?1.7:-1.7)-P;else L=vec3(s*(g_lamp.x-1.78),g_lamp.z,(floor(P.z/g_lamp.y)+float(i>>1))*g_lamp.y)-P;
    float d=dot(L,L);L/=sqrt(d);c+=g_lampc*max(dot(N,L)*.85+.15,0.)*pow(max(L.y,0.),1.4)*(g_gar>.5?9.:52.)/(6.+d);}
  return c;}
#ifdef AMASSA
// Batida: afunda e enruga a lataria perto do golpe (valores por carro)
instance uniform vec4 golpe=vec4(0.);instance uniform vec4 empurra=vec4(0.);
float perto(vec3 v){return golpe.w>0.?smoothstep(golpe.w,0.,distance(v,golpe.xyz))*empurra.w:0.;}
vec3 amassa(vec3 v){float k=perto(v);if(k<=0.)return v;vec3 r=vec3(ns(v.yz*6.),ns(v.xz*6.+4.),ns(v.xy*6.+9.))-.5;return v+empurra.xyz*k*(.65+.9*ns(v.xz*3.+v.y*4.))+r*.22*k;}
#else
float perto(vec3 v){return 0.;}
vec3 amassa(vec3 v){return v;}
#endif

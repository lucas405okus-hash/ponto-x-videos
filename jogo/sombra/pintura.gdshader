shader_type spatial;
#define AMASSA
render_mode cull_disabled;
#include "luz.gdshaderinc"
uniform vec3 cor:source_color=vec3(.6,.02,.02);uniform vec3 cor2:source_color=vec3(.8);uniform float faixa=0.;uniform vec4 portas;
uniform sampler2D arte:source_color,filter_linear_mipmap_anisotropic;uniform float numero=-1.;uniform float patro=0.;
varying vec3 O;varying float D;varying vec3 P;varying vec3 N;
void vertex(){O=VERTEX;D=perto(VERTEX);VERTEX=amassa(VERTEX);P=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;N=normalize((MODEL_MATRIX*vec4(NORMAL,0.)).xyz);}
void fragment(){vec3 n=normalize(N)*(FRONT_FACING?1.:-1.);vec3 v=normalize(CAMERA_POSITION_WORLD-P);vec3 c=cor;
  if(D>.02){vec3 q=normalize(cross(dFdx(P),dFdy(P)));if(dot(q,v)<0.)q=-q;n=normalize(mix(n,q,min(D*1.6,.9)));NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);}
  float px=max(fwidth(O.x),.0008);float st=smoothstep(.1+px,.1-px,abs(abs(O.x)-.19));
  if(faixa>.5&&faixa<1.5&&O.y>.56)c=mix(c,cor2,st*smoothstep(.0,.3,abs(NORMAL.y)+.35));if(faixa>1.5)c=mix(cor2,c,smoothstep(-px,px,O.y-.53-.05*O.z));
  float g=1.;float pz=max(fwidth(O.z),.002);
  if(abs(O.x)>.58&&O.y>.3&&O.y<1.02){g=min(smoothstep(.003,.003+pz*1.4,abs(O.z-portas.x)),smoothstep(.003,.003+pz*1.4,abs(O.z-portas.y)));}
  if(O.y>.6&&O.y<1.06&&abs(O.x)<.76&&(O.z>portas.w||O.z<portas.z))g=min(g,smoothstep(.003,.003+px*1.4,abs(abs(O.x)-.715)));
  if(numero>-.5&&abs(O.x)>.55){float s=sign(O.x),zc=(portas.x+portas.y)*.5;vec2 q=vec2(-s*(O.z-zc),.66-O.y);vec2 a=q/.46+.5;
    if(a.x>0.&&a.x<1.&&a.y>0.&&a.y<1.){vec4 t=texture(arte,(vec2(mod(numero,4.),floor(numero/4.))+a)*.25);c=mix(c,t.rgb,t.a);}
    vec2 b=vec2(q.x/.72,(.335-O.y)/.18)+.5;if(b.x>0.&&b.x<1.&&b.y>0.&&b.y<1.){vec4 t=texture(arte,vec2((mod(patro,2.)+b.x)*.5,.75+(floor(patro/2.)+b.y)*.125));c=mix(c,t.rgb,t.a);}}
  c*=mix(.08,1.,g);c=mix(c,vec3(.16,.15,.14),smoothstep(.52,.72,ns(O.zy*26.)*.7+D*.5)*step(.05,D));float ao=COLOR.r;float poeira=smoothstep(.55,.2,O.y)*(.4+.6*ns(O.zy*9.));
  ALBEDO=mix(c,vec3(.05,.045,.04),poeira*.45);METALLIC=.25*(1.-poeira);ROUGHNESS=mix(.28,.75,poeira);SPECULAR=.5;CLEARCOAT=g*(1.-poeira*.8);CLEARCOAT_ROUGHNESS=.03;AO=ao;AO_LIGHT_AFFECT=.35;
  vec3 R=reflect(-v,n);float F=.05+.95*pow(1.-max(dot(n,v),0.),5.);
  EMISSION=(ALBEDO*difusa(P,n)*.32+brilho(P,R,.0)*F*1.5*g+brilho(P,normalize(R+n*.3),1.)*c*.35)*ao;}

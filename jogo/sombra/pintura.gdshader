shader_type spatial;
render_mode cull_disabled;
#include "luz.gdshaderinc"
uniform vec3 cor:source_color=vec3(.6,.02,.02);uniform vec3 cor2:source_color=vec3(.8);uniform float faixa=0.;uniform vec4 portas;
varying vec3 O;varying vec3 P;varying vec3 N;
void vertex(){O=VERTEX;P=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;N=normalize((MODEL_MATRIX*vec4(NORMAL,0.)).xyz);}
void fragment(){vec3 n=normalize(N)*(FRONT_FACING?1.:-1.);vec3 v=normalize(CAMERA_POSITION_WORLD-P);vec3 c=cor;
  float px=max(fwidth(O.x),.0008);float st=smoothstep(.1+px,.1-px,abs(abs(O.x)-.19));
  if(faixa>.5&&faixa<1.5&&O.y>.56)c=mix(c,cor2,st*smoothstep(.0,.3,abs(NORMAL.y)+.35));if(faixa>1.5)c=mix(cor2,c,smoothstep(-px,px,O.y-.53-.05*O.z));
  float g=1.;float pz=max(fwidth(O.z),.002);
  if(abs(O.x)>.58&&O.y>.3&&O.y<1.02){g=min(smoothstep(.003,.003+pz*1.4,abs(O.z-portas.x)),smoothstep(.003,.003+pz*1.4,abs(O.z-portas.y)));}
  if(O.y>.6&&O.y<1.06&&abs(O.x)<.76&&(O.z>portas.w||O.z<portas.z))g=min(g,smoothstep(.003,.003+px*1.4,abs(abs(O.x)-.715)));
  c*=mix(.08,1.,g);float ao=COLOR.r;float poeira=smoothstep(.55,.2,O.y)*(.4+.6*ns(O.zy*9.));
  ALBEDO=mix(c,vec3(.05,.045,.04),poeira*.45);METALLIC=.25*(1.-poeira);ROUGHNESS=mix(.28,.75,poeira);SPECULAR=.5;CLEARCOAT=g*(1.-poeira*.8);CLEARCOAT_ROUGHNESS=.03;AO=ao;AO_LIGHT_AFFECT=.35;
  vec3 R=reflect(-v,n);float F=.05+.95*pow(1.-max(dot(n,v),0.),5.);
  EMISSION=(ALBEDO*difusa(P,n)*.32+brilho(P,R,.0)*F*1.5*g+brilho(P,normalize(R+n*.3),1.)*c*.35)*ao;}

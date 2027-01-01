render_mode cull_disabled;
#include "luz.gdshaderinc"
uniform vec3 cor:source_color=vec3(.5);uniform float metal=0.;uniform float aspero=.6;uniform vec3 luz:source_color=vec3(0.);uniform float forca=0.;
uniform sampler2D tex:source_color,repeat_enable,filter_linear_mipmap_anisotropic;uniform sampler2D nor:hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;uniform float escala=0.;uniform float tinge=0.;
varying float D;varying vec3 P;varying vec3 N;varying flat vec3 T;
void vertex(){D=perto(VERTEX);VERTEX=amassa(VERTEX);P=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;N=normalize((MODEL_MATRIX*vec4(NORMAL,0.)).xyz);T=INSTANCE_CUSTOM.rgb;}
void fragment(){vec3 n=normalize(N)*(FRONT_FACING?1.:-1.);vec3 v=normalize(CAMERA_POSITION_WORLD-P);vec3 c=tinge>.5?T:cor;
  if(D>.02){vec3 q=normalize(cross(dFdx(P),dFdy(P)));if(dot(q,v)<0.)q=-q;n=normalize(mix(n,q,min(D*1.6,.9)));NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);}
  if(escala>0.){vec3 w=abs(n);vec2 q=(w.y>w.x&&w.y>w.z?P.xz:w.x>w.z?P.zy*vec2(1.,-1.):P.xy*vec2(1.,-1.))*escala;vec3 t=texture(tex,q).rgb;c*=t*1.7;c*=.72+.45*ns(P.zy*.35+P.x);vec3 b=texture(nor,q).xyz*2.-1.;vec3 a=w.x>w.z?vec3(0,0,1):vec3(1,0,0);n=normalize(n+a*b.x*.5+vec3(0,1,0)*b.y*.5*(1.-w.y));NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);c*=mix(.5,1.,smoothstep(0.,1.1,P.y));}
  ALBEDO=c;METALLIC=metal;ROUGHNESS=aspero;float ao=max(COLOR.r,.0);AO=ao;AO_LIGHT_AFFECT=.3;
  vec3 R=reflect(-v,n);float F=mix(.05+.95*pow(1.-max(dot(n,v),0.),5.),1.,metal)*(1.-aspero)*(1.-aspero);
  EMISSION=luz*forca*step(D,.3)+(c*(1.-metal)*difusa(P,n)*.32+brilho(P,R,aspero)*F*mix(vec3(1.),c,metal))*ao;}

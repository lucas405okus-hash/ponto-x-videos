shader_type spatial;
#include "luz.gdshaderinc"
uniform float agita=1.;instance uniform vec4 quem=vec4(0.);
varying vec3 P;varying vec3 N;varying flat vec3 T;
void vertex(){float s=fract(INSTANCE_CUSTOM.r*97.3);float y=max(VERTEX.y-.1,0.);VERTEX.y+=abs(sin(TIME*(4.+s*2.)+s*40.))*.05*INSTANCE_CUSTOM.a*agita;VERTEX.x+=sin(TIME*1.6+s*50.)*.018*y;VERTEX.z+=sin(TIME*1.1+s*20.)*.012*y;
  P=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;N=normalize((MODEL_MATRIX*vec4(NORMAL,0.)).xyz);T=INSTANCE_CUSTOM.rgb+quem.rgb;}
vec3 pal(float i){vec3 k[10]={vec3(.25,.02,.02),vec3(.02,.05,.16),vec3(.03),vec3(.42,.4,.37),vec3(.05,.14,.08),vec3(.38,.2,.03),vec3(.16,.16,.17),vec3(.02,.13,.17),vec3(.3,.28,.26),vec3(.1,.03,.09)};return k[int(i*9.99)];}
vec3 pele(float i){vec3 k[5]={vec3(.36,.2,.13),vec3(.2,.1,.06),vec3(.5,.31,.22),vec3(.11,.055,.035),vec3(.3,.16,.1)};return k[int(i*4.99)];}
void fragment(){vec3 m=COLOR.rgb;vec3 c=pal(T.r)*step(.5,m.r)+mix(vec3(.02,.03,.07),vec3(.03,.03,.035),step(.5,T.g))*(T.g>.8?4.:1.)*step(.5,m.g)+pele(T.b)*step(.5,m.b);if(m.b>.5&&m.g>.15&&m.g<.5)c*=.22;if(m.b>.5&&m.r>.15&&m.r<.5)c*=vec3(.95,.55,.55);if(m.r+m.g+m.b<.5)c=vec3(.014,.01,.008);
  vec3 n=normalize(N);ALBEDO=c;ROUGHNESS=mix(.85,.5,step(.5,m.b));SPECULAR=.3;vec3 v=normalize(CAMERA_POSITION_WORLD-P);float b=pow(1.-max(dot(n,v),0.),2.5);EMISSION=c*difusa(P,n)*.36+c*(.035+.16*b)*(.5+.5*n.y+.3);}

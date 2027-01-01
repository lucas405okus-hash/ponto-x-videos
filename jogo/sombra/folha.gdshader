shader_type spatial;
render_mode cull_disabled;
#include "luz.gdshaderinc"
varying vec3 P;varying vec3 N;varying flat vec3 T;varying float H;
void vertex(){vec3 w=MODEL_MATRIX[3].xyz;H=VERTEX.y;float v=sin(TIME*1.3+w.x*.3+w.z*.17)+.5*sin(TIME*2.9+w.z*.9+VERTEX.x*3.);VERTEX.x+=v*.018*VERTEX.y;VERTEX.z+=v*.011*VERTEX.y;P=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;N=normalize((MODEL_MATRIX*vec4(NORMAL,0.)).xyz);T=INSTANCE_CUSTOM.rgb;}
void fragment(){vec3 n=normalize(mix(normalize(N)*(FRONT_FACING?1.:-1.),vec3(0.,1.,0.),.45));NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);vec3 c=T*(.55+.75*ns(P.xz*3.+P.y*2.))*mix(.35,1.1,clamp(H*.5,0.,1.));ALBEDO=c;ROUGHNESS=.75;SPECULAR=.25;BACKLIGHT=c*.6;EMISSION=c*difusa(P,n)*.4;}

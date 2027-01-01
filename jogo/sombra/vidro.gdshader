shader_type spatial;
render_mode cull_disabled,depth_draw_opaque;
#include "luz.gdshaderinc"
varying vec3 P;varying vec3 N;
void vertex(){P=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;N=normalize((MODEL_MATRIX*vec4(NORMAL,0.)).xyz);}
void fragment(){vec3 n=normalize(N);vec3 v=normalize(CAMERA_POSITION_WORLD-P);if(dot(n,v)<0.)n=-n;float F=.05+.95*pow(1.-max(dot(n,v),0.),5.);
  ALBEDO=vec3(.008,.012,.013);ROUGHNESS=.03;SPECULAR=.6;METALLIC=0.;ALPHA=clamp(.58+F,0.,1.);EMISSION=brilho(P,reflect(-v,n),0.)*F*1.6;}

shader_type spatial;
render_mode cull_disabled,alpha_to_coverage;
#include "luz.gdshaderinc"
uniform sampler2D cor:source_color,filter_linear_mipmap_anisotropic;uniform sampler2D nor:hint_normal,filter_linear_mipmap;uniform float relevo=0.;uniform int tipo=0;uniform float eu=0.;uniform vec3 camisa:source_color=vec3(1.); // 0 tecido, 1 pele, 2 cabelo, 3 olho
varying vec3 P;varying vec3 N;
void vertex(){P=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;N=normalize((MODEL_MATRIX*vec4(NORMAL,0.)).xyz);}
void fragment(){vec4 t=texture(cor,UV);float al=tipo==1?1.:clamp(t.a*(tipo==0?1.7:tipo==3?2.5:1.1),0.,1.);ALPHA=al;ALPHA_SCISSOR_THRESHOLD=.5;ALPHA_ANTIALIASING_EDGE=.3;ALPHA_TEXTURE_COORDINATE=UV*vec2(textureSize(cor,0));vec3 c=t.rgb;if(tipo==0&&t.a>.5&&t.a<.75)c*=camisa;if(eu>.5&&tipo==0&&t.a>.75&&t.a<.88)c=dot(camisa,vec3(.34))<.16?vec3(.62,.59,.52):vec3(.025);if(relevo>.5)NORMAL_MAP=texture(nor,UV).xyz;
  vec3 n=normalize(N)*(FRONT_FACING?1.:-1.);vec3 v=normalize(CAMERA_POSITION_WORLD-P);float b=pow(1.-max(dot(n,v),0.),3.);
  ROUGHNESS=tipo==1?.52:tipo==2?.55:tipo==3?.06:.9;SPECULAR=tipo==3?.6:tipo==1?.4:.22;ALBEDO=c;if(tipo==1)BACKLIGHT=vec3(.10,.03,.02)*c;if(tipo==0){RIM=.25;RIM_TINT=.8;}
  EMISSION=c*difusa(P,n)*.2+c*(.014+.07*b)*(.5+.5*n.y);}

shader_type spatial;
#include "luz.gdshaderinc"
varying vec3 P;varying vec3 N;varying flat vec3 T;
void vertex(){P=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;N=normalize((MODEL_MATRIX*vec4(NORMAL,0.)).xyz);T=INSTANCE_CUSTOM.rgb+floor(MODEL_MATRIX[3].xyz*.13)*.17;}
void fragment(){vec2 id=floor(UV),f=fract(UV);float r=h1(id+T.xy*31.+T.z*7.);vec3 n=normalize(N);vec3 v=normalize(CAMERA_POSITION_WORLD-P);if(dot(n,v)<0.)n=-n;
  ALBEDO=vec3(.015,.02,.025);ROUGHNESS=.08;SPECULAR=.6;vec3 e=vec3(0.);
  if(r>.62){vec3 w=mix(vec3(1.,.58,.25),vec3(.55,.75,1.),step(.92,r));vec2 par=(f-.5)+(-v.zy)*.12;float cort=smoothstep(.02,.0,abs(par.x)-.08-.3*h1(id*3.1+T.xz*9.));float teto=smoothstep(.1,.5,par.y+.25);e=w*(.25+.9*h1(id+T.zx*17.))*(.45+.55*teto)*mix(.45,1.,cort);}
  float F=.05+.95*pow(1.-max(dot(n,v),0.),5.);EMISSION=e*.9+brilho(P,reflect(-v,n),.2)*F*.4;}

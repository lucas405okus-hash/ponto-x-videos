shader_type spatial;
render_mode unshaded,blend_premul_alpha,depth_draw_never,cull_disabled,skip_vertex_transform,fog_disabled,shadows_disabled;
varying flat vec4 K;varying vec4 C;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}
void vertex(){K=INSTANCE_CUSTOM;C=COLOR;vec3 c=(VIEW_MATRIX*vec4(MODEL_MATRIX[3].xyz,1.)).xyz;vec2 e=VERTEX.xy*K.x;float s=sin(K.z),q=cos(K.z);
  if(K.y>1.5){vec3 up=(VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz;VERTEX=c+vec3(e.x,0.,0.)+up*e.y*K.w;}else VERTEX=c+vec3(e.x*q-e.y*s,e.x*s+e.y*q,0.);NORMAL=vec3(0.,0.,1.);}
void fragment(){vec2 U=UV*2.-1.;U.y=-U.y;float r=length(U);
  if(K.y<.5){float n=ns(U*2.2+K.w*17.)*.6+ns(U*5.+K.w*31.)*.4;float a=smoothstep(1.,.1,r+n*.95-.28)*C.a;ALBEDO=C.rgb*(.35+.4*U.y+1.05*n)*a;ALPHA=a;}
  else if(K.y<1.5){float g=exp(-r*r*7.)+.5*exp(-r*r*60.);ALBEDO=C.rgb*g*smoothstep(1.,.7,r);ALPHA=0.;}
  else if(K.y<2.5){float y=U.y*.5+.5,w=mix(1.,.12,y);ALBEDO=C.rgb*smoothstep(w,0.,abs(U.x))*smoothstep(0.,.5,y)*smoothstep(1.,.93,y)*y;ALPHA=0.;}
  else{ALBEDO=C.rgb*smoothstep(1.,0.,abs(U.x))*smoothstep(1.,.6,abs(U.y));ALPHA=0.;}}

shader_type canvas_item;
uniform sampler2D s:hint_screen_texture,repeat_disable,filter_linear;uniform float borrao=0.;
void fragment(){vec2 o=vec2(.5,.48),d=SCREEN_UV-o;float j=fract(sin(dot(FRAGCOORD.xy,vec2(12.98,78.2))+TIME)*43758.5);vec3 c=vec3(0.);
  if(borrao>.002){float k=borrao*smoothstep(.12,.7,length(d));for(int i=0;i<7;i++)c+=texture(s,o+d*(1.-k*(float(i)+j)/7.)).rgb;c/=7.;}else c=texture(s,SCREEN_UV).rgb;
  float a=dot(d,d);c.r=mix(c.r,texture(s,SCREEN_UV+d*a*.006).r,.6);c.b=mix(c.b,texture(s,SCREEN_UV-d*a*.006).b,.6);c*=1.-.5*smoothstep(.38,.95,length(d));float l=dot(c,vec3(.3,.59,.11));c=mix(c*vec3(.93,1.,1.05),c*vec3(1.05,1.,.93),smoothstep(.08,.6,l));c=mix(vec3(l),c,.96);c=mix(c,smoothstep(vec3(0.),vec3(1.),c),.28)+vec3(.006,.008,.012)*(1.-l);COLOR=vec4(c+(j-.5)*.022,1.);}

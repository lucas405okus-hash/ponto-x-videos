shader_type sky;
uniform sampler2D hdr:source_color,repeat_enable,filter_linear;uniform vec3 topo:source_color;uniform vec3 horiz:source_color;uniform vec3 luz:source_color;uniform vec3 astro=vec3(0.,.5,1.);uniform float dia=0.;uniform float forca=1.;uniform float gar=0.;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*ns(p);p=p*2.03+7.1;a*=.5;}return s;}
void sky(){vec3 d=EYEDIR;
  if(AT_CUBEMAP_PASS){COLOR=min(texture(hdr,SKY_COORDS).rgb,vec3(8.))*forca;}
  else{float y=max(d.y,0.);vec3 c=mix(horiz,topo,pow(y,.45));vec2 q=d.xz/(y+.12);vec2 w=vec2(TIME*.008,0.);float n=smoothstep(.42,.82,fbm(q*1.1+w+.6*fbm(q*2.+w)));float s=max(dot(d,normalize(astro)),0.);
    vec3 nc=mix(horiz*.8+luz*.03,luz*1.1+horiz*.3,dia*pow(s,3.));c=mix(c,nc,n*.8*smoothstep(0.,.12,y));float e=step(.9965,h1(floor(d.xy*260.)))*smoothstep(.35,.1,length(fract(d.xy*260.)-.5));c+=e*.5*(1.-n)*(1.-dia)*smoothstep(.15,.5,y);
    if(dia<.5)c+=vec3(.8,.9,1.)*(smoothstep(.9993,.9997,s)*1.6*(1.-n*.8)+pow(s,160.)*.14);else c+=vec3(1.,.42,.12)*(pow(s,8.)*.5+pow(s,300.)*3.*(1.-n*.6));
    COLOR=gar>.5?vec3(.01):c;}}

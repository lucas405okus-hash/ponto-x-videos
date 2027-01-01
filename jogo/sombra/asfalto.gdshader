shader_type spatial;
#include "luz.gdshaderinc"
uniform sampler2D cor:source_color,repeat_enable,filter_linear_mipmap_anisotropic;uniform sampler2D nor:hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;uniform sampler2D rug:repeat_enable,filter_linear_mipmap;
uniform sampler2D piso:source_color,repeat_enable,filter_linear_mipmap_anisotropic;uniform sampler2D reflexo:repeat_disable,filter_linear;uniform float chegada=201.;uniform float chuva=0.;global uniform float g_rural;uniform sampler2D terra:source_color,repeat_enable,filter_linear_mipmap_anisotropic;uniform sampler2D terran:hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;uniform sampler2D grama:source_color,repeat_enable,filter_linear_mipmap_anisotropic;uniform vec3 tomt:source_color=vec3(1.);uniform vec3 tomg:source_color=vec3(1.);uniform vec2 marca=vec2(-99.);uniform vec4 carro1=vec4(99.,99.,0.,2.);uniform vec4 carro2=vec4(99.,99.,0.,2.);uniform float esp=1.;
varying vec3 P;
void vertex(){P=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
float sombra(vec4 k){vec2 e=P.xz-k.xy;float c=cos(k.z),s=sin(k.z);e=vec2(e.x*c-e.y*s,e.x*s+e.y*c);vec2 q=max(abs(e)-vec2(.70,k.w-.3),0.);return 1.-.9*exp(-dot(q,q)*9.);}
void fragment(){vec3 v=normalize(CAMERA_POSITION_WORLD-P);float d=length(CAMERA_POSITION_WORLD-P),det=smoothstep(70.,6.,d);vec2 q=P.xz;float big=fbm(q*.16+3.),mid=fbm(q*1.1);vec3 c,b;float poc,r;
  if(g_gar>.5){c=texture(piso,q*.22).rgb*.2;b=vec3(0.);vec2 g=abs(fract(q/2.4)-.5);c*=1.-.6*smoothstep(.494,.499,max(g.x,g.y));c*=1.-.5*smoothstep(.5,.68,big);r=.3;poc=.55;}
  else{vec2 t=q*.28;c=mix(texture(cor,t).rgb,texture(cor,t*.37+.3).rgb,.4)*.62;b=(texture(nor,t).xyz*2.-1.)*det;r=texture(rug,t).r;float ax=abs(P.x);float gasto=.4+.6*smoothstep(.34,.56,fbm(q*2.3));
    c*=.75+.5*big;float rem=step(.72,ns(floor(q/vec2(3.1,7.3))*3.7))*step(ax,5.1);c*=1.-.14*rem;
    if(ax>6.4&&g_rural<.5){c=texture(piso,q*.3).rgb*.5*(1.-.5*smoothstep(.97,1.,fract(P.z/2.)));}
    c=mix(c,vec3(.55,.34,.03),smoothstep(.07,.05,g_rural>.5?max(ax,0.):abs(ax-.14))*(g_rural>.5?step(.55,fract(P.z/9.)):1.)*gasto*.9);c=mix(c,vec3(.55),smoothstep(.08,.06,abs(ax-5.3))*gasto*.85);
    float tm=smoothstep(.19,.1,abs(abs(ax-2.4)-.74))*step(-16.,P.z)*smoothstep(120.,0.,P.z)*(.5+.5*ns(vec2(P.x*30.,P.z*.4)));float nv=smoothstep(.2,.13,abs(abs(ax-2.4)-.74))*step(-14.,P.z)*smoothstep(0.,6.,(P.x<0.?marca.x:marca.y)-P.z)*(.75+.25*ns(vec2(P.x*44.,P.z*.9)));tm=max(tm,nv*1.1);c*=1.-.85*min(tm,1.1);r=mix(r,.4,tm*.6);
    if(ax<5.2){float s=step(abs(P.z-2.45),.09);s=max(s,step(abs(P.z-chegada),.5)*step(.5,fract((floor(P.x/.5)+floor((P.z-chegada)/.5))*.5)));c=mix(c,vec3(.6),s*(.45+.55*gasto));}
    poc=mix(.06,.34,g_molhado)+g_molhado*.62*smoothstep(.50,.60,big+.1*(mid-.5))-.12*tm;poc*=ax>6.4?.5:1.;
    if(g_rural>.5){float beira=ax-5.75-.5*(mid-.5)-.35*(ns(q*3.)-.5);float pt=P.z<-15.?smoothstep(23.,19.,ax+3.*(big-.5)):smoothstep(9.8,7.6,ax+2.5*(big-.5));
      vec3 tt=mix(texture(terra,q*.21).rgb,texture(terra,q*.073+.4).rgb,.45)*tomt;tt=mix(vec3(dot(tt,vec3(.3,.6,.1))),tt,.58);float trilha=smoothstep(.5,.2,abs(abs(ax-9.2)-.8))*step(P.z,-14.);tt*=.75+.5*big-.25*trilha;
      vec3 gg=mix(texture(grama,q*.31).rgb,texture(grama,q*.09).rgb,.4)*tomg*(.6+.8*mid);vec3 ch=mix(gg,tt,clamp(pt+.25*(mid-.5),0.,1.));float k=smoothstep(-.06,.10,beira);c=mix(c*mix(1.,.6,smoothstep(-.6,.0,beira)),ch,k);
      b=mix(b,(texture(terran,q*.21).xyz*2.-1.)*det*1.3,k);r=mix(r,.95,k);poc=mix(poc,clamp(smoothstep(.56,.66,big+.12*(mid-.5))*g_molhado*1.1-.15,0.,1.)*pt,k);c*=mix(1.,.6,k*poc);}
    c*=mix(1.,.55,clamp(poc*1.6,0.,1.));b.xy*=1.-.85*smoothstep(.4,.8,poc);
    if(chuva>.5){vec2 k=floor(q*3.),f=fract(q*3.)-.5;float a=fract(TIME*1.6+h1(k)*9.);float l=length(f);b.xy+=normalize(f+.001)*sin((l-a*.5)*60.)*smoothstep(.06,.0,abs(l-a*.5))*(1.-a)*det*.7;}}
  poc=clamp(poc,0.,1.);float so=sombra(carro1)*sombra(carro2);vec3 n=normalize(vec3(b.x*.35,1.,-b.y*.35));NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
  ALBEDO=c;ROUGHNESS=mix(r,.25,poc);SPECULAR=.35;AO=so;AO_LIGHT_AFFECT=.8;
  float F=mix(.05,1.,pow(1.-max(v.y,0.),4.2));vec2 uv=vec2(esp>.5?1.-SCREEN_UV.x:SCREEN_UV.x,SCREEN_UV.y);float sp=mix(.030,.005,poc)*(g_gar>.5?.6:1.);vec2 of=b.xy*mix(.05,.022,poc);vec3 e=vec3(0.);float ws=0.;
  for(int i=0;i<7;i++){float k=float(i)-3.;float w=exp(-k*k*.12);e+=min(texture(reflexo,uv+of+vec2(0.,k*sp)).rgb,vec3(1.6))*w;ws+=w;}
  EMISSION=c*difusa(vec3(P.x,0.,P.z),n)*.32*so+e/ws*F*mix(.25,1.25,poc)*mix(so,1.,.5);}

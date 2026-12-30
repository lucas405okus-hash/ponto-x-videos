shader_type spatial;
render_mode unshaded, cull_disabled;
// o sombreado anime corrigido pela exposição do mapa; "rival" puxa o uniforme para o vermelho
uniform sampler2D cor : source_color, filter_linear_mipmap;
uniform sampler2D brilho : source_color, hint_default_black, filter_linear_mipmap;
uniform vec3 sombra : source_color = vec3(0.62, 0.5, 0.62);
uniform vec3 tinta : source_color = vec3(0.86, 0.13, 0.1);
uniform float forca = 0.8;
uniform float rival = 1.0;
uniform float expo = 1.0;
void fragment() {
	vec3 n = normalize(FRONT_FACING ? NORMAL : -NORMAL);
	float l = smoothstep(0.02, 0.07, dot(n, normalize(vec3(-0.55, 0.45, 0.7))));
	float r = smoothstep(0.72, 0.80, 1.0 - max(dot(n, VIEW), 0.0)) * step(0.1, n.x);
	vec3 c = texture(cor, UV).rgb;
	float luz = dot(c, vec3(0.3, 0.55, 0.15));
	// pele e cores quentes ficam; azuis, verdes e cinzas viram uniforme rival
	float quente = smoothstep(0.08, 0.22, c.r - c.b);
	vec3 v = mix(mix(c, tinta * (luz * 1.4 + 0.04), 0.7), c, quente * 0.8);
	c = mix(c, v, rival);
	vec3 b = texture(brilho, UV).rgb;
	b = mix(b, vec3(1.0, 0.25, 0.12) * dot(b, vec3(0.4)), rival);
	ALBEDO = (c * mix(sombra, vec3(1.0), l) * forca + r * 0.12 + b) * expo;
}

shader_type spatial;
render_mode unshaded, cull_disabled;
// dois tons com luz fixa em relação à câmera: barato e igual em qualquer canto do cenário
uniform sampler2D cor : source_color, filter_linear_mipmap;
uniform sampler2D brilho : source_color, hint_default_black, filter_linear_mipmap;
uniform vec3 sombra : source_color = vec3(0.62, 0.58, 0.78);
uniform float forca = 0.82;
uniform float expo = 1.0;
void fragment() {
	vec3 n = normalize(FRONT_FACING ? NORMAL : -NORMAL);
	float l = smoothstep(0.02, 0.07, dot(n, normalize(vec3(-0.55, 0.45, 0.7))));
	float r = smoothstep(0.72, 0.80, 1.0 - max(dot(n, VIEW), 0.0)) * step(0.1, n.x);
	vec3 c = texture(cor, UV).rgb;
	ALBEDO = (c * mix(sombra, vec3(1.0), l) * forca + r * 0.12 + texture(brilho, UV).rgb) * expo;
}

shader_type spatial;
render_mode unshaded, cull_disabled;
// roupa solta: o mesmo sombreado em dois tons do personagem, com a cor vinda do vértice
uniform vec3 sombra : source_color = vec3(0.62, 0.58, 0.78);
uniform float forca = 0.82;
uniform float expo = 1.0;
varying vec3 tom;
void vertex() { tom = COLOR.rgb; }
void fragment() {
	vec3 n = normalize(FRONT_FACING ? NORMAL : -NORMAL);
	float l = smoothstep(0.02, 0.07, dot(n, normalize(vec3(-0.55, 0.45, 0.7))));
	ALBEDO = tom * mix(sombra, vec3(1.0), l) * forca * expo;
}

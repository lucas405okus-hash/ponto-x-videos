shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back, fog_disabled;
// Luz de recorte: borda acesa e um leve preenchimento para o inimigo não virar silhueta.
uniform vec3 borda : source_color = vec3(1.0, 0.45, 0.3);
uniform vec3 base : source_color = vec3(0.5, 0.6, 0.75);
uniform float forca = 0.2;
uniform float preenche = 0.012;

void fragment() {
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5);
	ALBEDO = borda * f * forca + base * preenche;
}

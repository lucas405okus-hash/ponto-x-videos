shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
uniform float expo = 1.0;
uniform vec3 cor : source_color = vec3(1.0, 0.35, 0.12);
uniform float forca = 1.0;
void fragment() {
	float faixa = smoothstep(0.86, 1.0, fract(UV.y * 14.0 - TIME * 0.5));
	float grade = smoothstep(0.94, 1.0, fract(UV.x * 60.0));
	float baixo = smoothstep(0.55, 1.0, UV.y);
	ALBEDO = cor * (0.09 + 0.16 * faixa + 0.1 * grade + 0.35 * baixo * baixo) * forca * expo;
}

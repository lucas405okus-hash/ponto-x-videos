shader_type spatial;
render_mode cull_back, depth_draw_never;
void fragment() {
	vec2 u = vec2(UV.x + UV.y, UV.x - UV.y) * 11.0;
	vec2 g = abs(fract(u) - 0.5);
	vec2 w = fwidth(u) + 0.0001;
	vec2 l = smoothstep(vec2(0.40) - w, vec2(0.45), g);
	float perto = max(l.x, l.y);
	ALBEDO = vec3(0.34, 0.36, 0.38);
	ALPHA = mix(perto, 0.22, clamp(max(w.x, w.y) * 1.6 - 0.3, 0.0, 1.0));
	METALLIC = 0.3;
	ROUGHNESS = 0.5;
}

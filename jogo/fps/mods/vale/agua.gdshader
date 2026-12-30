shader_type spatial;
render_mode depth_draw_opaque;
uniform sampler2D onda : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 fundo : source_color = vec3(0.05, 0.13, 0.13);
uniform vec3 raso : source_color = vec3(0.20, 0.24, 0.16);
varying vec3 pos;
void vertex() {
	pos = VERTEX;
	VERTEX.y += sin(TIME * 0.9 + pos.x * 0.5 + pos.z * 0.3) * 0.012;
}
void fragment() {
	vec2 u = pos.xz * 0.16;
	vec3 a = texture(onda, u + vec2(TIME * 0.030, TIME * 0.006)).rgb;
	vec3 b = texture(onda, u * 2.7 + vec2(TIME * 0.055, -TIME * 0.016)).rgb;
	vec2 n = (a.rg + b.rg - 1.0);
	float f = COLOR.r;
	float beira = 1.0 - smoothstep(0.0, 0.22, COLOR.r + n.x * 0.05);
	float espuma = smoothstep(0.52, 0.80, beira * (0.55 + b.g * 0.7) + sin(COLOR.r * 90.0 - TIME * 1.6) * 0.08 * beira);
	vec3 w = normalize(vec3(n.x * 0.55, 1.0, -n.y * 0.55));
	NORMAL = normalize((VIEW_MATRIX * vec4(w, 0.0)).xyz);
	float fr = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	ALBEDO = mix(mix(raso, fundo, smoothstep(0.05, 0.55, f)), vec3(0.62, 0.64, 0.62), espuma * 0.75);
	ALPHA = clamp(smoothstep(-0.02, 0.10, f) * 0.35 + smoothstep(0.05, 0.5, f) * 0.5 + fr * 0.6 + espuma * 0.3, 0.0, 0.97);
	ROUGHNESS = mix(0.07, 0.6, espuma);
	SPECULAR = 0.6;
}

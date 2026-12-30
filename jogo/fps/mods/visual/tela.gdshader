shader_type canvas_item;
uniform sampler2D tela : hint_screen_texture, filter_linear;

void fragment() {
	vec2 d = SCREEN_UV - 0.5;
	float r = dot(d, d);
	vec2 a = d * r * 0.008;
	vec3 c = vec3(texture(tela, SCREEN_UV - a).r, texture(tela, SCREEN_UV).g, texture(tela, SCREEN_UV + a).b);
	COLOR = vec4(c * (1.0 - smoothstep(0.12, 0.5, r) * 0.35), 1.0);
}

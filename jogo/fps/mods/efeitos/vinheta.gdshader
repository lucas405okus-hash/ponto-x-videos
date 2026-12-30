shader_type canvas_item;
render_mode blend_mix;
uniform vec3 cor : source_color = vec3(0.3, 1.0, 0.5);
uniform float forca = 0.0;

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float m = smoothstep(0.55, 1.35, length(p));
	COLOR = vec4(cor, m * forca);
}

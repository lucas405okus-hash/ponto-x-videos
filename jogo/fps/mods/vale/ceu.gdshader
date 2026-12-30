shader_type sky;
uniform sampler2D foto : filter_linear, repeat_enable;
uniform float giro = 0.0;
uniform float forca = 1.0;
uniform vec3 tinta = vec3(1.0);
void sky() {
	vec3 d = EYEDIR;
	vec2 u = vec2(fract(atan(d.x, -d.z) / TAU + 0.5 + giro), acos(clamp(max(d.y, 0.004), -1.0, 1.0)) / PI);
	vec3 c = textureLod(foto, u, 0.0).rgb;
	c = c * c;
	COLOR = min(c / max(vec3(1.0) - c, vec3(0.02)), vec3(20.0)) * forca * tinta;
}

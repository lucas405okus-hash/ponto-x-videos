shader_type sky;
uniform sampler2D foto : filter_linear, repeat_enable;
uniform float giro = 0.0;
uniform float forca = 1.0;
uniform vec3 tinta = vec3(1.0);
uniform vec3 beira = vec3(0.0);
uniform vec3 sol = vec3(0.0, 1.0, 0.0);
void sky() {
	vec3 d = EYEDIR;
	vec2 u = vec2(fract(atan(d.x, -d.z) / TAU + 0.5 + giro), acos(clamp(max(d.y, 0.004), -1.0, 1.0)) / PI / 0.515);
	vec3 c = textureLod(foto, u, 0.0).rgb;
	c = c * c;
	c = min(c / max(vec3(1.0) - c, vec3(0.05)), vec3(8.0)) * tinta;
	c = mix(c, vec3(1.45, 1.42, 1.50) * tinta, 0.5);
	float h = pow(1.0 - clamp(d.y, 0.0, 1.0), 3.5);
	float s = max(dot(normalize(d), sol), 0.0);
	c += beira * (h * 0.45 + pow(s, 5.0) * 0.5 + pow(s, 60.0) * 1.5);
	COLOR = c * forca;
}

shader_type sky;
// céu de dia assado por ferramentas/vale/ceu.py (meia esfera de cima)
uniform sampler2D foto : filter_linear, repeat_enable;
uniform float forca = 1.0;
void sky() {
	vec3 d = EYEDIR;
	vec2 u = vec2(fract(atan(d.x, -d.z) / TAU + 0.5), acos(clamp(max(d.y, 0.004), -1.0, 1.0)) / PI / 0.515);
	vec3 c = pow(textureLod(foto, u, 0.0).rgb, vec3(2.2)) * 1.6;
	if (AT_CUBEMAP_PASS) {
		// a luz que o céu joga no mapa é menos azul que o céu, para a sombra não ficar roxa
		c = mix(c, vec3(dot(c, vec3(0.25, 0.6, 0.15))) * vec3(1.06, 1.0, 0.95), 0.55) * 1.5;
	} else {
		// claro na tela: o AGX escurece e satura o azul
		c = (mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))), c, 0.86) + vec3(0.03, 0.06, 0.08)) * 2.2;
	}
	COLOR = c * forca;
}

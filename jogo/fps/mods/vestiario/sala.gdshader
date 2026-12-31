shader_type spatial;
render_mode unshaded, cull_disabled;
// chão (0), parede (1) e pódio (2) do vestiário, tudo sem luz de verdade para custar quase nada
uniform int parte = 0;
uniform float expo = 0.48;
uniform vec3 luz : source_color = vec3(1.0, 0.52, 0.13);
varying vec3 p;
void vertex() { p = VERTEX; }
float faixa(float x, float l, float s) { return 1.0 - smoothstep(l, l + s, abs(x)); }
void fragment() {
	vec3 c;
	float r = length(p.xz);
	if (parte == 1) {
		float a = atan(p.x, p.z) / 6.28318 * 22.0;
		float q = fract(a) - 0.5;
		float alt = p.y / 4.2 + 0.5;
		c = mix(vec3(0.030, 0.037, 0.055), vec3(0.075, 0.088, 0.125), smoothstep(0.0, 0.9, alt));
		c *= 0.72 + 0.28 * step(abs(q), 0.465);
		float porta = step(abs(q), 0.40) * step(0.05, alt) * step(alt, 0.60);
		c += porta * vec3(0.022, 0.027, 0.038);
		c -= porta * faixa(fract(alt * 40.0) - 0.5, 0.12, 0.05) * step(0.46, alt) * step(alt, 0.55) * step(abs(q), 0.2) * 0.05;
		float risco = faixa(alt - 0.665, 0.006, 0.004);
		float halo = exp(-abs(alt - 0.665) * 16.0);
		c += luz * (risco * 1.1 + halo * 0.16);
		float poste = faixa(abs(q) - 0.482, 0.006, 0.006) * step(alt, 0.66) * step(fract(a / 2.0), 0.5);
		c += vec3(0.35, 0.75, 1.0) * poste * 0.5;
	} else if (parte == 0) {
		vec2 g = abs(fract(p.xz * 1.25) - 0.5);
		float linha = smoothstep(0.482, 0.497, max(g.x, g.y));
		c = mix(vec3(0.085, 0.10, 0.14), vec3(0.03, 0.036, 0.052), smoothstep(0.6, 4.5, r));
		c *= 1.0 - linha * 0.45;
		c += luz * 0.30 * exp(-max(r - 0.95, 0.0) * 3.2);
	} else {
		c = mix(vec3(0.17, 0.19, 0.25), vec3(0.10, 0.115, 0.15), smoothstep(0.1, 0.9, r));
		c *= 1.0 - 0.6 * exp(-r * r * 9.0);
		c += luz * faixa(r - 0.80, 0.012, 0.01) * 0.9;
		if (p.y < 0.049) { c = mix(vec3(0.05), luz, 0.9); }
	}
	ALBEDO = c * expo;
}

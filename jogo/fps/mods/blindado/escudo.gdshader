shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;

uniform float dano = 0.0;
uniform float golpe = 0.0;
uniform vec2 ponto = vec2(0.5);

float hexagono(vec2 p) {
	vec2 r = vec2(1.0, 1.732);
	vec2 a = mod(p, r) - r * 0.5;
	vec2 b = mod(p - r * 0.5, r) - r * 0.5;
	vec2 g = abs(dot(a, a) < dot(b, b) ? a : b);
	return max(g.x, dot(g, normalize(r)));
}

vec2 sorteio(vec2 p) {
	return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453);
}

// distância até a borda entre células, para desenhar rachaduras
float rachas(vec2 p) {
	vec2 i = floor(p);
	float d1 = 8.0;
	float d2 = 8.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 c = i + vec2(float(x), float(y));
			float d = distance(p, c + sorteio(c));
			if (d < d1) {
				d2 = d1;
				d1 = d;
			} else if (d < d2) {
				d2 = d;
			}
		}
	}
	return d2 - d1;
}

void fragment() {
	vec2 m = UV * vec2(1.6, 2.1);
	float linha = smoothstep(0.42, 0.5, hexagono(m * 8.0));
	float fres = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0);
	vec2 borda = min(UV, 1.0 - UV) * vec2(1.6, 2.1);
	float aro = 1.0 - smoothstep(0.0, 0.05, min(borda.x, borda.y));
	float perto = 1.0 - smoothstep(0.0, 0.55, distance(m, ponto * vec2(1.6, 2.1)));
	float racha = 0.0;
	if (dano > 0.05) {
		float area = step(sorteio(floor(m * 2.5)).x, dano * 1.2);
		racha = (1.0 - smoothstep(0.0, 0.07, rachas(m * 3.5))) * area;
	}
	vec3 cor = mix(vec3(0.15, 0.75, 1.0), vec3(1.0, 0.35, 0.08), dano * dano);
	float a = 0.012 + linha * 0.055 + fres * 0.2 + aro * 0.45 + golpe * (0.08 + perto * (0.3 + linha));
	ALBEDO = cor * a + vec3(1.0, 0.9, 0.75) * racha * 0.45;
	ALPHA = 1.0;
}

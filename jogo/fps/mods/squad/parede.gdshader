shader_type spatial;
render_mode unshaded, shadows_disabled;
uniform float expo = 1.0;
uniform vec3 cor : source_color = vec3(0.2, 0.65, 1.0);
uniform float dano = 0.0;
varying vec3 p;
varying vec3 nl;
float acaso(vec2 v) {
	return fract(sin(dot(v, vec2(12.99, 78.23))) * 43758.5);
}
void vertex() {
	p = VERTEX;
	nl = NORMAL;
}
void fragment() {
	vec2 u = abs(nl.x) > 0.5 ? p.zy : p.xy;
	// placas em colmeia simples: fileiras deslocadas
	vec2 q = u * vec2(2.6, 3.0);
	q.x += 0.5 * mod(floor(q.y), 2.0);
	vec2 f = abs(fract(q) - 0.5);
	float junta = smoothstep(0.43, 0.48, max(f.x, f.y));
	float placa = 0.72 + 0.28 * acaso(floor(q));
	vec3 c = cor * (0.2 * placa + 0.05 * (u.y + 1.0));
	c = mix(c, cor * 0.62, junta * 0.8);
	c += cor * 0.14 * smoothstep(0.92, 1.0, fract(u.y * 0.4 - TIME * 0.35));
	// rachaduras: bordas de células tortas que aparecem com o dano
	vec2 g = floor(u * 3.4);
	vec2 h = fract(u * 3.4);
	float a = 9.0;
	float b = 9.0;
	for (int i = -1; i <= 1; i++) {
		for (int k = -1; k <= 1; k++) {
			vec2 o = vec2(float(i), float(k));
			float d = length(o + vec2(acaso(g + o), acaso(g + o + 17.3)) - h);
			if (d < a) { b = a; a = d; } else if (d < b) { b = d; }
		}
	}
	float racha = (1.0 - smoothstep(0.0, 0.02 + 0.035 * dano, b - a)) * step(0.05, dano);
	racha *= step(acaso(g * 0.5 + 3.1), dano * 1.4);
	c = mix(c, vec3(0.62, 0.75, 0.85), racha);
	c = mix(c, vec3(0.5, 0.2, 0.12) * 0.5, dano * 0.3);
	ALBEDO = c * expo;
}

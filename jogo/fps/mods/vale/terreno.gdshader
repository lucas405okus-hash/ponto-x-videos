shader_type spatial;
#define NIVEL 2
// 0 grama, 1 chão de mata, 2 trilha, 3 rocha, 4 seixos, 5 pátio. Leve: 4 leituras; Médio: 8; Alto: 9.
uniform sampler2DArray cor : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray nor : filter_linear_mipmap, repeat_enable;
uniform sampler2D mascara : filter_linear, repeat_disable;
uniform vec2 meia = vec2(96.0, 80.0);
uniform float agua_y = -3.12;
uniform float sombra = 1.0;
uniform float sombra_perto = 0.0;
uniform float sombra_longe = 60.0;
varying vec3 pos;
varying vec3 nm;
void vertex() {
	pos = VERTEX;
	nm = NORMAL;
}
vec2 lugar(int c, vec3 n) {
	if (c == 3) {
		return (abs(n.x) > abs(n.z) ? vec2(pos.z, -pos.y) : vec2(pos.x, -pos.y)) * 0.19;
	}
	return pos.xz * (c == 4 ? 0.42 : (c == 5 ? 0.25 : 0.31));
}
void fragment() {
	vec3 n = normalize(nm);
	vec2 uvm = (pos.xz + meia) / (meia * 2.0);
	vec3 mk = texture(mascara, uvm).rgb;
	float w[6];
	float rocha = smoothstep(0.80, 0.63, n.y + (mk.b - 0.5) * 0.28);
	float resto = 1.0 - rocha;
	w[0] = COLOR.r * resto; w[1] = COLOR.g * resto; w[2] = COLOR.b * resto; w[4] = COLOR.a * resto; w[5] = UV.x * resto; w[3] = rocha * 1.15;
	int a = 0; int b = 1;
	if (w[1] > w[0]) { a = 1; b = 0; }
	int d = -1;
	for (int i = 2; i < 6; i++) {
		if (w[i] > w[a]) { d = b; b = a; a = i; }
		else if (w[i] > w[b]) { d = b; b = i; }
		else if (d < 0 || w[i] > w[d]) { d = i; }
	}
	vec2 ua = lugar(a, n); vec2 ub = lugar(b, n);
	vec2 dx = dFdx(pos.xz) * 0.31; vec2 dy = dFdy(pos.xz) * 0.31;
	vec2 dxa = a == 3 ? dFdx(ua) : dx; vec2 dya = a == 3 ? dFdy(ua) : dy;
	if (a == 3) { dxa = clamp(dxa, -0.2, 0.2); dya = clamp(dya, -0.2, 0.2); }
	vec2 dxb = b == 3 ? dxa : dx; vec2 dyb = b == 3 ? dya : dy;
	vec3 ca = textureGrad(cor, vec3(ua, float(a)), dxa, dya).rgb;
	vec3 cb = textureGrad(cor, vec3(ub, float(b)), dxb, dyb).rgb;
	const vec3 L = vec3(0.4, 0.45, 0.15);
	float ha = w[a] + dot(ca, L) * 1.1; float hb = w[b] + dot(cb, L) * 1.1;
	hb = w[b] < 0.02 ? -1.0 : hb;
	float topo = max(ha, hb) - 0.16;
	float pa = max(ha - topo, 0.0); float pb = max(hb - topo, 0.0);
	float s = pa + pb;
	vec3 c = (ca * pa + cb * pb) / s;
	float longe = length(VERTEX);
	float rug = 0.92;
#if NIVEL > 0
	vec3 na = textureGrad(nor, vec3(ua, float(a)), dxa, dya).rgb;
	vec3 nb = textureGrad(nor, vec3(ub, float(b)), dxb, dyb).rgb;
	vec3 t = (na * pa + nb * pb) / s;
	rug = t.b;
	vec2 q = (t.rg * 2.0 - 1.0) * 1.15;
	vec3 nd = a == 3 ? (abs(n.x) > abs(n.z) ? vec3(0.0, q.y, q.x) : vec3(q.x, q.y, 0.0)) : vec3(q.x, 0.0, -q.y);
	n = normalize(n + nd);
#endif
#if NIVEL > 1
	// segunda escala da camada principal: quebra a repetição ao longe
	vec3 c2 = textureGrad(cor, vec3(ua * 0.23 + 0.37, float(a)), dxa * 0.23, dya * 0.23).rgb;
	c = mix(c, c * (0.35 + dot(c2, L) / max(dot(ca, L), 0.05) * 0.65), smoothstep(6.0, 40.0, longe) * 0.75);
#endif
	c *= mix(vec3(0.74, 0.80, 0.70), vec3(1.22, 1.14, 1.06), mk.b);
	float molhado = smoothstep(agua_y + 0.42, agua_y + 0.06, pos.y);
	c *= mix(1.0, 0.5, molhado);
	rug = mix(rug, 0.34, molhado);
	float dentro = step(0.0, uvm.x) * step(uvm.x, 1.0) * step(0.0, uvm.y) * step(uvm.y, 1.0);
	float ao = mix(UV.y, mk.r, dentro);
	float k = max(sombra_perto, smoothstep(sombra_longe * 0.75, sombra_longe, longe)) * sombra * dentro;
	ALBEDO = c * mix(1.0, ao, 0.45) * mix(1.0, 0.36 + 0.64 * mk.g, k);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ROUGHNESS = rug;
	SPECULAR = 0.3;
	AO = ao;
	AO_LIGHT_AFFECT = 0.2;
}

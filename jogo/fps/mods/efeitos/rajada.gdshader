shader_type spatial;
// Partículas sem simulação: cada quadrado calcula onde está a partir da idade da rajada.
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, skip_vertex_transform, shadows_disabled, fog_disabled;
uniform sampler2D fumaca : source_color, filter_linear;
uniform float idade = 0.0;
uniform float piso = -1000.0;
varying flat float tipo;
varying flat vec2 quadro;
varying float resto;
varying float forca;

void vertex() {
	float a = idade - CUSTOM0.w;
	float vida = CUSTOM1.z;
	float t = clamp(a / vida, 0.0, 1.0);
	float arrasto = max(CUSTOM2.x, 0.01);
	float e = exp(-arrasto * a);
	vec3 p = (MODEL_MATRIX * vec4(VERTEX + CUSTOM0.xyz * (1.0 - e) / arrasto, 1.0)).xyz;
	vec3 v = mat3(MODEL_MATRIX) * CUSTOM0.xyz * e;
	p.y -= 0.5 * CUSTOM1.w * a * a;
	v.y -= CUSTOM1.w * a;
	if (p.y < piso) {
		p.y = piso + (piso - p.y) * 0.3;
	}
	float raio = mix(CUSTOM1.x, CUSTOM1.y, 1.0 - (1.0 - t) * (1.0 - t));
	vec3 vp = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
	vec2 canto = UV;
	if (CUSTOM2.y > 0.0) {
		vec3 vv = mat3(VIEW_MATRIX) * v;
		vec2 d = normalize(vv.xy + vec2(0.0001));
		vp.xy += d * canto.x * (raio + length(vv.xy) * CUSTOM2.y) + vec2(-d.y, d.x) * canto.y * raio;
	} else {
		float g = UV2.y + a * (UV2.y - 3.0) * 0.25;
		vp.xy += mat2(vec2(cos(g), sin(g)), vec2(-sin(g), cos(g))) * canto * raio;
	}
	if (CUSTOM2.z == 1.0) {
		vp.z += min(raio * 0.6, max(-vp.z - 0.3, 0.0));
	}
	VERTEX = (a < 0.0 || a >= vida) ? vec3(0.0) : vp;
	tipo = CUSTOM2.z;
	quadro = vec2(mod(UV2.x, 2.0), floor(UV2.x / 2.0)) * 0.5;
	resto = t;
	forca = CUSTOM2.w;
}

void fragment() {
	float d = length(UV);
	float m;
	float cobre = 0.0;
	vec3 cor = COLOR.rgb * forca;
	if (tipo == 1.0) {
		vec4 f = texture(fumaca, quadro + (UV * 0.5 + 0.5) * 0.5);
		m = f.a * smoothstep(0.0, 0.12, resto) * (1.0 - resto) * COLOR.a;
		cor *= f.r;
		cobre = m;
	} else if (tipo == 3.0) {
		m = smoothstep(1.0, 0.6, d) * (1.0 - smoothstep(0.7, 1.0, resto)) * COLOR.a;
		cobre = m;
	} else {
		float g = max(1.0 - d, 0.0);
		m = (tipo == 0.0 ? smoothstep(0.0, 0.5, g) : g * g) * (1.0 - resto * resto) * COLOR.a;
	}
	ALBEDO = cor * m;
	ALPHA = cobre;
}

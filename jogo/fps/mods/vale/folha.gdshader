shader_type spatial;
render_mode cull_disabled, depth_prepass_alpha;
#define NIVEL 2
// árvore, arbusto e mato: recorte, vento no vértice e troca de nível por distância de cada planta
uniform sampler2D cor : source_color, filter_linear_mipmap;
uniform sampler2D nor : hint_normal, filter_linear_mipmap;
uniform float de = 0.0;
uniform float ate = 9999.0;
uniform float faixa = 3.0;
uniform float encolhe = 0.0;
uniform float vento = 1.0;
uniform vec3 olho_sombra;
varying float some;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float d = distance(o.xz, CAMERA_POSITION_WORLD.xz);
	some = 0.0;
	if (encolhe > 0.0) {
		VERTEX *= 1.0 - smoothstep(ate - faixa, ate, d + fract(o.x * 7.3 + o.z * 3.1) * faixa * 0.6);
	} else {
		some = max(smoothstep(ate - faixa, ate, d), 1.0 - smoothstep(de - faixa, de, d + 0.001));
		if (de <= 0.0) { some = smoothstep(ate - faixa, ate, d); }
		if (d > ate + 0.5 || d < de - faixa - 0.5) { VERTEX = vec3(0.0); }
	}
	float f = TIME * 1.3 + o.x * 0.35 + o.z * 0.27;
	float b = (sin(f) + 0.5 * sin(f * 2.3 + VERTEX.x * 1.7)) * UV2.y * vento;
	VERTEX.x += b * 0.42;
	VERTEX.z += b * 0.26;
	VERTEX.y += sin(f * 1.9 + VERTEX.z * 2.0) * UV2.y * vento * 0.18;
}
void fragment() {
	vec4 t = texture(cor, UV);
	float h = fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))));
	if (some > h) { discard; }
	float casca = 1.0 - UV2.x;
	vec3 c = t.rgb * COLOR.rgb * mix(0.55, 1.0, COLOR.a);
	ALBEDO = c;
	ALPHA = t.a * (1.0 + clamp(length(VERTEX) * 0.009, 0.0, 0.45));
	ALPHA_SCISSOR_THRESHOLD = 0.42;
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
#if NIVEL > 0
	NORMAL_MAP = texture(nor, UV).rgb;
	NORMAL_MAP_DEPTH = 0.8;
	BACKLIGHT = c * 0.75 * (1.0 - casca);
#endif
	ROUGHNESS = 0.82;
	SPECULAR = 0.25;
	AO = mix(0.35, 1.0, COLOR.a);
}

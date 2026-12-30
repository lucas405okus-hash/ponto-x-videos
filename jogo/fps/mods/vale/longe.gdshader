shader_type spatial;
render_mode cull_disabled, world_vertex_coords;
// impostor: um retângulo por árvore, com a foto do ângulo mais perto entre 8
uniform sampler2D cor : source_color, filter_linear_mipmap;
uniform sampler2D nor : filter_linear_mipmap;
uniform float de = 60.0;
uniform float faixa = 4.0;
varying vec3 dir;
varying vec3 lado;
varying float some;
varying float base;
varying vec3 tinta;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	vec3 d = CAMERA_POSITION_WORLD - o;
	float dist = length(d.xz);
	dir = normalize(vec3(d.x, 0.0, d.z) + vec3(0.0001));
	lado = vec3(dir.z, 0.0, -dir.x);
	float giro = atan(MODEL_MATRIX[2].x, MODEL_MATRIX[2].z);
	float k = mod(floor((atan(dir.x, dir.z) - giro) / 0.7853982 + 0.5) + 16.0, 8.0);
	float e = length(MODEL_MATRIX[1].xyz);
	vec4 i = INSTANCE_CUSTOM;
	VERTEX = o + lado * (UV.x - 0.5) * i.y * e + vec3(0.0, (1.0 - UV.y) * i.z * e, 0.0);
	base = 1.0 - UV.y;
	UV = vec2((k + UV.x) / 8.0, (i.x + UV.y) / 4.0);
	some = 1.0 - smoothstep(de - faixa, de, dist);
	if (dist < de - faixa) { VERTEX = o; }
	tinta = COLOR.rgb;
}
void fragment() {
	vec4 t = texture(cor, UV);
	float h = fract(52.9829189 * fract(dot(floor(FRAGCOORD.xy), vec2(0.06711056, 0.00583715))));
	if (1.0 - some < h) { discard; }
	vec3 n = texture(nor, UV).rgb * 2.0 - 1.0;
	vec3 w = normalize(lado * n.x + vec3(0.0, n.y + 0.45, 0.0) + dir * max(n.z, 0.15));
	ALBEDO = mix(vec3(dot(t.rgb, vec3(0.3, 0.6, 0.1))), t.rgb, 0.8) * vec3(0.92, 0.95, 1.0) * tinta * mix(0.35, 0.8, smoothstep(0.0, 0.55, base));
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = 0.4;
	NORMAL = normalize((VIEW_MATRIX * vec4(w, 0.0)).xyz);
	BACKLIGHT = t.rgb * 0.2;
	ROUGHNESS = 0.9;
	SPECULAR = 0.15;
}

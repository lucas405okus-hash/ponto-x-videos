shader_type spatial;
// Metal pintado com desgaste: cor da paleta, relevo e rugosidade por ruído (materiais PBR).
uniform sampler2D paleta : source_color, filter_nearest;
uniform sampler2D ruido : repeat_enable, filter_linear_mipmap;
uniform sampler2D relevo : hint_normal, repeat_enable, filter_linear_mipmap;
uniform float metal = 0.8;
uniform float aspereza = 0.38;
uniform float escala = 5.0;
uniform float gasto = 0.35;
uniform float brilho = 1.0;
uniform float corte = 1.0;
varying vec3 lp;
varying vec3 ln;

void vertex() {
	lp = VERTEX;
	ln = NORMAL;
	Z_CLIP_SCALE = corte;
}

void fragment() {
	vec3 a = abs(ln);
	vec2 uv = a.x > a.y && a.x > a.z ? lp.zy : (a.y > a.z ? lp.xz : lp.xy);
	uv *= escala;
	float n = texture(ruido, uv).r;
	float fino = texture(ruido, uv * 5.0).r;
	vec3 cor = texture(paleta, UV).rgb * brilho;
	float risco = smoothstep(0.62, 0.78, n) * gasto;
	cor *= mix(0.72, 1.12, fino);
	ALBEDO = mix(cor, vec3(0.42, 0.41, 0.39), risco * metal);
	METALLIC = metal * mix(0.8, 1.0, risco);
	ROUGHNESS = clamp(aspereza + (fino - 0.5) * 0.35 - risco * 0.12, 0.08, 1.0);
	NORMAL_MAP = texture(relevo, uv * 3.0).xyz;
	NORMAL_MAP_DEPTH = 0.45;
	SPECULAR = 0.5;
}

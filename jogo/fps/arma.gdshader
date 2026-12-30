shader_type spatial;
// Armas, luvas e mangas: cor, normal e ORM assados no Blender, mais um relevo fino repetido para perto.
uniform sampler2D cor : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D orm : hint_default_white, filter_linear_mipmap;
uniform sampler2D detalhe : hint_normal, repeat_enable, filter_linear_mipmap;
uniform float escala = 14.0;
uniform float fino = 0.25;
uniform float brilho = 1.0;
uniform float corte = 1.0;

void vertex() {
	Z_CLIP_SCALE = corte;
}

void fragment() {
	vec3 o = texture(orm, UV).rgb;
	vec2 n = texture(normal, UV).xy + (texture(detalhe, UV * escala).xy - 0.5) * fino * (1.0 - o.b * 0.7);
	ALBEDO = texture(cor, UV).rgb * brilho;
	AO = o.r;
	AO_LIGHT_AFFECT = 0.35;
	ROUGHNESS = o.g;
	METALLIC = o.b;
	SPECULAR = 0.35;
	NORMAL_MAP = vec3(n, 1.0);
}

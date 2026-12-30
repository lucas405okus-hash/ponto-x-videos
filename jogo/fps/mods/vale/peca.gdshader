shader_type spatial;
//PEDRA
#ifdef PEDRA
uniform sampler2DArray chao : source_color, filter_linear_mipmap, repeat_enable;
#endif
uniform sampler2D cor : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : hint_normal, filter_linear_mipmap;
uniform sampler2D orm : filter_linear_mipmap;
uniform float metal = 1.0;
uniform float tom = 1.0;
void fragment() {
	vec3 o = texture(orm, UV).rgb;
	float ao = COLOR.a;
	ALBEDO = texture(cor, UV).rgb * COLOR.rgb * tom * mix(0.5, 1.0, ao * o.r);
#ifdef PEDRA
	// grão fino de perto: a foto da pedra sozinha fica borrada a um metro
	vec3 g = texture(chao, vec3(UV * 9.0, 3.0)).rgb;
	ALBEDO *= mix(1.0, dot(g, vec3(0.4, 0.45, 0.15)) * 2.3 + 0.08, 0.7);
#endif
	NORMAL_MAP = texture(nor, UV).rgb;
	ROUGHNESS = o.g;
	METALLIC = o.b * metal;
	AO = o.r * ao;
}

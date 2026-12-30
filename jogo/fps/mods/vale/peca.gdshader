shader_type spatial;
uniform sampler2D cor : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D nor : hint_normal, filter_linear_mipmap;
uniform sampler2D orm : filter_linear_mipmap;
uniform float metal = 1.0;
uniform float tom = 1.0;
void fragment() {
	vec3 o = texture(orm, UV).rgb;
	float ao = COLOR.a;
	ALBEDO = texture(cor, UV).rgb * COLOR.rgb * tom * mix(0.5, 1.0, ao * o.r);
	NORMAL_MAP = texture(nor, UV).rgb;
	ROUGHNESS = o.g;
	METALLIC = o.b * metal;
	AO = o.r * ao;
}

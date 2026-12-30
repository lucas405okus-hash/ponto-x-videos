shader_type spatial;
uniform sampler2DArray cor : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray nor : filter_linear_mipmap, repeat_enable;
uniform float lampada = 1.0;
varying flat float camada;
varying float brilho;
varying float alto;
void vertex() {
	camada = floor(UV2.x + 0.5);
	brilho = UV2.y;
}
void fragment() {
	vec3 u = vec3(UV, camada);
	vec3 c = texture(cor, u).rgb * COLOR.rgb * COLOR.rgb * 1.15;
	vec3 n = texture(nor, u).rgb;
	c *= mix(0.45, 1.0, COLOR.a);
	ALBEDO = c;
	NORMAL_MAP = vec3(n.rg, 1.0);
	ROUGHNESS = clamp(n.b * 0.95 + 0.05, 0.25, 1.0);
	METALLIC = (camada == 5.0 || camada == 6.0) ? 0.45 : 0.0;
	AO = COLOR.a;
	EMISSION = c * brilho * vec3(1.0, 0.78, 0.52) * lampada;
}

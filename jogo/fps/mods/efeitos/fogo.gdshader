shader_type spatial;
// Quadro de uma folha 4x4 sempre virado para a câmera.
render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D folha : source_color, filter_linear;
uniform float quadro = 0.0;
uniform float giro = 0.0;
uniform float forca = 1.0;

void vertex() {
	vec3 centro = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float s = length(MODEL_MATRIX[0].xyz);
	vec2 c = mat2(vec2(cos(giro), sin(giro)), vec2(-sin(giro), cos(giro))) * VERTEX.xy * s;
	vec3 vp = centro + vec3(c, 0.0);
	vp.z += min(s * 0.35, max(-vp.z - 0.4, 0.0));
	POSITION = PROJECTION_MATRIX * vec4(vp, 1.0);
}

void fragment() {
	float q = min(floor(quadro), 15.0);
	float r = min(q + 1.0, 15.0);
	vec4 a = texture(folha, (UV + vec2(mod(q, 4.0), floor(q / 4.0))) * 0.25);
	vec4 b = texture(folha, (UV + vec2(mod(r, 4.0), floor(r / 4.0))) * 0.25);
	vec4 c = mix(a, b, fract(quadro));
	float quente = smoothstep(0.15, 0.7, c.r);
	ALBEDO = c.rgb * c.a * mix(1.0, forca, quente);
	ALPHA = c.a * mix(0.95, 0.55, quente);
}

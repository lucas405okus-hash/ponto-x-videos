shader_type spatial;
// Luz falsa: 0 = feixe em pé virado para a câmera, 1 = disco, 2 = anel de choque, 3 = clarão.
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform int forma = 1;
uniform vec3 cor : source_color = vec3(1.0);
uniform float forca = 1.0;

void vertex() {
	if (forma == 0) {
		vec3 centro = MODEL_MATRIX[3].xyz;
		vec3 lado = normalize(cross(vec3(0.0, 1.0, 0.0), INV_VIEW_MATRIX[3].xyz - centro));
		vec3 p = centro + lado * VERTEX.x * length(MODEL_MATRIX[0].xyz) + vec3(0.0, VERTEX.y * length(MODEL_MATRIX[1].xyz), 0.0);
		POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0);
	} else if (forma == 3) {
		vec3 centro = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
		POSITION = PROJECTION_MATRIX * vec4(centro + VERTEX * length(MODEL_MATRIX[0].xyz), 1.0);
	}
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float d = length(p);
	float m;
	if (forma == 0) {
		m = pow(max(1.0 - abs(p.x), 0.0), 2.5) * pow(UV.y, 1.6) * smoothstep(1.0, 0.85, UV.y);
	} else if (forma == 2) {
		m = smoothstep(0.55, 0.9, d) * smoothstep(1.0, 0.92, d);
	} else {
		m = pow(max(1.0 - d, 0.0), 2.0);
	}
	ALBEDO = cor * m * forca;
}

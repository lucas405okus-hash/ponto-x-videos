shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
void vertex() { VERTEX += NORMAL * 0.0028; }
void fragment() { ALBEDO = vec3(0.006, 0.005, 0.011); }

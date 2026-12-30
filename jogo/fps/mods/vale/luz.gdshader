shader_type spatial;
render_mode unshaded;
uniform float forca = 1.0;
void fragment() {
	ALBEDO = COLOR.rgb * COLOR.rgb * forca;
}

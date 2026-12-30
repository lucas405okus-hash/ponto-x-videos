extends RefCounted
# Modelo do drone montado uma vez e dividido entre todos. Frente em +Z, centro na origem.

const OLHO := Vector3(0, -0.02, 0.43)
const ROTORES: Array[Vector3] = [Vector3(0.52, 0.09, 0.42), Vector3(-0.52, 0.09, 0.42), Vector3(0.5, 0.09, -0.46), Vector3(-0.5, 0.09, -0.46)]

const HELICE := "shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x) + TIME * 47.0 * UV2.x;
	float pas = pow(abs(cos(a)), 6.0);
	float disco = smoothstep(1.0, 0.92, r) * smoothstep(0.1, 0.2, r);
	ALBEDO = mix(vec3(0.34, 0.37, 0.4), vec3(1.0, 0.45, 0.08), step(0.86, r));
	ALPHA = disco * (0.13 + 0.38 * pas + 0.25 * step(0.86, r));
}"

static var corpo: ArrayMesh
static var helices: ArrayMesh


static func _mat(cor: Color, metal: float, aspereza: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.metallic = metal
	m.roughness = aspereza
	m.roughness_texture = Player.textura("metal_rough.jpg", Player.ruido(false))
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE * 2.5
	m.rim_enabled = true
	m.rim = 0.8
	return m


static func _brilho(cor: Color, forca: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor * 0.4
	m.emission_enabled = true
	m.emission = cor
	m.emission_energy_multiplier = forca
	return m


static func _por(st: SurfaceTool, malha: PrimitiveMesh, pos: Vector3, giro := Vector3.ZERO, escala := Vector3.ONE) -> void:
	st.append_from(malha, 0, Transform3D(Basis.from_euler(giro) * Basis.from_scale(escala), pos))


static func _caixa(x: float, y: float, z: float) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = Vector3(x, y, z)
	return b


static func _cil(baixo: float, topo: float, h: float, lados := 8) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.bottom_radius = baixo
	c.top_radius = topo
	c.height = h
	c.radial_segments = lados
	c.rings = 0
	return c


static func _bola(r: float, lados: int, aneis: int) -> SphereMesh:
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 2.0
	s.radial_segments = lados
	s.rings = aneis
	return s


static func _anel(dentro: float, fora: float, voltas: int, lados: int) -> TorusMesh:
	var t := TorusMesh.new()
	t.inner_radius = dentro
	t.outer_radius = fora
	t.rings = voltas
	t.ring_segments = lados
	return t


static func montar() -> void:
	if corpo:
		return
	var escuro := SurfaceTool.new()
	var claro := SurfaceTool.new()
	var laranja := SurfaceTool.new()
	var olho := SurfaceTool.new()
	for st: SurfaceTool in [escuro, claro, laranja, olho]:
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var deita := Vector3(PI / 2, 0, 0)

	# fuselagem
	_por(escuro, _bola(0.27, 14, 7), Vector3.ZERO, Vector3.ZERO, Vector3(1.0, 0.62, 1.25))
	_por(claro, _cil(0.19, 0.11, 0.09, 8), Vector3(0, 0.17, -0.03))
	_por(escuro, _caixa(0.24, 0.12, 0.22), Vector3(0, -0.17, -0.08))
	_por(claro, _caixa(0.3, 0.09, 0.18), Vector3(0, 0.02, -0.33))
	_por(laranja, _caixa(0.07, 0.025, 0.3), Vector3(0, 0.222, -0.04))
	for s: float in [-1.0, 1.0]:
		_por(laranja, _caixa(0.025, 0.055, 0.3), Vector3(0.262 * s, 0.025, -0.02), Vector3(0, 0.08 * s, 0))
		_por(claro, _caixa(0.09, 0.11, 0.26), Vector3(0.22 * s, -0.06, 0.04), Vector3(0, 0, 0.35 * s))
		# canhões
		_por(escuro, _cil(0.035, 0.035, 0.34, 8), Vector3(0.13 * s, -0.17, 0.2), deita)
		_por(claro, _cil(0.048, 0.048, 0.07, 8), Vector3(0.13 * s, -0.17, 0.36), deita)
		# trem de pouso
		_por(claro, _cil(0.018, 0.018, 0.5, 6), Vector3(0.2 * s, -0.33, -0.02), deita)
		for z: float in [-0.14, 0.1]:
			_por(escuro, _cil(0.016, 0.016, 0.23, 6), Vector3(0.155 * s, -0.23, z), Vector3(0, 0, 0.45 * s))
		_por(escuro, _cil(0.008, 0.004, 0.2, 5), Vector3(0.08 * s, 0.27, -0.3), Vector3(-0.45, 0, -0.25 * s))
		_por(laranja, _bola(0.016, 6, 3), Vector3(0.104 * s, 0.36, -0.342))

	# braços, motores e protetores
	for p in ROTORES:
		var plano := Vector3(p.x, 0, p.z)
		var comp := plano.length() - 0.14
		var ang := atan2(p.x, p.z)
		var meio := plano.normalized() * (0.14 + comp * 0.5)
		_por(claro, _caixa(0.075, 0.045, comp), meio, Vector3(0, ang, 0))
		_por(laranja, _caixa(0.082, 0.052, 0.07), meio, Vector3(0, ang, 0))
		_por(escuro, _cil(0.075, 0.06, 0.13, 10), plano + Vector3.UP * 0.015)
		_por(laranja, _cil(0.064, 0.064, 0.018, 10), plano + Vector3.UP * 0.05)
		_por(claro, _cil(0.022, 0.008, 0.06, 6), plano + Vector3.UP * 0.11)
		_por(escuro, _anel(0.265, 0.295, 24, 4), p)
		for k in 3:
			var d := Basis(Vector3.UP, ang + PI + (k - 1) * 1.9) * Vector3(0, 0, 0.14)
			_por(escuro, _caixa(0.016, 0.012, 0.28), plano + d + Vector3.UP * 0.055, Vector3(0, ang + (k - 1) * 1.9, 0))

	# olho
	_por(claro, _cil(0.15, 0.125, 0.11, 14), Vector3(0, -0.02, 0.33), deita)
	_por(escuro, _anel(0.092, 0.14, 16, 6), OLHO + Vector3(0, 0, -0.035), deita)
	_por(olho, _bola(0.095, 14, 7), OLHO + Vector3(0, 0, -0.045))
	_por(laranja, _caixa(0.2, 0.035, 0.11), Vector3(0, 0.125, 0.37), Vector3(0.3, 0, 0))

	corpo = ArrayMesh.new()
	var mats := [_mat(Color(0.17, 0.185, 0.21), 0.65, 0.42), _mat(Color(0.38, 0.4, 0.44), 0.7, 0.35),
		_mat(Color(0.95, 0.36, 0.04), 0.35, 0.55), _brilho(Color(1.0, 0.07, 0.02), 1.4)]
	mats[2].emission_enabled = true
	mats[2].emission = Color(0.9, 0.3, 0.02)
	mats[2].emission_energy_multiplier = 0.8
	var lista: Array[SurfaceTool] = [escuro, claro, laranja, olho]
	for i in lista.size():
		lista[i].commit(corpo)
		corpo.surface_set_material(i, mats[i])

	var h := SurfaceTool.new()
	h.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in ROTORES.size():
		var sentido := 1.0 if i == 0 or i == 3 else -1.0
		for v: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
			h.set_normal(Vector3.UP)
			h.set_uv(v)
			h.set_uv2(Vector2(sentido, 0))
			h.add_vertex(ROTORES[i] + Vector3(v.x - 0.5, 0.005, v.y - 0.5) * 0.52)
	helices = h.commit()
	var sh := Shader.new()
	sh.code = HELICE
	var mh := ShaderMaterial.new()
	mh.shader = sh
	helices.surface_set_material(0, mh)


static func triangulos() -> int:
	var n := 0
	for m: ArrayMesh in [corpo, helices]:
		for s in m.get_surface_count():
			var i := m.surface_get_array_index_len(s)
			n += (i if i > 0 else m.surface_get_array_len(s)) / 3
	return n

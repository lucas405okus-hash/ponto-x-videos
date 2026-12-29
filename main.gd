extends Node3D
var rng := RandomNumberGenerator.new()
var hn := FastNoiseLite.new()
var cam := Camera3D.new()

func h(x: float, z: float) -> float:
	var road: float = clampf((absf(x - sin(z * 0.12) * 1.6) - 2.0) / 6.0, 0.0, 1.0)
	var far: float = clampf((Vector2(x, z).length() - 34.0) / 60.0, 0.0, 1.0)
	return hn.get_noise_2d(x, z) * 1.1 * road + far * far * 34.0 * (0.55 + 0.6 * hn.get_noise_2d(x * 0.35 + 90.0, z * 0.35))

func noise_tex(freq: float, normal: bool, a := Color.BLACK, b := Color.WHITE) -> NoiseTexture2D:
	var n := FastNoiseLite.new()
	n.frequency = freq
	n.fractal_octaves = 5
	var t := NoiseTexture2D.new()
	t.width = 512
	t.height = 512
	t.seamless = true
	t.noise = n
	t.generate_mipmaps = true
	if normal:
		t.as_normal_map = true
		t.bump_strength = 5.0
	else:
		var g := Gradient.new()
		g.set_color(0, a)
		g.set_color(1, b)
		t.color_ramp = g
	return t

func mat(a: Color, b: Color, rough := 0.9, metal := 0.0, freq := 0.02, uv := Vector3(0.6, 0.6, 0.6)) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = noise_tex(freq, false, a, b)
	m.normal_enabled = true
	m.normal_texture = noise_tex(freq * 1.5, true)
	m.normal_scale = 0.7
	m.roughness = rough
	m.metallic = metal
	m.uv1_triplanar = true
	m.uv1_scale = uv
	return m

func add(mesh: Mesh, m: Material, p: Vector3, r := Vector3.ZERO, parent: Node3D = null) -> MeshInstance3D:
	var i := MeshInstance3D.new()
	i.mesh = mesh
	i.material_override = m
	i.position = p
	i.rotation = r
	if parent == null:
		add_child(i)
	else:
		parent.add_child(i)
	return i

func box(s: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = s
	return b

func cyl(r1: float, r2: float, l: float, seg := 24) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = r1
	c.bottom_radius = r2
	c.height = l
	c.radial_segments = seg
	return c

func cap(r: float, l: float) -> CapsuleMesh:
	var c := CapsuleMesh.new()
	c.radius = r
	c.height = l
	return c

func sph(r: float) -> SphereMesh:
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 2.0
	return s

func glow(c: Color, e: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = e
	return m

func ground() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 220
	var size := 240.0
	for i in n + 1:
		for j in n + 1:
			var x: float = (float(i) / n - 0.5) * size
			var z: float = (float(j) / n - 0.5) * size
			var d: float = clampf((absf(x - sin(z * 0.12) * 1.6) - 1.3 + hn.get_noise_2d(x * 6.0, z * 6.0)) / 1.3, 0.0, 1.0)
			var c: Color = Color(0.62, 0.44, 0.27).lerp(Color(0.27, 0.34, 0.12), d)
			c = c.lerp(Color(0.34, 0.33, 0.33), clampf((h(x, z) - 13.0) / 12.0, 0.0, 1.0))
			st.set_color(c)
			st.add_vertex(Vector3(x, h(x, z), z))
	for i in n:
		for j in n:
			var a := i * (n + 1) + j
			for k in [a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2]:
				st.add_index(k)
	st.generate_normals()
	var m := mat(Color(0.55, 0.55, 0.55), Color(1.25, 1.2, 1.1), 1.0, 0.0, 0.03, Vector3(0.35, 0.35, 0.35))
	m.vertex_color_use_as_albedo = true
	add(st.commit(), m, Vector3.ZERO)

func grass() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for b in 9:
		var a := rng.randf() * TAU
		var o := Vector3(rng.randf_range(-0.16, 0.16), 0, rng.randf_range(-0.16, 0.16))
		var side := Vector3(cos(a), 0, sin(a)) * 0.012
		var bend := Vector3(-sin(a), 0, cos(a)) * rng.randf_range(0.05, 0.2)
		var hh := rng.randf_range(0.25, 0.55)
		var p := [o - side, o + side, o + bend * 0.35 + Vector3(0, hh * 0.6, 0) - side * 0.8, o + bend * 0.35 + Vector3(0, hh * 0.6, 0) + side * 0.8, o + bend + Vector3(0, hh, 0)]
		for t in [[0, 1, 2], [1, 3, 2], [2, 3, 4]]:
			for k in t:
				st.set_normal(Vector3(0, 1, 0))
				var s: float = p[k].y / 0.55
				st.set_color(Color(0.35 + s, 0.4 + s * 0.8, 0.35 + s * 0.4))
				st.add_vertex(p[k])
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.albedo_color = Color(0.45, 0.52, 0.16)
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.roughness = 0.8
	m.backlight_enabled = true
	m.backlight = Color(0.35, 0.34, 0.08)
	var mesh := st.commit()
	mesh.surface_set_material(0, m)
	var pts: Array[Transform3D] = []
	var tries := 0
	while pts.size() < 30000 and tries < 120000:
		tries += 1
		var z := 10.0 - pow(rng.randf(), 1.6) * 60.0
		var x := rng.randf_range(-1, 1) * (8.0 + (10.0 - z) * 0.9)
		if absf(x - sin(z * 0.12) * 1.6) < 1.75 + hn.get_noise_2d(x * 9.0, z * 9.0) * 1.4:
			continue
		if x > 3.6 and x < 12.2 and z < -9.0 and z > -17.5:
			continue
		var s := rng.randf_range(0.5, 1.35)
		pts.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s, s)), Vector3(x, h(x, z) - 0.02, z)))
	multi(mesh, pts, Color(0.8, 0.8, 0.8), Color(1.3, 1.15, 0.9))

func multi(mesh: Mesh, pts: Array[Transform3D], a: Color, b: Color) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = pts.size()
	for i in pts.size():
		mm.set_instance_transform(i, pts[i])
		mm.set_instance_color(i, a.lerp(b, rng.randf()))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	add_child(mi)

func trees() -> void:
	var bark := mat(Color(0.12, 0.08, 0.05), Color(0.42, 0.29, 0.19), 1.0, 0.0, 0.03, Vector3(2, 0.5, 2))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v in [Vector3(0, -0.5, 0), Vector3(0.24, 0, 0.05), Vector3(-0.24, 0, 0.05), Vector3(-0.24, 0, 0.05), Vector3(0.24, 0, 0.05), Vector3(0, 0.5, 0)]:
		st.set_normal(Vector3(0, 0.8, 0.6))
		st.set_color(Color.WHITE)
		st.add_vertex(v * 0.55)
	var lm := StandardMaterial3D.new()
	lm.vertex_color_use_as_albedo = true
	lm.albedo_color = Color(0.36, 0.42, 0.12)
	lm.cull_mode = BaseMaterial3D.CULL_DISABLED
	lm.roughness = 0.75
	lm.backlight_enabled = true
	lm.backlight = Color(0.4, 0.33, 0.06)
	var leaf := st.commit()
	leaf.surface_set_material(0, lm)
	var pts: Array[Transform3D] = []
	var places := [Vector2(-7.5, -7), Vector2(-12, -15), Vector2(-9, -26), Vector2(14.5, -8), Vector2(15, -21), Vector2(-17, -30), Vector2(7, -30), Vector2(-4.5, -38), Vector2(20, -34), Vector2(-24, -20), Vector2(26, -20), Vector2(12, -42), Vector2(-14, -44), Vector2(2, -52)]
	for q in places:
		var g := h(q.x, q.y)
		var hh := rng.randf_range(4.2, 6.2)
		add(cyl(0.13, 0.34, hh, 12), bark, Vector3(q.x, g + hh * 0.5 - 0.2, q.y), Vector3(rng.randf_range(-0.05, 0.05), 0, rng.randf_range(-0.06, 0.06)))
		for c in 9:
			var a := rng.randf() * TAU
			var rr := rng.randf_range(0.3, 2.0)
			var o := Vector3(q.x + cos(a) * rr, g + hh + rng.randf_range(-1.6, 1.3), q.y + sin(a) * rr)
			var br := Vector3(q.x, g + hh * 0.72, q.y)
			var lb := add(cyl(0.03, 0.08, br.distance_to(o), 6), bark, (br + o) * 0.5)
			lb.look_at_from_position((br + o) * 0.5, o, Vector3(0.01, 0, 1).normalized())
			lb.rotate_object_local(Vector3.RIGHT, -PI / 2)
			for l in 230:
				var d := Vector3(rng.randfn(), rng.randfn() * 0.75, rng.randfn()).normalized() * pow(rng.randf(), 0.4) * 1.35
				pts.append(Transform3D(Basis.from_euler(Vector3(rng.randf() * TAU, rng.randf() * TAU, rng.randf() * TAU)).scaled(Vector3.ONE * rng.randf_range(0.7, 1.3)), o + d))
	multi(leaf, pts, Color(0.55, 0.7, 0.5), Color(1.7, 1.25, 0.6))

func cabin() -> void:
	var g := Node3D.new()
	g.position = Vector3(8, h(8, -13), -13)
	g.rotation.y = -0.22
	add_child(g)
	var wood := mat(Color(0.2, 0.12, 0.07), Color(0.62, 0.42, 0.26), 0.85, 0.0, 0.02, Vector3(0.25, 2.2, 0.25))
	var dark := mat(Color(0.09, 0.06, 0.05), Color(0.28, 0.19, 0.14), 0.9, 0.0, 0.03, Vector3(1.5, 0.4, 0.4))
	var stone := mat(Color(0.2, 0.19, 0.18), Color(0.62, 0.58, 0.53), 0.95, 0.0, 0.05, Vector3(0.9, 0.9, 0.9))
	add(box(Vector3(7.0, 0.7, 6.0)), stone, Vector3(0, 0.1, 0), Vector3.ZERO, g)
	for i in 13:
		var y := 0.55 + i * 0.235
		add(cyl(0.135, 0.135, 6.6, 12), wood, Vector3(0, y, 2.6), Vector3(0, 0, PI / 2), g)
		add(cyl(0.135, 0.135, 5.4, 12), wood, Vector3(-3.1, y, 0), Vector3(PI / 2, 0, 0), g)
	add(box(Vector3(6.0, 3.1, 5.0)), dark, Vector3(0, 1.9, 0), Vector3.ZERO, g)
	var pr := PrismMesh.new()
	pr.size = Vector3(6.0, 2.1, 6.2)
	add(pr, dark, Vector3(0, 4.55, 0), Vector3(0, 0, 0), g)
	for s in [-1, 1]:
		for k in 9:
			add(box(Vector3(0.52, 0.09, 7.6)), wood if k % 2 == 0 else dark, Vector3(s * (0.22 + k * 0.42), 5.78 - k * 0.31, 0.5), Vector3(0, 0, -s * 0.635), g)
	add(box(Vector3(1.15, 2.2, 0.12)), dark, Vector3(0.2, 1.65, 2.76), Vector3.ZERO, g)
	var win := glow(Color(1.0, 0.62, 0.25), 3.2)
	for x in [-2.0, 2.3]:
		add(box(Vector3(1.15, 1.05, 0.08)), win, Vector3(x, 2.1, 2.75), Vector3.ZERO, g)
		for f in [Vector3(-0.6, 0, 0), Vector3(0.6, 0, 0), Vector3(0, 0, 0)]:
			add(box(Vector3(0.09, 1.2, 0.12)), wood, Vector3(x, 2.1, 2.8) + f, Vector3.ZERO, g)
		for f in [Vector3(0, -0.56, 0), Vector3(0, 0.56, 0), Vector3(0, 0, 0)]:
			add(box(Vector3(1.3, 0.09, 0.12)), wood, Vector3(x, 2.1, 2.8) + f, Vector3.ZERO, g)
		var l := OmniLight3D.new()
		l.light_color = Color(1.0, 0.6, 0.28)
		l.light_energy = 2.2
		l.omni_range = 5.5
		l.position = Vector3(x, 2.0, 3.5)
		g.add_child(l)
	add(box(Vector3(6.8, 0.16, 1.9)), wood, Vector3(0, 0.45, 3.7), Vector3.ZERO, g)
	for x in [-3.2, 0.9, 3.2]:
		add(box(Vector3(0.17, 2.7, 0.17)), dark, Vector3(x, 1.85, 4.5), Vector3.ZERO, g)
	add(box(Vector3(6.9, 0.18, 0.2)), dark, Vector3(0, 3.2, 4.5), Vector3.ZERO, g)
	add(box(Vector3(1.0, 2.8, 1.0)), stone, Vector3(-1.9, 5.7, -1.0), Vector3.ZERO, g)

func props() -> void:
	var wood := mat(Color(0.26, 0.16, 0.09), Color(0.72, 0.5, 0.3), 0.85, 0.0, 0.02, Vector3(0.5, 2.6, 0.5))
	var dark := mat(Color(0.13, 0.09, 0.06), Color(0.4, 0.28, 0.18), 0.9, 0.0, 0.03, Vector3(1.5, 1.5, 1.5))
	var hay := mat(Color(0.45, 0.31, 0.1), Color(0.98, 0.78, 0.38), 1.0, 0.0, 0.09, Vector3(1.6, 1.6, 1.6))
	var iron := mat(Color(0.12, 0.2, 0.19), Color(0.35, 0.48, 0.44), 0.45, 0.6, 0.03, Vector3(1, 1, 1))
	var rock := mat(Color(0.2, 0.19, 0.17), Color(0.6, 0.55, 0.48), 1.0, 0.0, 0.03, Vector3(0.8, 0.8, 0.8))
	for c in [[Vector2(-3.7, -3.5), 0.0, 1.15, 0.3], [Vector2(-4.7, -4.4), 0.0, 1.15, -0.2], [Vector2(-3.95, -3.8), 1.15, 0.8, 0.75], [Vector2(3.9, -5.6), 0.0, 1.0, 0.5]]:
		var s: float = c[2]
		var n := Node3D.new()
		n.position = Vector3(c[0].x, h(c[0].x, c[0].y) + c[1] + s * 0.5, c[0].y)
		n.rotation.y = c[3]
		add_child(n)
		add(box(Vector3.ONE * s * 0.94), wood, Vector3.ZERO, Vector3.ZERO, n)
		for e in 4:
			var r := Vector3(0, e * PI / 2, 0)
			var bs := Basis.from_euler(r)
			for q in [[Vector3(s, 0.13, 0.07), Vector3(0, s * 0.44, s * 0.48), 0.0], [Vector3(s, 0.13, 0.07), Vector3(0, -s * 0.44, s * 0.48), 0.0], [Vector3(0.13, s, 0.07), Vector3(s * 0.44, 0, s * 0.48), 0.0], [Vector3(s * 1.15, 0.12, 0.05), Vector3(0, 0, s * 0.48), 0.785]]:
				add(box(q[0]), dark, bs * q[1], Vector3(0, r.y, q[2]) if q[2] == 0.0 else (bs * Basis(Vector3.BACK, q[2])).get_euler(), n)
	for b in [Vector2(-6.8, -10.5), Vector2(-8.6, -12.4), Vector2(3.4, -20.5)]:
		add(cyl(0.85, 0.85, 1.35, 28), hay, Vector3(b.x, h(b.x, b.y) + 0.8, b.y), Vector3(PI / 2, rng.randf(), 0))
	for b in [Vector2(2.95, -6.5), Vector2(4.75, -6.6)]:
		var y := h(b.x, b.y)
		add(cyl(0.34, 0.34, 1.05, 24), iron, Vector3(b.x, y + 0.52, b.y))
		for k in [0.06, 0.38, 0.72, 1.02]:
			add(cyl(0.365, 0.365, 0.05, 24), iron, Vector3(b.x, y + k, b.y))
	for i in 15:
		var z := 5.0 - i * 2.1
		var x := -3.3 + sin(z * 0.12) * 1.6 - (0.7 if i < 6 else 0.0)
		if i in [3, 4]:
			continue
		var y := h(x, z)
		add(box(Vector3(0.14, 1.35, 0.14)), dark, Vector3(x, y + 0.55, z), Vector3(rng.randf_range(-0.06, 0.06), 0, rng.randf_range(-0.07, 0.07)))
		if i != 2:
			for k in [0.45, 0.95]:
				add(box(Vector3(0.07, 0.15, 2.15)), wood, Vector3(x, y + k, z - 1.05), Vector3(rng.randf_range(-0.04, 0.04), 0.06, 0))
	for i in 26:
		var x := rng.randf_range(-16, 16)
		var z := rng.randf_range(-36, 4)
		if absf(x) < 2.6:
			continue
		var s := rng.randf_range(0.15, 0.7)
		var m := add(sph(s), rock, Vector3(x, h(x, z) + s * 0.2, z), Vector3(rng.randf(), rng.randf(), rng.randf()))
		m.scale = Vector3(1.3, 0.7, 1.0)

# alvo original: drone de treino
func drone(p: Vector3, r: float, c: Color) -> void:
	var n := Node3D.new()
	n.position = p
	n.rotation.y = r
	add_child(n)
	var shell := StandardMaterial3D.new()
	shell.albedo_color = Color(0.86, 0.84, 0.8)
	shell.metallic = 0.3
	shell.roughness = 0.35
	var dk := StandardMaterial3D.new()
	dk.albedo_color = Color(0.06, 0.07, 0.09)
	dk.metallic = 0.7
	dk.roughness = 0.3
	var bd := add(sph(0.42), shell, Vector3.ZERO, Vector3.ZERO, n)
	bd.scale = Vector3(1, 0.86, 1)
	add(cyl(0.45, 0.45, 0.11, 40), dk, Vector3.ZERO, Vector3.ZERO, n)
	add(sph(0.23), dk, Vector3(0, 0.02, 0.27), Vector3.ZERO, n)
	add(sph(0.12), glow(c, 7.0), Vector3(0, 0.02, 0.43), Vector3.ZERO, n)
	for s in [-1, 1]:
		add(box(Vector3(0.5, 0.05, 0.14)), dk, Vector3(s * 0.62, 0.12, 0), Vector3(0, 0, s * 0.18), n)
		var t := TorusMesh.new()
		t.inner_radius = 0.2
		t.outer_radius = 0.27
		add(t, shell, Vector3(s * 0.98, 0.2, 0), Vector3.ZERO, n)
		add(cyl(0.19, 0.19, 0.015, 24), glow(c, 1.2), Vector3(s * 0.98, 0.2, 0), Vector3.ZERO, n)
	add(cyl(0.02, 0.02, 0.35, 8), dk, Vector3(0.12, 0.48, 0), Vector3.ZERO, n)
	var l := OmniLight3D.new()
	l.light_color = c
	l.light_energy = 1.6
	l.omni_range = 3.5
	l.position = Vector3(0, 0, 0.8)
	n.add_child(l)

func gun() -> void:
	var g := Node3D.new()
	g.position = Vector3(0.235, -0.235, -0.42)
	g.rotation = Vector3(0.015, 0.06, 0.0)
	cam.add_child(g)
	var steel := StandardMaterial3D.new()
	steel.albedo_color = Color(0.13, 0.14, 0.16)
	steel.metallic = 0.85
	steel.roughness = 0.34
	steel.normal_enabled = true
	steel.normal_texture = noise_tex(0.2, true)
	steel.normal_scale = 0.08
	steel.uv1_triplanar = true
	steel.uv1_scale = Vector3(6, 6, 6)
	var teal := StandardMaterial3D.new()
	teal.albedo_color = Color(0.05, 0.36, 0.36)
	teal.roughness = 0.4
	teal.metallic = 0.25
	teal.clearcoat_enabled = true
	var wood := mat(Color(0.2, 0.09, 0.04), Color(0.55, 0.29, 0.13), 0.45, 0.0, 0.02, Vector3(3, 16, 2))
	add(box(Vector3(0.062, 0.085, 0.36)), steel, Vector3(0, 0, 0), Vector3.ZERO, g)
	add(box(Vector3(0.066, 0.03, 0.30)), teal, Vector3(0, 0.03, 0.0), Vector3.ZERO, g)
	add(box(Vector3(0.058, 0.062, 0.30)), wood, Vector3(0, -0.006, -0.32), Vector3.ZERO, g)
	for k in 5:
		add(box(Vector3(0.062, 0.012, 0.018)), steel, Vector3(0, 0.014, -0.22 - k * 0.05), Vector3.ZERO, g)
	add(cyl(0.013, 0.013, 0.42), steel, Vector3(0, 0.012, -0.62), Vector3(PI / 2, 0, 0), g)
	add(cyl(0.023, 0.023, 0.1), steel, Vector3(0, 0.012, -0.83), Vector3(PI / 2, 0, 0), g)
	add(cyl(0.026, 0.026, 0.02), teal, Vector3(0, 0.012, -0.77), Vector3(PI / 2, 0, 0), g)
	add(box(Vector3(0.03, 0.014, 0.42)), steel, Vector3(0, 0.054, -0.1), Vector3.ZERO, g)
	for k in 14:
		add(box(Vector3(0.036, 0.008, 0.012)), steel, Vector3(0, 0.063, 0.08 - k * 0.028), Vector3.ZERO, g)
	add(box(Vector3(0.036, 0.16, 0.07)), steel, Vector3(0, -0.11, -0.11), Vector3(-0.22, 0, 0), g)
	add(box(Vector3(0.04, 0.03, 0.075)), teal, Vector3(0, -0.19, -0.128), Vector3(-0.22, 0, 0), g)
	add(box(Vector3(0.042, 0.13, 0.055)), wood, Vector3(0, -0.1, 0.12), Vector3(0.4, 0, 0), g)
	# mira holográfica
	add(box(Vector3(0.056, 0.022, 0.09)), steel, Vector3(0, 0.078, -0.02), Vector3.ZERO, g)
	for s in [-1, 1]:
		add(box(Vector3(0.006, 0.062, 0.05)), steel, Vector3(s * 0.029, 0.118, -0.03), Vector3.ZERO, g)
	add(box(Vector3(0.064, 0.007, 0.05)), steel, Vector3(0, 0.149, -0.03), Vector3.ZERO, g)
	var gl := StandardMaterial3D.new()
	gl.albedo_color = Color(0.4, 0.8, 0.9, 0.13)
	gl.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	gl.roughness = 0.05
	add(box(Vector3(0.052, 0.058, 0.002)), gl, Vector3(0, 0.118, -0.03), Vector3.ZERO, g)
	add(sph(0.0022), glow(Color(1, 0.25, 0.15), 8.0), Vector3(0, 0.118, -0.034), Vector3.ZERO, g)
	# mãos com luvas e mangas
	var glove := mat(Color(0.12, 0.09, 0.07), Color(0.4, 0.28, 0.18), 0.8, 0.0, 0.05, Vector3(9, 9, 9))
	var sleeve := mat(Color(0.4, 0.13, 0.09), Color(0.78, 0.3, 0.2), 0.95, 0.0, 0.08, Vector3(8, 8, 8))
	add(cap(0.036, 0.12), glove, Vector3(0.012, -0.088, 0.135), Vector3(0.4, 0, 0.1), g)
	for k in 4:
		add(cap(0.0125, 0.075), glove, Vector3(-0.012, -0.062 - k * 0.025, 0.092 + k * 0.008), Vector3(0.1, 0.3, PI / 2), g)
	add(cap(0.046, 0.42), sleeve, Vector3(0.085, -0.2, 0.34), Vector3(1.05, 0.28, 0), g)
	add(cap(0.036, 0.13), glove, Vector3(-0.012, -0.055, -0.33), Vector3(PI / 2, 0, 0), g)
	for k in 4:
		add(cap(0.012, 0.07), glove, Vector3(0.033, -0.022, -0.285 - k * 0.027), Vector3(0, 0, 0.12), g)
	add(cap(0.013, 0.08), glove, Vector3(-0.036, -0.004, -0.31), Vector3(1.2, 0, 0.1), g)
	add(cap(0.046, 0.52), sleeve, Vector3(-0.12, -0.17, -0.13), Vector3(1.05, -0.5, 0), g)

func panel(l: CanvasLayer, r: Rect2, c: Color, rad := 6, border := 0) -> void:
	var p := Panel.new()
	var s := StyleBoxFlat.new()
	s.bg_color = c
	s.set_corner_radius_all(rad)
	s.set_border_width_all(border)
	s.border_color = Color(1, 1, 1, 0.55)
	p.add_theme_stylebox_override("panel", s)
	p.position = r.position
	p.size = r.size
	l.add_child(p)

func label(l: CanvasLayer, t: String, p: Vector2, s: int, c := Color.WHITE, w := 0.0) -> void:
	var b := Label.new()
	b.text = t
	b.position = p
	b.add_theme_font_size_override("font_size", s)
	b.add_theme_color_override("font_color", c)
	b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
	b.add_theme_constant_override("outline_size", 6)
	if w > 0.0:
		b.size.x = w
		b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_child(b)

func hud() -> void:
	var l := CanvasLayer.new()
	add_child(l)
	for r in [Rect2(799, 424, 2, 12), Rect2(799, 464, 2, 12), Rect2(774, 449, 12, 2), Rect2(814, 449, 12, 2)]:
		panel(l, r, Color(1, 1, 1, 0.95), 0)
	panel(l, Rect2(660, 18, 280, 48), Color(0.03, 0.05, 0.08, 0.6), 10)
	label(l, "7   |   02:14   |   5", Vector2(660, 24), 24, Color.WHITE, 280)
	panel(l, Rect2(36, 812, 330, 54), Color(0.03, 0.05, 0.08, 0.55), 10)
	label(l, "86", Vector2(50, 815), 32)
	panel(l, Rect2(112, 826, 236, 12), Color(1, 1, 1, 0.18), 4)
	panel(l, Rect2(112, 826, 203, 12), Color(0.95, 0.96, 0.92), 4)
	panel(l, Rect2(112, 844, 150, 7), Color(0.16, 0.78, 0.76), 3)
	label(l, "24", Vector2(1010, 800), 48)
	label(l, "/ 96", Vector2(1076, 822), 24, Color(1, 1, 1, 0.75))
	panel(l, Rect2(32, 28, 170, 170), Color(0.05, 0.09, 0.09, 0.6), 85, 2)
	panel(l, Rect2(104, 28, 24, 170), Color(0.85, 0.68, 0.46, 0.5), 4)
	panel(l, Rect2(142, 74, 30, 24), Color(0.8, 0.8, 0.8, 0.6), 2)
	panel(l, Rect2(111, 118, 12, 12), Color(0.3, 1.0, 0.6), 6)
	panel(l, Rect2(92, 66, 9, 9), Color(1, 0.35, 0.25), 5)
	panel(l, Rect2(120, 50, 9, 9), Color(1, 0.35, 0.25), 5)
	for b in [[Vector2(1452, 700), 120, "ATIRAR", Color(0.85, 0.3, 0.16, 0.45)], [Vector2(1352, 640), 78, "MIRA", Color(0, 0, 0, 0.35)], [Vector2(1340, 770), 78, "PULAR", Color(0, 0, 0, 0.35)], [Vector2(1470, 590), 78, "TROCAR", Color(0, 0, 0, 0.35)]]:
		panel(l, Rect2(b[0], Vector2(b[1], b[1])), b[3], b[1] / 2, 2)
		label(l, b[2], b[0] + Vector2(0, b[1] / 2.0 - 12), 15, Color.WHITE, b[1])
	panel(l, Rect2(96, 610, 160, 160), Color(1, 1, 1, 0.08), 80, 2)
	panel(l, Rect2(146, 646, 64, 64), Color(1, 1, 1, 0.35), 32)

func _ready() -> void:
	rng.seed = 11
	hn.seed = 4
	hn.frequency = 0.035
	var we := WorldEnvironment.new()
	var e := Environment.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.16, 0.27, 0.5)
	sm.sky_horizon_color = Color(1.0, 0.62, 0.36)
	sm.sky_curve = 0.13
	sm.ground_horizon_color = Color(0.85, 0.52, 0.34)
	sm.ground_bottom_color = Color(0.2, 0.16, 0.13)
	sm.sun_angle_max = 12.0
	sm.sun_curve = 0.08
	var sky := Sky.new()
	sky.sky_material = sm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.85
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_exposure = 1.05
	e.tonemap_white = 6.0
	e.ssao_enabled = true
	e.ssao_radius = 1.2
	e.ssao_intensity = 2.5
	e.ssil_enabled = true
	e.glow_enabled = true
	e.glow_intensity = 0.7
	e.glow_bloom = 0.06
	e.volumetric_fog_enabled = true
	e.volumetric_fog_density = 0.011
	e.volumetric_fog_albedo = Color(1.0, 0.82, 0.66)
	e.volumetric_fog_anisotropy = 0.65
	e.volumetric_fog_length = 90.0
	e.fog_enabled = true
	e.fog_light_color = Color(0.95, 0.62, 0.42)
	e.fog_density = 0.0035
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.06
	e.adjustment_saturation = 1.12
	we.environment = e
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-15, 142, 0)
	sun.light_color = Color(1.0, 0.72, 0.44)
	sun.light_energy = 2.6
	sun.light_angular_distance = 0.6
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 80.0
	sun.light_volumetric_fog_energy = 1.4
	add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-35, -20, 0)
	fill.light_color = Color(0.62, 0.74, 1.0)
	fill.light_energy = 0.45
	fill.light_volumetric_fog_energy = 0.0
	add_child(fill)
	cam.position = Vector3(0.2, 1.72 + h(0.2, 6.5), 6.5)
	cam.rotation_degrees = Vector3(-1.5, -7, 0)
	cam.fov = 68
	cam.near = 0.03
	add_child(cam)
	cam.current = true
	ground()
	grass()
	trees()
	cabin()
	props()
	drone(Vector3(0.9, 2.05, -7.0), 0.1, Color(1.0, 0.32, 0.14))
	drone(Vector3(-2.6, 2.9, -15.0), 0.3, Color(1.0, 0.32, 0.14))
	gun()
	hud()
	for i in 45:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://foto.png")
	print("FOTO OK")
	get_tree().quit()

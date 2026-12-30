extends Node3D
# Placas e telas de sinalização presas em paredes achadas por raycast ao redor da rota.
const FONTE: Font = preload("res://menu/font/PT_Sans-Web-Bold.ttf")
const TEXTOS := [
	["NÚCLEO", "reator principal  >>>", Color(0.35, 0.85, 1.0)],
	["SETOR 3", "manutenção e carga", Color(0.95, 0.95, 0.9)],
	["PERIGO", "ALTA TENSÃO", Color(1.0, 0.72, 0.12)],
	["SAÍDA", "rota de evacuação", Color(0.4, 1.0, 0.55)],
	["REATOR", "temperatura crítica", Color(1.0, 0.35, 0.28)],
]
const LARGURA := 1.6
const ALTURA := 0.7

var total := 0
var malhas: Array[MeshInstance3D] = []
var cache := {}

func montar(g: Node, maximo := 10) -> void:
	var esp: PhysicsDirectSpaceState3D = g.mundo.get_world_3d().direct_space_state
	var usados: Array[Vector3] = []
	var caixa := QuadMesh.new()
	caixa.size = Vector2(LARGURA, ALTURA)
	var fundo := _material(Color(0.012, 0.018, 0.026))
	for m: MeshInstance3D in g.cenario.find_children("*", "MeshInstance3D", true, false):
		if m.mesh and m.is_visible_in_tree():
			malhas.append(m)
	# pontos da rota e o meio dos trechos entre eles
	var lugares: Array[Vector3] = g.rota.duplicate()
	for i: int in g.grafo.get_point_ids():
		for k: int in g.grafo.get_point_connections(i):
			if k > i:
				lugares.append(g.grafo.get_point_position(i).lerp(g.grafo.get_point_position(k), 0.5))
	for p: Vector3 in lugares:
		if total >= maximo:
			break
		if usados.any(func(u: Vector3) -> bool: return u.distance_to(p) < 12.0):
			continue
		var achou := {}
		for h: float in [2.1, 1.6, 2.7]:
			achou = _parede(esp, p + Vector3.UP * h)
			if not achou.is_empty():
				break
		if achou.is_empty():
			continue
		var n: Vector3 = achou.normal
		var placa := Node3D.new()
		add_child(placa)
		placa.global_transform = Transform3D(Basis.looking_at(-n, Vector3.UP), achou.position + n * 0.09)
		var t: Array = TEXTOS[total % TEXTOS.size()]
		var cor: Color = t[2]
		_quad(placa, caixa, fundo, Vector3.ZERO, Vector2.ONE)
		var faixa := _material(cor * 0.45)
		_quad(placa, caixa, faixa, Vector3(0, 0.41, 0.001), Vector2(1.0, 0.07))
		_quad(placa, caixa, faixa, Vector3(0, -0.41, 0.001), Vector2(1.0, 0.07))
		_texto(placa, t[0], 90, cor * 0.7, Vector3(0, 0.11, 0.01))
		_texto(placa, t[1], 40, cor * 0.5, Vector3(0, -0.23, 0.01))
		usados.append(p)
		total += 1
	cache.clear()

# parede em pé, a até 9 m, plana em toda a área da placa
func _parede(esp: PhysicsDirectSpaceState3D, de: Vector3) -> Dictionary:
	for i in 16:
		var dir := Vector3.FORWARD.rotated(Vector3.UP, i * PI / 8.0 + 0.2)
		var a := esp.intersect_ray(PhysicsRayQueryParameters3D.create(de, de + dir * 10.0, 1))
		if a.is_empty() or absf(a.normal.y) > 0.12 or de.distance_to(a.position) < 1.6:
			continue
		var n: Vector3 = a.normal
		var lado := n.cross(Vector3.UP).normalized()
		var plana := true
		for c: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
			var q: Vector3 = a.position + lado * c.x * LARGURA * 0.55 + Vector3.UP * c.y * ALTURA * 0.6
			var b := esp.intersect_ray(PhysicsRayQueryParameters3D.create(q + n * 0.5, q - n * 0.3, 1))
			if b.is_empty() or absf((b.position - a.position).dot(n)) > 0.06:
				plana = false
				break
		if plana and _encosta(a.position, n, lado):
			return a
	return {}

# a colisão é simplificada: confere na malha desenhada se há parede atrás da placa inteira e nada na frente
func _encosta(p: Vector3, n: Vector3, lado: Vector3) -> bool:
	var area := AABB(p, Vector3.ZERO).grow(1.6)
	var perto := malhas.filter(func(m: MeshInstance3D) -> bool: return (m.global_transform * m.get_aabb()).intersects(area))
	for c: Vector2 in [Vector2.ZERO, Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(0, -1), Vector2(0, 1)]:
		var q := p + lado * c.x * LARGURA * 0.5 + Vector3.UP * c.y * ALTURA * 0.5
		var fundo := 9.0
		for m: MeshInstance3D in perto:
			var inv := m.global_transform.affine_inverse()
			var de := inv * (q + n * 0.8)
			var achou := _triangulos(m.mesh).intersect_ray(de, (inv.basis * -n).normalized())
			if not achou.is_empty():
				fundo = minf(fundo, (m.global_transform * (achou.position as Vector3) - q).dot(-n))
		# 0 = na colisão; negativo = algo na frente; positivo = a placa flutuaria
		if fundo < -0.07 or fundo > 0.2:
			return false
	return true

func _triangulos(m: Mesh) -> TriangleMesh:
	if not cache.has(m):
		cache[m] = m.generate_triangle_mesh()
	return cache[m]

func _material(cor: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = cor
	return m

func _quad(pai: Node3D, malha: Mesh, mat: Material, pos: Vector3, escala: Vector2) -> void:
	var q := MeshInstance3D.new()
	q.mesh = malha
	q.material_override = mat
	q.position = pos
	q.scale = Vector3(escala.x, escala.y, 1)
	q.visibility_range_end = 45.0
	pai.add_child(q)

func _texto(pai: Node3D, texto: String, tam: int, cor: Color, pos: Vector3) -> void:
	var l := Label3D.new()
	l.text = texto
	l.font = FONTE
	l.font_size = tam
	l.pixel_size = 0.0032
	l.outline_size = 0
	l.modulate = Color(cor, 1.0)
	l.position = pos
	l.visibility_range_end = 45.0
	pai.add_child(l)

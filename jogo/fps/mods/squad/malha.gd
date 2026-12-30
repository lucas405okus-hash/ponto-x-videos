extends RefCounted
# Malha fina de caminhos entre as duas bases, com a cobertura de cada ponto já calculada.
# É feita em fatias durante a compra; no combate os bots só consultam, sem raio nenhum.
const FATIA_US := 3500
const VIZINHOS: Array[Vector2i] = [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]
const MAXIMO := 2600

var g: Node
var a := AStar3D.new()
var pos: PackedVector3Array = []
var cob: PackedByteArray = []
var passo := 1.8
var origem := Vector3.ZERO
var pronta := false
var ligada := false
var cancelada := false
var de_base: Array[PackedInt32Array] = [PackedInt32Array(), PackedInt32Array()]
var faixas: Array[PackedInt32Array] = []
var centros: PackedInt32Array = []
var presos := {}
var _celas := {}
var _capsula := CapsuleShape3D.new()
var _t0 := 0

func _cede() -> void:
	if Time.get_ticks_usec() - _t0 > FATIA_US:
		await g.get_tree().physics_frame
		_t0 = Time.get_ticks_usec()

func _cela(p: Vector3) -> Vector3i:
	return Vector3i(roundi((p.x - origem.x) / passo), roundi(p.y / 2.0), roundi((p.z - origem.z) / passo))

func _soma(p: Vector3, c: Vector3i) -> int:
	var id := pos.size()
	pos.append(p)
	cob.append(0)
	a.add_point(id, p)
	_celas[c] = id
	return id

func _cabe(p: Vector3) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = _capsula
	q.transform.origin = p + Vector3.UP * 1.1
	q.collision_mask = 1
	return g.mundo.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()

func _passa(de: Vector3, ate: Vector3) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = _capsula
	q.transform.origin = de + Vector3.UP * 1.1
	q.motion = ate - de
	q.collision_mask = 1
	var esp: PhysicsDirectSpaceState3D = g.mundo.get_world_3d().direct_space_state
	if esp.cast_motion(q)[0] < 0.999:
		return false
	# rampa passa, degrau alto (caixa, mureta) não
	if absf(de.y - ate.y) > 0.4:
		var n := ceili(de.distance_to(ate) / 0.15)
		var y := de.y
		for i in range(1, n + 1):
			var p := de.lerp(ate, float(i) / n)
			var r := esp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, maxf(de.y, ate.y) + 0.6, p.z), Vector3(p.x, minf(de.y, ate.y) - 0.6, p.z), 1))
			if r.is_empty() or absf(r.position.y - y) > 0.45:
				return false
			y = r.position.y
	return true

func montar(b0: Vector3, b1: Vector3) -> void:
	_t0 = Time.get_ticks_usec()
	_capsula.radius = 0.4
	_capsula.height = 1.5
	passo = clampf(b0.distance_to(b1) / 28.0, 1.6, 2.6)
	origem = b0
	var meio := (b0 + b1) * 0.5
	var raio := b0.distance_to(b1) * 0.5 + 14.0
	var fila: PackedInt32Array = [_soma(b0, _cela(b0))]
	var i := 0
	while i < fila.size() and pos.size() < MAXIMO:
		var id := fila[i]
		i += 1
		var p := pos[id]
		var c := _cela(p)
		for v in VIZINHOS:
			var q := Vector3(origem.x + (c.x + v.x) * passo, p.y, origem.z + (c.z + v.y) * passo)
			var achou := vizinho(c, v, p.y)
			if achou < 0:
				if Vector2(q.x - meio.x, q.z - meio.z).length() > raio:
					continue
				var r := PhysicsRayQueryParameters3D.create(q + Vector3.UP * 1.3, q + Vector3.DOWN * 1.3, 1)
				var h: Dictionary = g.mundo.get_world_3d().direct_space_state.intersect_ray(r)
				if h.is_empty() or h.normal.y < 0.75 or not _cabe(h.position):
					continue
				var nc := Vector3i(c.x + v.x, roundi(h.position.y / 2.0), c.z + v.y)
				if _celas.has(nc) or not _passa(p, h.position):
					continue
				achou = _soma(h.position, nc)
				fila.append(achou)
			elif a.are_points_connected(id, achou) or not _passa(p, pos[achou]):
				continue
			a.connect_points(id, achou)
		await _cede()
		if cancelada:
			return
	# diagonais só onde os dois lados existem
	for n in pos.size():
		var c := _cela(pos[n])
		for v: Vector2i in [Vector2i(1, 1), Vector2i(1, -1)]:
			var x := vizinho(c, Vector2i(v.x, 0), pos[n].y)
			var z := vizinho(c, Vector2i(0, v.y), pos[n].y)
			var d := vizinho(c, v, pos[n].y)
			if x >= 0 and z >= 0 and d >= 0 and a.are_points_connected(n, x) and a.are_points_connected(x, d) and a.are_points_connected(n, z) and a.are_points_connected(z, d):
				a.connect_points(n, d)
		if n % 8 == 0:
			await _cede()
			if cancelada:
				return
	ligada = pos[a.get_closest_point(b1)].distance_to(b1) < passo * 1.5
	if not ligada:
		_reserva()
	await _cobrir()
	if cancelada:
		return
	_medir(0, b0)
	_medir(1, b1)
	_dividir(b0, b1)
	pronta = true

# sem ligação entre as bases na malha fina: usa o grafo do mapa
func _reserva() -> void:
	push_warning("squad: malha fina não ligou as bases; usando o grafo do mapa")
	a.clear()
	pos.clear()
	cob.clear()
	_celas.clear()
	var de := {}
	for id in g.grafo.get_point_ids():
		var p: Vector3 = g.grafo.get_point_position(id)
		de[id] = _soma(p, _cela(p))
	for id in g.grafo.get_point_ids():
		for k in g.grafo.get_point_connections(id):
			a.connect_points(de[id], de[k])

func vizinho(c: Vector3i, v: Vector2i, y: float) -> int:
	for dy: int in [0, 1, -1]:
		var id: int = _celas.get(Vector3i(c.x + v.x, c.y + dy, c.z + v.y), -1)
		if id >= 0 and absf(pos[id].y - y) < 1.35:
			return id
	return -1

func _cobrir() -> void:
	var esp: PhysicsDirectSpaceState3D = g.mundo.get_world_3d().direct_space_state
	for n in pos.size():
		var o := pos[n] + Vector3.UP * 1.15
		var bits := 0
		for k in 8:
			var d := Vector3(cos(k * TAU / 8.0), 0, sin(k * TAU / 8.0))
			if not esp.intersect_ray(PhysicsRayQueryParameters3D.create(o, o + d * 1.9, 1)).is_empty():
				bits |= 1 << k
		cob[n] = bits
		if n % 4 == 0:
			await _cede()
			if cancelada:
				return

func _medir(qual: int, b: Vector3) -> void:
	var d := PackedInt32Array()
	d.resize(pos.size())
	d.fill(-1)
	var fila: PackedInt32Array = [a.get_closest_point(b)]
	d[fila[0]] = 0
	var i := 0
	while i < fila.size():
		var id := fila[i]
		i += 1
		for k in a.get_point_connections(id):
			if d[k] < 0:
				d[k] = d[id] + 1
				fila.append(k)
	de_base[qual] = d

# linha do meio (mesma distância das duas bases) repartida em faixas de avanço
func _dividir(b0: Vector3, b1: Vector3) -> void:
	var meio: Array[int] = []
	var menor := 1 << 30
	for n in pos.size():
		var x := de_base[0][n]
		var y := de_base[1][n]
		if x >= 0 and y >= 0 and absi(x - y) <= 2:
			meio.append(n)
			menor = mini(menor, x + y)
	meio = meio.filter(func(n: int) -> bool: return de_base[0][n] + de_base[1][n] < menor * 1.7 + 4)
	if meio.is_empty():
		meio = [a.get_closest_point((b0 + b1) * 0.5)]
	var lado := (b1 - b0).cross(Vector3.UP).normalized()
	var lo := INF
	var hi := -INF
	for n in meio:
		var s := (pos[n] - b0).dot(lado)
		lo = minf(lo, s)
		hi = maxf(hi, s)
	var partes: Array[PackedInt32Array] = [PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]
	for n in meio:
		partes[clampi(int((pos[n] - b0).dot(lado) - lo) * 3 / maxi(ceili(hi - lo), 1), 0, 2)].append(n)
		if absi(de_base[0][n] - de_base[1][n]) <= 1 and a.get_point_connections(n).size() >= 6:
			centros.append(n)
	for p in partes:
		if not p.is_empty():
			faixas.append(p)
	if centros.is_empty():
		centros.append(meio[0])

func perto(p: Vector3) -> int:
	return a.get_closest_point(p)

func reto(de: Vector3, ate: Vector3) -> bool:
	var d := de.distance_to(ate)
	var n := ceili(d / (passo * 0.3))
	var antes := -1
	for i in range(0, n + 1):
		var p := de.lerp(ate, float(i) / n)
		var id := vizinho(_cela(p), Vector2i.ZERO, p.y)
		if id < 0 or a.is_point_disabled(id):
			return false
		# parede fina: as duas celas existem, mas não há passagem entre elas
		if antes >= 0 and id != antes and not a.are_points_connected(antes, id):
			return false
		antes = id
	return true

# ligação que se mostrou bloqueada na prática sai da malha
func desligar(p: Vector3, rumo: Vector3) -> void:
	var id := perto(p)
	rumo.y = 0.0
	for k in a.get_point_connections(id):
		var v := pos[k] - p
		v.y = 0.0
		if v.normalized().dot(rumo.normalized()) > 0.8 and a.get_point_connections(id).size() > 2:
			a.disconnect_points(id, k)

func caminho(de: Vector3, ate: Vector3) -> PackedVector3Array:
	var bruto := a.get_point_path(perto(de), perto(ate), true)
	if bruto.size() < 3:
		return bruto
	# estica a corda: tira o zigue-zague da grade
	var fim := PackedVector3Array()
	var i := 0
	if reto(de, bruto[1]):
		i = 1
	fim.append(bruto[i])
	while i < bruto.size() - 1:
		var k := mini(i + 7, bruto.size() - 1)
		while k > i + 1 and not reto(bruto[i], bruto[k]):
			k -= 1
		fim.append(bruto[k])
		i = k
	return fim

static func setor(v: Vector3) -> int:
	return posmod(roundi(atan2(v.z, v.x) / (TAU / 8.0)), 8)

func coberto(id: int, inimigo: Vector3) -> bool:
	return cob[id] & (1 << setor(inimigo - pos[id])) != 0

# melhor ponto coberto por perto; "ideal" é a distância que a arma prefere
func abrigo(de: Vector3, inimigo: Vector3, ideal: float, fugir: bool, evita: Array) -> int:
	var c := _cela(de)
	var r := ceili((12.0 if fugir else 8.0) / passo)
	var melhor := -1
	var nota := -INF
	for x in range(-r, r + 1):
		for z in range(-r, r + 1):
			var id := vizinho(c, Vector2i(x, z), de.y)
			if id < 0 or a.is_point_disabled(id) or not coberto(id, inimigo):
				continue
			var p := pos[id]
			var d := p.distance_to(inimigo)
			var s := -p.distance_to(de) * 0.8 - absf(d - ideal) * (0.1 if fugir else 0.45) + randf() * 1.5
			if fugir:
				s += minf(d, 30.0) * 0.4
			for e: Vector3 in evita:
				if e.distance_to(p) < 1.8:
					s -= 8.0
			if s > nota:
				nota = s
				melhor = id
	return melhor

# ponto vizinho de onde dá para ver por cima do canto
func espreita(id: int, inimigo: Vector3) -> int:
	var melhor := -1
	var nota := -INF
	var frente := (inimigo - pos[id]).normalized()
	for k in a.get_point_connections(id):
		if a.is_point_disabled(k) or coberto(k, inimigo):
			continue
		var v := pos[k] - pos[id]
		var s := 1.0 - absf(v.normalized().dot(frente)) + randf() * 0.4
		if s > nota:
			nota = s
			melhor = k
	return melhor

# desvio lateral para chegar por outro ângulo
func flanco(de: Vector3, inimigo: Vector3, lado: float) -> Vector3:
	var v := inimigo - de
	var p := inimigo - v * 0.35 + v.cross(Vector3.UP).normalized() * lado * clampf(v.length() * 0.6, 6.0, 14.0)
	return pos[perto(p)]

func fechar(p: Vector3, x: Vector3, meia: float) -> PackedInt32Array:
	var ids := PackedInt32Array()
	if not pronta:
		return ids
	var c := _cela(p)
	for dx in range(-2, 3):
		for dz in range(-2, 3):
			var id := vizinho(c, Vector2i(dx, dz), p.y)
			if id < 0:
				continue
			var v := pos[id] - p
			var ao_longo := clampf(v.dot(x), -meia, meia)
			if (v - x * ao_longo).length() < 0.75:
				ids.append(id)
				presos[id] = int(presos.get(id, 0)) + 1
				a.set_point_disabled(id, true)
	return ids

func abrir(ids: PackedInt32Array) -> void:
	for id in ids:
		presos[id] = int(presos.get(id, 1)) - 1
		if presos[id] <= 0:
			presos.erase(id)
			a.set_point_disabled(id, false)

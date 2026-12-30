extends Node
# Inimigo "drone": quadricóptero de combate. Código em res://fps/mods/drone/.
const Inimigo := preload("res://fps/mods/drone/inimigo.gd")
const Malha := preload("res://fps/mods/drone/malha.gd")

var g: Node


func _ready() -> void:
	var n := CharacterBody3D.new()
	n.name = "Drone"
	n.set_script(Inimigo)
	var cena := PackedScene.new()
	cena.pack(n)
	n.free()
	g.inimigos["drone"] = {cena = cena, peso = 0.5, desde = 2, cobra = 1}


func _curar(j: Player) -> void:
	j.vida = 100.0
	j.colete = 100.0


func _plano(a: Node3D, b: Node3D) -> float:
	return Vector2(a.global_position.x - b.global_position.x, a.global_position.z - b.global_position.z).length()


# espera o próximo aviso começar
func _ate_mirar(t, j: Player, r: Node3D) -> bool:
	for i in 600:
		if r.estado == Inimigo.Estado.MIRA:
			return true
		_curar(j)
		t.mirar(r)
		await get_tree().physics_frame
	return false


func testar(t) -> void:
	var j: Player = await t.partida()
	var r: Node3D = await t.arena("drone", 18.0)
	t.confere("nasce", r != null and r.is_in_group("robos") and not r.dead)
	t.confere("triangulos %d <= 3000" % Malha.triangulos(), Malha.triangulos() <= 3000)
	t.confere("motor em laco", r.motor.playing and r.motor.stream.loop_mode == AudioStreamWAV.LOOP_FORWARD and r.motor.stream.loop_end > 1000)
	var antes := _plano(r, j)

	var avisou := -1
	var atirou := -1
	for i in 900:
		_curar(j)
		if avisou < 0 and r.laser.visible:
			avisou = i
		if r.disparos > 0:
			atirou = i
			break
		await get_tree().physics_frame
	t.confere("avisa com laser %.2f s antes de atirar" % ((atirou - avisou) / 60.0), avisou >= 0 and atirou - avisou >= 34)
	await t.seg(3.0)
	_curar(j)
	var d := _plano(r, j)
	t.confere("se aproxima: de %.1f para %.1f m" % [antes, d], d < antes - 3.0 and d > 5.5 and d < 13.5)
	var h: float = r.centro().y - j.global_position.y
	t.confere("flutua a %.1f m" % h, h > 1.9 and h < 3.2)

	await _ate_mirar(t, j, r)
	_curar(j)
	await t.seg(1.8)
	t.confere("fere jogador parado", j.vida + j.colete < 200.0)

	var tentou := 0
	var ilesos := 0
	for n in 3:
		if not await _ate_mirar(t, j, r):
			break
		t.mirar(r)
		var lado := 1.0
		if j.test_move(j.global_transform, Basis(Vector3.UP, j.giro) * Vector3(3.5, 0, 0)):
			lado = -1.0
		_curar(j)
		var p0 := j.global_position
		j.mover = Vector2(lado, 0)
		await t.seg(1.6)
		j.mover = Vector2.ZERO
		# só conta se havia espaço para andar
		if p0.distance_to(j.global_position) > 2.0:
			tentou += 1
			ilesos += 1 if j.vida + j.colete >= 200.0 else 0
	t.confere("desvia andando de lado (%d de %d)" % [ilesos, tentou], tentou > 0 and ilesos == tentou)

	r.parado = true
	await t.seg(0.6)
	t.confere("olho e ponto fraco", r.critico(r.olho()) and not r.critico(r.centro() - r.global_basis.z * 0.5))

	# empurra o drone contra a parede mais próxima
	var alto: Vector3 = r.centro()
	var parede := {}
	for i in 32:
		var dir := Vector3.FORWARD.rotated(Vector3.UP, TAU * i / 32.0)
		var c: Dictionary = r._raio(alto, alto + dir * 25.0)
		if not c.is_empty() and absf(c.normal.y) < 0.2 and (parede.is_empty() or alto.distance_to(c.position) < alto.distance_to(parede.position)):
			parede = c
	if parede.is_empty():
		t.confere("achou uma parede para testar", false)
	else:
		var volta: Vector3 = r.global_position
		var n: Vector3 = parede.normal
		r.global_position = parede.position + n * 1.5 - Vector3.UP * r.ALTO
		r.empurra = -n * 6.0
		await t.seg(1.0)
		var folga: float = (r.centro() - parede.position).dot(n)
		t.confere("nao atravessa parede (folga %.2f m)" % folga, folga > 0.3)
		r.empurra = Vector3.ZERO
		r.global_position = volta
		r.reset_physics_interpolation()

	r.ferir(9999.0)
	await t.seg(4.0)
	r = await t.arena("drone", 9.0)
	_curar(j)
	r.parado = true
	await t.seg(1.5)
	t.mirar(r)
	await t.quadros(2)
	await t.foto("drone_9m")
	r.parado = false
	r.recarga = 0.0
	await _ate_mirar(t, j, r)
	await t.seg(0.25)
	t.mirar(r)
	await t.foto("aviso")
	await t.seg(0.5)
	t.mirar(r)
	await t.foto("rajada")

	r.parado = true
	r.estado = Inimigo.Estado.VOA
	r.laser.visible = false
	await t.seg(1.0)
	var volta_j := j.global_position
	var frente: Vector3 = r.global_basis.z.rotated(Vector3.UP, 0.45)
	j.set_physics_process(false)
	j.global_position = r.centro() + frente * 1.7 - Vector3.UP * 1.75
	j.reset_physics_interpolation()
	j.suporte.process_mode = Node.PROCESS_MODE_DISABLED
	await t.quadros(3)
	t.mirar(r)
	await t.quadros(4)
	j.suporte.visible = false
	await t.foto("drone_perto")
	j.global_position = volta_j
	j.reset_physics_interpolation()
	j.suporte.process_mode = Node.PROCESS_MODE_INHERIT
	j.set_physics_process(true)

	r.parado = false
	r.recarga = 99.0
	var caiu := [false]
	r.exploded.connect(func() -> void: caiu[0] = true)
	await t.seg(1.0)
	for i in 30:
		if r.dead:
			break
		_curar(j)
		t.mirar(r)
		await t.quadros(2)
		j.atirando = true
		await t.seg(0.12)
		j.atirando = false
		await t.seg(0.05)
	t.confere("morre com tiro", r.dead)
	await t.seg(0.25)
	if is_instance_valid(r):
		t.mirar(r)
		await t.foto("queda")
	await t.seg(2.0)
	var piso: Dictionary = g.chao(r.global_position, 0.5)
	t.confere("cai e explode no chao", caiu[0] and not piso.is_empty() and absf(r.global_position.y - piso.position.y) < 0.4)
	await t.seg(3.5)
	t.confere("some depois", not is_instance_valid(r))

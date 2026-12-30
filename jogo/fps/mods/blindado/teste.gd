extends RefCounted

var t: Node

func _tiros(j: Player, r: Node3D, n: int, alto := 1.3) -> void:
	for i in n:
		j.municao[j.arma] = 30
		t.mirar(r, alto)
		await t.quadros(2)
		j.atirar()
		await t.quadros(1)

func _curar(j: Player) -> void:
	j.vida = 100.0
	j.colete = 100.0

func rodar(teste: Node) -> void:
	t = teste
	var j: Player = await t.partida()
	var reg: Dictionary = t.g.inimigos.blindado
	t.confere("registrado", reg.desde == 3 and reg.cobra == 2)
	var r: Node3D = await t.arena("blindado", 5.0)
	r.parado = true
	_curar(j)
	r.global_position = j.global_position + (r.global_position - j.global_position).normalized() * 3.6
	await t.seg(0.6)
	t.mirar(r, 1.25)
	await t.foto("frente")

	var tris := 0
	for m: MeshInstance3D in r.find_children("*", "MeshInstance3D", true, false):
		if m.mesh is ArrayMesh:
			tris += m.mesh.surface_get_array_len(0) / 3
	print("DIAG triangulos=", tris)
	t.confere("modelo ate 5 mil triangulos", tris <= 5000)

	j.equipar("fuzil", true)
	j.mirando = true
	await t.seg(0.5)
	var vida: float = r.health
	var esc: float = r.escudo
	await _tiros(j, r, 3)
	t.confere("tiro de frente nao fere com escudo", r.health == vida)
	t.confere("tiro de frente gasta o escudo", r.escudo < esc)
	await _tiros(j, r, 4)
	j.mirando = false
	await t.seg(0.4)
	await t.foto("escudo_rachado")
	j.mirando = true
	for i in 30:
		if r.escudo <= 0.0:
			break
		await _tiros(j, r, 1)
	t.confere("escudo quebra", r.escudo <= 0.0 and not r.barreira.visible)
	vida = r.health
	await _tiros(j, r, 2)
	t.confere("sem escudo, tiro de frente fere", r.health < vida)
	await t.seg(8.5)
	t.confere("escudo volta apos 8 s", r.escudo == r.escudo_max and r.barreira.visible)

	r.rotation.y += PI
	await t.seg(0.2)
	vida = r.health
	await _tiros(j, r, 1, 1.62)
	var tirou: float = vida - r.health
	print("DIAG dano pelas costas=", tirou)
	t.confere("tiro por tras no tanque fere em dobro", tirou > Dados.dano("fuzil") * 1.6 and r.escudo == r.escudo_max)
	j.mirando = false
	await t.seg(0.5)
	t.mirar(r, 1.25)
	await t.foto("costas")

	# granada na frente: metade vai para o escudo, metade passa
	r.rotation.y += PI
	await t.quadros(3)
	vida = r.health
	esc = r.escudo
	j.explodiu.emit(r.global_position + r.global_basis.z * 2.0)
	r.ferir(100.0)
	t.confere("granada ignora metade do escudo", is_equal_approx(vida - r.health, 50.0) and is_equal_approx(esc - r.escudo, 50.0))

	# vira devagar
	var de := r.rotation.y
	r.rotation.y += PI
	r.recarga_canhao = 99.0
	r.parado = false
	await t.seg(1.0)
	t.confere("vira devagar", absf(angle_difference(r.rotation.y, de)) > 1.2)
	r.queue_free()
	r.remove_from_group("robos")

	_curar(j)
	r = await t.arena("blindado", 10.0)
	r.recarga_canhao = 0.0
	for i in 60:
		if r.estado == 1:
			break
		await t.seg(0.05)
	t.confere("canhao avisa antes", r.estado == 1 and r.sons.carga.playing)
	await t.seg(0.8)
	t.confere("canhao brilha", r.luz.visible and r.plasma.emission_energy_multiplier > 3.0)
	t.confere("nao fere durante o aviso", j.vida + j.colete == 200.0)
	t.mirar(r, 1.25)
	await t.foto("carregando")
	for i in 60:
		if j.vida + j.colete < 200.0:
			break
		await t.seg(0.05)
	t.confere("canhao fere", j.vida + j.colete < 200.0)

	await t.seg(1.0)
	_curar(j)
	r.recarga_canhao = 0.0
	for i in 80:
		if r.estado == 1:
			break
		await t.seg(0.05)
	await t.seg(0.8)
	var lado: Vector3 = r.global_basis.x * 5.0
	var p0 := j.global_position
	j.global_position = p0 + (lado if t.g.livre(p0 + lado, 0.4) else -lado)
	j.reset_physics_interpolation()
	await t.seg(2.0)
	t.confere("da para desviar", j.vida + j.colete == 200.0)
	r.queue_free()
	r.remove_from_group("robos")

	_curar(j)
	r = await t.arena("blindado", 3.0)
	r.recarga_canhao = 99.0
	r.global_position = j.global_position + (r.global_position - j.global_position).normalized() * 2.4
	for i in 40:
		if r.estado == 2:
			break
		await t.seg(0.05)
	t.confere("investida avisa", r.estado == 2 and j.vida + j.colete == 200.0)
	var antes := j.global_position
	await t.seg(1.3)
	print("DIAG empurrao=", antes.distance_to(j.global_position))
	t.confere("investida fere e empurra", j.vida + j.colete < 200.0 and antes.distance_to(j.global_position) > 0.6)

	var mortes := [0]
	r.exploded.connect(func() -> void: mortes[0] += 1)
	r.ferir(99999.0)
	r.ferir(99999.0)
	t.confere("morre uma vez", r.dead and mortes[0] == 1)
	await t.seg(6.0)
	t.confere("corpo some", not is_instance_valid(r))
	t.g.ir_lobby()
	await t.quadros(3)

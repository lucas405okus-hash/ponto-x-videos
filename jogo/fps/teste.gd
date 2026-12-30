extends Node
# Roda no GitHub: passa pelas telas, tira fotos e confere as regras principais.
var g: Node
var n := 0
var falhas := 0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	g = get_parent()
	_rodar()

func quadros(q: int) -> void:
	for i in q:
		await get_tree().process_frame

func foto(nome: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	print("TEMPO ", Time.get_ticks_msec() / 1000, " s, quadro ", Engine.get_frames_drawn())
	await quadros(4)
	await RenderingServer.frame_post_draw
	n += 1
	get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
	print("FOTO ", nome)

func confere(nome: String, ok: bool) -> void:
	print("OK   " if ok else "FALHA ", nome)
	if not ok:
		falhas += 1

func _rodar() -> void:
	print("COMECOU ", Time.get_ticks_msec() / 1000)
	await get_tree().create_timer(1.5).timeout
	Dados.d.creditos = 5000
	Dados.salvar()
	await foto("lobby")
	g.lobby.abrir("arsenal")
	await foto("arsenal")
	g.lobby.olhando = "precisao"
	g.lobby.abrir("arsenal")
	await foto("arsenal_rifle")
	g.lobby.abrir("missoes")
	await foto("missoes")
	g.lobby.abrir("ajustes")
	await foto("ajustes")
	g.lobby.abrir("operador")
	g.lobby.jogar.emit("operacao", 0)
	await get_tree().create_timer(1.5).timeout
	var j: Player = g.jogador
	confere("jogador no chao", j.is_on_floor())
	await foto("entrada")
	var p0 := j.global_position
	j.mover = Vector2(0, -1)
	await get_tree().create_timer(1.5).timeout
	j.mover = Vector2.ZERO
	confere("jogador anda", p0.distance_to(j.global_position) > 2.0)
	g.ir_lobby()
	await quadros(3)
	g.comecar("sobrevivencia", 0)
	await get_tree().create_timer(1.5).timeout
	j = g.jogador
	await foto("reator")
	# coloca um robô na frente
	g.pausa_onda = 999.0
	var frente := Vector3(-sin(j.giro), 0, -cos(j.giro))
	var lugar := j.global_position + frente * 9.0
	var c: Dictionary = g.chao(lugar, 1.5)
	g.nascer(c.position if not c.is_empty() else lugar)
	var r: Node3D = get_tree().get_nodes_in_group("robos")[0]
	await get_tree().create_timer(1.0).timeout
	mirar(j, r)
	await foto("robo")
	for k: String in Dados.ARMAS:
		j.equipar(k, true)
		await get_tree().create_timer(0.4).timeout
		mirar(j, r)
		await foto("arma_" + k)
		j.mirando = true
		await get_tree().create_timer(0.6).timeout
		await foto("mira_" + k)
		j.mirando = false
	j.equipar("fuzil", true)
	await get_tree().create_timer(0.3).timeout
	var antes: int = j.municao.fuzil
	var vida: float = r.health
	mirar(j, r)
	j.atirando = true
	await get_tree().create_timer(0.5).timeout
	await foto("tiro")
	j.atirando = false
	_diag(j, r)
	confere("gasta municao", j.municao.fuzil < antes)
	confere("tiro fere o robo", r.dead or r.health < vida)
	j.recarregar()
	await get_tree().create_timer(0.7).timeout
	await foto("recarga")
	await get_tree().create_timer(2.0).timeout
	confere("recarrega", j.municao.fuzil == 30)
	var v0 := j.vida + j.colete
	for i in 9:
		await get_tree().create_timer(1.0).timeout
		_diag(j, r)
	confere("robo ataca", j.vida + j.colete < v0 or r.dead)
	await foto("ataque")
	if not r.dead:
		r.ferir(9999.0)
	confere("robo morre", r.dead)
	await get_tree().create_timer(0.3).timeout
	await foto("explosao")
	g.pausa_onda = 0.0
	await get_tree().create_timer(4.0).timeout
	confere("onda nasce", g.vivos() > 0)
	g.pausar()
	await foto("pausa")
	g.continuar()
	j.ferir(9999.0, Vector3.ZERO)
	await get_tree().create_timer(3.0).timeout
	confere("tela final", g.estado == "fim")
	await foto("fim")
	g.ir_lobby()
	await quadros(5)
	confere("volta ao lobby", g.estado == "lobby")
	print("RESULTADO falhas=", falhas)
	get_tree().quit()

func _diag(j: Player, r: Node3D) -> void:
	var o := j.camera.global_position
	var q := PhysicsRayQueryParameters3D.create(o, o - j.camera.global_basis.z * 60.0, 0xFFFFFFFF, [j.get_rid()])
	var c := j.get_world_3d().direct_space_state.intersect_ray(q)
	print("DIAG jogador ", j.global_position, " robo ", r.global_position, " camada ", r.collision_layer, " estado ", r.state, " ve ", r.alvo_visivel, " vida ", r.health, " bate em ", c.get("collider"), " ", c.get("position"))

func mirar(j: Player, r: Node3D) -> void:
	var v: Vector3 = r.global_position + Vector3.UP * 1.3 - j.camera.global_position
	j.giro = atan2(-v.x, -v.z)
	j.inclina = atan2(v.y, Vector2(v.x, v.z).length())

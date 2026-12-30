extends Node
# Roda sem ninguém olhando: --teste (base) ou --teste=modulo. Com "--fotos" também tira fotos.
var g: Node
var n := 0
var falhas := 0
var fotos := "--fotos" in OS.get_cmdline_user_args()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	g = get_parent()
	if fotos:
		# não desenha enquanto espera; precisa de --fixed-fps
		RenderingServer.render_loop_enabled = false
	_rodar()

func quadros(q: int) -> void:
	for i in q:
		await get_tree().process_frame

func seg(t: float) -> void:
	await get_tree().create_timer(t).timeout

func foto(nome: String) -> void:
	if not fotos:
		return
	RenderingServer.render_loop_enabled = true
	await quadros(3)
	await RenderingServer.frame_post_draw
	n += 1
	get_viewport().get_texture().get_image().save_png("user://%02d_%s.png" % [n, nome])
	RenderingServer.render_loop_enabled = false
	print("FOTO ", nome, " ", Time.get_ticks_msec() / 1000, " s")

func confere(nome: String, ok: bool) -> void:
	print("OK   " if ok else "FALHA ", nome)
	if not ok:
		falhas += 1

# entra numa partida e devolve o jogador
func partida(modo := "sobrevivencia", dif := 0) -> Player:
	if g.estado != "lobby":
		g.ir_lobby()
		await quadros(3)
	g.comecar(modo, dif)
	await seg(1.0)
	return g.jogador

# leva o jogador a um lugar com visão livre e põe um inimigo na frente dele
func arena(tipo := "robo", distancia := 9.0) -> Node3D:
	g.pausa_onda = 999.0
	var j: Player = g.jogador
	var melhor := []
	var erro := 99.0
	for a: int in g.grafo.get_point_ids():
		for b: int in g.grafo.get_point_connections(a):
			var p: Vector3 = g.grafo.get_point_position(a)
			var q: Vector3 = g.grafo.get_point_position(b)
			var e := absf(p.distance_to(q) - distancia) + absf(p.y - q.y) * 6.0
			if e < erro and g.livre(p) and g.livre(q):
				erro = e
				melhor = [p, q]
	j.global_position = melhor[0] + Vector3.UP * 0.1
	j.velocity = Vector3.ZERO
	j.reset_physics_interpolation()
	var r: Node3D = g.nascer(melhor[1], tipo)
	await seg(0.3)
	mirar(r)
	await quadros(2)
	return r

func mirar(r: Node3D, alto := 1.2) -> void:
	var j: Player = g.jogador
	var v: Vector3 = r.global_position + Vector3.UP * alto - j.camera.global_position
	j.giro = atan2(-v.x, -v.z)
	j.inclina = atan2(v.y, Vector2(v.x, v.z).length())

func _rodar() -> void:
	await seg(1.0)
	var qual := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--teste="):
			qual = a.get_slice("=", 1)
	if qual == "":
		await _base()
	elif g.mods.has(qual) and g.mods[qual].has_method("testar"):
		await g.mods[qual].testar(self)
	else:
		confere("modulo " + qual + " tem testar(t)", false)
	print("RESULTADO falhas=", falhas)
	get_tree().quit()

func _base() -> void:
	Dados.d.creditos = 5000
	Dados.salvar()
	await foto("lobby")
	for a: String in g.lobby.abas:
		g.lobby.abrir(a)
		await quadros(2)
	confere("lobby ocupa a tela", g.lobby.size.x > 1000)
	g.lobby.abrir("arsenal")
	await foto("arsenal")
	var j: Player = await partida("operacao")
	confere("jogador no chao", j.is_on_floor())
	confere("painel ocupa a tela", g.hud.size.x > 1000 and g.hud.botoes.tiro[0].x > 800)
	await foto("entrada")
	var p0 := j.global_position
	j.mover = Vector2(0, -1)
	await seg(1.5)
	j.mover = Vector2.ZERO
	confere("jogador anda", p0.distance_to(j.global_position) > 2.0)
	j = await partida()
	await foto("reator")
	var r := await arena()
	await foto("robo")
	for k: String in Dados.ARMAS:
		j.equipar(k, true)
		await seg(0.3)
		mirar(r)
		var antes: int = j.municao[k]
		var vida: float = r.health
		j.vida = 100.0
		j.colete = 100.0
		j.mirando = true
		await seg(0.5)
		mirar(r)
		await quadros(2)
		j.atirando = true
		await seg(0.15)
		j.atirando = false
		confere(k + " gasta municao", j.municao[k] < antes)
		confere(k + " fere o robo", r.dead or r.health < vida)
		j.mirando = false
		r.health = maxf(r.health, 300.0)
	j.equipar("fuzil", true)
	j.recarregar()
	await seg(3.0)
	confere("recarrega", j.municao.fuzil == 30)
	j.vida = 100.0
	j.colete = 100.0
	for i in 12:
		await seg(1.0)
		if j.vida + j.colete < 200.0:
			break
	confere("robo ataca", j.vida + j.colete < 200.0)
	await foto("ataque")
	r.ferir(9999.0)
	confere("robo morre", r.dead)
	for k: String in g.inimigos:
		j.vida = 100.0
		var q := await arena(k)
		confere("nasce " + k, q != null and q.is_in_group("robos"))
		q.ferir(99999.0)
		confere("morre " + k, q.dead)
	j.vida = 100.0
	g.pausa_onda = 0.0
	await seg(4.0)
	confere("onda nasce", g.vivos() > 0)
	g.pausar()
	await foto("pausa")
	g.continuar()
	j.ferir(9999.0, Vector3.ZERO)
	await seg(3.0)
	confere("tela final", g.estado == "fim")
	await foto("fim")
	g.ir_lobby()
	await quadros(5)
	confere("volta ao lobby", g.estado == "lobby")
	for m: String in Dados.modos:
		j = await partida(m)
		await seg(2.0)
		confere("modo " + m + " abre", g.estado == "partida" and j.ativo)
	g.ir_lobby()
	await quadros(3)

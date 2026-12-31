extends Node
# Só testes da tela de jogo (--teste=hud).
var g: Node

func _toque(i: int, p: Vector2, desce: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.index = i
	e.position = p
	e.pressed = desce
	g.hud._input(e)

func _arrasta(i: int, p: Vector2, rel: Vector2) -> void:
	var e := InputEventScreenDrag.new()
	e.index = i
	e.position = p
	e.relative = rel
	g.hud._input(e)

func testar(t) -> void:
	var j: Player = await t.partida("sobrevivencia")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	g.pausa_onda = 999.0
	var h: Control = g.hud
	await t.arena("robo", 9.0)
	for q in get_tree().get_nodes_in_group("robos"):
		q.process_mode = Node.PROCESS_MODE_DISABLED

	# tamanhos de tela
	for tam: Vector2i in [Vector2i(1600, 720), Vector2i(1280, 720), Vector2i(2400, 1080), Vector2i(1600, 720)]:
		get_window().size = tam
		await t.quadros(5)
		var r := Rect2(Vector2.ZERO, h.size)
		var dentro := true
		var sobre := ""
		var chaves: Array = h.botoes.keys()
		for k: String in chaves:
			var b: Array = h.botoes[k]
			dentro = dentro and r.grow(-b[1]).has_point(b[0])
			for o: String in chaves:
				if o > k and k != "troca" and o != "troca" and b[0].distance_to(h.botoes[o][0]) < b[1] + h.botoes[o][1]:
					sobre += k + "/" + o + " "
		t.confere("%s botoes dentro (tela %s)" % [tam, h.size], dentro)
		t.confere("%s sem botoes sobrepostos %s" % [tam, sobre], sobre == "")
		var certos := true
		for k: String in chaves:
			if k in ["troca", "pausa"]:
				continue
			# borda folgada: 1,15 raio para fora do centro da tela
			_toque(7, h.botoes[k][0], true)
			certos = certos and h.dedos.get(7) == k
			_toque(7, h.botoes[k][0], false)
			j.mirando = false
			j.agachado = false
			h.corrida = false
		t.confere("%s cada botao responde" % tam, certos)
		j.granadas = 3
		j.kits = 2

	# área segura (câmera furada)
	var jan := Vector2(get_window().size)
	h.area_teste = Rect2(90, 0, jan.x - 150, jan.y - 20)
	h.montar_botoes()
	t.confere("area segura afasta botoes", h.margem.x > 50 and h.margem.z > 30 and h.botoes.tiro2[0].x > 90 + 50 and h.botoes.pausa[0].x < h.size.x - 48 - 30)
	h.area_teste = Rect2()
	h.montar_botoes()

	# andar e correr com o manche
	await t.arena("robo", 9.0)
	var p0 := j.global_position
	var ini := Vector2(200, h.size.y - 230)
	_toque(0, ini, true)
	_arrasta(0, ini + Vector2(0, -40), Vector2(0, -40))
	await t.seg(0.3)
	t.confere("manche pouco: anda sem correr", j.mover.y < -0.3 and not j.correndo)
	_arrasta(0, ini + Vector2(0, -140), Vector2(0, -100))
	await t.seg(0.6)
	t.confere("manche ate o fim: corre", j.correndo)
	t.confere("jogador andou", p0.distance_to(j.global_position) > 1.0)

	# corrida travada: um toque, sem segurar nada
	_toque(0, ini, false)
	await t.arena("robo", 9.0)
	p0 = j.global_position
	_toque(3, h.botoes.corre[0], true)
	_toque(3, h.botoes.corre[0], false)
	await t.seg(0.8)
	t.confere("corre sem segurar", h.corrida and j.correndo and p0.distance_to(j.global_position) > 1.5)
	await t.foto("correndo")
	_toque(0, ini, true)
	_arrasta(0, ini + Vector2(0, 90), Vector2(0, 90))
	await t.seg(0.1)
	t.confere("puxar para tras solta a corrida", not h.corrida and not j.correndo)
	_toque(0, ini, false)
	_toque(3, h.botoes.corre[0], true)
	_toque(3, h.botoes.corre[0], false)
	_toque(3, h.botoes.corre[0], true)
	_toque(3, h.botoes.corre[0], false)
	await t.seg(0.1)
	t.confere("segundo toque para", not h.corrida and j.mover == Vector2.ZERO)
	_toque(0, ini, true)
	_arrasta(0, ini + Vector2(0, -100), Vector2(0, -100))

	# segundo dedo olha enquanto anda
	var g0 := j.giro
	var meio := Vector2(h.size.x * 0.68, h.size.y * 0.35)
	_toque(1, meio, true)
	_arrasta(1, meio + Vector2(60, 0), Vector2(60, 0))
	t.confere("olha com segundo dedo andando", j.giro < g0 - 0.05 and j.mover.y < -0.5)
	_toque(1, meio, false)

	# atirar e olhar com o mesmo dedo
	g0 = j.giro
	var muni: int = j.municao[j.arma]
	var tiro: Vector2 = h.botoes.tiro[0]
	_toque(1, tiro, true)
	_arrasta(1, tiro + Vector2(-50, 0), Vector2(-50, 0))
	await t.seg(0.35)
	t.confere("atira", j.municao[j.arma] < muni)
	t.confere("olha atirando", j.giro > g0 + 0.05 and j.atirando)
	_toque(2, h.botoes.tiro2[0], true)
	_toque(1, tiro, false)
	t.confere("segundo botao de tiro mantem o fogo", j.atirando)
	_toque(2, h.botoes.tiro2[0], false)
	t.confere("solta e para", not j.atirando and j.mover.y < -0.5)
	_toque(0, ini, false)
	t.confere("solta manche e para", j.mover == Vector2.ZERO)

	# evento real passando pelo Input
	var e := InputEventScreenTouch.new()
	e.index = 3
	e.position = get_viewport().get_final_transform() * (h.botoes.tiro[0] as Vector2)
	e.pressed = true
	Input.parse_input_event(e)
	await t.quadros(3)
	t.confere("toque pelo Input chega", h.dedos.get(3) == "tiro" and j.atirando)
	e = e.duplicate()
	e.pressed = false
	Input.parse_input_event(e)
	await t.quadros(3)
	t.confere("soltar pelo Input", not j.atirando)

	# trocar
	await t.seg(0.6)
	var antes := j.arma
	_toque(0, h.botoes.troca[0], true)
	_toque(0, h.botoes.troca[0], false)
	t.confere("troca de arma", j.arma != antes)
	await t.seg(0.6)
	_toque(0, h.botoes.troca[0], true)
	_toque(0, h.botoes.troca[0], false)
	await t.seg(0.6)

	# mira por arma
	var raios := {}
	for k: String in Dados.ARMAS:
		j.equipar(k, true)
		j.velocity = Vector3.ZERO
		j.espalha = 0.0
		await t.seg(0.5)
		raios[k] = h.abertura
		await t.quadros(2)
	t.confere("mira da escopeta maior que a do fuzil", raios.escopeta > raios.fuzil + 10.0)

	# espaços de arma: cada um chama a sua
	j.equipar("fuzil", true)
	var a_t: Rect2 = h._area_troca()
	_toque(0, a_t.end - Vector2(30, 20), true)
	_toque(0, Vector2.ZERO, false)
	t.confere("toque na pistola", j.arma == "pistola")
	await t.seg(0.6)
	_toque(0, a_t.end - Vector2(30, 20), true)
	_toque(0, Vector2.ZERO, false)
	t.confere("tocar na arma que já está na mão não troca", j.arma == "pistola")
	_toque(0, a_t.position + Vector2(40, a_t.size.y - 20), true)
	_toque(0, Vector2.ZERO, false)
	t.confere("toque na principal", j.arma != "pistola")
	await t.seg(0.6)

	# recarga
	j.equipar("fuzil", true)
	j.municao.fuzil = 3
	await t.quadros(3)
	_toque(0, h.botoes.recarga[0], true)
	_toque(0, h.botoes.recarga[0], false)
	await t.seg(0.5)
	t.confere("arco de recarga com duracao certa", j.recarga > 0.0 and is_equal_approx(h.recarga_total, Dados.tempo_troca("fuzil")))
	await t.seg(2.0)

	# acertos, abates, feed, sequência
	g.ir_lobby()
	await t.quadros(3)
	j = await t.partida("sobrevivencia")
	g.pausa_onda = 999.0
	h = g.hud
	var a: Node3D = await t.arena("robo", 9.0)
	var b: Node3D = g.nascer(a.global_position + Vector3(1.2, 0, 0.8), "robo")
	a.process_mode = Node.PROCESS_MODE_DISABLED
	b.process_mode = Node.PROCESS_MODE_DISABLED
	await t.quadros(3)
	var pts: int = g.pontos
	for r: Node3D in [a, b]:
		var matou: bool = r.ferir(9999.0)
		j.acertou.emit(r == b, matou, 120.0, r.global_position + Vector3.UP * 1.5)
	t.confere("feed com dois abates", h.feed.size() == 2 and h.feed[0][0] == "Robô")
	t.confere("feed marca critico so no segundo", not h.feed[0][3] and h.feed[1][3])
	t.confere("sequencia dupla", h.seq == 2 and h.seq_pontos == 200.0)
	t.confere("marcador de abate", h.marca_tipo == 2 and h.marca > 0.0)
	t.confere("sem aviso duplicado", not h.msg.begins_with("Robô destruído"))
	t.confere("pontos do jogo seguem iguais", g.pontos - pts == 235)
	await t.seg(1.0)
	t.confere("pontos animados chegam", roundi(h.pontos_vis) == g.pontos)

	# dano com atraso e direção
	j.vida = 100.0
	j.colete = 0.0
	await t.quadros(3)
	j.ferir(40.0, j.global_position + j.camera.global_basis.x * 5.0)
	await t.quadros(3)
	t.confere("barra atrasada", h.vida_atraso > j.vida + 20.0)
	t.confere("indicador a direita", h.feridas.size() == 1 and h.feridas[0][0] > 1.0)
	await t.seg(1.6)
	t.confere("barra alcanca", absf(h.vida_atraso - j.vida) < 1.0)

	# granada
	j.jogar_granada()
	await t.quadros(3)
	t.confere("granada rastreada", h.granadas_vivas.size() == 1)
	await t.seg(2.0)
	t.confere("granada some", h.granadas_vivas.is_empty())

	# pausa
	_toque(0, Vector2(200, h.size.y - 230), true)
	_arrasta(0, Vector2(200, h.size.y - 330), Vector2(0, -100))
	_toque(1, h.botoes.pausa[0], true)
	t.confere("pausa pelo toque", g.estado == "pausa" and not h.visible and j.mover == Vector2.ZERO and h.dedos.is_empty() and h.manche < 0)
	g.continuar()
	t.confere("continua", g.estado == "partida" and h.visible)

	# contagem entre ondas
	g.onda = 2
	g.pausa_onda = 4.5
	await t.quadros(3)
	t.confere("contagem da proxima onda", h.inimigos_vivos.is_empty())
	await t.foto("contagem")

	if not t.fotos:
		return
	# fotos com combate
	j.vida = 100.0
	j.colete = 50.0
	g.pausa_onda = 999.0
	a = await t.arena("robo", 8.0)
	a.process_mode = Node.PROCESS_MODE_DISABLED
	b = g.nascer(j.global_position - j.camera.global_basis.z * -6.0, "robo")
	b.process_mode = Node.PROCESS_MODE_DISABLED
	for i in 2:
		h._morreu(a)
	j.acertou.emit(false, true, 60.0, a.global_position + Vector3.UP * 1.6)
	j.acertou.emit(true, true, 120.0, a.global_position + Vector3.UP * 1.8)
	j.municao.fuzil = 4
	j.ferir(30.0, j.global_position + j.camera.global_basis.x * 5.0)
	t.mirar(a)
	await t.quadros(8)
	await t.foto("combate")
	h.area_teste = Rect2(60, 0, get_window().size.x - 100, get_window().size.y)
	h.montar_botoes()
	j.municao.fuzil = 30
	j.municao.pistola = 15
	h.feridas.clear()
	j.jogar_granada()
	j.recarga = 1.0
	_toque(0, Vector2(220, h.size.y - 230), true)
	_arrasta(0, Vector2(220, h.size.y - 340), Vector2(0, -110))
	_toque(1, h.botoes.tiro[0], true)
	j.atirando = false
	await t.quadros(10)
	await t.foto("granada_toque")
	_toque(0, Vector2.ZERO, false)
	_toque(1, Vector2.ZERO, false)
	h.area_teste = Rect2()
	j.equipar("escopeta", true)
	get_window().size = Vector2i(1280, 720)
	g.onda = 3
	await t.seg(1.0)
	await t.foto("escopeta_16x9")

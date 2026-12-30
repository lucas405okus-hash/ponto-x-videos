extends RefCounted
# --teste=squad. SQUAD_PARTE (ambiente) escolhe: regras, partidas, equilibrio; vazio roda as duas primeiras.
var t: Node
var sq: Node
var g: Node

func rodar(teste: Node, modulo: Node) -> void:
	t = teste
	sq = modulo
	g = sq.g
	var parte := OS.get_environment("SQUAD_PARTE")
	if t.fotos:
		await _fotos()
		return
	if parte in ["", "regras"]:
		await _regras()
	if parte in ["", "partidas"]:
		await _partidas()
	if parte == "equilibrio":
		await _equilibrio()
	sq.so_bots = false
	sq.sem_corpo = false
	sq.niveis_iguais = false

func _entra(dif := 0) -> Player:
	var j: Player = await t.partida("squad", dif)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	return j

func _ate(cond: Callable, limite: float) -> bool:
	var ini: float = sq.relogio
	while not cond.call():
		await t.quadros(1)
		if sq.relogio - ini > limite or g.estado != "partida":
			return cond.call()
	return true

func _congela() -> void:
	for m: RefCounted in sq.membros:
		if m.corpo is CharacterBody3D and not m.corpo is Player:
			m.corpo.parado = true

# ponto da malha com linha livre até outro à distância pedida
func _par(d: float) -> Array:
	var melhor := []
	var erro := 99.0
	for i in 400:
		var a: Vector3 = sq.malha.pos[randi() % sq.malha.pos.size()]
		var b: Vector3 = sq.malha.pos[randi() % sq.malha.pos.size()]
		var e := absf(a.distance_to(b) - d) + absf(a.y - b.y) * 3.0
		if e < erro and sq.malha.reto(a, b) and sq.livre_entre(a + Vector3.UP * 1.2, b + Vector3.UP * 1.2):
			erro = e
			melhor = [a, b]
	return melhor

func _por(m: RefCounted, p: Vector3, para: Vector3) -> void:
	var v := para - p
	if m.corpo is Player:
		m.corpo.global_position = p + Vector3.UP * 0.1
		m.corpo.velocity = Vector3.ZERO
		m.corpo.giro = atan2(-v.x, -v.z)
		m.corpo.inclina = 0.0
		m.corpo.reset_physics_interpolation()
	else:
		m.corpo.renascer(p, atan2(v.x, v.z))
		m.corpo.parado = true

func _regras() -> void:
	seed(5)
	print("DIAG órfãos no começo ", Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	t.confere("squad é o primeiro modo", Dados.modos.keys()[0] == "squad" and g.lobby.modo == "squad")
	var cred: int = int(Dados.d.creditos)
	var j := await _entra()
	var eu: RefCounted = sq.eu
	t.confere("8 participantes, 4 rivais e 3 aliados", sq.membros.size() == 8 and t.get_tree().get_nodes_in_group("robos").size() == 4 and t.get_tree().get_nodes_in_group("aliados").size() == 3)
	t.confere("começa com pistola e na compra", j.arma == "pistola" and sq.fase == "compra" and sq.tela.loja_aberta())
	await _ate(func() -> bool: return sq.malha.pronta, 11.0)
	print("DIAG malha ", sq.malha.pos.size(), " pontos, passo ", sq.malha.passo, ", faixas ", sq.malha.faixas.map(func(f: PackedInt32Array) -> int: return f.size()), ", pronta em ", snappedf(sq.relogio, 0.1), " s")
	t.confere("malha liga as duas bases", sq.malha.ligada)
	t.confere("há mais de um caminho", sq.malha.faixas.size() >= 2)
	# compra
	var antes: int = eu.dinheiro
	t.confere("compra colete", sq.comprar("colete") and j.colete == 100.0 and eu.dinheiro == antes - 500)
	t.confere("não repete colete", not sq.comprar("colete") and eu.dinheiro == antes - 500)
	t.confere("sem dinheiro não compra", not sq.comprar("precisao") and j.arma == "pistola")
	eu.dinheiro = 5000
	t.confere("compra fuzil e equipa", sq.comprar("fuzil") and j.arma == "fuzil" and eu.dinheiro == 3100)
	sq.comprar("granada")
	sq.comprar("parede")
	t.confere("granada e parede contam", j.granadas == 1 and eu.paredes == 2)
	t.confere("lobby não gasta", int(Dados.d.creditos) == cred)
	# barreira
	sq.tela.abrir_loja(false)
	await t.quadros(2)
	j.mover = Vector2(0, -1)
	await t.seg(2.5)
	t.confere("barreira segura o jogador", Vector2(j.global_position.x - sq.base_de(0).x, j.global_position.z - sq.base_de(0).z).length() < sq.RAIO_BASE)
	j.mover = Vector2.ZERO
	var rival: RefCounted = sq.membros[4]
	t.confere("sem dano na compra", not rival.corpo.ferir(500.0) and rival.corpo.health == 100.0)
	await _ate(func() -> bool: return sq.fase == "combate", 14.0)
	_congela()
	t.confere("combate começa", sq.fase == "combate" and not sq.tela.loja_aberta())
	# aliado não fere aliado
	var amigo: RefCounted = sq.membros[1]
	t.confere("aliado não fere aliado", not sq.atingir(amigo, 90.0, eu, false, Vector3.ZERO) and amigo.corpo.health == 100.0)
	var p := _par(9.0)
	_por(eu, p[0], p[1])
	_por(amigo, p[1], p[0])
	for i in range(2, 8):
		if i != 4:
			_por(sq.membros[i], sq.lugares[1][i % 4], p[0])
	await t.seg(0.6)
	t.mirar(amigo.corpo)
	j.atirando = true
	await t.seg(0.6)
	j.atirando = false
	t.confere("tiro no aliado não tira vida", amigo.corpo.health == 100.0)
	# tiro no rival, cabeça e parede
	_por(amigo, sq.lugares[0][1], p[0])
	_por(rival, p[1], p[0])
	rival.corpo.colete = 0.0
	await t.seg(0.6)
	t.mirar(rival.corpo)
	j.mirando = true
	await t.seg(0.5)
	j.atirando = true
	await t.seg(0.12)
	j.atirando = false
	t.confere("jogador fere o rival", rival.corpo.health < 100.0)
	t.confere("cabeça vale mais", rival.corpo.critico(rival.corpo.global_position + Vector3.UP * 1.6) and not rival.corpo.critico(rival.corpo.global_position + Vector3.UP * 1.1))
	rival.corpo.critico_agora = false
	rival.corpo.health = 100.0
	j.inclina = 0.0
	sq.pedir_parede()
	await t.quadros(12)
	var w: StaticBody3D = null
	for q: StaticBody3D in sq.paredes:
		if q.de_pe():
			w = q
	t.confere("parede sobe e gasta uma", w != null and eu.paredes == 1)
	t.confere("parede apoiada no chão", absf(w.global_position.y - (j.global_position.y)) < 0.4)
	t.confere("parede tapa a visão", not sq.livre_entre(j.global_position + Vector3.UP * 1.5, rival.corpo.global_position + Vector3.UP * 1.2))
	t.mirar(w, 1.0)
	j.atirando = true
	await t.seg(0.5)
	t.confere("parede segura os tiros", rival.corpo.health == 100.0 and w.vida < w.VIDA)
	j.municao.fuzil = 30
	await t.seg(1.6)
	j.atirando = false
	j.mirando = false
	t.confere("parede quebra", not w.de_pe() and w.collision_layer == 0)
	# mesma pontaria sem ninguém no meio: o bot acerta o jogador
	j.vida = 100.0
	sq.disparo(rival, rival.corpo.olho(), (sq.peito(eu) - rival.corpo.olho()).normalized(), Vector2.ZERO)
	t.confere("rival fere o jogador", j.vida < 100.0)
	# granada de bot
	j.vida = 100.0
	j.colete = 0.0
	t.confere("bot joga granada", sq.jogar_granada(rival, j.global_position))
	await _ate(func() -> bool: return sq.granadas.is_empty(), 4.0)
	print("DIAG granada tirou ", 100.0 - j.vida)
	t.confere("granada do bot cai perto", j.vida < 90.0)
	# caído e levantado
	# longe da vista dos rivais, que ficam na base deles
	_por(amigo, sq.lugares[0][1], p[0])
	_por(rival, sq.lugares[1][0], p[0])
	await t.quadros(3)
	sq.atingir(amigo, 400.0, rival, false, Vector3.ZERO)
	t.confere("aliado cai em vez de morrer", amigo.caido and amigo.vivo and not amigo.corpo.dead)
	j.global_position = amigo.corpo.global_position + Vector3(0.9, 0.1, 0)
	await t.seg(3.3)
	t.confere("jogador levanta o aliado em 3 s", amigo.de_pe() and amigo.corpo.health >= 30.0 and eu.resgates == 1)
	j.ferir(500.0, Vector3.ZERO)
	t.confere("jogador cai e a partida segue", eu.caido and not j.ativo and g.estado == "partida")
	_por(amigo, j.global_position, sq.bases[0])
	amigo.corpo.global_position = sq.malha.pos[sq.malha.perto(j.global_position + Vector3(3, 0, 0))]
	amigo.corpo.parado = false
	await _ate(func() -> bool: return eu.de_pe(), 9.0)
	t.confere("bot levanta o jogador", eu.de_pe() and j.ativo and j.vida >= 30.0)
	amigo.corpo.parado = true
	sq.atingir(rival, 400.0, eu, false, Vector3.ZERO)
	t.confere("derrubar rival conta e ele fica caído", rival.caido)
	sq.atingir(rival, 100.0, eu, false, Vector3.ZERO)
	t.confere("caído pode ser finalizado", not rival.vivo and rival.corpo.dead and eu.abates == 1 and eu.mortes == 0)
	# sem ajuda o tempo acaba
	var outro: RefCounted = sq.membros[5]
	sq.atingir(outro, 400.0, eu, false, Vector3.ZERO)
	await _ate(func() -> bool: return not outro.vivo, 14.0)
	t.confere("caído sem socorro é eliminado", not outro.vivo)
	# zona
	j.vida = 100.0
	sq.resta = sq.TEMPO_ZONA
	await t.quadros(3)
	t.confere("zona abre nos 40 s finais", sq.zona_t > 0.0 and sq.zona_r > 20.0)
	sq.zona_t = 20.0
	var longe: Vector3 = sq.lugares[0][0] if sq.zona_c.distance_to(sq.lugares[0][0]) > sq.zona_c.distance_to(sq.lugares[1][0]) else sq.lugares[1][0]
	_por(eu, longe, sq.zona_c)
	var vida0 := j.vida
	sq.zona_t = 31.0
	await t.seg(1.5)
	t.confere("zona fere fora", j.vida < vida0)
	j.global_position = sq.malha.pos[sq.malha.perto(sq.zona_c)] + Vector3.UP * 0.1
	await t.quadros(3)
	j.vida = 90.0
	await t.seg(1.5)
	t.confere("dentro da zona não fere", j.vida >= 90.0)
	# observador
	sq.zona_t = 0.001
	sq.resta = 30.0
	j.ferir(500.0, Vector3.ZERO)
	sq.atingir(eu, 100.0, sq.membros[6], false, Vector3.ZERO)
	await t.quadros(5)
	t.confere("eliminado observa aliado", sq.camera.current and sq.observado != null and sq.observado.time == 0 and g.hud.so_camadas)
	var quem: RefCounted = sq.observado
	sq.observar(null)
	t.confere("troca de observado", sq.observado != quem)
	await t.seg(1.0)
	t.confere("câmera perto do aliado", sq.camera.global_position.distance_to(sq.observado.corpo.global_position) < 5.0)
	# tempo esgotado: mais vida ganha
	for i in 4:
		if sq.membros[i].de_pe():
			sq.membros[i].corpo.health = 50.0
		if sq.membros[4 + i].de_pe():
			sq.membros[4 + i].corpo.health = 20.0
	var din: int = eu.dinheiro
	sq.resta = 0.0
	await t.quadros(3)
	t.confere("no fim do tempo ganha quem tem mais vida", sq.placar == [1, 0] and sq.fase == "fim_rodada")
	t.confere("vitória paga", eu.dinheiro == din + 2300)
	await _ate(func() -> bool: return sq.fase == "compra", 6.0)
	t.confere("quem morreu volta de pistola; vivo guarda", j.ativo and j.arma == "pistola" and j.vida == 100.0 and j.camera.current and not g.hud.so_camadas or sq.tela.loja_aberta())
	# troca de lado
	var lado: Vector3 = sq.base_de(0)
	while sq.rodada < 4:
		sq.resta = 0.0
		await _ate(func() -> bool: return sq.fase == "combate", 3.0)
		_congela()
		sq._fim_rodada(sq.rodada % 2, "teste")
		sq.resta = 0.0
		await _ate(func() -> bool: return sq.fase == "compra", 3.0)
	t.confere("troca de lado na 4a rodada", sq.base_de(0) != lado and j.global_position.distance_to(sq.base_de(0)) < 7.0)
	while g.estado == "partida":
		sq.resta = 0.0
		await _ate(func() -> bool: return sq.fase == "combate", 3.0)
		sq._fim_rodada(0, "teste")
		sq.resta = 0.0
		await _ate(func() -> bool: return sq.fase == "compra", 3.0)
	t.confere("4 vitórias encerram", sq.placar[0] == 4 and g.estado == "fim" and g.janela != null)
	t.confere("créditos pagos no fim", int(Dados.d.creditos) > cred)
	g.ir_lobby()
	await t.quadros(8)
	var nos0: int = Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	for i in 2:
		await _entra()
		await t.seg(1.0)
		g.ir_lobby()
		await t.quadros(10)
	var nos1: int = Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
	print("DIAG nós ", nos0, " -> ", nos1, " órfãos ", Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	t.confere("volta ao lobby sem vazar", g.estado == "lobby" and nos1 <= nos0 + 4 and t.get_tree().get_nodes_in_group("robos").is_empty())
	t.confere("lobby lembra o modo", g.lobby.modo == "squad")

# joga uma partida inteira só com bots e devolve o resumo
func _so_bots(semente: int, rodadas := 0, dif := 1, iguais := true) -> Dictionary:
	sq.so_bots = true
	sq.sem_corpo = OS.get_environment("SQUAD_CORPO") == ""
	sq.niveis_iguais = iguais
	seed(semente)
	await _entra(dif)
	seed(semente)
	var t0 := Time.get_ticks_msec()
	var contato: Array = []
	var ultima := 0
	var ini := 0.0
	var quadros := 0
	while g.estado == "partida":
		await t.quadros(1)
		quadros += 1
		if sq.fase == "compra" and sq.resta > 0.5 and sq.malha.pronta:
			sq.resta = 0.5
		if sq.fase == "fim_rodada" and sq.resta > 0.3:
			sq.resta = 0.3
			if rodadas > 0 and sq.historico.size() >= rodadas:
				break
			if rodadas > 0:
				sq.placar = [0, 0]
		if sq.fase == "combate":
			if ultima != sq.rodada:
				ultima = sq.rodada
				ini = sq.relogio
				contato.append(-1.0)
			if contato[-1] < 0.0 and sq.membros.any(func(m: RefCounted) -> bool: return m.dano_rodada > 0.0):
				contato[-1] = snappedf(sq.relogio - ini, 0.1)
	var ms := maxi(Time.get_ticks_msec() - t0, 1)
	return {placar = sq.placar.duplicate(), historico = sq.historico.duplicate(), contato = contato, conta = sq.conta.duplicate(), travadas = sq.travadas, tempo = sq.relogio, ms_quadro = float(ms) / maxi(quadros, 1)}

func _partidas() -> void:
	for s: int in [11, 22, 33]:
		var r := await _so_bots(s)
		var tempos: Array = r.historico.map(func(h: Dictionary) -> int: return roundi(h.tempo))
		print("DIAG semente ", s, " placar ", r.placar, " rodadas(s) ", tempos, " contato ", r.contato, " tiros ", r.conta.tiros, " acerto ", snappedf(float(r.conta.acertos) / maxi(r.conta.tiros, 1), 0.01), " travadas ", r.travadas, " ms/quadro ", snappedf(r.ms_quadro, 0.01))
		var soma: int = r.placar[0] + r.placar[1]
		t.confere("semente %d: placar coerente" % s, r.placar.max() == 4 and r.placar.min() <= 3 and soma == r.historico.size())
		t.confere("semente %d: há confronto em toda rodada" % s, r.contato.all(func(c: float) -> bool: return c > 0.0 and c < 60.0))
		var a := float(r.conta.acertos) / maxi(r.conta.tiros, 1)
		t.confere("semente %d: acerto humano" % s, a > 0.12 and a < 0.5 and r.conta.tiros > 80)
		t.confere("semente %d: quase não prende" % s, r.travadas < soma * 11)
		var ab := 0
		var mo := 0
		for m: RefCounted in sq.membros:
			ab += m.abates
			mo += m.mortes
		t.confere("semente %d: eliminações batem com quedas" % s, ab <= mo and ab > 0)
	g.ir_lobby()
	await t.quadros(3)

func _equilibrio() -> void:
	var n := 36  # com 12 o acaso sozinho passa de 75% em cerca de 4% das vezes
	var qtd := OS.get_environment("SQUAD_RODADAS")
	if qtd != "":
		n = int(qtd)
	var dif := OS.get_environment("SQUAD_DIF")
	var r := await _so_bots(int(OS.get_environment("SQUAD_SEMENTE")) + 7, n, int(dif) if dif != "" else 1, dif == "")
	var time := 0
	var lado := 0
	var esgotou := 0
	for h: Dictionary in r.historico:
		time += h.venceu
		lado += h.lado
		if h.tempo > 89.0:
			esgotou += 1
	var total: int = r.historico.size()
	print("DIAG rodadas ", total, " time 1 venceu ", time, " base 1 venceu ", lado, " tempo esgotado ", esgotou, " tempos ", r.historico.map(func(h: Dictionary) -> int: return roundi(h.tempo)), " acerto ", snappedf(float(r.conta.acertos) / maxi(r.conta.tiros, 1), 0.01), " travadas ", r.travadas, " ms/quadro ", snappedf(r.ms_quadro, 0.01))
	if dif == "":
		t.confere("nenhum time acima de 75%", maxi(time, total - time) <= total * 0.75)
		t.confere("nenhuma base acima de 75%", maxi(lado, total - lado) <= total * 0.75)

func _fotos() -> void:
	seed(3)
	var j := await _entra(1)
	await _ate(func() -> bool: return sq.malha.pronta, 11.0)
	sq.eu.dinheiro = 2400
	sq.tela._atualizar()
	await t.foto("squad_compra")
	sq.eu.dinheiro = 5000
	sq.comprar("fuzil")
	sq.comprar("colete")
	sq.resta = 0.0
	await _ate(func() -> bool: return sq.fase == "combate", 3.0)
	_congela()
	var p := _par(13.0)
	_por(sq.eu, p[0], p[1])
	var lado: Vector3 = (p[1] - p[0]).cross(Vector3.UP).normalized()
	var perto := func(q: Vector3) -> Vector3: return sq.malha.pos[sq.malha.perto(q)]
	_por(sq.membros[4], p[1], p[0])
	_por(sq.membros[5], perto.call(p[0].lerp(p[1], 0.7) + lado * 2.4), p[0])
	_por(sq.membros[6], perto.call(p[1] - lado * 3.5), p[0])
	_por(sq.membros[1], perto.call(p[0].lerp(p[1], 0.35) - lado * 2.6), p[1])
	_por(sq.membros[2], perto.call(p[0].lerp(p[1], 0.3) + lado * 3.2), p[1])
	for i: int in [1, 2, 4, 5, 6]:
		sq.membros[i].corpo.health = 100.0
		sq.membros[i].corpo.parado = false
	j.vida = 100.0
	await t.seg(1.0)
	await t.foto("squad_confronto")
	_congela()
	# de perto: rival mirando de lado, rival correndo e aliado caído
	_por(sq.membros[4], perto.call(p[0].lerp(p[1], 0.32) + lado * 0.4), p[0])
	_por(sq.membros[5], perto.call(p[0].lerp(p[1], 0.4) + lado * 3.4), p[0] + lado * 9.0)
	_por(sq.membros[6], perto.call(p[0].lerp(p[1], 0.95)), p[0])
	_por(sq.membros[2], sq.lugares[0][0], p[0])
	_por(sq.membros[1], perto.call(p[0].lerp(p[1], 0.42) - lado * 2.0), p[1])
	_por(sq.eu, p[0], p[1])
	var b4: CharacterBody3D = sq.membros[4].corpo
	b4.empunhar("precisao")
	b4.alvo = sq.membros[1]
	b4.visto_t = 0.1
	b4.velocity = Vector3.ZERO
	var b5: CharacterBody3D = sq.membros[5].corpo
	b5.empunhar("fuzil")
	b5.parado = false
	b5.pensa_t = 9.0
	b5.ir(b5.global_position - lado * 6.0)
	sq.atingir(sq.membros[1], 400.0, sq.membros[6], false, Vector3.ZERO)
	j.camera.fov = 40.0
	await t.seg(0.25)
	b5.parado = true
	b5.set_physics_process(false)
	j.set_process(false)
	await t.seg(0.6)
	j.camera.fov = 42.0
	await t.foto("squad_perto")
	j.set_process(true)
	b5.set_physics_process(true)
	_congela()
	j.vida = 100.0
	if not sq.eu.vivo or not j.ativo:
		sq.eu.vivo = true
		sq.eu.caido = false
		sq._repor_jogador(true)
	sq.eu.paredes = 2
	_por(sq.eu, p[0], p[1])
	await t.quadros(3)
	sq.pedir_parede()
	await t.seg(0.4)
	for q: StaticBody3D in sq.paredes:
		if q.de_pe():
			q.ferir(170.0)
	j.global_position -= (p[1] - p[0]).normalized() * 1.4
	j.giro += 0.15
	await t.seg(0.3)
	await t.foto("squad_parede")
	for i: int in [1, 2, 3]:
		sq.membros[i].corpo.parado = false
	if sq.membros[1].de_pe() or sq.membros[2].de_pe() or sq.membros[3].de_pe():
		sq.eu.caido = false
		j.ferir(900.0, Vector3.ZERO)
		sq.atingir(sq.eu, 200.0, sq.membros[4], false, Vector3.ZERO)
	await t.seg(1.2)
	await t.foto("squad_observador")
	sq.placar = [3, 2]
	if sq.fase == "combate":
		sq._fim_rodada(0, "time eliminado")
	sq.resta = 0.0
	await t.quadros(5)
	if g.estado == "partida":
		sq._fim_partida()
	await t.quadros(3)
	await t.foto("squad_final")

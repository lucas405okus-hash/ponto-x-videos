extends Node
# Só testes do jogador: --teste=jogador. Física medida numa pista montada acima do mapa.
var g: Node
const PISTA := Vector3(0, 200, 0)

const ALVO := """extends CharacterBody3D
var dead := false
var health := 1000.0
func ferir(v: float) -> bool:
	health -= v
	return false
func critico(_p: Vector3) -> bool:
	return false
"""

var t: Node
var j: Player
var pecas: Array[Node] = []

func testar(teste: Node) -> void:
	t = teste
	j = await t.partida()
	g.pausa_onda = 999.0
	await _rotas()
	_caixa(Vector3(0, -0.5, 0), Vector3(80, 1, 80))
	await _peso()
	await _deslize()
	await _beiradas()
	await _pulos()
	await _quinas()
	await _quedas()
	await _ajuda()
	await _armas()
	await _golpe()
	await _granada()
	await _morte()

func _caixa(centro: Vector3, tam: Vector3, solta := false) -> StaticBody3D:
	var c := StaticBody3D.new()
	var f := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = tam
	f.shape = s
	c.add_child(f)
	g.partida.add_child(c)
	c.global_position = PISTA + centro
	if solta:
		pecas.append(c)
	return c

func _limpar() -> void:
	for p in pecas:
		p.free()
	pecas.clear()

func _fisica(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func _por(p: Vector3, assenta := 20) -> void:
	j.mover = Vector2.ZERO
	j.atirando = false
	j.mirando = false
	j.agachado = false
	j.pulo = 0.0
	j.vida = 100.0
	j.colete = 50.0
	j.giro = 0.0
	j.inclina = 0.0
	j.recuo = Vector2.ZERO
	j.acumulado = Vector2.ZERO
	j.desliza_espera = 0.0
	j.velocity = Vector3.ZERO
	j.global_position = PISTA + p + Vector3.UP * 0.05
	j.reset_physics_interpolation()
	await _fisica(assenta)

func _plano() -> float:
	return Vector2(j.velocity.x, j.velocity.z).length()

func _rel() -> Vector3:
	return j.global_position - PISTA

# o piso tem de ser contínuo ao longo da linha (a grade dos inimigos também liga pontos por cima de vãos)
func _andavel(a: Vector3, b: Vector3) -> bool:
	var passos := int(Vector2(b.x - a.x, b.z - a.z).length() / 0.35) + 1
	var h := a.y
	for i in passos + 1:
		var p := a.lerp(b, float(i) / passos)
		var c: Dictionary = g.chao(Vector3(p.x, h, p.z), 0.6)
		if c.is_empty() or absf(c.position.y - h) > 0.4:
			return false
		h = c.position.y
	return absf(h - b.y) < 0.5

func _rotas() -> void:
	var grafo := AStar3D.new()
	var ids: Array = Array(g.grafo.get_point_ids())
	for i: int in ids:
		grafo.add_point(i, g.grafo.get_point_position(i))
	for i: int in ids:
		for k: int in g.grafo.get_point_connections(i):
			var a: Vector3 = g.grafo.get_point_position(i)
			var b: Vector3 = g.grafo.get_point_position(k)
			if k > i and _andavel(a, b) and _andavel(b, a):
				grafo.connect_points(i, k)
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var feitos := 0
	var chegou := 0
	var metros := 0.0
	var voltas := 0
	while feitos < 10 and voltas < 2000:
		voltas += 1
		var c: PackedVector3Array = grafo.get_point_path(ids[rng.randi() % ids.size()], ids[rng.randi() % ids.size()])
		if c.size() < 3 or c.size() > 9:
			continue
		feitos += 1
		j.global_position = c[0] + Vector3.UP * 0.1
		j.velocity = Vector3.ZERO
		j.reset_physics_interpolation()
		var i := 1
		var passos := 0
		while i < c.size() and passos < 3600:
			var v: Vector3 = c[i] - j.global_position
			if Vector2(v.x, v.z).length() < 1.0 and absf(v.y) < 1.5:
				metros += c[i].distance_to(c[i - 1])
				i += 1
				continue
			j.giro = atan2(-v.x, -v.z)
			j.mover = Vector2(0, -0.8)
			j.vida = 100.0
			passos += 1
			await get_tree().physics_frame
		j.mover = Vector2.ZERO
		if i >= c.size():
			chegou += 1
		else:
			print("DIAG preso de ", c[i - 1], " a ", c[i], " em ", j.global_position)
	print("DIAG rotas: ", chegou, "/", feitos, " chegaram, ", roundi(metros), " m andados")
	t.confere("anda a rota ate o destino (10 trechos)", feitos >= 6 and chegou == feitos)

func _peso() -> void:
	await _por(Vector3(0, 0, 30))
	j.mover = Vector2(0, -0.85)
	await _fisica(2)
	var cedo := _plano()
	await _fisica(30)
	var cheio := _plano()
	var z := _rel().z
	j.mover = Vector2.ZERO
	await _fisica(2)
	var freando := _plano()
	await _fisica(30)
	print("DIAG peso: 2 quadros %.1f, cheio %.1f, freando %.1f m/s, parada em %.2f m" % [cedo, cheio, freando, z - _rel().z])
	t.confere("arranca com peso", cedo < cheio * 0.5 and cheio > 3.9)
	t.confere("freia com peso e para", freando > 2.0 and _plano() < 0.05 and z - _rel().z < 0.8)

func _deslize() -> void:
	await _por(Vector3(0, 0, 30))
	j.mover = Vector2(0, -1)
	await _fisica(30)
	var ini := _rel()
	j.agachado = true
	await _fisica(2)
	var comecou := j.deslizando
	var n := 2
	var rolo := 0.0
	var baixo := 2.0
	while j.deslizando and n < 120:
		await get_tree().physics_frame
		rolo = maxf(rolo, absf(j.camera.rotation.z))
		baixo = minf(baixo, j.altura)
		n += 1
	var dist := ini.distance_to(_rel())
	print("DIAG deslize: %.2f m em %.2f s, inclina %.3f rad, camera a %.2f m" % [dist, n / 60.0, rolo, baixo])
	t.confere("agachar correndo desliza", comecou and dist > 4.5 and dist < 7.0)
	t.confere("deslize dura uns 0,8 s", n / 60.0 > 0.7 and n / 60.0 < 0.95)
	t.confere("deslize inclina e baixa a camera", rolo > 0.05 and baixo < 1.1)
	j.agachado = false
	await _fisica(15)
	j.agachado = true
	await _fisica(3)
	t.confere("deslize tem espera", not j.deslizando)

func _beiradas() -> void:
	for alt: float in [0.8, 1.3, 1.7]:
		_caixa(Vector3(0, alt * 0.5, -4), Vector3(4, alt, 4), true)
		await _por(Vector3(0, 0, -1.3))
		j.mover = Vector2(0, -0.8)
		await _fisica(10)
		j.pulo = 0.15
		await _fisica(75)
		print("DIAG beirada %.1f m: pe a %.2f m, z %.2f" % [alt, _rel().y, _rel().z])
		if alt <= 1.3:
			t.confere("sobe beirada de %.1f m" % alt, absf(_rel().y - alt) < 0.1 and _rel().z < -2.1)
		else:
			t.confere("nao sobe muro de 1,7 m", _rel().y < 0.2 and not j.escalando)
		_limpar()

func _pulos() -> void:
	for atraso: int in [5, 16]:
		_caixa(Vector3(0, 1.5, 0), Vector3(4, 3, 4), true)
		await _por(Vector3(0, 3, 0))
		j.mover = Vector2(0, -0.85)
		var n := 0
		while j.is_on_floor() and n < 120:
			await get_tree().physics_frame
			n += 1
		await _fisica(atraso - 1)
		j.pulo = 0.15
		await _fisica(2)
		if atraso == 5:
			t.confere("pulo tolerado logo depois da borda", j.velocity.y > 3.0)
		else:
			t.confere("pulo tarde demais nao vale", j.velocity.y < 0.0)
		_limpar()
	await _por(Vector3(0, 1.2, 10), 0)
	var apertou := false
	var pulou := false
	for i in 60:
		await get_tree().physics_frame
		if not apertou and _rel().y < 0.35:
			apertou = true
			j.pulo = 0.15
		pulou = pulou or (apertou and j.velocity.y > 3.0)
	t.confere("pulo apertado antes de tocar o chao sai", pulou)

func _quinas() -> void:
	for i in 8:
		_caixa(Vector3(0, 0.125 * (i + 1), -2.0 - i * 0.5), Vector3(3, 0.25 * (i + 1), 0.5), true)
	_caixa(Vector3(0, 1.0, -7.75), Vector3(3, 2.0, 4), true)
	await _por(Vector3(0, 0, 0))
	j.mover = Vector2(0, -0.8)
	await _fisica(130)
	print("DIAG escada: pe a %.2f m, z %.2f" % [_rel().y, _rel().z])
	t.confere("sobe escada de 8 degraus", _rel().y > 1.9)
	_limpar()
	_caixa(Vector3(0, 0.2, -4), Vector3(3, 0.4, 4), true)
	await _por(Vector3(0, 0, 0))
	j.mover = Vector2(0, -0.6)
	await _fisica(75)
	t.confere("sobe degrau de 0,4 m andando", absf(_rel().y - 0.4) < 0.08)
	_limpar()
	var passou := 0
	for lado: float in [-0.3, -0.15, 0.0, 0.15, 0.3]:
		_caixa(Vector3(1.0, 1.5, -3), Vector3(2, 3, 2), true)
		await _por(Vector3(lado, 0, 0))
		j.mover = Vector2(0, -0.8)
		await _fisica(110)
		if _rel().z < -4.5:
			passou += 1
		_limpar()
	print("DIAG quinas: contornou ", passou, "/5")
	t.confere("nao prende em quina", passou >= 4)

func _quedas() -> void:
	var dano := []
	for alt: float in [2.0, 9.0]:
		await _por(Vector3(0, alt, 10), 0)
		await _fisica(100)
		dano.append(100.0 - j.vida)
	print("DIAG queda: 2 m tira %.0f, 9 m tira %.0f" % [dano[0], dano[1]])
	t.confere("queda baixa nao fere", dano[0] == 0.0)
	t.confere("queda alta fere sem matar", dano[1] > 20.0 and dano[1] < 70.0 and j.ativo)

func _boneco(p: Vector3) -> CharacterBody3D:
	var s := GDScript.new()
	s.source_code = ALVO
	s.reload()
	var r: CharacterBody3D = s.new()
	r.collision_layer = 3
	var f := CollisionShape3D.new()
	var c := CapsuleShape3D.new()
	c.radius = 0.4
	c.height = 1.8
	f.shape = c
	f.position.y = 0.9
	r.add_child(f)
	g.partida.add_child(r)
	r.global_position = PISTA + p
	r.add_to_group("robos")
	pecas.append(r)
	return r

func _erro(r: Node3D) -> float:
	return rad_to_deg((-j.camera.global_basis.z).angle_to(r.global_position + Vector3.UP * 0.9 - j.camera.global_position))

func _apontar(r: Node3D, desvio := 0.0) -> void:
	var v := r.global_position + Vector3.UP * 0.9 - j.camera.global_position
	j.giro = atan2(-v.x, -v.z) + deg_to_rad(desvio)
	j.inclina = atan2(v.y, Vector2(v.x, v.z).length())

func _ajuda() -> void:
	await _por(Vector3(0, 0, 10))
	var r := _boneco(Vector3(0, 0, -2))
	j.equipar("fuzil", true)
	var ganho := {}
	for caso: String in ["com", "desligada", "sem toque", "atras do muro"]:
		j.mirando = false
		j.ajuda_forcada = caso != "sem toque"
		Dados.guardar("jogador", "ajuda", caso != "desligada")
		if caso == "atras do muro":
			_caixa(Vector3(0, 2, 4), Vector3(10, 4, 0.5), true)
		await t.seg(0.3)
		_apontar(r, 4.0)
		await t.quadros(2)
		var antes := _erro(r)
		var balas: int = j.municao.fuzil
		j.mirando = true
		await t.seg(0.5)
		ganho[caso] = antes - _erro(r)
		t.confere("ajuda nao atira sozinha (%s)" % caso, j.municao.fuzil == balas)
	print("DIAG ajuda ao mirar, graus corrigidos: ", ganho)
	t.confere("leve correcao ao comecar a mirar", ganho.com > 1.5 and ganho.com < 4.01)
	t.confere("sem correcao desligada, sem toque ou atras de muro", absf(ganho.desligada) < 0.1 and absf(ganho["sem toque"]) < 0.1 and absf(ganho["atras do muro"]) < 0.1)
	_limpar()
	r = _boneco(Vector3(0, 0, -2))
	Dados.guardar("jogador", "ajuda", true)
	j.ajuda_forcada = true
	j.mirando = false
	await t.seg(0.6)
	var giros := []
	for desvio: float in [0.0, 30.0]:
		_apontar(r, desvio)
		await _fisica(3)
		var antes := j.giro
		j.olhar(Vector2(10, 0))
		giros.append(absf(j.giro - antes))
	# mira que gruda: prende no peito, arrastar para cima sobe para a cabeça, arrastar de lado solta
	j.equipar("fuzil", true)
	j.municao.fuzil = 30
	_apontar(r, 5.0)
	j.atirando = true
	await t.seg(0.5)
	var ponto := func() -> float: return (j.camera.global_position - j.camera.global_basis.z * j.camera.global_position.distance_to(r.global_position + Vector3.UP * 1.3)).y - r.global_position.y
	var peito: float = ponto.call()
	t.confere("gruda no inimigo (%.1f graus)" % _erro(r), j.grude == r and absf(_erro(r)) < 2.0)
	for i in 6:
		j.olhar(Vector2(0, -20))
		await t.quadros(3)
	await t.seg(0.25)
	var topo: float = ponto.call()
	print("DIAG grude: peito %.2f m, puxando %.2f m" % [peito, topo])
	t.confere("puxar para cima vai para a cabeca", peito < 1.4 and topo > 1.45 and topo < 1.8)
	for i in 8:
		j.olhar(Vector2(40, 0))
	t.confere("arrastar de lado solta", j.grude == null)
	j.atirando = false
	await t.seg(0.6)
	_apontar(r, 30.0)
	j.atirando = true
	await t.seg(0.2)
	t.confere("nao gruda em quem esta longe da mira", j.grude == null)
	j.atirando = false
	await t.seg(0.5)
	print("DIAG atrito: sobre o alvo / fora = %.2f" % (giros[0] / giros[1]))
	t.confere("atrito sobre o inimigo", absf(giros[0] / giros[1] - Player.AJUDA_ATRITO) < 0.02)
	j.ajuda_forcada = false
	_limpar()
	var sens := []
	for mira: bool in [false, true]:
		j.mirando = mira
		await t.seg(0.6)
		var antes := j.giro
		j.olhar(Vector2(10, 0))
		sens.append(absf(j.giro - antes) / j.camera.fov)
	print("DIAG sensibilidade mirando: %.2f" % (sens[1] / sens[0]))
	t.confere("fator de sensibilidade ao mirar", absf(sens[1] / sens[0] - 0.8) < 0.02)

func _rajada(n: int) -> Array:
	var ini := Vector2(j.giro, j.inclina)
	var balas: int = j.municao[j.arma]
	var passos := []
	j.atirando = true
	var visto := balas
	var q := 0
	while balas - j.municao[j.arma] < n and q < 300:
		await t.quadros(1)
		q += 1
		if j.municao[j.arma] != visto:
			visto = j.municao[j.arma]
			passos.append(j.acumulado)
	j.atirando = false
	await t.quadros(8)
	return [passos, Vector2(j.giro, j.inclina) - ini]

func _armas() -> void:
	await _por(Vector3(0, 0, 10))
	j.equipar("fuzil", true)
	j.municao.fuzil = 30
	await t.seg(0.5)
	var fechada: float = j.dispersao()
	var a: Array = await _rajada(6)
	var aberta: float = j.dispersao()
	var subiu: float = a[1].y
	await t.seg(1.2)
	var sobrou := j.inclina
	print("DIAG fuzil: dispersao %.2f -> %.2f -> %.2f graus; recuo subiu %.3f, sobrou %.3f rad" % [fechada, aberta, j.dispersao(), subiu, sobrou])
	t.confere("dispersao abre e fecha", aberta > fechada * 1.4 and absf(j.dispersao() - fechada) < 0.05)
	t.confere("recuo sobe e volta em parte", subiu > 0.02 and sobrou > subiu * 0.15 and sobrou < subiu * 0.6)
	await _por(Vector3(0, 0, 10))
	j.municao.fuzil = 30
	var b: Array = await _rajada(6)
	t.confere("primeiros tiros previsiveis", a[0].size() >= 5 and b[0].size() >= 5 and a[0][4].distance_to(b[0][4]) < 0.004)
	var lados := []
	for i in range(7, 30):
		lados.append(j.padrao_recuo("fuzil", i).x)
	t.confere("depois varre para os dois lados", lados.min() < -0.5 and lados.max() > 0.5)

	j.municao.fuzil = 10
	var tatica: float = j.tempo_recarga("fuzil")
	j.municao.fuzil = 0
	var vazia: float = j.tempo_recarga("fuzil")
	t.confere("recarga tatica mais rapida", tatica < vazia * 0.8)
	j.municao.fuzil = 10
	j.reservas.fuzil = 100
	j.recarregar()
	await t.seg(0.6)
	j.alternar()
	await t.seg(2.0)
	t.confere("trocar cancela a recarga", j.arma == "pistola" and j.municao.fuzil == 10 and j.recarga <= 0.0)

	j.equipar("escopeta", true)
	j.municao.escopeta = 2
	j.reservas.escopeta = 20
	j.recarregar()
	var um: float = Dados.tempo_troca("escopeta")
	await t.seg(um * (Player.CARTUCHO_INICIO + Player.CARTUCHO * 2.5))
	var meio: int = j.municao.escopeta
	t.confere("escopeta entra cartucho a cartucho", meio == 4 and j.recarga > 0.0)
	j.atirando = true
	await t.seg(0.4)
	j.atirando = false
	t.confere("atirar interrompe a recarga da escopeta", j.municao.escopeta == meio - 1 and j.recarga <= 0.0)
	j.recarregar()
	await t.seg(4.0)
	t.confere("escopeta enche o tubo", j.municao.escopeta == 7)
	j.equipar("fuzil", true)

func _golpe() -> void:
	await _por(Vector3(0, 0, 10))
	var r := _boneco(Vector3(0, 0, 8.5))
	await _fisica(3)
	j.golpear()
	var um: float = 1000.0 - r.get("health")
	j.golpear()
	t.confere("golpe fere 80 e espera", um == 80.0 and r.get("health") == 920.0)
	await t.seg(1.0)
	j.golpear()
	t.confere("golpe volta apos 0,9 s", r.get("health") == 840.0)
	r.global_position = PISTA + Vector3(0, 0, 6.8)
	await _fisica(3)
	await t.seg(1.0)
	j.golpear()
	t.confere("golpe nao alcanca a 3 m", r.get("health") == 840.0)
	_limpar()

func _granada() -> void:
	await _por(Vector3(0, 0, 20))
	var fim := [Vector3.INF]
	j.explodiu.connect(func(p: Vector3) -> void: fim[0] = p, CONNECT_ONE_SHOT)
	j.granadas = 3
	j.inclina = 1.0
	await t.quadros(3)
	j.mirar_granada(true)
	await t.quadros(2)
	var arco: PackedVector3Array = j.trajetoria_granada()
	t.confere("arco aparece ao segurar e nao gasta", j.mirando_granada and arco.size() > 8 and j.granadas == 3)
	j.jogar_granada()
	await t.seg(2.0)
	var erro: float = arco[arco.size() - 1].distance_to(fim[0])
	print("DIAG granada: erro da previsao %.2f m" % erro)
	t.confere("granada segue o arco previsto", erro < 0.6 and not j.mirando_granada)

func _morte() -> void:
	await _por(Vector3(0, 0, 10))
	j.colete = 0.0
	j.ferir(999.0, j.global_position + Vector3(3, 1, 0))
	await t.seg(1.2)
	t.confere("camera tomba ao morrer", not j.ativo and j.altura < 0.4 and absf(j.camera.rotation.z) > 0.9)

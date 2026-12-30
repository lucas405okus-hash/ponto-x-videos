extends Node
# Áudio: barramentos, efeitos, ambiente e música em camadas. Tudo ligado por sinais.
# Os arquivos vêm de ferramentas/sons.py; o tiro de cada arma é o campo "som" em dados.gd.
var g: Node

const PASTA := "res://fps/recursos/audio/"
# nome: [volume em dB, vozes, intervalo mínimo em s]
const EFEITOS := {
	"critico": [-6.0, 3, 0.05], "abate": [-4.0, 3, 0.08], "coleta": [-8.0, 2, 0.05], "compra": [-5.0, 2, 0.1],
	"botao": [-10.0, 3, 0.04], "jogar": [-5.0, 1, 0.1], "vitoria": [-3.0, 1, 0.5], "derrota": [-3.0, 1, 0.5],
	"onda": [-7.0, 1, 0.5], "batimento": [-4.0, 2, 0.3], "ferido": [-5.0, 3, 0.15],
	"cartucho_caindo": [-17.0, 4, 0.05], "cartucho_escopeta": [-14.0, 2, 0.05],
	"recarga_sai": [-7.0, 2, 0.0], "recarga_entra": [-5.0, 2, 0.0], "recarga_ferrolho": [-6.0, 2, 0.0], "recarga_cinta": [-9.0, 2, 0.0],
	"recarga_tampa": [-6.0, 2, 0.0], "recarga_cartucho": [-6.0, 4, 0.0], "recarga_bomba": [-5.0, 2, 0.0],
}
const SORTEADOS := ["ferido", "cartucho_caindo", "cartucho_escopeta"]
# [fração do tempo de recarga, som]
const RECARGAS := {
	"pistola": [[0.08, "sai"], [0.5, "entra"], [0.78, "ferrolho"]],
	"fuzil": [[0.06, "sai"], [0.48, "entra"], [0.76, "ferrolho"]],
	"metralhadora": [[0.04, "tampa"], [0.16, "sai"], [0.34, "cinta"], [0.55, "entra"], [0.72, "tampa"], [0.86, "ferrolho"]],
	"escopeta": [[0.08, "cartucho"], [0.25, "cartucho"], [0.42, "cartucho"], [0.59, "cartucho"], [0.78, "bomba"]],
	"precisao": [[0.05, "ferrolho"], [0.22, "sai"], [0.55, "entra"], [0.8, "ferrolho"]],
}

var sons := {}
var vezes := {}
var ultima := {}
var agenda: Array = []
var pool: Array[AudioStreamPlayer3D] = []
var pool_i := 0
var impactos_t := 0.0
var impactos_n := 0
var relogio := 0.0
var creditos := 0
var abafa := 0.0

var rec_arma := ""
var rec_total := 1.0
var rec_i := 0
var cartuchos := 0
var coracao := 0.0
var piso := "metal"
var piso_t := 0.0
var passos := {}
var granadas: Array[RigidBody3D] = []

var ambiente := AudioStreamPlayer.new()
var musica_lobby := AudioStreamPlayer.new()
var combate := AudioStreamPlayer.new()
var camadas := AudioStreamSynchronized.new()
# ganhos lineares: lobby, ambiente, base, percussão, tensão
var ganho := [0.0, 0.0, 0.0, 0.0, 0.0]

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_barramentos()
	for k: String in EFEITOS:
		var a := AudioStreamPlayer.new()
		a.stream = load(PASTA + k + (".tres" if k in SORTEADOS else ".wav"))
		a.volume_db = EFEITOS[k][0]
		a.max_polyphony = EFEITOS[k][1]
		a.bus = &"Sons"
		add_child(a)
		sons[k] = a
	for k: String in ["metal", "concreto"]:
		passos[k] = load(PASTA + "passo_" + k + ".tres")
	for i in 8:
		var a := AudioStreamPlayer3D.new()
		a.bus = &"Sons"
		a.unit_size = 7.0
		a.max_distance = 70.0
		a.area_mask = 0
		a.max_polyphony = 2
		add_child(a)
		pool.append(a)
	ambiente.stream = _laco("reator")
	ambiente.bus = &"Ambiente"
	add_child(ambiente)
	musica_lobby.stream = _laco("musica_lobby")
	musica_lobby.bus = &"Musica"
	add_child(musica_lobby)
	camadas.stream_count = 3
	var i := 0
	for k: String in ["combate_base", "combate_percussao", "combate_tensao"]:
		camadas.set_sync_stream(i, _laco(k))
		camadas.set_sync_stream_volume(i, -80.0)
		i += 1
	combate.stream = camadas
	combate.bus = &"Musica"
	add_child(combate)
	creditos = int(Dados.d.creditos)
	_volumes()

	get_tree().node_added.connect(_no_novo)
	Dados.mudou.connect(_dados_mudaram)
	g.ajustes_mudaram.connect(_volumes)
	g.pronto.connect(_calar_cenario)
	g.partida_comecou.connect(_partida)
	g.partida_acabou.connect(func(venceu: bool, _r: Dictionary) -> void:
		agenda.clear()
		rec_arma = ""
		toca("vitoria" if venceu else "derrota"))
	g.onda_comecou.connect(func(_n: int) -> void: toca("onda"))
	g.item_pego.connect(_item)
	g.inimigo_nasceu.connect(_inimigo)
	g.inimigo_morreu.connect(func(_r: Node3D) -> void: abafa = minf(abafa, -5.0))

func _laco(nome: String) -> AudioStreamOggVorbis:
	var s: AudioStreamOggVorbis = load(PASTA + nome + ".ogg")
	s.loop = true
	return s

func _barramentos() -> void:
	for nome: String in ["Sons", "Musica", "Ambiente"]:
		if AudioServer.get_bus_index(nome) >= 0:
			continue
		AudioServer.add_bus()
		var i := AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, nome)
		AudioServer.set_bus_send(i, &"Master")
		if nome == "Sons":
			var r := AudioEffectReverb.new()
			r.room_size = 0.35
			r.damping = 0.6
			r.hipass = 0.25
			r.wet = 0.07
			r.dry = 1.0
			AudioServer.add_bus_effect(i, r)
	var lim := AudioEffectHardLimiter.new()
	lim.ceiling_db = -0.5
	AudioServer.add_bus_effect(0, lim)

func _volumes() -> void:
	var m := float(Dados.d.musica)
	var i := AudioServer.get_bus_index("Musica")
	AudioServer.set_bus_mute(i, m <= 0.0)
	AudioServer.set_bus_volume_db(i, linear_to_db(maxf(m, 0.0001)) - 7.0 + abafa)
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Ambiente"), abafa)

# a música antiga do cenário sai; a nossa entra no lugar
func _calar_cenario() -> void:
	var m: AudioStreamPlayer = g.cenario.get_node_or_null("Music")
	if m:
		m.stop()
		m.autoplay = false

func toca(nome: String, tom := 1.0) -> void:
	if relogio - float(ultima.get(nome, -9.0)) < float(EFEITOS[nome][2]):
		return
	ultima[nome] = relogio
	_conta(nome)
	var a: AudioStreamPlayer = sons[nome]
	a.pitch_scale = tom
	a.play()

func _conta(nome: String) -> void:
	vezes[nome] = int(vezes.get(nome, 0)) + 1

func toca_3d(nome: String, p: Vector3, db: float) -> void:
	var a := pool[pool_i]
	pool_i = (pool_i + 1) % pool.size()
	a.stream = load(PASTA + nome + ".tres")
	a.volume_db = db
	a.global_position = p
	a.play()
	_conta(nome)

func _no_novo(n: Node) -> void:
	if n is BaseButton:
		var b := n as BaseButton
		b.pressed.connect(func() -> void:
			toca("jogar" if b is Button and (b as Button).text == "JOGAR" else "botao"))

func _dados_mudaram() -> void:
	var c := int(Dados.d.creditos)
	if g.estado == "lobby":
		if c < creditos:
			toca("compra")
		elif c > creditos:
			toca("coleta")
	creditos = c

func _item(_tipo: String) -> void:
	g.jogador.sons.troca.stop()
	toca("coleta")

func _inimigo(r: Node3D) -> void:
	var a := r.get_node_or_null("SoundEffects/Explosion") as AudioStreamPlayer3D
	if a:
		a.stream = load(PASTA + "explosao.wav")
		a.bus = &"Sons"
		a.area_mask = 0
		a.unit_size = 12.0
		a.volume_db = -3.0

func _partida(j: Player) -> void:
	agenda.clear()
	rec_arma = ""
	piso_t = 0.0
	coracao = 0.0
	var troca := {"recarga": null, "vazio": "vazio.wav", "troca": "troca.wav", "pulo": "pulo.wav", "cai": "pouso.wav", "bum": "explosao.wav", "passo": "passo_metal.tres", "tiro": ""}
	var volume := {"vazio": -6.0, "troca": -8.0, "pulo": -14.0, "cai": -7.0, "bum": -2.0, "passo": -11.0, "tiro": -5.0}
	for k: String in troca:
		var a: AudioStreamPlayer = j.sons[k]
		a.bus = &"Sons"
		if troca[k] == null:
			a.stream = null
			continue
		if troca[k] != "":
			a.stream = load(PASTA + troca[k])
		a.volume_db = volume[k]
	j.sons.tiro.max_polyphony = 10
	j.ferido.connect(func(_d: float) -> void: toca("ferido"))
	j.acertou.connect(func(critico: bool, matou: bool, _v: float, _p: Vector3) -> void:
		if matou:
			toca("abate")
		elif critico:
			toca("critico"))
	j.bateu.connect(_bateu)
	j.disparou.connect(_disparou)
	j.explodiu.connect(_explodiu)
	j.recarregou.connect(func(arma: String) -> void:
		rec_arma = arma
		rec_total = maxf(j.recarga, 0.1)
		rec_i = 0)
	j.trocou.connect(func(_a: String) -> void: rec_arma = "")
	g.partida.child_entered_tree.connect(_granada)

func _bateu(p: Vector3, _n: Vector3, alvo: Object) -> void:
	# a escopeta acerta 9 vezes no mesmo instante: bastam 2 sons
	if relogio - impactos_t > 0.06:
		impactos_t = relogio
		impactos_n = 0
	if impactos_n >= 2:
		return
	impactos_n += 1
	if alvo is Node and (alvo as Node).is_in_group("robos"):
		toca_3d("impacto_robo", p, -3.0)
	else:
		toca_3d("impacto_metal", p, -8.0)

func _disparou(arma: String, _o: Vector3, _f: Vector3) -> void:
	cartuchos += 1
	if arma == "escopeta" or arma == "precisao":
		agenda.append([relogio + 0.55, "cartucho_escopeta" if arma == "escopeta" else "cartucho_caindo"])
	elif arma == "pistola" or cartuchos % 2 == 0:
		agenda.append([relogio + 0.42, "cartucho_caindo"])

func _explodiu(p: Vector3) -> void:
	var j: Player = g.jogador
	j.sons.bum.volume_db = clampf(1.0 - p.distance_to(j.global_position) * 0.25, -12.0, 0.0)
	abafa = -11.0
	_conta("explosao")

func _granada(n: Node) -> void:
	var r := n as RigidBody3D
	if r == null or r.collision_layer != 0 or not is_equal_approx(r.mass, 0.4):
		return
	granadas.append(r)
	r.contact_monitor = true
	r.max_contacts_reported = 2
	r.body_entered.connect(func(_b: Node) -> void:
		# a velocidade de antes da batida (depois dela quase não sobra nada)
		var v := float(r.get_meta("v", 0.0))
		if v > 1.5 and relogio - float(ultima.get("granada", -9.0)) > 0.09:
			ultima["granada"] = relogio
			toca_3d("granada", r.global_position, clampf(-14.0 + v * 1.5, -14.0, -2.0)))

# fora do reator (área de som "externa" do cenário) o piso é concreto
func piso_em(p: Vector3) -> String:
	var q := PhysicsPointQueryParameters3D.new()
	q.position = p + Vector3.UP * 0.5
	q.collide_with_areas = true
	q.collide_with_bodies = false
	for c: Dictionary in g.mundo.get_world_3d().direct_space_state.intersect_point(q):
		if (c.collider as Node).name == &"SoundOutside":
			return "concreto"
	return "metal"

func _physics_process(dt: float) -> void:
	for i in range(granadas.size() - 1, -1, -1):
		if not is_instance_valid(granadas[i]):
			granadas.remove_at(i)
		else:
			granadas[i].set_meta("v", granadas[i].linear_velocity.length())
	if g.estado != "partida" or not is_instance_valid(g.jogador):
		return
	piso_t -= dt
	if piso_t <= 0.0:
		piso_t = 0.25
		piso = piso_em(g.jogador.global_position)
		g.jogador.sons.passo.stream = passos[piso]

func _process(dt: float) -> void:
	if abafa < 0.0:
		abafa = minf(abafa + dt * 12.0, 0.0)
		_volumes()
	if g.estado != "pausa":
		relogio += dt
	_musica(dt)
	if g.estado != "partida" or not is_instance_valid(g.jogador):
		return
	var j: Player = g.jogador
	if rec_arma != "":
		var etapas: Array = RECARGAS[rec_arma]
		var feito := 1.0 - maxf(j.recarga, 0.0) / rec_total
		while rec_i < etapas.size() and feito >= float(etapas[rec_i][0]):
			toca("recarga_" + etapas[rec_i][1], randf_range(0.97, 1.03))
			rec_i += 1
		if j.recarga <= 0.0 or j.arma != rec_arma:
			rec_arma = ""
	while not agenda.is_empty() and relogio >= float(agenda[0][0]):
		toca(agenda.pop_front()[1])
	coracao -= dt
	if j.ativo and j.vida < 35.0 and coracao <= 0.0:
		coracao = lerpf(0.6, 1.05, j.vida / 35.0)
		toca("batimento")

func _musica(dt: float) -> void:
	var alvo := [0.0, 0.0, 0.0, 0.0, 0.0]
	if g.estado == "lobby":
		alvo[0] = 1.0
	elif (g.estado == "partida" or g.estado == "pausa") and is_instance_valid(g.jogador):
		var v: int = g.vivos()
		alvo[1] = 0.12 if piso == "concreto" else 0.3
		alvo[2] = 1.0 if v > 0 else 0.5
		alvo[3] = 1.0 if v > 0 else 0.0
		alvo[4] = 1.0 if v > 0 and (g.jogador.vida < 40.0 or v >= 4) else 0.0
	for i in 5:
		ganho[i] = move_toward(ganho[i], alvo[i], dt * (1.2 if alvo[i] > ganho[i] else 0.5))
	_liga(musica_lobby, ganho[0])
	_liga(ambiente, ganho[1])
	var toca_combate := maxf(ganho[2], maxf(ganho[3], ganho[4])) > 0.0
	if toca_combate and not combate.playing:
		combate.play()
	elif not toca_combate and combate.playing:
		combate.stop()
	if toca_combate:
		for i in 3:
			camadas.set_sync_stream_volume(i, linear_to_db(maxf(ganho[i + 2], 0.0001)))

func _liga(a: AudioStreamPlayer, v: float) -> void:
	if v > 0.0:
		a.volume_db = linear_to_db(v)
		if not a.playing:
			a.play()
	elif a.playing:
		a.stop()

# ---------- teste ----------
func _n(nome: String) -> int:
	return int(vezes.get(nome, 0))

# espera até a condição valer (no máximo t segundos)
func _ate(t, cond: Callable, max_s := 2.0) -> bool:
	for i in int(max_s * 60):
		if cond.call():
			return true
		await t.quadros(1)
	return cond.call()

func testar(t) -> void:
	for b: String in ["Sons", "Musica", "Ambiente"]:
		t.confere("barramento " + b, AudioServer.get_bus_index(b) > 0)
	t.confere("limitador no master", range(AudioServer.get_bus_effect_count(0)).any(func(i: int) -> bool: return AudioServer.get_bus_effect(0, i) is AudioEffectHardLimiter))
	t.confere("musica antiga calada", not g.cenario.get_node("Music").playing)
	await t.seg(1.0)
	t.confere("musica do lobby toca", musica_lobby.playing and musica_lobby.stream.loop)

	var antes := _n("botao")
	g.lobby.abas["arsenal"].pressed.emit()
	t.confere("som de botao", _n("botao") > antes)
	Dados.d.creditos = 5000
	Dados.salvar()
	await t.seg(0.3)
	Dados.gastar(600)
	Dados.salvar()
	t.confere("som de compra", _n("compra") == 1)
	var musica := float(Dados.d.musica)
	Dados.d.musica = 0.0
	Dados.salvar()
	t.confere("musica zero fica muda", AudioServer.is_bus_mute(AudioServer.get_bus_index("Musica")))
	Dados.d.musica = musica
	Dados.salvar()

	var j: Player = await t.partida("operacao")
	await t.seg(0.5)
	t.confere("entrada e concreto", piso == "concreto")
	j = await t.partida()
	g.pausa_onda = 999.0
	await t.seg(1.5)
	t.confere("reator e metal", piso == "metal")
	t.confere("ambiente em laco", ambiente.playing and ambiente.stream.loop)
	t.confere("lobby calado na partida", not musica_lobby.playing)
	t.confere("so a base sem robos", combate.playing and ganho[2] > 0.0 and ganho[3] == 0.0)

	for p: String in ["concreto", "metal"]:
		j.sons.passo.stop()
		j.sons.passo.stream = passos[p]
		j.mover = Vector2(0, -1 if p == "metal" else 1)
		piso_t = 99.0
		var ok := await _ate(t, func() -> bool: return j.sons.passo.playing, 3.0)
		j.mover = Vector2.ZERO
		t.confere("passo em " + p, ok)
	piso_t = 0.0
	await t.seg(0.5)
	j.sons.cai.stop()
	j.global_position.y += 2.5
	j.reset_physics_interpolation()
	t.confere("som de pouso", await _ate(t, func() -> bool: return j.sons.cai.playing, 3.0))

	var r: Node3D = await t.arena("robo", 9.0)
	r.health = 99999.0
	await t.seg(0.6)
	t.confere("percussao com robo vivo", ganho[3] > 0.2)
	t.confere("som de explosao do robo trocado", r.get_node("SoundEffects/Explosion").stream.resource_path.ends_with("explosao.wav"))
	var vistos := {}
	for k: String in Dados.ARMAS:
		j.equipar(k)
		await t.seg(0.5)
		t.mirar(r)
		await t.quadros(2)
		var robo := _n("impacto_robo")
		var casca := _n("cartucho_caindo") + _n("cartucho_escopeta")
		j.atirar()
		j.atirar()
		vistos[j.sons.tiro.stream.resource_path] = true
		t.confere("tiro " + k, j.sons.tiro.playing and j.sons.tiro.stream.resource_path.ends_with("tiro_%s.tres" % k))
		t.confere("impacto no robo " + k, _n("impacto_robo") > robo)
		await t.seg(0.8)
		t.confere("cartucho " + k, _n("cartucho_caindo") + _n("cartucho_escopeta") > casca)
		j.municao[k] = 0
		j.reservas[k] = 999
		var total := 0
		for nome: String in vezes:
			if nome.begins_with("recarga_"):
				total += _n(nome)
		j.recarregar()
		await t.seg(Dados.tempo_troca(k) + 0.2)
		for nome: String in vezes:
			if nome.begins_with("recarga_"):
				total -= _n(nome)
		t.confere("recarga %s em %d etapas" % [k, -total], -total == RECARGAS[k].size())
	t.confere("5 tiros diferentes", vistos.size() == 5)
	t.confere("som de troca", j.sons.troca.stream.resource_path.ends_with("troca.wav"))

	var parede := _n("impacto_metal")
	j.equipar("fuzil", true)
	j.inclina = -1.2
	await t.quadros(2)
	j.atirar()
	t.confere("impacto em metal", _n("impacto_metal") > parede)
	j.municao.fuzil = 0
	j.reservas.fuzil = 0
	j.atirar()
	t.confere("som de arma vazia", j.sons.vazio.playing and j.sons.vazio.stream.resource_path.ends_with("vazio.wav"))

	j.acertou.emit(true, false, 1.0, r.global_position)
	t.confere("som de critico", _n("critico") > 0)
	j.acertou.emit(false, true, 1.0, r.global_position)
	t.confere("som de abate", _n("abate") > 0)
	r.ferir(999999.0)
	j.vida = 100.0
	j.colete = 100.0
	j.ferir(10.0, r.global_position)
	t.confere("som de ferido", _n("ferido") > 0)
	antes = _n("batimento")
	j.vida = 20.0
	j.sem_dano = 0.0
	await t.seg(2.0)
	t.confere("batimento com vida baixa", _n("batimento") >= antes + 2)
	j.vida = 100.0
	antes = _n("batimento")
	await t.seg(1.5)
	t.confere("batimento para com vida cheia", _n("batimento") == antes)

	j.inclina = -0.2
	j.granadas = 2
	j.jogar_granada()
	var abafou := await _ate(t, func() -> bool: return abafa < -5.0, 3.0)
	t.confere("granada quica", _n("granada") > 0)
	t.confere("explosao toca e abafa a musica", abafou and j.sons.bum.playing and j.sons.bum.stream.resource_path.ends_with("explosao.wav"))
	await t.seg(1.5)
	t.confere("volume volta depois", abafa == 0.0)

	antes = _n("coleta")
	j.vida = 100.0
	g._largar(j.global_position)
	await t.seg(0.3)
	t.confere("som de coleta", _n("coleta") > antes)
	antes = _n("onda")
	g.pausa_onda = 0.0
	await t.seg(1.0)
	t.confere("som de onda", _n("onda") > antes)
	for i in 4:
		g.nascer()
	j.vida = 100.0
	await t.seg(1.5)
	t.confere("tensao com muitos robos", ganho[4] > 0.5)
	g.terminar(true)
	t.confere("som de vitoria", _n("vitoria") == 1)
	await t.seg(3.0)
	t.confere("combate para no fim", not combate.playing)
	await t.partida()
	g.terminar(false)
	t.confere("som de derrota", _n("derrota") == 1)
	antes = _n("botao")
	g.janela.find_children("*", "Button", true, false)[1].pressed.emit()
	await t.seg(1.0)
	t.confere("botao da tela final", _n("botao") > antes and musica_lobby.playing)

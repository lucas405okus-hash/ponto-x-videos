extends CharacterBody3D
# Bot do Contra Squad: vê, lembra, se cobre, espia, atira em rajadas, flanqueia e ajuda o time.
signal exploded
signal perdido(robo: Node3D)

const Torso := preload("res://fps/mods/squad/torso.gd")
const NIVEIS := [
	{reacao = Vector2(0.6, 0.8), erro = 7.5, piso = 2.3, calma = 1.1, foge = 2.6, cabeca = 0.0, parede = 0.35, granada = 0.2, gira = 5.0},
	{reacao = Vector2(0.45, 0.65), erro = 5.5, piso = 1.5, calma = 0.8, foge = 1.8, cabeca = 0.08, parede = 0.65, granada = 0.45, gira = 6.5},
	{reacao = Vector2(0.35, 0.5), erro = 4.2, piso = 1.05, calma = 0.6, foge = 1.3, cabeca = 0.16, parede = 0.85, granada = 0.7, gira = 8.0},
]
# ideal: distância de combate; ousa: vontade de avançar; flanco: chance de dar a volta; espera: segura posição no meio
const ESTILOS := {
	"lince": {ideal = 24.0, ousa = 0.25, flanco = 0.15, espera = 6.0, armas = ["precisao", "fuzil"]},
	"falcao": {ideal = 13.0, ousa = 0.8, flanco = 0.3, espera = 1.0, armas = ["fuzil", "escopeta"]},
	"marreta": {ideal = 15.0, ousa = 0.55, flanco = 0.1, espera = 2.5, armas = ["metralhadora", "fuzil", "escopeta"]},
	"faisca": {ideal = 10.0, ousa = 0.6, flanco = 0.6, espera = 1.5, armas = ["escopeta", "fuzil"]},
}
const RAJADA := {"pistola": Vector2i(1, 3), "fuzil": Vector2i(3, 6), "metralhadora": Vector2i(6, 12), "escopeta": Vector2i(1, 1), "precisao": Vector2i(1, 1)}
const PAUSA := {"pistola": Vector2(0.2, 0.4), "fuzil": Vector2(0.28, 0.6), "metralhadora": Vector2(0.35, 0.7), "escopeta": Vector2(0.85, 1.1), "precisao": Vector2(1.1, 1.6)}
const ALCANCE := {"pistola": 28.0, "fuzil": 45.0, "metralhadora": 38.0, "escopeta": 13.0, "precisao": 70.0}
const MODELO_ARMA := {"pistola": "arma_curta", "fuzil": "arma_fuzil", "metralhadora": "arma_pesada", "escopeta": "arma_pesada", "precisao": "arma_longa"}
const CORRE := 5.3
const ANDA_MIRA := 2.1
const PASSO_CORRE := 4.0
const PASSO_MIRA := 1.05
const OLHO := 1.58

var sq: Node
var m: RefCounted
var nivel: Dictionary = NIVEIS[1]
var estilo: Dictionary = ESTILOS.lince

# contrato de inimigo
var dead := false
var health := 100.0
var rota: Callable

var colete := 0.0
var pente := 15
var kits := 0
var granadas := 0
var parado := true

# mira
var olha := 0.0
var olha_v := 0.0
var alvo: RefCounted
var alvo_visivel := false
var visto_t := 0.0
var reacao := 0.5
var erro := 5.0
var desvio := Vector2.ZERO
var desvio_t := 0.0
var rajada := 0
var espera_t := 0.0
var recarga := 0.0
var na_cabeca := false
# cabeça
var pensa_t := 0.0
var volta := 0
var acao := "avancar"
var trilha: PackedVector3Array = []
var trilha_i := 0
var destino := Vector3.INF
var move_t := 0.0
var coberto_t := 0.0
var ponto_coberto := -1
var espia_t := 0.0
var sem_dano := 99.0
var de_onde := Vector3.ZERO
var curando := 0.0
var parede_t := 0.0
var granada_t := 0.0
var via := Vector3.INF
var segura_t := 0.0
var socorre: RefCounted
var afasta := Vector3.ZERO
var preso_t := 0.0
var preso_em := Vector3.INF
var vezes := 0
var ultimo := Vector3.ZERO
var critico_agora := false
# corpo
var modelo: Node3D
var anim: AnimationPlayer
var torso: SkeletonModifier3D
var mao: Node3D
var cano := Node3D.new()
var clarao: MeshInstance3D
var clarao_t := 0.0
var armas := {}
var som := AudioStreamPlayer3D.new()
var forma := CollisionShape3D.new()
var na_tela: VisibleOnScreenNotifier3D
var anim_t := 0.0
var ferido_t := 0.0
var some_t := 0.0
var passo_t := 0.0

func montar(membro: RefCounted, modulo: Node) -> void:
	m = membro
	sq = modulo
	estilo = ESTILOS[m.chave]
	set_meta("membro", m)
	set_meta("tipo", "robo")
	set_meta("oculto", m.time == 1)
	collision_layer = 2
	collision_mask = 1
	floor_snap_length = 0.45
	floor_max_angle = deg_to_rad(50)
	var c := CapsuleShape3D.new()
	c.radius = 0.32
	c.height = 1.82
	forma.shape = c
	forma.position.y = 0.94
	add_child(forma)
	modelo = sq.g.mods.personagens.criar(m.chave, sq.g.mods.personagens.skin_de(m.chave) if m.time == 0 else "padrao")
	add_child(modelo)
	sq.vestir(modelo, m.time)
	anim = modelo.find_child("AnimationPlayer", true, false)
	anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var esq: Skeleton3D = modelo.find_children("*", "Skeleton3D", true, false)[0]
	torso = Torso.new()
	esq.add_child(torso)
	torso.preparar(esq)
	mao = modelo.find_children("*", "BoneAttachment3D", true, false)[-1]
	for f in mao.get_children():
		f.queue_free()
	mao.add_child(cano)
	clarao = MeshInstance3D.new()
	clarao.mesh = sq.malha_clarao
	clarao.visible = false
	clarao.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cano.add_child(clarao)
	som.unit_size = 11.0
	som.max_distance = 90.0
	som.max_polyphony = 3
	som.bus = &"Sons"
	som.position.y = 1.3
	add_child(som)
	na_tela = VisibleOnScreenNotifier3D.new()
	na_tela.aabb = AABB(Vector3(-1.3, 0, -1.3), Vector3(2.6, 2.0, 2.6))
	add_child(na_tela)

func configurar(_onda: int, dif: int) -> void:
	calibrar(dif)

# nível quebrado (0,6; 1,75) mistura os dois vizinhos: serve para os aliados acompanharem a dificuldade
func calibrar(v: float) -> void:
	var a: Dictionary = NIVEIS[int(v)]
	var b: Dictionary = NIVEIS[mini(int(v) + 1, 2)]
	nivel = {}
	for k: String in a:
		nivel[k] = lerp(a[k], b[k], v - int(v))

func cacar(_jogador: Node3D) -> void:
	pass

func renascer(p: Vector3, giro: float) -> void:
	global_position = p
	velocity = Vector3.ZERO
	modelo.rotation.y = giro
	modelo.position = Vector3.ZERO
	modelo.visible = true
	reset_physics_interpolation()
	olha = giro
	olha_v = 0.0
	dead = false
	health = 100.0
	collision_layer = 2
	_forma(false)
	pente = int(Dados.ARMAS[m.arma].pente)
	alvo = null
	alvo_visivel = false
	recarga = 0.0
	curando = 0.0
	rajada = 0
	espera_t = 0.0
	trilha.clear()
	destino = Vector3.INF
	move_t = 0.0
	coberto_t = 0.0
	ponto_coberto = -1
	sem_dano = 99.0
	parede_t = randf_range(0.0, 2.0)
	granada_t = randf_range(4.0, 9.0)
	via = Vector3.INF
	segura_t = 0.0
	socorre = null
	acao = "avancar"
	preso_t = 0.0
	ferido_t = 0.0
	pensa_t = m.indice * 0.035
	empunhar(m.arma)
	anim.speed_scale = 1.0
	anim.play("parado", 0.0)

func empunhar(k: String) -> void:
	m.arma = k
	pente = int(Dados.ARMAS[k].pente)
	var qual: String = MODELO_ARMA[k]
	if not armas.has(qual):
		armas[qual] = sq.fazer_arma(qual, m.time)
		mao.add_child(armas[qual])
	for q: String in armas:
		armas[q].visible = q == qual
	cano.position = Vector3(0, 0.07, sq.pontas[qual])
	som.stream = load(Dados.ARMAS[k].som)
	som.volume_db = 1.0

func _forma(deitado: bool) -> void:
	forma.rotation.x = PI * 0.5 if deitado else 0.0
	forma.position = Vector3(0, 0.36, 0) if deitado else Vector3(0, 0.94, 0)
	if deitado:
		forma.position += Basis(Vector3.UP, modelo.rotation.y) * Vector3(0, 0, -0.45)
		forma.rotation = Vector3(PI * 0.5, modelo.rotation.y, 0)

# ---------- dano ----------
func critico(p: Vector3) -> bool:
	critico_agora = not m.caido and p.y - global_position.y > 1.44
	return critico_agora

# contrato: quem chama direto é sempre o jogador (tiro, golpe e granada dele)
func ferir(v: float) -> bool:
	var c := critico_agora
	critico_agora = false
	return sq.atingir(m, v, sq.eu, c, sq.eu.corpo.global_position)

func levou(v: float, origem: Vector3) -> void:
	var tira := minf(colete, v * 0.6)
	colete -= tira
	health -= v - tira
	if v > 1.5 and origem != Vector3.INF:
		sem_dano = 0.0
		de_onde = origem
		curando = 0.0
		if ferido_t <= 0.0 and rajada <= 0:
			ferido_t = 0.28

func cair() -> void:
	health = 0.0
	alvo = null
	alvo_visivel = false
	trilha.clear()
	curando = 0.0
	recarga = 0.0
	velocity = Vector3.ZERO
	_forma(true)
	torso.giro = 0.0
	torso.inclina = 0.0
	anim.speed_scale = 1.0
	anim.play("morrer", 0.12)

func morrer(ja_no_chao: bool) -> void:
	if dead:
		return
	if not ja_no_chao:
		cair()
	dead = true
	collision_layer = 0
	some_t = 0.0
	exploded.emit()

func levantar(v: float) -> void:
	health = v
	_forma(false)
	sem_dano = 0.0
	espera_t = 0.6
	move_t = 0.0
	anim.play_backwards("morrer", 0.0)
	ferido_t = 0.7
	anim.speed_scale = 2.3
	acao = "avancar"

# ---------- laço ----------
func _physics_process(dt: float) -> void:
	if clarao_t > 0.0:
		clarao_t -= dt
		if clarao_t <= 0.0:
			clarao.visible = false
	if dead:
		some_t += dt
		if some_t > 6.0 and modelo.visible:
			modelo.position.y -= dt * 0.5
			modelo.visible = some_t < 8.0
		return
	if m.caido:
		_assentar(dt)
		return
	sem_dano += dt
	parede_t -= dt
	granada_t -= dt
	espera_t -= dt
	ferido_t -= dt
	if not parado:
		pensa_t -= dt
		if pensa_t <= 0.0:
			var d := 0.22 + randf() * 0.06
			pensa_t += d
			_pensar(d)
	_agir(dt)
	_andar(dt)
	_mirar(dt)
	if not parado:
		_atirar(dt)
	_animar()

func _process(dt: float) -> void:
	if sq.sem_corpo or not modelo.visible:
		return
	# fora da tela a pose só precisa mudar de vez em quando
	anim_t += dt
	if na_tela.is_on_screen() or anim_t > 0.2:
		anim.advance(anim_t)
		anim_t = 0.0

func _agir(dt: float) -> void:
	if recarga > 0.0:
		recarga -= dt
		if recarga <= 0.0:
			pente = int(Dados.ARMAS[m.arma].pente)
	if curando > 0.0:
		curando -= dt
		if curando <= 0.0:
			kits -= 1
			health = minf(health + 55.0, 100.0)

func recarregar() -> void:
	if recarga <= 0.0 and pente < int(Dados.ARMAS[m.arma].pente):
		recarga = float(Dados.ARMAS[m.arma].troca) + (0.8 if m.arma == "escopeta" else 0.0)
		rajada = 0

func olho() -> Vector3:
	return global_position + Vector3.UP * OLHO

func _ve(q: RefCounted, livre_de_angulo := false) -> bool:
	var p: Vector3 = sq.peito(q)
	var o := olho()
	var v := p - o
	var d := v.length()
	if d > 75.0:
		return false
	if d > 4.0 and not livre_de_angulo:
		var h := Vector2(v.x, v.z).normalized()
		if h.dot(Vector2(sin(olha), cos(olha))) < 0.34:
			return false
	return sq.livre_entre(o, p)

# no máximo 2 raios de visão por decisão
func _perceber(d: float) -> void:
	var viu := false
	if alvo and not alvo.vivo:
		alvo = null
	if alvo:
		viu = _ve(alvo, true)
	var lista: Array = sq.membros_de(1 - m.time)
	var achado: RefCounted = null
	for i in lista.size():
		volta = (volta + 1) % lista.size()
		var q: RefCounted = lista[volta]
		if q == alvo or not q.vivo:
			continue
		if viu and alvo.de_pe() and global_position.distance_to(q.corpo.global_position) > global_position.distance_to(alvo.corpo.global_position) * 0.6:
			continue
		if q.caido and sq.alguem_de_pe(1 - m.time) and viu:
			continue
		if _ve(q):
			achado = q
		break
	if achado:
		alvo = achado
		viu = true
		visto_t = 0.0
		reacao = randf_range(nivel.reacao.x, nivel.reacao.y)
		erro = nivel.erro
		na_cabeca = randf() < nivel.cabeca
		rajada = 0
	elif viu and not alvo_visivel:
		# reapareceu: já esperava, mas ainda precisa reagir
		visto_t = 0.0
		reacao = nivel.reacao.x
		erro = maxf(erro, nivel.erro * 0.6)
	if viu:
		sq.viu(m.time, alvo)
	elif alvo and visto_t < -1.5:
		alvo = null
	alvo_visivel = viu
	if not viu and alvo:
		visto_t = minf(visto_t, 0.0) - d

func _pensar(d: float) -> void:
	if not sq.malha.pronta:
		return
	_perceber(d)
	move_t -= d
	coberto_t -= d
	espia_t -= d
	segura_t -= d
	_afastar()
	_destravar(d)
	if sq.fora_da_zona(global_position, 2.5):
		acao = "zona"
		if destino == Vector3.INF or sq.fora_da_zona(destino, 2.0):
			ir(sq.dentro_da_zona())
		return
	if alvo_visivel:
		_combater()
	else:
		_procurar()

func _combater() -> void:
	var onde: Vector3 = alvo.corpo.global_position
	var dist := global_position.distance_to(onde)
	socorre = null
	var exposto := sem_dano < 0.7
	if exposto and m.paredes > 0 and parede_t <= 0.0 and dist > 5.0:
		parede_t = 6.0
		if randf() < nivel.parede and not sq.malha.coberto(sq.malha.perto(global_position), onde):
			if sq.erguer_parede(m, onde - global_position):
				coberto_t = randf_range(0.8, 1.6)
				espia_t = 0.0
				move_t = 0.0
				trilha.clear()
				if pente < int(Dados.ARMAS[m.arma].pente) * 0.6:
					recarregar()
				return
	var fraco := health < 38.0 and exposto
	if (fraco or recarga > 0.0) and move_t <= 0.0:
		var a: int = sq.malha.abrigo(global_position, onde, estilo.ideal, true, sq.lugares_do_time(m))
		if a >= 0:
			_cobrir(a, randf_range(1.2, 2.2))
			move_t = 1.6
			return
	if move_t > 0.0:
		return
	var ideal := minf(estilo.ideal, ALCANCE[m.arma] * 0.8)
	acao = "combate"
	if dist > ideal * 1.5 and randf() < 0.4 + estilo.ousa * 0.5:
		ir(onde, ideal)
		move_t = randf_range(0.8, 1.4)
	elif randf() < 0.55 - estilo.ousa * 0.3:
		var a: int = sq.malha.abrigo(global_position, onde, ideal, false, sq.lugares_do_time(m))
		if a >= 0:
			_cobrir(a, randf_range(0.5, 1.2))
			move_t = randf_range(1.6, 2.6)
		else:
			_lateral(onde)
	elif m.arma == "precisao" and randf() < 0.6:
		trilha.clear()
		move_t = randf_range(0.8, 1.4)
	else:
		_lateral(onde)

func _lateral(onde: Vector3) -> void:
	var v := (onde - global_position).normalized()
	var lado := v.cross(Vector3.UP) * (1.0 if randf() < 0.5 else -1.0) * randf_range(1.5, 3.2)
	ir(global_position + lado + v * randf_range(-1.0, 1.0 + estilo.ousa))
	move_t = randf_range(0.7, 1.5)

func _cobrir(id: int, tempo: float) -> void:
	ponto_coberto = id
	coberto_t = tempo
	acao = "cobertura"
	ir(sq.malha.pos[id])

func _procurar() -> void:
	var arma: Dictionary = Dados.ARMAS[m.arma]
	var ameaca: Array = sq.ameaca(m.time, global_position)
	var calmo := sem_dano > 1.2
	# atingido sem ver de onde: vira para lá e procura abrigo
	if sem_dano < 0.4 and move_t <= 0.0 and acao != "cobertura":
		var a: int = sq.malha.abrigo(global_position, de_onde, estilo.ideal, true, sq.lugares_do_time(m))
		if a >= 0:
			_cobrir(a, randf_range(0.8, 1.6))
			move_t = 1.0
			return
	if pente < int(arma.pente) * 0.45:
		recarregar()
	if health < 62.0 and kits > 0 and calmo and curando <= 0.0 and recarga <= 0.0:
		curando = 1.6
	if curando > 0.0:
		return
	if socorre and (not socorre.caido or not socorre.vivo):
		socorre = null
	if socorre == null and calmo:
		socorre = sq.quem_socorrer(m)
	if socorre:
		acao = "socorro"
		var p: Vector3 = socorre.corpo.global_position
		if global_position.distance_to(p) > 1.5:
			if destino.distance_to(p) > 1.0 or trilha.is_empty():
				ir(p)
		else:
			trilha.clear()
		return
	if acao == "socorro":
		acao = "avancar"
	if not ameaca.is_empty():
		var onde: Vector3 = ameaca[0]
		var idade: float = ameaca[1]
		var dist := global_position.distance_to(onde)
		if granadas > 0 and granada_t <= 0.0 and ameaca[2] > 1.8 and idade < 5.0 and dist > 7.0 and dist < 24.0:
			granada_t = randf_range(5.0, 9.0)
			if randf() < nivel.granada and sq.jogar_granada(m, onde):
				granadas -= 1
				return
		if coberto_t > 0.0:
			return
		# estava coberto: sai pelo canto, atira e volta
		if ponto_coberto >= 0 and global_position.distance_to(sq.malha.pos[ponto_coberto]) < 1.2 and espia_t <= 0.0:
			var e: int = sq.malha.espreita(ponto_coberto, onde)
			ponto_coberto = -1
			if e >= 0:
				acao = "espiar"
				espia_t = randf_range(1.4, 2.6)
				ir(sq.malha.pos[e])
				return
		if acao == "espiar" and espia_t > 0.0:
			return
		if dist < 3.5:
			sq.esquecer(m.time, ameaca[3])
			return
		if move_t <= 0.0 and (trilha.is_empty() or acao != "cacar"):
			acao = "cacar"
			move_t = randf_range(1.5, 3.0)
			if randf() < estilo.flanco and dist > 9.0:
				ir(sq.malha.flanco(global_position, onde, 1.0 if m.indice % 2 == 0 else -1.0))
			elif estilo.espera > 4.0 and dist < estilo.ideal and randf() < 0.6:
				trilha.clear()
			else:
				ir(onde)
		return
	if acao in ["cobertura", "espiar", "combate"] and coberto_t > 0.0:
		return
	if trilha.is_empty() and segura_t <= 0.0:
		_avancar()

# sem ninguém à vista: vai pela sua faixa, segura um pouco e entra no lado de lá
func _avancar() -> void:
	acao = "avancar"
	if via == Vector3.INF:
		via = sq.faixa_de(m)
		ir(via)
	elif global_position.distance_to(via) < 3.0 and segura_t > -0.5:
		ir(sq.busca(m))
	elif global_position.distance_to(via) < 3.0:
		segura_t = randf_range(0.3, 1.0) * estilo.espera
		if segura_t < 0.6:
			ir(sq.busca(m))
	else:
		ir(sq.busca(m))

func _afastar() -> void:
	afasta = Vector3.ZERO
	for q: RefCounted in sq.membros_de(m.time):
		if q == m or not q.de_pe():
			continue
		var v: Vector3 = global_position - q.corpo.global_position
		v.y = 0.0
		var d := v.length()
		if d < 1.2:
			afasta += (v / d if d > 0.05 else Vector3(sin(m.indice), 0, cos(m.indice))) * (1.2 - d) * 2.2

func _destravar(d: float) -> void:
	var quer := trilha_i < trilha.size() and curando <= 0.0
	if quer and global_position.distance_to(ultimo) < 0.12:
		preso_t += d
		if preso_t > 0.6:
			preso_t = 0.0
			sq.travadas += 1
			vezes = vezes + 1 if preso_em.distance_to(global_position) < 1.0 else 1
			preso_em = global_position
			if vezes >= 2 and is_on_wall():
				sq.malha.desligar(global_position, trilha[trilha_i] - global_position)
			var alvo_final := destino
			var ids: PackedInt64Array = sq.malha.a.get_point_connections(sq.malha.perto(global_position))
			if ids.size() > 0:
				trilha = PackedVector3Array([sq.malha.pos[ids[randi() % ids.size()]]])
				trilha_i = 0
				destino = alvo_final
	else:
		preso_t = 0.0
	ultimo = global_position

# "ate": para quando chegar a essa distância
var _para_a := 0.0
func ir(p: Vector3, ate := 0.0) -> void:
	destino = p
	_para_a = ate
	trilha = sq.malha.caminho(global_position, p)
	trilha_i = 0

func _andar(dt: float) -> void:
	var quer := Vector3.ZERO
	if trilha_i < trilha.size() and curando <= 0.0 and not parado:
		var v := trilha[trilha_i] - global_position
		v.y = 0.0
		var d := v.length()
		if d < 0.45:
			trilha_i += 1
		if _para_a > 0.0 and global_position.distance_to(destino) < _para_a:
			trilha_i = trilha.size()
		if trilha_i >= trilha.size():
			trilha.clear()
		elif d > 0.01:
			quer = v / d
	var correndo := quer != Vector3.ZERO and not _mirando()
	quer *= CORRE if correndo else ANDA_MIRA
	if not parado:
		quer += afasta
	var h := Vector3(velocity.x, 0, velocity.z).move_toward(quer, dt * 20.0)
	if quer == Vector3.ZERO and h.length_squared() < 0.001 and is_on_floor():
		velocity = Vector3.ZERO
		return
	velocity.x = h.x
	velocity.z = h.z
	velocity.y = 0.0 if is_on_floor() else velocity.y - 13.0 * dt
	move_and_slide()
	if is_on_wall() and quer != Vector3.ZERO and is_on_floor():
		_degrau(quer)
	if correndo:
		passo_t -= h.length() * dt
		if passo_t <= 0.0:
			passo_t = 5.5
			sq.barulho(m, 13.0)
	if global_position.y < sq.chao_minimo:
		sq.resgatar(self)

func _assentar(dt: float) -> void:
	if is_on_floor():
		return
	velocity = Vector3(0, velocity.y - 13.0 * dt, 0)
	move_and_slide()

func _degrau(quer: Vector3) -> void:
	var cima := Vector3.UP * 0.5
	if test_move(global_transform, cima):
		return
	# a base da cápsula é redonda: sem avançar o bastante ela pousa na quina e escorrega de volta
	for avanco: float in [0.2, 0.36, 0.5]:
		var frente := quer.normalized() * avanco
		if test_move(global_transform.translated(cima), frente):
			return
		var k := KinematicCollision3D.new()
		if test_move(global_transform.translated(cima + frente), -cima, k) and k.get_normal().y > 0.65:
			global_position += frente + cima + k.get_travel() + Vector3.UP * 0.01
			return

func _mirando() -> bool:
	return alvo != null and visto_t > -0.8 or acao == "espiar" or acao == "socorro"

func _mirar(dt: float) -> void:
	var para := Vector3.INF
	if alvo:
		para = sq.peito(alvo) if alvo_visivel else sq.lembrado(m.time, alvo) + Vector3.UP * 1.2
		if alvo_visivel:
			visto_t = maxf(visto_t, 0.0) + dt
			if na_cabeca and not alvo.caido:
				para.y += 0.35
	elif sem_dano < 1.5:
		para = de_onde + Vector3.UP * 1.2
	elif acao in ["espiar", "cacar", "cobertura", "combate"] and trilha.is_empty() or acao == "espiar":
		var a: Array = sq.ameaca(m.time, global_position)
		if not a.is_empty():
			para = a[0] + Vector3.UP * 1.2
	var giro := olha
	var alto := 0.0
	if para != Vector3.INF:
		var v := para - olho()
		giro = atan2(v.x, v.z)
		alto = clampf(atan2(v.y, Vector2(v.x, v.z).length()), -0.7, 0.7)
	elif velocity.length() > 1.0:
		giro = atan2(velocity.x, velocity.z)
	elif not parado and via != Vector3.INF:
		var v: Vector3 = sq.base_de(1 - m.time) - global_position
		giro = atan2(v.x, v.z) + sin(sq.relogio * 0.9 + m.indice) * 0.6
	var passo: float = nivel.gira * dt
	var falta := wrapf(giro - olha, -PI, PI)
	olha = wrapf(olha + clampf(falta * minf(1.0, dt * 14.0), -passo, passo), -PI, PI)
	olha_v = lerpf(olha_v, alto, minf(1.0, dt * 10.0))

func _atirar(dt: float) -> void:
	if not alvo_visivel or alvo == null or not alvo.vivo or curando > 0.0:
		return
	# a mira assenta com o tempo e abre com alvo correndo
	var vel: float = alvo.corpo.velocity.length()
	erro = lerpf(erro, nivel.piso + nivel.foge * minf(vel / 5.0, 1.4), 1.0 - exp(-dt / nivel.calma))
	if visto_t < reacao or recarga > 0.0 or espera_t > 0.0:
		return
	var a: Dictionary = Dados.ARMAS[m.arma]
	if pente <= 0:
		recarregar()
		return
	var v: Vector3 = sq.peito(alvo) - olho()
	var dist := v.length()
	if dist > ALCANCE[m.arma] * 1.25 or absf(wrapf(atan2(v.x, v.z) - olha, -PI, PI)) > 0.12:
		return
	if alvo.caido and randf() < 0.5:
		espera_t = 0.3
		return
	if rajada <= 0:
		if m.arma == "precisao" and visto_t < reacao + 0.5:
			return
		var r: Vector2i = RAJADA[m.arma]
		rajada = randi_range(r.x, r.y) + (2 if dist < 8.0 else 0)
		desvio = _sorteio()
	rajada -= 1
	pente -= 1
	espera_t = float(a.cad)
	if rajada <= 0:
		var p: Vector2 = PAUSA[m.arma]
		espera_t = maxf(randf_range(p.x, p.y), float(a.cad))
	erro += 0.22 * float(a.coice)
	desvio = desvio.lerp(_sorteio(), 0.55)
	if na_cabeca:
		v.y += 0.35
	sq.disparo(m, olho(), v.normalized(), deg_to_rad(1.0) * desvio * (1.35 if velocity.length() > 1.5 else 1.0))
	clarao.visible = not sq.sem_corpo
	clarao.rotation.z = randf() * TAU
	clarao_t = 0.05
	som.pitch_scale = randf_range(0.95, 1.05)
	som.play()

func _sorteio() -> Vector2:
	return Vector2(randfn(0.0, 0.62), randfn(0.0, 0.5)) * erro

# ---------- corpo ----------
func _toca(nome: String, mistura := 0.18) -> void:
	if anim.assigned_animation != nome or not anim.is_playing():
		anim.play(nome, mistura)

func _animar() -> void:
	if ferido_t > 0.0 and anim.assigned_animation == "morrer":
		return
	var h := Vector2(velocity.x, velocity.z)
	var vel := h.length()
	var mira := _mirando()
	var giro := olha
	var ritmo := 1.0
	if vel > 0.35:
		var rumo := atan2(h.x, h.y)
		var dif := wrapf(rumo - olha, -PI, PI)
		# de costas para o rumo: anda para trás em vez de dar meia-volta
		if mira and absf(dif) > 1.75:
			dif = wrapf(dif - PI, -PI, PI)
			ritmo = -1.0
		giro = olha + clampf(dif, -1.05, 1.05) if mira else rumo
	modelo.rotation.y = lerp_angle(modelo.rotation.y, giro, 0.22)
	torso.giro = clampf(wrapf(olha - modelo.rotation.y, -PI, PI), -1.2, 1.2) if mira or vel > 0.35 else 0.0
	torso.inclina = olha_v if mira else 0.0
	if vel > 0.35:
		if vel > 3.2:
			anim.speed_scale = vel / PASSO_CORRE
			_toca("correr")
		elif mira:
			anim.speed_scale = ritmo * clampf(vel / PASSO_MIRA, 0.6, 2.4)
			_toca("andar_mira")
		else:
			anim.speed_scale = clampf(vel / 1.25, 0.6, 2.4)
			_toca("andar")
		return
	anim.speed_scale = 1.0
	if clarao_t > 0.0 or rajada > 0 and mira:
		_toca("atirar", 0.06)
	elif ferido_t > 0.0 and not mira:
		_toca("ferido", 0.06)
	elif mira:
		_toca("mirar")
	else:
		_toca("parado")

extends CharacterBody3D
# Bípede pesado. Frente em +Z. Escudo frontal, tanque fraco nas costas, canhão e investida.
signal exploded()
signal perdido(robo: Node3D)

enum Estado {ANDAR, CARREGAR, AVISO, INVESTIR, DESCANSO}

const Modelo := preload("res://fps/mods/blindado/modelo.gd")
const ESCUDO := preload("res://fps/mods/blindado/escudo.gdshader")
const Projetil := preload("res://fps/mods/blindado/projetil.gd")
const SONS := "res://fps/recursos/blindado/%s.wav"
const VEL := 1.6
const GIRO := 1.1
const FRENTE := deg_to_rad(62.0)
const VOLTA_ESCUDO := 8.0
const ARCO := deg_to_rad(48.0)
const RAIO_ESCUDO := 0.98

var dead := false
var health := 600.0
var rota: Callable
var escudo := 260.0
var escudo_max := 260.0
var sem_tiro := 0.0
var dano_canhao := 32.0
var dano_investida := 22.0
var recarga_canhao := 2.5
var recarga_investida := 0.0
var estado := Estado.ANDAR
var t_estado := 0.0
var parado := false
var mira := Vector3.ZERO

var player: Node3D
var alvo_visivel := false
var passo_alvo := Vector3.ZERO
var t_rota := 0.0
var t_cego := 0.0
var fase := 0.0
var anda := 0.0
var golpe := 0.0
var acertou_investida := false
var _ponto := Vector3.INF
var _bum := Vector3.ZERO
var _bum_quadro := -1

var modelo := Node3D.new()
var quadril := Node3D.new()
var tronco := Node3D.new()
var coxas: Array[Node3D] = []
var canelas: Array[Node3D] = []
var canhao := Node3D.new()
var nucleo := MeshInstance3D.new()
var luz := OmniLight3D.new()
var visor := StandardMaterial3D.new()
var plasma := StandardMaterial3D.new()
var tanque := StandardMaterial3D.new()
var barreira := MeshInstance3D.new()
var mat_escudo := ShaderMaterial.new()
var cacos := CPUParticles3D.new()
var faiscas := CPUParticles3D.new()
var formas: Array[CollisionShape3D] = []
var formas_escudo: Array[CollisionShape3D] = []
var sons := {}
var bola: Node3D

func _ready() -> void:
	collision_layer = 3
	collision_mask = 3
	floor_snap_length = 0.4
	var cap := CapsuleShape3D.new()
	cap.radius = 0.52
	cap.height = 2.3
	_forma(cap, Vector3(0, 1.15, 0))
	var cx := BoxShape3D.new()
	cx.size = Vector3(0.66, 0.72, 0.3)
	_forma(cx, Vector3(0, 1.62, -0.52))
	var placa := BoxShape3D.new()
	placa.size = Vector3(0.56, 2.0, 0.08)
	for i: int in [-1, 0, 1]:
		var a := i * ARCO * 0.66
		var f := _forma(placa, Vector3(sin(a) * RAIO_ESCUDO, 1.36, cos(a) * RAIO_ESCUDO))
		f.rotation.y = a
		formas_escudo.append(f)
	_corpo()
	_escudo_visual()
	for n: String in ["carga", "tiro", "passo", "escudo_tiro", "quebra", "volta", "aviso", "morte"]:
		var s := AudioStreamPlayer3D.new()
		s.stream = load(SONS % n)
		s.unit_size = 9.0
		s.max_distance = 60.0
		s.position.y = 1.4
		add_child(s)
		sons[n] = s
	bola = Projetil.new()
	add_child(bola)

func _forma(s: Shape3D, p: Vector3) -> CollisionShape3D:
	var f := CollisionShape3D.new()
	f.shape = s
	f.position = p
	add_child(f)
	formas.append(f)
	return f

func _malha(pai: Node3D, nome: String, p := Vector3.ZERO) -> Node3D:
	var m := MeshInstance3D.new()
	m.mesh = Modelo.malha(nome)
	m.position = p
	pai.add_child(m)
	return m

func _brilho(m: StandardMaterial3D, cor: Color, forca: float) -> void:
	m.albedo_color = cor * 0.5
	m.emission_enabled = true
	m.emission = cor
	m.emission_energy_multiplier = forca

func _luminoso(pai: Node3D, m: Material, tam: Vector3, p: Vector3) -> void:
	var b := BoxMesh.new()
	b.size = tam
	var i := MeshInstance3D.new()
	i.mesh = b
	i.material_override = m
	i.position = p
	pai.add_child(i)

func _corpo() -> void:
	add_child(modelo)
	modelo.add_child(quadril)
	quadril.position.y = 1.09
	_malha(quadril, "quadril")
	quadril.add_child(tronco)
	_malha(tronco, "tronco")
	for s: float in [-1.0, 1.0]:
		var coxa := Node3D.new()
		coxa.position = Vector3(0.27 * s, -0.04, 0)
		quadril.add_child(coxa)
		_malha(coxa, "coxa")
		var canela := Node3D.new()
		canela.position.y = -0.48
		coxa.add_child(canela)
		_malha(canela, "canela")
		coxas.append(coxa)
		canelas.append(canela)
	canhao.position = Vector3(-0.78, 0.66, 0)
	tronco.add_child(canhao)
	_malha(canhao, "canhao")
	_malha(tronco, "braco", Vector3(0.66, 0.66, 0))
	_brilho(visor, Color(1.0, 0.5, 0.08), 2.0)
	_luminoso(tronco, visor, Vector3(0.18, 0.035, 0.02), Vector3(0, 1.085, 0.25))
	_brilho(tanque, Color(1.0, 0.42, 0.04), 1.6)
	for x: float in [-0.14, 0.14]:
		_luminoso(tronco, tanque, Vector3(0.05, 0.3, 0.03), Vector3(x, 0.56, -0.6))
	_brilho(plasma, Color(1.0, 0.55, 0.12), 0.0)
	var e := SphereMesh.new()
	e.radius = 0.09
	e.height = 0.18
	e.radial_segments = 10
	e.rings = 5
	nucleo.mesh = e
	nucleo.material_override = plasma
	nucleo.position = Vector3(0, -0.12, 0.85)
	canhao.add_child(nucleo)
	luz.light_color = Color(1.0, 0.55, 0.15)
	luz.omni_range = 4.5
	luz.light_bake_mode = Light3D.BAKE_DISABLED
	luz.visible = false
	nucleo.add_child(luz)
	faiscas = _particulas(Color(1.0, 0.65, 0.2), 20, 0.04, 5.0)
	faiscas.position = Vector3(0, 1.4, 0)

func _particulas(cor: Color, n: int, tam: float, vel: float) -> CPUParticles3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = cor
	var b := BoxMesh.new()
	b.size = Vector3(tam, tam, tam * 0.3)
	b.material = m
	var p := CPUParticles3D.new()
	p.mesh = b
	p.amount = n
	p.one_shot = true
	p.explosiveness = 0.95
	p.lifetime = 0.8
	p.emitting = false
	p.spread = 180.0
	p.initial_velocity_min = vel * 0.4
	p.initial_velocity_max = vel
	add_child(p)
	return p

func _escudo_visual() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 14
	for i in n:
		for k: Array in [[0, 0], [0, 1], [1, 1], [0, 0], [1, 1], [1, 0]]:
			var u := float(i + int(k[0])) / n
			var v := float(k[1])
			var a := lerpf(-ARCO, ARCO, u)
			st.set_uv(Vector2(u, v))
			st.set_normal(Vector3(sin(a), 0, cos(a)))
			st.add_vertex(Vector3(sin(a) * RAIO_ESCUDO, lerpf(2.38, 0.34, v), cos(a) * RAIO_ESCUDO))
	mat_escudo.shader = ESCUDO
	st.set_material(mat_escudo)
	barreira.mesh = st.commit()
	barreira.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(barreira)
	cacos = _particulas(Color(0.35, 0.85, 1.0), 40, 0.11, 6.0)
	cacos.position = Vector3(0, 1.4, RAIO_ESCUDO)
	cacos.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	cacos.emission_box_extents = Vector3(0.6, 0.9, 0.05)

func configurar(onda: int, dif: int) -> void:
	health = 420.0 + 45.0 * onda + 90.0 * dif
	escudo_max = 200.0 + 22.0 * onda + 40.0 * dif
	escudo = escudo_max
	dano_canhao = 28.0 + 7.0 * dif + onda
	dano_investida = 18.0 + 6.0 * dif

func cacar(j: Node3D) -> void:
	player = j
	bola.alvo_jogador = j
	bola.dano = dano_canhao
	j.explodiu.connect(_explosao)

func _explosao(p: Vector3) -> void:
	_bum = p
	_bum_quadro = Engine.get_process_frames()

func _de_frente(p: Vector3) -> bool:
	var v := to_local(p)
	return absf(atan2(v.x, v.z)) < FRENTE

# o tiro chama critico() logo antes de ferir(): o ponto distingue bala de explosão
func critico(p: Vector3) -> bool:
	_ponto = p
	if escudo > 0.0 and player and _de_frente(player.global_position):
		return false
	var v := to_local(p)
	return v.z < -0.3 and absf(v.x) < 0.42 and v.y > 1.2 and v.y < 2.05

func ferir(v: float) -> bool:
	var bala := _ponto != Vector3.INF
	var p := _ponto
	_ponto = Vector3.INF
	if dead:
		return false
	sem_tiro = 0.0
	if escudo > 0.0:
		if bala and player and _de_frente(player.global_position):
			_no_escudo(v, p)
			return false
		if not bala and _bum_quadro == Engine.get_process_frames() and _de_frente(_bum):
			v *= 0.5
			_no_escudo(v, _bum)
	health = maxf(health - v, 0.0)
	faiscas.restart()
	if health <= 0.0:
		_morrer()
	return dead

func _no_escudo(v: float, p: Vector3) -> void:
	escudo = maxf(escudo - v, 0.0)
	var l := to_local(p)
	mat_escudo.set_shader_parameter("ponto", Vector2(clampf(atan2(l.x, l.z) / ARCO * 0.5 + 0.5, 0, 1), clampf((2.38 - l.y) / 2.04, 0, 1)))
	golpe = 1.0
	_atualiza_escudo()
	if escudo > 0.0:
		sons.escudo_tiro.pitch_scale = randf_range(0.9, 1.1) - 0.25 * (1.0 - escudo / escudo_max)
		sons.escudo_tiro.play()
	else:
		sons.quebra.play()
		cacos.restart()
		_liga_escudo(false)

func _liga_escudo(sim: bool) -> void:
	barreira.visible = sim
	for f in formas_escudo:
		f.set_deferred("disabled", not sim)

func _atualiza_escudo() -> void:
	mat_escudo.set_shader_parameter("dano", 1.0 - escudo / escudo_max)

func _physics_process(delta: float) -> void:
	if dead:
		return
	sem_tiro += delta
	golpe = maxf(golpe - delta * 4.0, 0.0)
	mat_escudo.set_shader_parameter("golpe", golpe)
	if sem_tiro >= VOLTA_ESCUDO and escudo < escudo_max:
		if escudo <= 0.0:
			sons.volta.play()
			golpe = 1.0
			_liga_escudo(true)
		escudo = escudo_max
		_atualiza_escudo()
	velocity.x = 0.0
	velocity.z = 0.0
	velocity += get_gravity() * delta
	var antes := global_position
	if player and not parado:
		_pensar(delta)
	move_and_slide()
	_animar(delta, Vector2(global_position.x - antes.x, global_position.z - antes.z).length())

func _pensar(delta: float) -> void:
	t_rota -= delta
	if t_rota <= 0.0:
		t_rota = 0.3
		alvo_visivel = _ve_jogador()
		passo_alvo = player.global_position if alvo_visivel or not rota.is_valid() else rota.call(global_position, player.global_position)
	t_cego = 0.0 if alvo_visivel else t_cego + delta
	if t_cego > 30.0 or global_position.y < -40.0:
		t_cego = 0.0
		perdido.emit(self)
		return
	recarga_canhao -= delta
	recarga_investida -= delta
	t_estado -= delta
	var dist := global_position.distance_to(player.global_position)
	var vivo: bool = player.ativo
	match estado:
		Estado.ANDAR:
			var erro := _virar(player.global_position if alvo_visivel else passo_alvo, GIRO, delta)
			if vivo and alvo_visivel and dist < 3.0 and recarga_investida <= 0.0 and absf(erro) < 0.8:
				_mudar(Estado.AVISO, 0.65)
				sons.aviso.play()
			elif vivo and alvo_visivel and dist > 4.0 and dist < 35.0 and recarga_canhao <= 0.0 and absf(erro) < 0.3:
				_mudar(Estado.CARREGAR, 1.0)
				mira = player.global_position
				sons.carga.play()
			elif dist > 2.3 or not alvo_visivel:
				_avancar(VEL * maxf(cos(erro), 0.0))
		Estado.CARREGAR:
			# a mira trava nos últimos 0,3 s: é a hora de sair do lugar
			if t_estado > 0.3:
				mira = player.global_position
			_virar(mira, GIRO * 0.6, delta)
			if t_estado <= 0.0:
				bola.lancar(nucleo.global_position, mira + Vector3.UP * 0.8)
				sons.tiro.play()
				recarga_canhao = 3.8
				_mudar(Estado.DESCANSO, 0.7)
		Estado.AVISO:
			if t_estado > 0.25:
				_virar(player.global_position, GIRO, delta)
			if t_estado <= 0.0:
				acertou_investida = false
				_mudar(Estado.INVESTIR, 0.3)
		Estado.INVESTIR:
			_avancar(8.0)
			var v := player.global_position - global_position
			if not acertou_investida and vivo and Vector2(v.x, v.z).length() < 1.9 and absf(v.y) < 1.5 and global_basis.z.dot(v.normalized()) > 0.4:
				acertou_investida = true
				player.ferir(dano_investida, global_position + Vector3.UP * 1.4)
				var empurra := Vector3(v.x, 0, v.z).normalized() * 11.0
				player.velocity = empurra + Vector3.UP * 2.5
				player.tremor = 1.0
			if t_estado <= 0.0:
				recarga_investida = 3.0
				_mudar(Estado.DESCANSO, 0.9)
		Estado.DESCANSO:
			if t_estado <= 0.0:
				_mudar(Estado.ANDAR, 0.0)

func _mudar(e: Estado, t: float) -> void:
	estado = e
	t_estado = t

func _virar(para: Vector3, vel: float, delta: float) -> float:
	var v := para - global_position
	var erro := angle_difference(rotation.y, atan2(v.x, v.z))
	rotation.y += clampf(erro, -vel * delta, vel * delta)
	return erro

func _avancar(vel: float) -> void:
	var f := global_basis.z
	var p := global_position + f * 0.9
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.6, p + Vector3.DOWN * 1.6, 1)
	if get_world_3d().direct_space_state.intersect_ray(q).is_empty():
		return
	velocity.x = f.x * vel
	velocity.z = f.z * vel

func _animar(delta: float, andou: float) -> void:
	anda = move_toward(anda, clampf(andou / maxf(delta, 0.001) / VEL, 0.0, 1.0), delta * 4.0)
	var antes := fase
	fase += andou * 3.4
	if anda > 0.5 and floorf(antes / PI) != floorf(fase / PI):
		sons.passo.pitch_scale = randf_range(0.9, 1.05)
		sons.passo.play()
		if player:
			var d := global_position.distance_to(player.global_position)
			if d < 11.0:
				player.tremor = maxf(player.tremor, 0.34 * (1.0 - d / 11.0))
	var s := sin(fase)
	quadril.position.y = 1.09 + (absf(cos(fase)) * 0.07 - 0.04) * anda
	quadril.rotation = Vector3(0, s * 0.07 * anda, s * 0.055 * anda)
	for i in 2:
		var lado := 1.0 if i == 0 else -1.0
		coxas[i].rotation.x = s * lado * 0.42 * anda - 0.1
		canelas[i].rotation.x = maxf(-cos(fase) * lado, 0.0) * 0.65 * anda + 0.1
	var inclina := 0.05 * anda
	var carga := 0.0
	if estado == Estado.CARREGAR:
		carga = 1.0 - clampf(t_estado, 0.0, 1.0)
		inclina = -0.08 * carga
	elif estado == Estado.AVISO:
		inclina = -0.28
	elif estado == Estado.INVESTIR:
		inclina = 0.4
	tronco.rotation.x = lerpf(tronco.rotation.x, inclina, 1.0 - exp(-delta * 9.0))
	tronco.rotation.z = -s * 0.06 * anda
	var aviso := estado == Estado.AVISO or estado == Estado.INVESTIR
	visor.emission = Color(1.0, 0.08, 0.02) if aviso else Color(1.0, 0.5, 0.08)
	visor.emission_energy_multiplier = 6.0 if aviso and fmod(t_estado, 0.16) > 0.06 else 2.0
	plasma.emission_energy_multiplier = carga * 7.0
	nucleo.scale = Vector3.ONE * (0.4 + carga * 1.7 + (sin(carga * 40.0) * 0.15 if carga > 0.0 else 0.0))
	nucleo.visible = carga > 0.0
	luz.visible = carga > 0.0
	luz.light_energy = carga * 3.0

func _ve_jogador() -> bool:
	var q := PhysicsRayQueryParameters3D.create(global_position + Vector3.UP * 2.0, player.global_position + Vector3.UP, 0xFFFFFFFF, [get_rid()])
	var c := get_world_3d().direct_space_state.intersect_ray(q)
	return not c.is_empty() and c.collider == player

func _morrer() -> void:
	dead = true
	estado = Estado.ANDAR
	collision_layer = 0
	collision_mask = 0
	for f in formas:
		f.set_deferred("disabled", true)
	barreira.visible = false
	nucleo.visible = false
	visor.emission_energy_multiplier = 0.0
	tanque.emission_energy_multiplier = 0.0
	sons.carga.stop()
	sons.morte.play()
	faiscas.restart()
	var ex: Node3D = load(Projetil.EXPLOSAO).instantiate()
	get_parent().add_child(ex)
	ex.global_position = global_position + Vector3.UP * 1.4
	ex.scale = Vector3.ONE * 1.6
	exploded.emit()
	# os joelhos cedem e o corpo tomba
	var tw := create_tween()
	tw.tween_property(quadril, "position:y", 0.6, 0.45).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	for i in 2:
		tw.parallel().tween_property(coxas[i], "rotation:x", -1.1, 0.45)
		tw.parallel().tween_property(canelas[i], "rotation:x", 1.9, 0.45)
	tw.tween_property(modelo, "rotation:x", 1.25, 0.6).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tw.parallel().tween_property(modelo, "position", Vector3(0, 0.12, 0), 0.6)
	tw.tween_interval(3.0)
	tw.tween_property(modelo, "position:y", -1.2, 0.8)
	tw.tween_callback(queue_free)

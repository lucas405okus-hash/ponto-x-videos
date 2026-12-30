extends CharacterBody3D
# Drone de combate. A origem fica ALTO abaixo do centro, para a mira e a granada comuns acertarem.

signal exploded()
signal perdido(robo: Node3D)

enum Estado { VOA, MIRA, RAJADA }

const Malha := preload("res://fps/mods/drone/malha.gd")
const IMPACTO: PackedScene = preload("res://enemies/red_robot/laser/impact_effect/impact_effect.tscn")
const EXPLOSAO := "res://enemies/red_robot/audio/explosion.wav"
const ALTO := 1.2
const VOO := 2.5
const PERTO := 7.0
const LONGE := 12.0
const AVISO := 0.6
const TRAVA := 0.35
const VEL_TIRO := 17.0

var dead := false
var health := 50.0
var rota: Callable

var dano := 6.0
var espera_tiro := 2.6
var vel_max := 4.2
var jogador: Player
var estado := Estado.VOA
var t_estado := 0.0
var recarga := 1.4
var na_rajada := 0
var disparos := 0
var alvo := Vector3.ZERO
var lado := 1.0
var t_lado := 0.0
var t_vista := 0.0
var t_cego := 0.0
var visto := false
var passo := Vector3.ZERO
var t_morto := 0.0
var caiu := false
var fase := randf() * TAU
# só para os testes
var parado := false
var empurra := Vector3.ZERO

var modelo := Node3D.new()
var forma := CollisionShape3D.new()
var laser := MeshInstance3D.new()
var fumaca: CPUParticles3D
var cacos: CPUParticles3D
var motor := AudioStreamPlayer3D.new()
var som_aviso := AudioStreamPlayer3D.new()
var som_tiro := AudioStreamPlayer3D.new()
var tiros: Array[MeshInstance3D] = []
var dirs: Array[Vector3] = []
var vidas: Array[float] = []

static var mat_laser: StandardMaterial3D
static var malha_laser: BoxMesh
static var malha_tiro: SphereMesh
static var som_motor: AudioStreamWAV


func _ready() -> void:
	collision_layer = 3
	collision_mask = 3
	motion_mode = CharacterBody3D.MOTION_MODE_FLOATING
	_recursos()
	var e := SphereShape3D.new()
	e.radius = 0.56
	forma.shape = e
	forma.position.y = ALTO
	add_child(forma)
	modelo.position.y = ALTO
	modelo.scale = Vector3.ONE * 1.2
	add_child(modelo)
	for m: ArrayMesh in [Malha.corpo, Malha.helices]:
		var mi := MeshInstance3D.new()
		mi.mesh = m
		if m == Malha.helices:
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		modelo.add_child(mi)
	laser.mesh = malha_laser
	laser.material_override = mat_laser
	_solto(laser)
	for i in 3:
		var t := MeshInstance3D.new()
		t.mesh = malha_tiro
		_solto(t)
		tiros.append(t)
		dirs.append(Vector3.ZERO)
		vidas.append(0.0)
	_som(motor, som_motor, -7.0, 5.0, modelo)
	motor.pitch_scale = randf_range(0.95, 1.05)
	motor.play()
	_som(som_aviso, load("res://fps/recursos/drone/aviso.wav"), 0.0, 9.0, modelo)
	_som(som_tiro, load("res://fps/recursos/drone/tiro.wav"), -2.0, 9.0, modelo)
	som_tiro.max_polyphony = 3


static func _recursos() -> void:
	Malha.montar()
	if mat_laser:
		return
	mat_laser = StandardMaterial3D.new()
	mat_laser.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat_laser.albedo_color = Color(1.0, 0.04, 0.03)
	malha_laser = BoxMesh.new()
	malha_laser.size = Vector3(0.014, 0.014, 1.0)
	malha_laser.material = mat_laser
	var mt := StandardMaterial3D.new()
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.albedo_color = Color(1.0, 0.42, 0.12) * 2.0
	malha_tiro = SphereMesh.new()
	malha_tiro.radius = 0.09
	malha_tiro.height = 0.18
	malha_tiro.radial_segments = 8
	malha_tiro.rings = 4
	malha_tiro.material = mt
	som_motor = load("res://fps/recursos/drone/motor.wav").duplicate()
	som_motor.loop_mode = AudioStreamWAV.LOOP_FORWARD
	som_motor.loop_end = int(som_motor.get_length() * som_motor.mix_rate)


func _solto(m: MeshInstance3D) -> void:
	m.top_level = true
	m.visible = false
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	add_child(m)


func _som(a: AudioStreamPlayer3D, s: AudioStream, db: float, tam: float, pai: Node) -> void:
	a.stream = s
	a.volume_db = db
	a.unit_size = tam
	a.max_distance = 60.0
	pai.add_child(a)


func configurar(onda: int, dif: int) -> void:
	health = 45.0 + 7.0 * onda + 17.5 * dif
	dano = 5.0 + 1.5 * dif + 0.4 * onda
	espera_tiro = maxf(3.0 - 0.5 * dif - 0.1 * onda, 1.6)
	vel_max = 4.0 + 0.5 * dif


func cacar(j: Node3D) -> void:
	jogador = j as Player
	lado = 1.0 if randf() < 0.5 else -1.0


func critico(p: Vector3) -> bool:
	return modelo.to_local(p).normalized().z > 0.86


func ferir(v: float) -> bool:
	if dead:
		return false
	health = maxf(health - v, 0.0)
	modelo.rotation.z += randf_range(-0.25, 0.25)
	if health > 0.0:
		return false
	_morrer()
	return true


func centro() -> Vector3:
	return global_position + Vector3.UP * ALTO


func olho() -> Vector3:
	return modelo.global_transform * Malha.OLHO


func _raio(de: Vector3, ate: Vector3, mascara := 1) -> Dictionary:
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(de, ate, mascara, [get_rid()]))


func _peito() -> Vector3:
	return jogador.global_position + Vector3.UP * jogador.capsula.height * 0.65


func _physics_process(dt: float) -> void:
	_projeteis(dt)
	if dead:
		_cair(dt)
		return
	if not is_instance_valid(jogador):
		return
	t_vista -= dt
	if t_vista <= 0.0:
		t_vista = 0.2
		# o drone e o seu cano precisam ver: nada de atirar pela quina
		visto = _raio(centro(), _peito()).is_empty() and _raio(olho(), _peito()).is_empty()
		if not visto and rota.is_valid():
			var c := _raio(centro(), centro() + Vector3.DOWN * 6.0)
			var pe: Vector3 = c.position if not c.is_empty() else global_position
			passo = rota.call(pe, jogador.global_position)
	t_cego = 0.0 if visto else t_cego + dt
	if t_cego > 25.0 or global_position.y < -40.0:
		t_cego = 0.0
		perdido.emit(self)
		return
	_voar(dt)
	_atacar(dt)


func _voar(dt: float) -> void:
	var ate := jogador.global_position - global_position
	var plano := Vector3(ate.x, 0, ate.z)
	var dist := plano.length()
	var frente := plano / maxf(dist, 0.01)
	var quer := Vector3.ZERO
	t_lado -= dt
	if t_lado <= 0.0:
		t_lado = randf_range(2.0, 4.0)
		if randf() < 0.4:
			lado = -lado
	var piso := jogador.global_position.y
	var altura := VOO
	if visto:
		var tangente := frente.cross(Vector3.UP) * lado
		if dist > LONGE - 0.5:
			quer = frente + tangente * 0.3
		elif dist < PERTO + 0.8:
			quer = -frente + tangente * 0.5
		else:
			quer = tangente * 0.6 + frente * (dist - 9.5) * 0.15
	else:
		var p := passo - global_position
		quer = Vector3(p.x, 0, p.z).normalized()
		# pela rota voa mais baixo, onde o caminho foi conferido
		piso = passo.y
		altura = 1.8
	if quer.length() > 0.01:
		quer = _desviar(quer.limit_length()) * vel_max
	if estado != Estado.VOA:
		quer *= 0.25
	var baixo := _raio(centro(), centro() + Vector3.DOWN * 4.0)
	if not baixo.is_empty():
		piso = maxf(piso, baixo.position.y) if visto else baixo.position.y
	var y := piso + altura + sin(Time.get_ticks_msec() * 0.003 + fase) * 0.15 - ALTO
	quer.y = clampf((y - global_position.y) * 2.5, -2.5, 2.5)
	if parado:
		quer = Vector3.ZERO
	if empurra != Vector3.ZERO:
		quer = empurra
	var antes := velocity
	velocity = velocity.move_toward(quer, 10.0 * dt)
	var acel := (velocity - antes) / maxf(dt, 0.001)
	move_and_slide()
	if is_on_wall():
		lado = -lado

	var olhar := plano if visto or velocity.length() < 0.5 else velocity
	rotation.y = lerp_angle(rotation.y, atan2(olhar.x, olhar.z), 1.0 - exp(-dt * 8.0))
	var v := velocity * global_basis
	var a := acel * global_basis
	var inclina := Vector2(v.z * 0.05 + a.z * 0.025, -v.x * 0.055 - a.x * 0.025)
	if estado != Estado.VOA:
		var d := alvo - centro()
		inclina.x = atan2(-d.y, Vector2(d.x, d.z).length())
	modelo.rotation.x = lerpf(modelo.rotation.x, clampf(inclina.x, -0.5, 0.5), 1.0 - exp(-dt * 7.0))
	modelo.rotation.z = lerpf(modelo.rotation.z, clampf(inclina.y, -0.4, 0.4), 1.0 - exp(-dt * 7.0))
	motor.pitch_scale = lerpf(motor.pitch_scale, 1.0 + velocity.length() * 0.05, 1.0 - exp(-dt * 4.0))


# parede ou fim do piso à frente: tenta ângulos cada vez maiores, primeiro pelo lado atual
func _desviar(dir: Vector3) -> Vector3:
	for ang: float in [0.0, 0.7, -0.7, 1.4, -1.4, 2.4]:
		var d := dir.rotated(Vector3.UP, ang * lado)
		var ponta := centro() + d.normalized() * 1.4
		var ombro := d.normalized().cross(Vector3.UP) * 0.5
		if _raio(centro() + ombro, ponta + ombro).is_empty() and _raio(centro() - ombro, ponta - ombro).is_empty() \
				and not _raio(ponta, ponta + Vector3.DOWN * 6.0).is_empty():
			if absf(ang) > 1.0:
				lado = -lado
			return d
	return Vector3.ZERO


func _atacar(dt: float) -> void:
	var d := jogador.global_position.distance_to(global_position)
	match estado:
		Estado.VOA:
			recarga -= dt if visto else 0.0
			if recarga <= 0.0 and visto and d < 16.0 and jogador.ativo and not parado:
				estado = Estado.MIRA
				t_estado = 0.0
				alvo = _peito()
				som_aviso.play()
		Estado.MIRA:
			t_estado += dt
			# acompanha, depois trava: é a hora de sair da linha
			if t_estado < TRAVA:
				alvo = _peito()
			laser.visible = t_estado < TRAVA or fmod(t_estado, 0.08) < 0.055
			_apontar_laser()
			if t_estado >= AVISO:
				estado = Estado.RAJADA
				t_estado = 0.0
				na_rajada = 0
		Estado.RAJADA:
			t_estado -= dt
			laser.visible = false
			if t_estado <= 0.0:
				_disparar(na_rajada)
				na_rajada += 1
				t_estado = 0.13
				if na_rajada >= 3:
					estado = Estado.VOA
					recarga = espera_tiro * randf_range(0.85, 1.15)


func _apontar_laser() -> void:
	var de := olho()
	var dir := (alvo - de).normalized()
	var c := _raio(de, de + dir * 40.0)
	# para antes da câmera para não tapar a visão
	var fim: float = de.distance_to(c.position) if not c.is_empty() else 40.0
	fim = minf(fim, maxf(de.distance_to(alvo) - 0.5, 0.5))
	laser.global_transform = Transform3D(Basis.looking_at(dir), de + dir * fim * 0.5).scaled_local(Vector3(1, 1, fim))


func _disparar(i: int) -> void:
	var de := olho()
	var t := tiros[i]
	dirs[i] = (alvo + Vector3(randf_range(-0.12, 0.12), randf_range(-0.12, 0.12), randf_range(-0.12, 0.12)) - de).normalized()
	vidas[i] = 2.0
	t.global_transform = Transform3D(Basis.looking_at(dirs[i]), de).scaled_local(Vector3(1, 1, 3.5))
	t.visible = true
	disparos += 1
	som_tiro.play()


func _projeteis(dt: float) -> void:
	for i in tiros.size():
		if vidas[i] <= 0.0:
			continue
		vidas[i] -= dt
		var t := tiros[i]
		var de := t.global_position
		var ate := de + dirs[i] * VEL_TIRO * dt
		var parede := _raio(de, ate)
		if not parede.is_empty():
			ate = parede.position
		if is_instance_valid(jogador) and jogador.ativo:
			var pe := jogador.global_position
			var par := Geometry3D.get_closest_points_between_segments(de, ate, pe + Vector3.UP * 0.35, pe + Vector3.UP * (jogador.capsula.height - 0.25))
			if par[0].distance_to(par[1]) < 0.42:
				jogador.ferir(dano, de - dirs[i] * 6.0)
				vidas[i] = 0.0
		t.global_position = ate
		if not parede.is_empty():
			jogador.faisca(ate, parede.normal)
			vidas[i] = 0.0
		if vidas[i] <= 0.0:
			t.visible = false


func _morrer() -> void:
	dead = true
	forma.set_deferred("disabled", true)
	collision_layer = 0
	collision_mask = 0
	estado = Estado.VOA
	laser.visible = false
	som_aviso.stop()
	velocity = Vector3(velocity.x * 0.5, 1.2, velocity.z * 0.5)
	fumaca = _particulas(16, 0.9, 0.16, Color(0.09, 0.09, 0.1, 0.7))
	fumaca.local_coords = false
	fumaca.gravity = Vector3(0, 1.2, 0)
	fumaca.initial_velocity_max = 0.6
	fumaca.spread = 180.0
	modelo.add_child(fumaca)


func _particulas(n: int, dura: float, raio: float, cor: Color) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	var m := SphereMesh.new()
	m.radius = raio
	m.height = raio * 2.0
	m.radial_segments = 6
	m.rings = 3
	var mt := StandardMaterial3D.new()
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mt.albedo_color = cor
	m.material = mt
	p.mesh = m
	p.amount = n
	p.lifetime = dura
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.3
	return p


func _cair(dt: float) -> void:
	t_morto += dt
	if caiu:
		if t_morto > 3.0 and vidas.max() <= 0.0:
			queue_free()
		return
	velocity.y -= 9.0 * dt
	var de := centro()
	var ate := de + velocity * dt
	var lateral := _raio(de, de + Vector3(velocity.x, 0, velocity.z).normalized() * 0.5)
	if not lateral.is_empty():
		velocity.x = 0.0
		velocity.z = 0.0
		ate = de + velocity * dt
	var chao := _raio(de, ate + Vector3.DOWN * 0.3) if velocity.y < 0.0 else {}
	global_position = ate - Vector3.UP * ALTO
	modelo.rotate_y(dt * (6.0 + t_morto * 12.0))
	modelo.rotation.z = lerpf(modelo.rotation.z, 0.7, dt * 3.0)
	motor.pitch_scale = maxf(1.4 - t_morto * 0.7, 0.5)
	if not chao.is_empty() or t_morto > 4.0:
		_explodir(chao.position if not chao.is_empty() else de)


func _explodir(p: Vector3) -> void:
	caiu = true
	t_morto = 0.0
	global_position = p
	modelo.visible = false
	fumaca.emitting = false
	# a fumaça já solta continua visível depois que o modelo some
	fumaca.reparent(self)
	motor.stop()
	var ex: Node3D = IMPACTO.instantiate()
	get_parent().add_child(ex)
	ex.global_position = p + Vector3.UP * 0.4
	ex.scale = Vector3.ONE * 1.6
	cacos = _particulas(14, 0.9, 0.05, Color(1.0, 0.45, 0.1))
	cacos.one_shot = true
	cacos.explosiveness = 1.0
	cacos.direction = Vector3.UP
	cacos.spread = 70.0
	cacos.initial_velocity_min = 2.0
	cacos.initial_velocity_max = 6.0
	add_child(cacos)
	cacos.position.y = 0.2
	var som := AudioStreamPlayer3D.new()
	_som(som, load(EXPLOSAO), -3.0, 10.0, self)
	som.play()
	exploded.emit()

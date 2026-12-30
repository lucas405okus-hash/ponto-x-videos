class_name Player
extends CharacterBody3D
# Jogador em primeira pessoa: movimento, câmera, armas e granada.
signal morreu
signal acertou(critico: bool, matou: bool, dano: float, ponto: Vector3)
signal ferido(direcao: float)
signal aviso(texto: String)
signal disparou(arma: String, origem: Vector3, fim: Vector3)
signal recarregou(arma: String)
signal trocou(arma: String)
signal explodiu(ponto: Vector3)
signal bateu(ponto: Vector3, normal: Vector3, alvo: Object)

const BRACOS: PackedScene = preload("res://fps/recursos/fps_demo_arms.glb")
const CLARAO: Texture2D = preload("res://fps/recursos/muzzle_flash_fps_1.png")
const FURO: Texture2D = preload("res://fps/recursos/decal_bullethole_1.png")
const EXPLOSAO: PackedScene = preload("res://enemies/red_robot/laser/impact_effect/impact_effect.tscn")

var vida := 100.0
var colete := 50.0
var arma := "fuzil"
var municao := {}
var reservas := {}
var granadas := 3
var kits := 2
var curando := 0.0
var tiros := 0
var acertos := 0

var mover := Vector2.ZERO
var atirando := false
var mirando := false
var agachado := false
var correndo := false
var pulo := 0.0
var ativo := true

var giro := 0.0
var inclina := 0.0
var recuo := Vector2.ZERO
var espera := 0.0
var recarga := 0.0
var trocando := 0.0
var sem_dano := 0.0
var espalha := 0.0
var foi_solto := true
var passo_t := 0.0
var bal := 0.0
var queda := 0.0
var tremor := 0.0
var mola := 0.0
var inercia := Vector2.ZERO
var mira_t := 0.0
var altura := 1.65

var cabeca := Node3D.new()
var camera := Camera3D.new()
var suporte := Node3D.new()
var bracos: Node3D
var anim: AnimationPlayer
var clarao := Node3D.new()
var luz_tiro := OmniLight3D.new()
var forma := CollisionShape3D.new()
var capsula := CapsuleShape3D.new()
var materiais: Array[ShaderMaterial] = []
var sons := {}
var furos: Array[MeshInstance3D] = []
var furo_i := 0
var tracos: Array[MeshInstance3D] = []
var traco_i := 0
var faiscas: Array[CPUParticles3D] = []
var faisca_i := 0

func _ready() -> void:
	collision_layer = 6
	collision_mask = 7
	floor_snap_length = 0.45
	floor_max_angle = deg_to_rad(50)
	capsula.radius = 0.35
	capsula.height = 1.8
	forma.shape = capsula
	forma.position.y = 0.95
	add_child(forma)
	add_child(cabeca)
	cabeca.position.y = altura
	cabeca.add_child(camera)
	camera.fov = 74
	camera.near = 0.04
	camera.far = 260
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	camera.add_child(suporte)
	bracos = BRACOS.instantiate()
	suporte.add_child(bracos)
	anim = bracos.find_child("AnimationPlayer", true, false)
	var mb := material_arma(false)
	mb.set_shader_parameter("corte", 0.4)
	var mm := material_arma(true)
	mm.set_shader_parameter("corte", 0.4)
	for m: MeshInstance3D in bracos.find_children("*", "MeshInstance3D", true, false):
		m.layers = 2
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.extra_cull_margin = 4.0
		if m.name.begins_with("fps_arms"):
			m.material_override = mb
		else:
			m.material_override = mm
			m.mesh = malha_hd(m.name, m.mesh)
	# luzes só da arma, para ela não sumir nos cantos escuros
	for l: Array in [[Vector3(-0.6, 0.5, 0.3), Color(1.0, 0.72, 0.45), 0.55], [Vector3(0.9, 0.35, -0.7), Color(0.45, 0.85, 1.0), 0.45]]:
		var o := OmniLight3D.new()
		o.position = l[0]
		o.light_color = l[1]
		o.light_energy = l[2]
		o.omni_range = 2.6
		o.light_cull_mask = 2
		o.light_bake_mode = Light3D.BAKE_DISABLED
		camera.add_child(o)
	var mf := StandardMaterial3D.new()
	mf.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mf.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mf.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mf.albedo_texture = CLARAO
	mf.albedo_color = Color(1.0, 0.75, 0.4) * 1.6
	mf.cull_mode = BaseMaterial3D.CULL_DISABLED
	for r in 3:
		var q := MeshInstance3D.new()
		var qm := QuadMesh.new()
		qm.size = Vector2(0.42, 0.42)
		q.mesh = qm
		q.material_override = mf
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if r > 0:
			q.rotation = Vector3(0, PI / 2, 0) if r == 1 else Vector3(PI / 2, 0, 0)
		clarao.add_child(q)
	luz_tiro.light_color = Color(1.0, 0.68, 0.35)
	luz_tiro.light_energy = 3.0
	luz_tiro.omni_range = 9.0
	clarao.add_child(luz_tiro)
	clarao.visible = false
	bracos.add_child(clarao)
	for s: Array in [["tiro", ""], ["recarga", "res://fps/recursos/reload.wav"], ["vazio", "res://fps/recursos/no_bullets.wav"], ["passo", "res://player/audio/step.wav"], ["pulo", "res://player/audio/jump.wav"], ["cai", "res://player/audio/land.wav"], ["troca", "res://fps/recursos/change_weapon.wav"], ["bum", "res://enemies/red_robot/audio/explosion.wav"]]:
		var a := AudioStreamPlayer.new()
		if s[1] != "":
			a.stream = load(s[1])
		a.max_polyphony = 6
		a.volume_db = {"passo": -14.0, "pulo": -12.0, "cai": -10.0, "tiro": -5.0}.get(s[0], -6.0)
		add_child(a)
		sons[s[0]] = a
	for k: String in Dados.ARMAS:
		municao[k] = Dados.ARMAS[k].pente
		reservas[k] = Dados.ARMAS[k].reserva

static func material_arma(metal: bool) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://fps/arma.gdshader")
	m.set_shader_parameter("paleta", preload("res://fps/recursos/fps_demo_texture.png"))
	var base := "metal" if metal else "tecido"
	m.set_shader_parameter("ruido", textura(base + "_rough.jpg", ruido(false)))
	m.set_shader_parameter("relevo", textura(base + "_nor.jpg", ruido(true)))
	if not metal:
		m.set_shader_parameter("metal", 0.0)
		m.set_shader_parameter("aspereza", 0.88)
		m.set_shader_parameter("escala", 9.0)
		m.set_shader_parameter("gasto", 0.0)
		m.set_shader_parameter("brilho", 0.8)
	return m

# malhas com cantos arredondados, feitas no Blender (se existirem)
static var _hd: Node
static func malha_hd(nome: String, original: Mesh) -> Mesh:
	if _hd == null:
		if not ResourceLoader.exists("res://fps/recursos/armas_hd.glb"):
			return original
		_hd = load("res://fps/recursos/armas_hd.glb").instantiate()
	var n := _hd.find_child(nome, true, false)
	return (n as MeshInstance3D).mesh if n is MeshInstance3D else original

static func textura(nome: String, reserva: Texture2D) -> Texture2D:
	var arq := "res://fps/recursos/" + nome
	return load(arq) if ResourceLoader.exists(arq) else reserva

static var _ruidos := {}
static func ruido(normal: bool) -> NoiseTexture2D:
	if _ruidos.has(normal):
		return _ruidos[normal]
	var n := FastNoiseLite.new()
	n.frequency = 0.03
	n.fractal_octaves = 5
	var t := NoiseTexture2D.new()
	t.width = 256
	t.height = 256
	t.seamless = true
	t.generate_mipmaps = true
	t.as_normal_map = normal
	t.bump_strength = 3.0
	t.noise = n
	_ruidos[normal] = t
	return t

# prepara tudo o que é reaproveitado (object pooling): furos, rastros e faíscas
func preparar(mundo: Node) -> void:
	var mf := StandardMaterial3D.new()
	mf.albedo_texture = FURO
	mf.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mf.roughness = 0.9
	mf.render_priority = 1
	var mt := StandardMaterial3D.new()
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mt.albedo_color = Color(1.0, 0.72, 0.35) * 1.5
	var ms := StandardMaterial3D.new()
	ms.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ms.albedo_color = Color(1.0, 0.78, 0.4) * 2.0
	for i in 30:
		var f := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(0.14, 0.14)
		f.mesh = q
		f.material_override = mf
		f.visible = false
		mundo.add_child(f)
		furos.append(f)
	for i in 8:
		var t := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(0.018, 0.018, 1)
		t.mesh = b
		t.material_override = mt
		t.visible = false
		t.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		mundo.add_child(t)
		tracos.append(t)
	for i in 10:
		var p := CPUParticles3D.new()
		var e := BoxMesh.new()
		e.size = Vector3(0.012, 0.05, 0.012)
		p.mesh = e
		p.material_override = ms
		p.particle_flag_align_y = true
		p.amount = 12
		p.lifetime = 0.4
		p.one_shot = true
		p.explosiveness = 1.0
		p.emitting = false
		p.spread = 55.0
		p.direction = Vector3(0, 0, 1)
		p.initial_velocity_min = 2.0
		p.initial_velocity_max = 7.0
		mundo.add_child(p)
		faiscas.append(p)
	equipar(arma, true)

func equipar(k: String, ja := false) -> void:
	arma = k
	recarga = 0.0
	mirando = false
	trocando = 0.0 if ja else 0.45
	var a: Dictionary = Dados.ARMAS[k]
	for m: MeshInstance3D in bracos.find_children("*", "MeshInstance3D", true, false):
		m.visible = m.name.begins_with("fps_arms") or m.name == a.no or m.name == a.no + "_ammo"
	anim.play(a.anim + "_fire")
	anim.seek(anim.current_animation_length, true)
	anim.pause()
	var malha: MeshInstance3D = bracos.find_child(a.no, true, false)
	var ponta := bracos.global_transform.affine_inverse() * malha.global_transform * malha.get_aabb()
	clarao.position = Vector3(ponta.get_center().x, ponta.end.y - ponta.size.y * 0.38, ponta.position.z - 0.06)
	sons.tiro.stream = load(a.som)
	if not ja:
		sons.troca.play()
		trocou.emit(k)

func alternar() -> void:
	if trocando <= 0.0 and ativo:
		equipar("pistola" if arma != "pistola" else String(Dados.d.primaria))

func olhar(v: Vector2) -> void:
	var k := 0.0042 * float(Dados.d.sens) * camera.fov / 74.0
	giro -= v.x * k
	inclina = clampf(inclina - v.y * k, -1.45, 1.45)
	inercia += v * 0.0006

func recarregar() -> void:
	var a: Dictionary = Dados.ARMAS[arma]
	if recarga > 0.0 or trocando > 0.0 or municao[arma] >= a.pente or reservas[arma] <= 0:
		return
	recarga = Dados.tempo_troca(arma)
	mirando = false
	anim.play(a.anim + "_reload", 0.1, anim.get_animation(a.anim + "_reload").length / recarga)
	sons.recarga.play()
	recarregou.emit(arma)

func curar() -> void:
	if kits > 0 and vida < 100.0 and curando <= 0.0 and ativo:
		kits -= 1
		curando = 1.6
		aviso.emit("Aplicando kit médico")

func ferir(v: float, origem: Vector3) -> void:
	if not ativo:
		return
	sem_dano = 0.0
	var absorve := minf(colete, v * 0.6)
	colete -= absorve
	vida -= v - absorve
	tremor = minf(tremor + 0.6, 1.0)
	var loc := camera.global_transform.affine_inverse() * origem
	ferido.emit(atan2(loc.x, -loc.z))
	Input.vibrate_handheld(120)
	if vida <= 0.0:
		vida = 0.0
		ativo = false
		atirando = false
		mirando = false
		morreu.emit()

func jogar_granada() -> void:
	if granadas <= 0 or not ativo:
		return
	granadas -= 1
	var g := RigidBody3D.new()
	g.collision_layer = 0
	g.collision_mask = 1
	g.mass = 0.4
	var c := CollisionShape3D.new()
	var e := SphereShape3D.new()
	e.radius = 0.07
	c.shape = e
	g.add_child(c)
	var m := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 0.07
	s.height = 0.17
	m.mesh = s
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.12, 0.14, 0.12)
	mt.metallic = 0.7
	mt.roughness = 0.4
	mt.emission_enabled = true
	mt.emission = Color(1, 0.25, 0.05)
	mt.emission_energy_multiplier = 0.6
	m.material_override = mt
	g.add_child(m)
	get_parent().add_child(g)
	g.global_position = camera.global_position - camera.global_basis.z * 0.6
	g.linear_velocity = -camera.global_basis.z * 15.0 + Vector3.UP * 3.0 + velocity * 0.5
	await get_tree().create_timer(1.7).timeout
	if not is_instance_valid(g):
		return
	var p := g.global_position
	g.queue_free()
	var ex: Node3D = EXPLOSAO.instantiate()
	get_parent().add_child(ex)
	ex.global_position = p
	ex.scale = Vector3.ONE * 2.6
	sons.bum.play()
	explodiu.emit(p)
	tremor = clampf(1.4 - p.distance_to(global_position) * 0.06, tremor, 1.0)
	for r in get_tree().get_nodes_in_group("robos"):
		var dist: float = p.distance_to(r.global_position + Vector3.UP)
		if dist < 8.0 and not r.dead:
			var v := 190.0 * (1.0 - dist / 9.0)
			var matou: bool = r.ferir(v)
			acertou.emit(false, matou, v, r.global_position + Vector3.UP * 1.4)
	var meu := p.distance_to(global_position)
	if meu < 5.0:
		ferir(55.0 * (1.0 - meu / 6.0), p)

func atirar() -> void:
	var a: Dictionary = Dados.ARMAS[arma]
	if municao[arma] <= 0:
		if reservas[arma] > 0:
			recarregar()
		else:
			sons.vazio.play()
			espera = 0.4
			aviso.emit("Sem munição: troque de arma")
		return
	municao[arma] -= 1
	tiros += 1
	espera = a.cad
	curando = 0.0
	anim.play(a.anim + "_fire")
	anim.seek(0.0)
	sons.tiro.pitch_scale = float(a.tom) * randf_range(0.96, 1.04)
	sons.tiro.play()
	clarao.visible = true
	clarao.rotation.z = randf() * TAU
	clarao.scale = Vector3.ONE * randf_range(0.7, 1.15) * (0.55 if mirando else 1.0)
	var abre: float = lerpf(a.abre, a.abre_mira, mira_t) * (1.0 + espalha) * (1.5 if velocity.length() > 2.0 else 1.0) * (0.7 if agachado else 1.0)
	espalha = minf(espalha + 0.12, 1.2)
	var origem := camera.global_position
	var contou := false
	for i in int(a.projeteis):
		var ang := randf() * TAU
		var r := deg_to_rad(abre) * sqrt(randf())
		var dir := (-camera.global_basis.z + camera.global_basis.x * cos(ang) * r + camera.global_basis.y * sin(ang) * r).normalized()
		var q := PhysicsRayQueryParameters3D.create(origem, origem + dir * 200.0, 3, [get_rid()])
		var c := get_world_3d().direct_space_state.intersect_ray(q)
		var fim: Vector3 = origem + dir * 90.0
		if not c.is_empty():
			fim = c.position
			faisca(fim, c.normal)
			if c.collider.is_in_group("robos"):
				var robo: Node3D = c.collider
				var critico: bool = robo.critico(fim)
				var v: float = Dados.dano(arma) * (2.0 if critico else 1.0) * clampf(1.15 - origem.distance_to(fim) * 0.006, 0.6, 1.0)
				var matou: bool = robo.ferir(v)
				if not contou:
					contou = true
					acertos += 1
				acertou.emit(critico, matou, v, fim)
			elif c.collider is StaticBody3D:
				furo(fim, c.normal)
		if not c.is_empty():
			bateu.emit(fim, c.normal, c.collider)
		if i < 3:
			traco(clarao.global_position, fim)
		if i == 0:
			disparou.emit(arma, origem, fim)
	var co := Dados.coice(arma) * (0.7 if mirando else 1.0) * (0.75 if agachado else 1.0)
	recuo += Vector2(randf_range(-0.35, 0.35), 1.0) * co * 0.011
	mola = minf(mola + 0.5 * co, 1.6)
	tremor = maxf(tremor, 0.10 * co)
	Input.vibrate_handheld(18)

func furo(p: Vector3, n: Vector3) -> void:
	var f := furos[furo_i]
	furo_i = (furo_i + 1) % furos.size()
	f.visible = true
	f.global_position = p + n * 0.012
	f.look_at(p - n, Vector3.UP if absf(n.y) < 0.95 else Vector3.RIGHT)
	f.rotate_object_local(Vector3.FORWARD, randf() * TAU)
	f.reset_physics_interpolation()

func faisca(p: Vector3, n: Vector3) -> void:
	var s := faiscas[faisca_i]
	faisca_i = (faisca_i + 1) % faiscas.size()
	s.global_position = p
	s.look_at(p - n, Vector3.UP if absf(n.y) < 0.95 else Vector3.RIGHT)
	s.reset_physics_interpolation()
	s.restart()

func traco(a: Vector3, b: Vector3) -> void:
	var dist := a.distance_to(b)
	if dist < 3.0:
		return
	var t := tracos[traco_i]
	traco_i = (traco_i + 1) % tracos.size()
	var dir := (b - a) / dist
	var l := minf(7.0, dist * 0.5)
	t.visible = true
	t.global_position = a + dir * l * 0.5
	t.look_at(b, Vector3.UP if absf(dir.y) < 0.95 else Vector3.RIGHT)
	t.scale = Vector3(1, 1, l)
	var tw := create_tween()
	tw.tween_property(t, "global_position", b - dir * l * 0.5, dist / 320.0)
	tw.tween_callback(t.hide)

func _physics_process(dt: float) -> void:
	var dir := Vector2.ZERO
	if ativo:
		dir = (mover + Input.get_vector("esq", "dir", "frente", "tras")).limit_length()
	correndo = dir.y < -0.6 and dir.length() > 0.9 and not mirando and not agachado and not atirando and recarga <= 0.0
	var vel := 2.4 if agachado else (3.0 if mirando else (7.2 if correndo else 4.8))
	var base := Basis(Vector3.UP, giro)
	var quer := base * Vector3(dir.x, 0, dir.y) * vel
	var k := 1.0 - exp(-dt * (12.0 if is_on_floor() else 2.5))
	velocity.x = lerpf(velocity.x, quer.x, k)
	velocity.z = lerpf(velocity.z, quer.z, k)
	pulo -= dt
	if is_on_floor():
		if queda < -6.0:
			sons.cai.play()
			mola += 0.8
		if pulo > 0.0 and ativo:
			velocity.y = 5.2
			pulo = 0.0
			agachado = false
			sons.pulo.play()
	else:
		velocity.y -= 13.0 * dt
	queda = velocity.y
	var h := 1.2 if agachado else 1.8
	if absf(capsula.height - h) > 0.01:
		if h < capsula.height or not test_move(global_transform, Vector3.UP * 0.6):
			capsula.height = h
			forma.position.y = h * 0.5 + 0.05
		else:
			agachado = true
	move_and_slide()
	# sobe degraus baixos
	if is_on_floor() and is_on_wall() and quer.length() > 1.0:
		var frente := quer.normalized() * 0.3
		var alto := global_transform.translated(Vector3.UP * 0.42)
		if not test_move(global_transform, Vector3.UP * 0.42) and not test_move(alto, frente):
			global_position += Vector3.UP * 0.2 + frente * 0.12
	var plano := Vector2(velocity.x, velocity.z).length()
	if is_on_floor() and plano > 1.5:
		passo_t -= dt * plano
		if passo_t <= 0.0:
			passo_t = 2.5 if correndo else 2.0
			sons.passo.pitch_scale = randf_range(0.9, 1.1)
			sons.passo.play()
	if global_position.y < -35.0 and ativo:
		ferir(999.0, global_position)

func _process(dt: float) -> void:
	var a: Dictionary = Dados.ARMAS[arma]
	espera -= dt
	trocando = maxf(trocando - dt, 0.0)
	sem_dano += dt
	if clarao.visible and espera < float(a.cad) - 0.045:
		clarao.visible = false
	if curando > 0.0:
		curando -= dt
		if curando <= 0.0 and ativo:
			vida = minf(vida + 55.0, 100.0)
			aviso.emit("+55 de vida")
	if ativo and sem_dano > 6.0 and vida < 40.0:
		vida = minf(vida + 6.0 * dt, 40.0)
	if recarga > 0.0:
		recarga -= dt
		if recarga <= 0.0:
			var n: int = mini(int(a.pente) - int(municao[arma]), int(reservas[arma]))
			municao[arma] += n
			reservas[arma] -= n
	if atirando and ativo and espera <= 0.0 and recarga <= 0.0 and trocando <= 0.0 and (a.auto or foi_solto):
		foi_solto = false
		atirar()
	if not atirando:
		foi_solto = true
		espalha = maxf(espalha - dt * 3.0, 0.0)
	# câmera
	var sobe := recuo * (1.0 - exp(-dt * 22.0))
	recuo -= sobe
	giro += sobe.x
	inclina = clampf(inclina + sobe.y, -1.45, 1.45)
	mira_t = move_toward(mira_t, 1.0 if mirando else 0.0, dt * 5.5)
	var m := smoothstep(0.0, 1.0, mira_t)
	altura = lerpf(altura, (1.1 if agachado else 1.65) if ativo else 0.35, 1.0 - exp(-dt * 10.0))
	var plano := Vector2(velocity.x, velocity.z).length()
	bal += dt * plano * 1.35
	var forca := minf(plano / 5.0, 1.4) * (1.0 if is_on_floor() else 0.1)
	tremor = maxf(tremor - dt * 2.2, 0.0)
	mola = lerpf(mola, 0.0, 1.0 - exp(-dt * 11.0))
	inercia = inercia.lerp(Vector2.ZERO, 1.0 - exp(-dt * 9.0)).limit_length(0.09)
	cabeca.position.y = altura
	cabeca.rotation = Vector3(0, giro, 0)
	camera.position = Vector3(cos(bal) * 0.012, -absf(sin(bal)) * 0.028, 0) * forca * (1.0 - m * 0.8)
	var t2 := tremor * tremor
	camera.rotation = Vector3(inclina + randf_range(-1, 1) * t2 * 0.025, randf_range(-1, 1) * t2 * 0.02, (0.0 if ativo else 0.5) - inercia.x * 0.12)
	var zoom: float = lerpf(74.0, a.zoom, m) + (5.0 if correndo else 0.0)
	camera.fov = lerpf(camera.fov, zoom, 1.0 - exp(-dt * 14.0))
	# arma na mão: balanço, inércia, coice, corrida e troca
	var p: Vector3 = (a.pos as Vector3).lerp(a.mira, m)
	p += Vector3(cos(bal) * 0.014, -absf(sin(bal)) * 0.012, 0) * forca * (1.0 - m * 0.9)
	p += Vector3(-inercia.x, inercia.y, 0) * (1.0 - m * 0.7)
	p.y += sin(Time.get_ticks_msec() * 0.0016) * 0.0025
	p.z += mola * 0.045
	p.y -= sin(clampf(trocando / 0.45, 0, 1) * PI) * 0.35
	var r := Vector3(mola * 0.035 - inercia.y * 0.6, -inercia.x * 0.9, inercia.x * 0.8)
	if correndo:
		p += Vector3(-0.04, -0.07, 0.03)
		r += Vector3(-0.18, 0.42, 0.1)
	if curando > 0.0:
		p.y -= 0.22
		r.x -= 0.4
	var suave := 1.0 - exp(-dt * 16.0)
	suporte.position = suporte.position.lerp(p, suave)
	suporte.rotation = suporte.rotation.lerp(r, suave)
	suporte.visible = ativo and not (arma == "precisao" and mira_t > 0.9)

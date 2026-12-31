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
signal golpeou(acertou_algo: bool)
signal deslizou
signal escalou(altura_beirada: float)
signal caiu(dano: float)

const BRACOS: PackedScene = preload("res://fps/recursos/armas/armas.glb")
const CLARAO: Texture2D = preload("res://fps/recursos/muzzle_flash_fps_1.png")
const FURO: Texture2D = preload("res://fps/recursos/decal_bullethole_1.png")
const EXPLOSAO: PackedScene = preload("res://enemies/red_robot/laser/impact_effect/impact_effect.tscn")

# sensação: movimento
const VEL_ANDAR := 4.8
const VEL_CORRER := 7.2
const VEL_MIRAR := 3.0
const VEL_AGACHADO := 2.4
const ACEL := 32.0
const FREIO := 26.0
const ACEL_AR := 9.0
const GRAVIDADE := 13.0
const PULO_VEL := 5.2
const COIOTE := 0.12
const DESLIZE_TEMPO := 0.8
const DESLIZE_ESPERA := 1.0
const DESLIZE_INICIO := 9.5
const DESLIZE_FIM := 4.0
const DESLIZE_MINIMO := 5.5
const DEGRAU := 0.45
const BEIRADA_MAX := 1.3
const FOLGA_QUINA := 0.36  # quanto de uma quina o jogador contorna sozinho
const PE := 0.05  # a sola fica um pouco acima da origem
const QUEDA_SEGURA := 11.0
const QUEDA_DANO := 9.0
# sensação: armas
const TEMPO_TROCA := 0.45
const RECARGA_TATICA := 0.75
const COM_CAMARA := ["fuzil", "metralhadora", "precisao"]
const CARTUCHO := 0.28  # fração do tempo de recarga da escopeta gasta em cada cartucho
const CARTUCHO_INICIO := 0.25
const GOLPE_ALCANCE := 2.0
const GOLPE_DANO := 80.0
const GOLPE_ESPERA := 0.9
const GRANADA_FORCA := 15.0
const GRANADA_PAVIO := 1.7
# recuo dos primeiros tiros (lado, subida); depois as automáticas varrem para os lados
const RECUO := {
	"fuzil": [Vector2(0, 1.0), Vector2(0.05, 1.15), Vector2(0.1, 1.25), Vector2(0.18, 1.25), Vector2(0.12, 1.1), Vector2(-0.1, 1.0), Vector2(-0.25, 0.9)],
	"metralhadora": [Vector2(0, 0.9), Vector2(-0.08, 1.0), Vector2(-0.14, 1.1), Vector2(-0.1, 1.15), Vector2(0.05, 1.1), Vector2(0.15, 1.0), Vector2(0.2, 0.9), Vector2(0.25, 0.8)],
	"pistola": [Vector2(0.12, 1.0)],
	"escopeta": [Vector2(0, 1.0)],
	"precisao": [Vector2(0.08, 1.0)],
}
const ABRE_TIRO := {"pistola": 0.22, "fuzil": 0.11, "metralhadora": 0.07, "escopeta": 0.15, "precisao": 0.6}
const RECUPERA := 0.65
# sensação: ajuda de mira (só toque e controle)
const AJUDA_ALCANCE := 40.0
const AJUDA_RAIO := 0.7
const AJUDA_ATRITO := 0.6
const AJUDA_CONE := 7.0
const AJUDA_FRACAO := 0.6
const AJUDA_MAXIMO := 4.0
const AJUDA_TEMPO := 0.18
# mira que gruda: atirando, prende no peito; arrastar para cima sobe para a cabeça; arrastar de lado solta
const GRUDE_CONE := 9.0
const GRUDE_SOLTA := 18.0
const GRUDE_FORCA := 13.0
const GRUDE_PUXA := 105.0  # pixels de arrasto do peito à cabeça
const GRUDE_FUGA := 130.0

var vida := 100.0
var colete := 50.0
var arma := "fuzil"
var primaria := ""  # vazio: a do lobby; os modos com loja trocam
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

var deslizando := false
var escalando := false
var mirando_granada := false
var ajuda_forcada := false  # testes: liga a ajuda de mira sem tela de toque
var mira_alvo: Node3D  # inimigo visível sob a mira (só com a ajuda ligada)
var grude: Node3D  # inimigo em que a mira está presa
var puxa := 0.0  # 0 no peito, 1 na cabeça
var _fuga := 0.0
var _grude_espera := 0.0
var coiote := 0.0
var desliza_t := 0.0
var desliza_espera := 0.0
var golpe_espera := 0.0
var golpe_t := 0.0
var serie := 0
var desde_tiro := 9.0
var acumulado := Vector2.ZERO
var _desliza_dir := Vector3.ZERO
var _agachado_antes := false
var _mirando_antes := false
var _no_ar := false
var _chao_y := 0.0
var _topo_y := 0.0
var _preso_t := 0.0
var _esc_t := 0.0
var _esc_dur := 0.3
var _esc_de := Vector3.ZERO
var _esc_ate := Vector3.ZERO
var _tiro_pendente := false
var _corr := Vector2.ZERO
var _corr_t := 0.0
var _passo_f := 0.0
var _lado := 0.0
var _pouso := 0.0
var _pouso_v := 0.0
var _suave_y := 0.0
var _morte_t := 0.0
var _morte_h := 1.65
var _morte_lado := 1.0
var _arco: MultiMeshInstance3D
var _alvo_arco: MeshInstance3D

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
	var peles := {}
	for m: MeshInstance3D in bracos.find_children("*", "MeshInstance3D", true, false):
		m.layers = 2
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.extra_cull_margin = 4.0
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED  # a luz assada do cenário pintava o metal de laranja
		var de := "bracos" if m.name.begins_with("fps_arms") else str(m.name).trim_suffix("_ammo")
		if not peles.has(de):
			peles[de] = material_arma(de != "bracos", de)
			peles[de].set_shader_parameter("corte", 0.4)
		m.material_override = peles[de]
	# luzes só da arma, para ela não sumir nos cantos escuros
	for l: Array in [[Vector3(-0.6, 0.5, 0.3), Color(1.0, 0.88, 0.74), 0.4], [Vector3(0.9, 0.35, -0.7), Color(0.45, 0.85, 1.0), 0.4]]:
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

const PELES := {
	"bracos": ["res://fps/recursos/armas/bracos_cor.jpg", "res://fps/recursos/armas/bracos_normal.png", "res://fps/recursos/armas/bracos_orm.jpg"],
	"pistol": ["res://fps/recursos/armas/pistol_cor.jpg", "res://fps/recursos/armas/pistol_normal.png", "res://fps/recursos/armas/pistol_orm.jpg"],
	"assualt": ["res://fps/recursos/armas/assualt_cor.jpg", "res://fps/recursos/armas/assualt_normal.png", "res://fps/recursos/armas/assualt_orm.jpg"],
	"lmg": ["res://fps/recursos/armas/lmg_cor.jpg", "res://fps/recursos/armas/lmg_normal.png", "res://fps/recursos/armas/lmg_orm.jpg"],
	"shotgun": ["res://fps/recursos/armas/shotgun_cor.jpg", "res://fps/recursos/armas/shotgun_normal.png", "res://fps/recursos/armas/shotgun_orm.jpg"],
	"rifle": ["res://fps/recursos/armas/rifle_cor.jpg", "res://fps/recursos/armas/rifle_normal.png", "res://fps/recursos/armas/rifle_orm.jpg"],
}
static func material_arma(metal: bool, nome := "assualt") -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://fps/arma.gdshader")
	for i in 3:
		m.set_shader_parameter(["cor", "normal", "orm"][i], load(PELES[nome][i]))
	m.set_shader_parameter("brilho", 0.62)
	m.set_shader_parameter("detalhe", textura(("metal" if metal else "tecido") + "_nor.jpg", ruido(true)))
	if not metal:
		m.set_shader_parameter("escala", 9.0)
		m.set_shader_parameter("fino", 0.45)
	return m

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
	trocando = 0.0 if ja else TEMPO_TROCA
	espera = 0.0
	serie = 0
	espalha = 0.0
	_tiro_pendente = false
	sons.recarga.stop()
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
		var outra := "pistola" if arma != "pistola" else (primaria if primaria != "" else String(Dados.d.primaria))
		if outra != arma:
			equipar(outra)

func olhar(v: Vector2) -> void:
	var k := 0.0042 * float(Dados.d.sens) * camera.fov / 74.0
	k *= lerpf(1.0, float(Dados.extra("jogador", "sens_mira", 0.8)), mira_t)
	if is_instance_valid(grude):
		puxa = clampf(puxa - v.y / GRUDE_PUXA, 0.0, 1.0)
		_fuga += v.x
		if absf(_fuga) < GRUDE_FUGA:
			giro -= v.x * k * 0.15
			return
		_soltar_grude(0.45)
	if is_instance_valid(mira_alvo) and ajuda_ligada():
		k *= AJUDA_ATRITO
	var d := -v * k
	giro += d.x
	inclina = clampf(inclina + d.y, -1.45, 1.45)
	# o que o jogador já compensou na mão não volta sozinho
	if d.x * acumulado.x < 0.0:
		acumulado.x = move_toward(acumulado.x, 0.0, absf(d.x))
	if d.y * acumulado.y < 0.0:
		acumulado.y = move_toward(acumulado.y, 0.0, absf(d.y))
	inercia += v * 0.0006

func tempo_recarga(k: String) -> float:
	if k == "escopeta":
		return Dados.tempo_troca(k) * (CARTUCHO_INICIO + CARTUCHO * mini(int(Dados.ARMAS[k].pente) - int(municao[k]), int(reservas[k])))
	return Dados.tempo_troca(k) * (RECARGA_TATICA if k in COM_CAMARA and int(municao[k]) > 0 else 1.0)

func recarregar() -> void:
	var a: Dictionary = Dados.ARMAS[arma]
	if not ativo or escalando or recarga > 0.0 or trocando > 0.0 or municao[arma] >= a.pente or reservas[arma] <= 0:
		return
	var total := tempo_recarga(arma)
	recarga = Dados.tempo_troca(arma) * (CARTUCHO_INICIO + CARTUCHO) if arma == "escopeta" else total
	mirando = false
	anim.play(a.anim + "_reload", 0.1, anim.get_animation(a.anim + "_reload").length / total)
	sons.recarga.pitch_scale = 1.0
	sons.recarga.play()
	recarregou.emit(arma)

func _recarga(dt: float) -> void:
	var a: Dictionary = Dados.ARMAS[arma]
	# escopeta: atirar interrompe a recarga
	if arma == "escopeta" and atirando and foi_solto and int(municao[arma]) > 0:
		recarga = 0.0
		espera = maxf(espera, 0.18)
		_tiro_pendente = true
		sons.recarga.stop()
		anim.play(a.anim + "_fire")
		anim.seek(anim.current_animation_length, true)
		anim.pause()
		return
	recarga -= dt
	if recarga > 0.0:
		return
	var n: int = mini(int(a.pente) - int(municao[arma]), int(reservas[arma]))
	if arma == "escopeta":
		n = mini(n, 1)
	municao[arma] += n
	reservas[arma] -= n
	if arma == "escopeta":
		sons.recarga.pitch_scale = 1.8
		sons.recarga.play()
		if int(municao[arma]) < int(a.pente) and int(reservas[arma]) > 0:
			recarga = Dados.tempo_troca(arma) * CARTUCHO

func golpear() -> void:
	if not ativo or escalando or golpe_espera > 0.0:
		return
	golpe_espera = GOLPE_ESPERA
	golpe_t = 0.3
	recarga = 0.0
	mirando = false
	mirar_granada(false)
	sons.recarga.stop()
	espera = maxf(espera, 0.45)
	sons.troca.play()
	var origem := camera.global_position
	var frente := -camera.global_basis.z
	var q := PhysicsRayQueryParameters3D.create(origem, origem + frente * GOLPE_ALCANCE, 3, [get_rid()])
	var c := get_world_3d().direct_space_state.intersect_ray(q)
	var alvo: Node3D = null
	var ponto := Vector3.ZERO
	var normal := -frente
	if not c.is_empty():
		ponto = c.position
		normal = c.normal
		if c.collider.is_in_group("robos"):
			alvo = c.collider
	if alvo == null:
		# folga para o toque: quem está perto e à frente também leva
		var melhor := GOLPE_ALCANCE
		var plano := Vector2(frente.x, frente.z).normalized()
		for r: Node3D in get_tree().get_nodes_in_group("robos"):
			var v := r.global_position - global_position
			var h := Vector2(v.x, v.z)
			if not r.dead and h.length() <= melhor and absf(v.y) < 2.0 and plano.dot(h.normalized()) > 0.7 and _ve(r):
				melhor = h.length()
				alvo = r
				ponto = _centro(r)
	if alvo and not alvo.dead:
		var matou: bool = alvo.ferir(GOLPE_DANO)
		acertou.emit(false, matou, GOLPE_DANO, ponto)
	if alvo or not c.is_empty():
		tremor = maxf(tremor, 0.35)
		faisca(ponto, normal)
		bateu.emit(ponto, normal, alvo if alvo else c.collider)
		Input.vibrate_handheld(40)
	golpeou.emit(alvo != null)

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
		_morrer(loc.x)

# tombo não passa pelo colete
func _machucar_queda(v: float) -> void:
	sem_dano = 0.0
	vida -= v
	tremor = minf(tremor + 0.5, 1.0)
	ferido.emit(PI)
	caiu.emit(v)
	Input.vibrate_handheld(150)
	if vida <= 0.0:
		_morrer(randf() - 0.5)

func _morrer(lado: float) -> void:
	vida = 0.0
	ativo = false
	atirando = false
	mirando = false
	deslizando = false
	escalando = false
	recarga = 0.0
	sons.recarga.stop()
	mirar_granada(false)
	_morte_t = 0.0
	_morte_h = altura
	_morte_lado = 1.0 if lado >= 0.0 else -1.0
	morreu.emit()

func _saida_granada() -> Array:
	var frente := -camera.global_basis.z
	var p := camera.global_position + frente * 0.6
	var q := PhysicsRayQueryParameters3D.create(camera.global_position, p + frente * 0.1, 1)
	var c := get_world_3d().direct_space_state.intersect_ray(q)
	if not c.is_empty():
		p = c.position - frente * 0.1
	return [p, frente * GRANADA_FORCA + Vector3.UP * 3.0 + velocity * 0.5]

# pontos do arco previsto até a primeira batida (o último é onde bate ou estoura)
func trajetoria_granada() -> PackedVector3Array:
	var s := _saida_granada()
	var p: Vector3 = s[0]
	var v: Vector3 = s[1]
	var grav: Vector3 = ProjectSettings.get_setting("physics/3d/default_gravity_vector") * float(ProjectSettings.get_setting("physics/3d/default_gravity"))
	var passo := 1.0 / Engine.physics_ticks_per_second
	var pontos := PackedVector3Array([p])
	var antes := p
	var espaco := get_world_3d().direct_space_state
	var total := int(GRANADA_PAVIO / passo)
	for i in total:
		v += grav * passo
		p += v * passo
		if i % 5 == 4 or i == total - 1:
			var q := PhysicsRayQueryParameters3D.create(antes, p, 1)
			var c := espaco.intersect_ray(q)
			if not c.is_empty():
				pontos.append(c.position)
				break
			pontos.append(p)
			antes = p
	return pontos

func mirar_granada(ligado: bool) -> void:
	mirando_granada = ligado and ativo and granadas > 0
	if mirando_granada and _arco == null:
		var mt := StandardMaterial3D.new()
		mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mt.albedo_color = Color(1.0, 0.6, 0.2)
		var e := SphereMesh.new()
		e.radius = 0.035
		e.height = 0.07
		e.radial_segments = 6
		e.rings = 3
		e.material = mt
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = e
		mm.instance_count = 24
		_arco = MultiMeshInstance3D.new()
		_arco.multimesh = mm
		_arco.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_arco.top_level = true
		_arco.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(_arco)
		var anel := TorusMesh.new()
		anel.inner_radius = 0.28
		anel.outer_radius = 0.34
		anel.material = mt
		_alvo_arco = MeshInstance3D.new()
		_alvo_arco.mesh = anel
		_alvo_arco.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_alvo_arco.top_level = true
		_alvo_arco.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		add_child(_alvo_arco)
	if _arco:
		_arco.visible = mirando_granada
		_alvo_arco.visible = mirando_granada
		if mirando_granada:
			_desenhar_arco()

func _desenhar_arco() -> void:
	var p := trajetoria_granada()
	_arco.global_transform = Transform3D.IDENTITY
	var mm := _arco.multimesh
	var n := mini(p.size() - 1, mm.instance_count)
	for i in n:
		mm.set_instance_transform(i, Transform3D(Basis(), p[i + 1]))
	mm.visible_instance_count = n
	_alvo_arco.global_position = p[p.size() - 1] + Vector3.UP * 0.05

func jogar_granada() -> void:
	mirar_granada(false)
	if granadas <= 0 or not ativo:
		return
	granadas -= 1
	var g := RigidBody3D.new()
	g.collision_layer = 0
	g.collision_mask = 1
	g.mass = 0.4
	g.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	g.continuous_cd = true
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
	var saida := _saida_granada()
	get_parent().add_child(g)
	g.global_position = saida[0]
	g.reset_physics_interpolation()
	g.linear_velocity = saida[1]
	await get_tree().create_timer(GRANADA_PAVIO, false).timeout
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

# abertura atual do tiro, em graus
func dispersao() -> float:
	var a: Dictionary = Dados.ARMAS[arma]
	var mov := 1.5 if Vector2(velocity.x, velocity.z).length() > 2.0 else 1.0
	if deslizando:
		mov = 1.4
	elif not is_on_floor():
		mov = 2.0
	return lerpf(a.abre, a.abre_mira, mira_t) * (1.0 + espalha) * mov * (0.7 if agachado else 1.0) * (0.5 if is_instance_valid(grude) else 1.0)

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
	if desde_tiro > float(a.cad) + 0.25:
		serie = 0
	desde_tiro = 0.0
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
	var abre := dispersao()
	espalha = minf(espalha + float(ABRE_TIRO[arma]), 1.2)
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
	var chute := padrao_recuo(arma, serie) * co * 0.011
	serie += 1
	recuo += chute
	acumulado += chute
	mola = minf(mola + 0.5 * co, 1.6)
	tremor = maxf(tremor, 0.10 * co)
	Input.vibrate_handheld(18)

func padrao_recuo(k: String, n: int) -> Vector2:
	var p: Array = RECUO[k]
	if n < p.size():
		return p[n]
	if not Dados.ARMAS[k].auto:
		return p[p.size() - 1]
	return Vector2(sin((n - p.size()) * 0.55 + 0.6) * 0.8 + randf_range(-0.15, 0.15), 0.35)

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

# ---------- ajuda de mira ----------
func ajuda_ligada() -> bool:
	if not bool(Dados.extra("jogador", "ajuda", true)):
		return false
	return ajuda_forcada or DisplayServer.is_touchscreen_available() or not Input.get_connected_joypads().is_empty()

func _centro(r: Node3D) -> Vector3:
	for c in r.get_children():
		if c is CollisionShape3D:
			return c.global_position
	return r.global_position + Vector3.UP * 1.2

func _ve(r: Node3D) -> bool:
	var q := PhysicsRayQueryParameters3D.create(camera.global_position, _centro(r), 3, [get_rid()])
	var c := get_world_3d().direct_space_state.intersect_ray(q)
	return c.is_empty() or c.collider == r

# inimigo visível mais perto do centro da tela, até "cone" radianos (ou em cima dele)
func _alvo(cone: float) -> Node3D:
	var frente := -camera.global_basis.z
	var melhor: Node3D = null
	var menor := INF
	for r: Node3D in get_tree().get_nodes_in_group("robos"):
		if r.dead:
			continue
		var v := _centro(r) - camera.global_position
		var dist := v.length()
		if dist > AJUDA_ALCANCE:
			continue
		var ang := frente.angle_to(v)
		if ang < maxf(cone, atan(AJUDA_RAIO / dist)) and ang < menor and _ve(r):
			menor = ang
			melhor = r
	return melhor

func _cabeca(r: Node3D) -> Vector3:
	return r.olho() if r.has_method("olho") else r.global_position + Vector3.UP * 1.62

func _soltar_grude(espera_t: float) -> void:
	grude = null
	puxa = 0.0
	_fuga = 0.0
	_grude_espera = espera_t

func _grudar(dt: float) -> void:
	_grude_espera -= dt
	_fuga = move_toward(_fuga, 0.0, dt * 160.0)
	if not atirando or not ativo or recarga > 0.0 or escalando or not ajuda_ligada() or int(Dados.d.grude) == 0:
		if grude or puxa > 0.0:
			_soltar_grude(0.0)
		return
	if grude and (not is_instance_valid(grude) or grude.dead or not _ve(grude)):
		_soltar_grude(0.08)
	if grude == null:
		if _grude_espera > 0.0:
			return
		grude = _alvo(deg_to_rad(GRUDE_CONE))
		if grude == null:
			return
	var alto := _cabeca(grude)
	var v := _centro(grude).lerp(alto, 0.35 + 0.65 * puxa) - camera.global_position
	var falta := Vector2(wrapf(atan2(-v.x, -v.z) - giro, -PI, PI), atan2(v.y, Vector2(v.x, v.z).length()) - inclina)
	if falta.length() > deg_to_rad(GRUDE_SOLTA):
		_soltar_grude(0.3)
		return
	var f := 1.0 - exp(-dt * GRUDE_FORCA)
	giro += falta.x * f
	inclina = clampf(inclina + falta.y * f, -1.45, 1.45)
	acumulado = Vector2.ZERO

func _comecar_mira() -> void:
	var r := _alvo(deg_to_rad(AJUDA_CONE))
	if r == null:
		return
	var v := _centro(r) - camera.global_position
	var falta := Vector2(wrapf(atan2(-v.x, -v.z) - giro, -PI, PI), atan2(v.y, Vector2(v.x, v.z).length()) - inclina)
	_corr = (falta * AJUDA_FRACAO).limit_length(deg_to_rad(AJUDA_MAXIMO))
	_corr_t = AJUDA_TEMPO

# ---------- movimento ----------
func deslizar() -> bool:
	var h := Vector3(velocity.x, 0, velocity.z)
	if not ativo or deslizando or escalando or desliza_espera > 0.0 or not is_on_floor() or h.length() < DESLIZE_MINIMO:
		return false
	deslizando = true
	agachado = true
	_agachado_antes = true
	desliza_t = 0.0
	_desliza_dir = h.normalized()
	mola += 0.4
	sons.passo.pitch_scale = 0.55
	sons.passo.play()
	deslizou.emit()
	return true

func _fim_deslize() -> void:
	deslizando = false
	desliza_espera = DESLIZE_ESPERA

# procura uma beirada à frente e começa a subir (altura contada do chão de onde saiu)
func _beirada(frente: Vector3) -> bool:
	var espaco := get_world_3d().direct_space_state
	for d: float in [0.55, 0.8]:
		if not test_move(global_transform, frente * d):
			continue
		var p := global_position + frente * d
		var sola := _chao_y + PE
		var q := PhysicsRayQueryParameters3D.create(Vector3(p.x, sola + BEIRADA_MAX + 0.25, p.z), Vector3(p.x, global_position.y + 0.25, p.z), 1)
		var c := espaco.intersect_ray(q)
		if c.is_empty() or c.normal.y < 0.75:
			continue
		var topo: float = c.position.y
		if topo - sola > BEIRADA_MAX + 0.02 or topo - sola < DEGRAU or topo - global_position.y < 0.3:
			continue
		var sobe := Vector3.UP * (topo - global_position.y + 0.08)
		if test_move(global_transform, sobe) or test_move(global_transform.translated(sobe), frente * d):
			continue
		escalando = true
		agachado = false
		deslizando = false
		pulo = 0.0
		coiote = 0.0
		recarga = 0.0
		mirando = false
		sons.recarga.stop()
		capsula.height = 1.8
		forma.position.y = 0.95
		_esc_t = 0.0
		_esc_dur = 0.22 + 0.16 * (topo - sola)
		_esc_de = global_position
		_esc_ate = Vector3(p.x, topo - PE + 0.02, p.z)
		velocity = Vector3.ZERO
		sons.pulo.play()
		escalou.emit(topo - sola)
		return true
	return false

func _escalar(dt: float) -> void:
	_esc_t += dt / _esc_dur
	var y := smoothstep(0.0, 0.7, _esc_t)
	var h := smoothstep(0.35, 1.0, _esc_t)
	global_position = Vector3(lerpf(_esc_de.x, _esc_ate.x, h), lerpf(_esc_de.y, _esc_ate.y + 0.06, y), lerpf(_esc_de.z, _esc_ate.z, h))
	if _esc_t >= 1.0:
		escalando = false
		global_position = _esc_ate
		var v := _esc_ate - _esc_de
		velocity = Vector3(v.x, 0, v.z).normalized() * 2.0
		_chao_y = _esc_ate.y
		_topo_y = _esc_ate.y
		queda = 0.0
		_no_ar = false

# de raspão numa quina: escorrega para o lado livre em vez de travar
func _contornar(quer: Vector3, dt: float) -> void:
	var frente := quer.normalized()
	if get_real_velocity().dot(frente) > quer.length() * 0.35:
		return
	var lado := frente.cross(Vector3.UP)
	for d: float in [0.18, FOLGA_QUINA]:
		for s: float in [1.0, -1.0]:
			var desvio := lado * d * s
			if not test_move(global_transform, desvio) and not test_move(global_transform.translated(desvio), frente * 0.45):
				move_and_collide(lado * s * minf(d, 3.0 * dt))
				return

# sobe degraus: levanta, avança e assenta no piso de cima
func _degrau(quer: Vector3) -> void:
	var frente := quer.normalized() * 0.22
	var cima := Vector3.UP * DEGRAU
	if test_move(global_transform, cima):
		return
	var alto := global_transform.translated(cima)
	if test_move(alto, frente):
		return
	var bate := KinematicCollision3D.new()
	if not test_move(alto.translated(frente), -cima, bate):
		return
	var subida := DEGRAU + bate.get_travel().y
	if subida < 0.04 or bate.get_normal().y < cos(floor_max_angle):
		return
	global_position += frente + Vector3.UP * (subida + 0.01)
	_suave_y -= subida

func _physics_process(dt: float) -> void:
	var dir := Vector2.ZERO
	if ativo:
		dir = (mover + Input.get_vector("esq", "dir", "frente", "tras")).limit_length()
	pulo -= dt
	coiote -= dt
	desliza_espera -= dt
	mira_alvo = _alvo(0.0) if ativo and ajuda_ligada() else null
	if escalando:
		_escalar(dt)
		return
	var no_chao := is_on_floor()
	if no_chao:
		coiote = COIOTE
		_chao_y = global_position.y
	# agachar correndo vira deslize
	if agachado and not _agachado_antes and dir.y < -0.3:
		deslizar()
	_agachado_antes = agachado
	correndo = dir.y < -0.6 and dir.length() > 0.9 and not mirando and not agachado and not atirando and recarga <= 0.0
	var vel := VEL_AGACHADO if agachado else (VEL_MIRAR if mirando else (VEL_CORRER if correndo else VEL_ANDAR))
	var base := Basis(Vector3.UP, giro)
	var quer := base * Vector3(dir.x, 0, dir.y) * vel
	var h := Vector2(velocity.x, velocity.z)
	var alvo := Vector2(quer.x, quer.z)
	if deslizando:
		desliza_t += dt
		var rapido := lerpf(DESLIZE_INICIO, DESLIZE_FIM, desliza_t / DESLIZE_TEMPO)
		var lado := base * Vector3(dir.x, 0, 0)
		_desliza_dir = (_desliza_dir + lado * dt * 0.8).normalized()
		h = Vector2(_desliza_dir.x, _desliza_dir.z) * rapido
		if desliza_t >= DESLIZE_TEMPO or not agachado or not ativo or (desliza_t > 0.1 and get_real_velocity().length() < 2.0):
			_fim_deslize()
	elif no_chao:
		h = h.move_toward(alvo, (ACEL if alvo.length() >= h.length() - 0.1 and alvo != Vector2.ZERO else FREIO) * dt)
	elif alvo != Vector2.ZERO:
		# no ar dá para corrigir o rumo sem perder o embalo
		h = h.move_toward(alvo.normalized() * maxf(alvo.length(), h.length()), ACEL_AR * dt)
	velocity.x = h.x
	velocity.z = h.y
	var frente := quer.normalized()
	if pulo > 0.0 and coiote > 0.0 and ativo:
		if deslizando:
			_fim_deslize()
		if dir.y < -0.3 and _beirada(frente):
			return
		velocity.y = PULO_VEL
		pulo = 0.0
		coiote = 0.0
		agachado = false
		sons.pulo.play()
	elif not no_chao:
		if ativo and dir.y < -0.3 and _no_ar and velocity.y > -4.0 and _beirada(frente):
			return
		velocity.y -= GRAVIDADE * dt
	queda = velocity.y
	var alto := 1.2 if agachado else 1.8
	if absf(capsula.height - alto) > 0.01:
		if alto < capsula.height or not test_move(global_transform, Vector3.UP * 0.6):
			capsula.height = alto
			forma.position.y = alto * 0.5 + 0.05
		else:
			agachado = true
			_agachado_antes = true
	move_and_slide()
	if no_chao and is_on_wall() and velocity.y <= 0.0 and quer.length() > 1.0:
		_degrau(quer)
		_contornar(quer, dt)
	_cair(dt)
	var plano := Vector2(velocity.x, velocity.z).length()
	if is_on_floor() and plano > 1.5 and not deslizando:
		passo_t -= dt * plano
		if passo_t <= 0.0:
			passo_t = 2.5 if correndo else 2.0
			sons.passo.pitch_scale = randf_range(0.9, 1.1)
			sons.passo.play()
	if global_position.y < -35.0 and ativo:
		ferir(999.0, global_position)

func _cair(dt: float) -> void:
	if not is_on_floor():
		if not _no_ar:
			_no_ar = true
			_topo_y = global_position.y
		_topo_y = maxf(_topo_y, global_position.y)
		# entalado numa quina: vale como chão (dá para pular) e empurra para fora
		_preso_t = _preso_t + dt if velocity.y < -2.0 and get_real_velocity().length() < 0.6 else 0.0
		if _preso_t > 0.2:
			_preso_t = 0.0
			velocity.y = 0.0
			coiote = 0.3
			_topo_y = global_position.y
			if get_slide_collision_count() > 0:
				var n := get_slide_collision(0).get_normal()
				global_position += Vector3(n.x, 0, n.z).normalized() * 0.12 + Vector3.UP * 0.05
		return
	_preso_t = 0.0
	if not _no_ar:
		return
	_no_ar = false
	# vale o menor entre a velocidade e a altura: entalar ou ser levado não machuca
	var v := minf(-queda, sqrt(2.0 * GRAVIDADE * maxf(_topo_y - global_position.y, 0.0)))
	if v > 4.0:
		sons.cai.play()
		mola += minf(v * 0.1, 1.2)
		_pouso_v -= minf(v * 0.16, 2.4)
	if v > QUEDA_SEGURA and ativo:
		_machucar_queda((v - QUEDA_SEGURA) * QUEDA_DANO)

func _process(dt: float) -> void:
	var a: Dictionary = Dados.ARMAS[arma]
	espera -= dt
	golpe_espera -= dt
	golpe_t = maxf(golpe_t - dt, 0.0)
	desde_tiro += dt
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
		_recarga(dt)
	if (atirando and (a.auto or foi_solto) or _tiro_pendente) and ativo and not escalando and espera <= 0.0 and recarga <= 0.0 and trocando <= 0.0:
		foi_solto = false
		_tiro_pendente = false
		atirar()
	if not atirando:
		foi_solto = true
	if desde_tiro > float(a.cad) + 0.05:
		espalha = maxf(espalha - dt * 2.8, 0.0)
	# câmera
	if mirando and not _mirando_antes and ativo and ajuda_ligada():
		_comecar_mira()
	_mirando_antes = mirando
	if _corr_t > 0.0 and mirando:
		var f := minf(dt, _corr_t) / AJUDA_TEMPO
		giro += _corr.x * f
		inclina += _corr.y * f
		_corr_t -= dt
	else:
		_corr_t = 0.0
	var sobe := recuo * (1.0 - exp(-dt * 22.0))
	recuo -= sobe
	giro += sobe.x
	inclina = clampf(inclina + sobe.y, -1.45, 1.45)
	_grudar(dt)
	# parte do recuo volta sozinha quando para de atirar
	if desde_tiro > float(a.cad) + 0.1:
		var volta := acumulado * (1.0 - exp(-dt * 7.0))
		acumulado -= volta
		giro -= volta.x * RECUPERA
		inclina = clampf(inclina - volta.y * RECUPERA, -1.45, 1.45)
	if mirando_granada:
		_desenhar_arco()
	mira_t = move_toward(mira_t, 1.0 if mirando else 0.0, dt * 5.5)
	var m := smoothstep(0.0, 1.0, mira_t)
	altura = lerpf(altura, 0.95 if deslizando else (1.1 if agachado else 1.65), 1.0 - exp(-dt * 10.0))
	var plano := Vector2(velocity.x, velocity.z).length()
	bal += dt * plano * 1.35
	var anda := minf(plano / 5.0, 1.4) if is_on_floor() and not deslizando else 0.0
	_passo_f = lerpf(_passo_f, anda, 1.0 - exp(-dt * 9.0))
	var forca := _passo_f
	var lateral := Vector3(velocity.x, 0, velocity.z).dot(Basis(Vector3.UP, giro).x) / VEL_CORRER
	_lado = lerpf(_lado, clampf(lateral, -1.0, 1.0), 1.0 - exp(-dt * 8.0))
	var passo := minf(dt, 0.033)
	_pouso_v += (-_pouso * 120.0 - _pouso_v * 16.0) * passo
	_pouso += _pouso_v * passo
	_suave_y = lerpf(_suave_y, 0.0, 1.0 - exp(-dt * 14.0))
	tremor = maxf(tremor - dt * 2.2, 0.0)
	mola = lerpf(mola, 0.0, 1.0 - exp(-dt * 11.0))
	inercia = inercia.lerp(Vector2.ZERO, 1.0 - exp(-dt * 9.0)).limit_length(0.09)
	cabeca.position.y = altura + _suave_y
	cabeca.rotation = Vector3(0, giro, 0)
	camera.position = Vector3(cos(bal) * 0.014 * forca, -absf(sin(bal)) * 0.028 * forca, 0) * (1.0 - m * 0.8) + Vector3(0, _pouso, 0)
	var t2 := tremor * tremor
	var rolo := -inercia.x * 0.12 - _lado * 0.022 * (1.0 - m * 0.7) + cos(bal) * 0.004 * forca * (1.0 - m)
	if deslizando:
		rolo += 0.09
	var passa := sin(clampf(_esc_t, 0.0, 1.0) * PI) if escalando else 0.0
	camera.rotation = Vector3(inclina + randf_range(-1, 1) * t2 * 0.025 - passa * 0.12 + _pouso * 0.25, randf_range(-1, 1) * t2 * 0.02, lerpf(camera.rotation.z, rolo + passa * 0.06, 1.0 - exp(-dt * 14.0)))
	if not ativo and vida <= 0.0:
		_tombo(dt)
	var zoom: float = lerpf(74.0, a.zoom, m) + (5.0 if correndo else 0.0) + (7.0 if deslizando else 0.0)
	camera.fov = lerpf(camera.fov, zoom, 1.0 - exp(-dt * 14.0))
	# arma na mão: balanço, inércia, coice, corrida, golpe e troca
	var p: Vector3 = (a.pos as Vector3).lerp(a.mira, m)
	p += Vector3(cos(bal) * 0.014, -absf(sin(bal)) * 0.012, 0) * forca * (1.0 - m * 0.9)
	p += Vector3(-inercia.x - _lado * 0.018, inercia.y + clampf(-velocity.y * 0.004, -0.035, 0.035) + _pouso * 0.3, 0) * (1.0 - m * 0.7)
	p.y += sin(Time.get_ticks_msec() * 0.0016) * 0.0035 * (1.0 - m * 0.8)
	p.z += mola * 0.045
	p.y -= sin(clampf(trocando / TEMPO_TROCA, 0, 1) * PI) * 0.35
	var r := Vector3(mola * 0.035 - inercia.y * 0.6, -inercia.x * 0.9, inercia.x * 0.8 - _lado * 0.05 * (1.0 - m))
	if correndo:
		p += Vector3(-0.04 + sin(bal) * 0.018, -0.07 + absf(cos(bal)) * 0.012, 0.03)
		r += Vector3(-0.18, 0.42, 0.1)
	if deslizando:
		p += Vector3(-0.05, -0.02, 0.0) * (1.0 - m)
		r.z += 0.25 * (1.0 - m)
	if golpe_t > 0.0:
		var g := sin((1.0 - golpe_t / 0.3) * PI)
		p += Vector3(-0.2, 0.04, -0.28) * g
		r += Vector3(0.1, 0.9, 0.5) * g
	if curando > 0.0 or escalando or mirando_granada:
		p.y -= 0.22
		r.x -= 0.4
	var suave := 1.0 - exp(-dt * 16.0)
	suporte.position = suporte.position.lerp(p, suave)
	suporte.rotation = suporte.rotation.lerp(r, suave)
	suporte.visible = ativo and not (arma == "precisao" and mira_t > 0.9)

# queda da câmera na morte: joelhos cedem, tomba de lado e quica
func _tombo(dt: float) -> void:
	_morte_t += dt
	var k := minf(_morte_t / 0.65, 1.0)
	var quica := sin(clampf((_morte_t - 0.65) / 0.25, 0.0, 1.0) * PI) * 0.07
	altura = lerpf(_morte_h, 0.28, k * k) + quica
	cabeca.position.y = altura
	camera.position = Vector3(_morte_lado * 0.18 * k, 0, 0)
	var g := k * k * (3.0 - 2.0 * k)
	camera.rotation = Vector3(lerpf(inclina, 0.12, g), 0, _morte_lado * (1.15 * k * k - quica))

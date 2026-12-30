extends Node
# Imagem da partida: exposição, cor, névoa, luzes de apoio, recorte dos inimigos, poeira,
# placas, alerta de onda e núcleo pulsando. Níveis: 0 Leve, 1 Médio, 2 Alto.
const Placas := preload("res://fps/mods/visual/placas.gd")
const LUZES := [2, 4, 5]
const POEIRA := [0, 18, 30]
const EXPOSICAO := 4.8

var g: Node
var ambiente_original: Environment
var ambiente: Environment
var lut: ImageTexture3D
var recorte := ShaderMaterial.new()
var enfeites: Node3D
var placas: Node3D
var chave: DirectionalLight3D
var poeira: CPUParticles3D
var pool: Array[OmniLight3D] = []
var alvos: Array[Vector3] = []
var alerta: Array[SpotLight3D] = []
var alerta_t := 0.0
var nucleo: OmniLight3D
var camada := CanvasLayer.new()
var relogio := 0.0
var troca_t := 0.0

func _ready() -> void:
	recorte.shader = load("res://fps/mods/visual/recorte.gdshader")
	camada.layer = 0
	var r := ColorRect.new()
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var m := ShaderMaterial.new()
	m.shader = load("res://fps/mods/visual/tela.gdshader")
	r.material = m
	camada.add_child(r)
	camada.visible = false
	add_child(camada)
	g.partida_comecou.connect(_comecar)
	g.lobby_abriu.connect(func(_l: Control) -> void: _sair())
	g.ajustes_mudaram.connect(_ajustar)
	g.onda_comecou.connect(_alarme)
	g.inimigo_nasceu.connect(_recortar)
	g.inimigo_morreu.connect(_apagar_recorte)

func qualidade() -> int:
	return clampi(int(Dados.d.qualidade), 0, 2)

# correção de cor: levanta as sombras, puxa o escuro para o azul e tira o excesso de marrom
func _lut() -> ImageTexture3D:
	const N := 24
	var fatias: Array[Image] = []
	for z in N:
		var img := Image.create(N, N, false, Image.FORMAT_RGB8)
		for y in N:
			for x in N:
				var c := Vector3(x, y, z) / float(N - 1)
				var l := c.dot(Vector3(0.2126, 0.7152, 0.0722))
				c = Vector3(l, l, l).lerp(c, 0.9)
				c = Vector3(pow(maxf(c.x, 0.0), 0.8), pow(maxf(c.y, 0.0), 0.8), pow(maxf(c.z, 0.0), 0.8))
				c = c * 0.965 + Vector3.ONE * 0.032
				var s := pow(1.0 - clampf(l, 0.0, 1.0), 3.0)
				c += Vector3(-0.014, 0.004, 0.024) * s + Vector3(0.02, 0.004, -0.022) * l * l
				img.set_pixel(x, y, Color(c.x, c.y, c.z))
		fatias.append(img)
	var t := ImageTexture3D.new()
	t.create(Image.FORMAT_RGB8, N, N, N, false, fatias)
	return t

func _preparar() -> void:
	if ambiente:
		return
	ambiente_original = g.cenario.world_environment.environment
	lut = _lut()
	ambiente = ambiente_original.duplicate()
	ambiente.tonemap_mode = Environment.TONE_MAPPER_AGX
	ambiente.tonemap_exposure = EXPOSICAO
	ambiente.tonemap_agx_contrast = 1.32
	ambiente.ambient_light_color = Color(0.3, 0.36, 0.46)
	ambiente.background_energy_multiplier = 0.45
	ambiente.fog_enabled = true
	ambiente.fog_mode = Environment.FOG_MODE_DEPTH
	ambiente.fog_light_color = Color(0.17, 0.22, 0.29)
	ambiente.fog_light_energy = 1.0
	ambiente.fog_depth_begin = 10.0
	ambiente.fog_depth_end = 110.0
	ambiente.fog_depth_curve = 1.2
	ambiente.fog_density = 0.75
	ambiente.fog_sky_affect = 0.3
	ambiente.adjustment_enabled = true
	ambiente.adjustment_brightness = 1.0
	ambiente.adjustment_contrast = 1.0
	ambiente.adjustment_saturation = 1.05
	ambiente.adjustment_color_correction = lut
	ambiente.glow_intensity = 0.35
	ambiente.glow_bloom = 0.0
	ambiente.glow_hdr_threshold = 1.1
	ambiente.glow_hdr_luminance_cap = 4.0

	enfeites = Node3D.new()
	g.mundo.add_child(enfeites)
	placas = Placas.new()
	enfeites.add_child(placas)
	placas.montar(g)
	for i in 5:
		var o := OmniLight3D.new()
		o.omni_range = 11.0
		o.omni_attenuation = 1.2
		o.light_energy = 0.0
		o.light_specular = 0.3
		o.light_cull_mask = 1
		o.light_bake_mode = Light3D.BAKE_DISABLED
		o.distance_fade_enabled = true
		o.distance_fade_begin = 28.0
		o.distance_fade_length = 8.0
		o.visible = false
		enfeites.add_child(o)
		pool.append(o)
		alvos.append(Vector3.INF)
	for i in 2:
		var s := SpotLight3D.new()
		s.light_color = Color(1.0, 0.12, 0.06)
		s.light_energy = 6.0
		s.spot_range = 14.0
		s.spot_angle = 38.0
		s.light_cull_mask = 1
		s.light_bake_mode = Light3D.BAKE_DISABLED
		s.visible = false
		enfeites.add_child(s)
		alerta.append(s)
	var plasma: Node3D = g.cenario.get_node_or_null("Core/Plasma")
	if plasma and plasma.is_inside_tree():
		nucleo = OmniLight3D.new()
		nucleo.light_color = Color(1.0, 0.62, 0.28)
		nucleo.omni_range = 34.0
		nucleo.light_cull_mask = 1
		nucleo.light_bake_mode = Light3D.BAKE_DISABLED
		nucleo.distance_fade_enabled = true
		nucleo.distance_fade_begin = 55.0
		enfeites.add_child(nucleo)
		nucleo.global_position = plasma.global_position

func _comecar(jogador: Player) -> void:
	if g.mapa:
		return
	_preparar()
	g.cenario.world_environment.environment = ambiente
	enfeites.visible = true
	alerta_t = 0.0
	troca_t = 0.0
	alvos.fill(Vector3.INF)
	for o in pool:
		o.light_energy = 0.0
	# luz de modelagem que acompanha o olhar, sem sombra
	chave = DirectionalLight3D.new()
	chave.light_color = Color(0.72, 0.82, 1.0)
	chave.light_energy = 0.22
	chave.light_specular = 0.25
	chave.light_cull_mask = 1
	chave.light_bake_mode = Light3D.BAKE_DISABLED
	chave.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	chave.rotation = Vector3(-0.6, 0.45, 0)
	jogador.camera.add_child(chave)
	poeira = _poeira()
	g.partida.add_child(poeira)
	_ajustar()

func _poeira() -> CPUParticles3D:
	var grad := Gradient.new()
	grad.set_color(0, Color(1, 1, 1, 1))
	grad.set_color(1, Color(1, 1, 1, 0))
	var tex := GradientTexture2D.new()
	tex.gradient = grad
	tex.width = 16
	tex.height = 16
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(0.5, 0.0)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.albedo_texture = tex
	m.albedo_color = Color(0.3, 0.34, 0.4, 0.45)
	m.proximity_fade_enabled = false
	var q := QuadMesh.new()
	q.size = Vector2(0.022, 0.022)
	q.material = m
	var p := CPUParticles3D.new()
	p.mesh = q
	p.lifetime = 6.0
	p.preprocess = 6.0
	p.local_coords = false
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(3.5, 1.6, 3.5)
	p.gravity = Vector3(0, -0.015, 0)
	p.spread = 180.0
	p.initial_velocity_min = 0.03
	p.initial_velocity_max = 0.14
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.4
	return p

# depois do aplicar_ajustes do jogo: só completa o que depende da qualidade
func _ajustar() -> void:
	if not ambiente or g.estado == "lobby":
		return
	var q := qualidade()
	ambiente.glow_enabled = q > 0
	for o: Node in placas.get_children():
		o.visible = q > 0 or o.get_index() % 2 == 0
	if is_instance_valid(poeira):
		poeira.visible = q > 0
		poeira.emitting = q > 0
		if q > 0 and poeira.amount != POEIRA[q]:
			poeira.amount = POEIRA[q]
	for i in range(LUZES[q], pool.size()):
		pool[i].visible = false
		alvos[i] = Vector3.INF
	troca_t = 0.0

func _sair() -> void:
	camada.visible = false
	if ambiente:
		g.cenario.world_environment.environment = ambiente_original
		ambiente_original.glow_enabled = qualidade() > 0
		enfeites.visible = false

func _process(dt: float) -> void:
	if not ambiente or not g.jogador or g.mapa or g.estado == "lobby":
		return
	camada.visible = qualidade() == 2 and g.estado == "partida"
	relogio += dt
	var olho: Vector3 = g.jogador.camera.global_position
	if is_instance_valid(poeira):
		poeira.global_position = olho - g.jogador.camera.global_basis.z * 2.5
	if nucleo:
		nucleo.light_energy = 1.6 + 0.7 * sin(relogio * 2.4) + 0.2 * sin(relogio * 7.3)
	troca_t -= dt
	if troca_t <= 0.0:
		troca_t = 0.5
		_distribuir(olho)
	for i in LUZES[qualidade()]:
		var o := pool[i]
		var alvo := alvos[i]
		var certo := alvo != Vector3.INF and o.position.is_equal_approx(alvo)
		o.light_energy = move_toward(o.light_energy, 1.1 if certo else 0.0, dt * 4.0)
		if not certo and o.light_energy <= 0.0 and alvo != Vector3.INF:
			o.position = alvo
			o.light_color = Color(1.0, 0.72, 0.46) if hash(alvo) % 3 == 0 else Color(0.5, 0.72, 1.0)
		o.visible = o.light_energy > 0.0
	if alerta_t > 0.0:
		alerta_t -= dt
		for i in alerta.size():
			alerta[i].rotation = Vector3(-0.45, relogio * 5.0 + i * PI, 0)
			alerta[i].visible = alerta_t > 0.0

# as luzes do pool vão para os pontos da rota mais perto do jogador, espalhados
func _distribuir(olho: Vector3) -> void:
	var perto: Array = g.rota.duplicate()
	perto.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_squared_to(olho) < b.distance_squared_to(olho))
	var querem: Array[Vector3] = []
	for p: Vector3 in perto:
		if querem.size() >= LUZES[qualidade()]:
			break
		var alto := p + Vector3.UP * 2.8
		if querem.all(func(q: Vector3) -> bool: return q.distance_to(alto) > 6.0):
			querem.append(alto)
	var sobra := querem.duplicate()
	for i in LUZES[qualidade()]:
		if sobra.has(alvos[i]):
			sobra.erase(alvos[i])
		else:
			alvos[i] = Vector3.INF
	for i in LUZES[qualidade()]:
		if alvos[i] == Vector3.INF and not sobra.is_empty():
			alvos[i] = sobra.pop_front()

func _alarme(_n: int) -> void:
	if not ambiente or not g.jogador or g.mapa:
		return
	alerta_t = 6.0
	var olho: Vector3 = g.jogador.global_position
	var frente: Vector3 = -g.jogador.camera.global_basis.z
	var perto: Array = g.rota.filter(func(p: Vector3) -> bool: return p.distance_to(olho) > 4.0 and (p - olho).dot(frente) > 0.0)
	if perto.is_empty():
		perto = g.rota.duplicate()
	perto.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.distance_squared_to(olho) < b.distance_squared_to(olho))
	for i in alerta.size():
		alerta[i].global_position = perto[mini(i * 2, perto.size() - 1)] + Vector3.UP * 3.2
		alerta[i].visible = true

func malhas_inimigo(r: Node) -> Array:
	return r.find_children("*", "MeshInstance3D", true, false).filter(func(m: MeshInstance3D) -> bool:
		var caminho := str(r.get_path_to(m))
		if caminho.contains("RayFrom") or caminho.begins_with("Death"):
			return false
		var mt := m.get_active_material(0) if m.mesh and m.mesh.get_surface_count() > 0 else null
		return not (mt is BaseMaterial3D and mt.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED))

func _recortar(r: Node3D) -> void:
	# 1/EXPOSICAO porque o tonemap multiplica também o que não recebe luz
	recorte.set_shader_parameter("forca", 1.3 / EXPOSICAO)
	recorte.set_shader_parameter("preenche", 0.07 / EXPOSICAO)
	for m: MeshInstance3D in malhas_inimigo(r):
		if not m.material_overlay:
			m.material_overlay = recorte

func _apagar_recorte(r: Node3D) -> void:
	for m: MeshInstance3D in r.find_children("*", "MeshInstance3D", true, false):
		if m.material_overlay == recorte:
			m.material_overlay = null

# --- teste ---

# média, fração quase preta e fração estourada da imagem 3D (sem o painel)
func _medir(t: Node) -> Vector3:
	g.hud.visible = false
	RenderingServer.render_loop_enabled = true
	await t.quadros(3)
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	RenderingServer.render_loop_enabled = false
	g.hud.visible = true
	img.convert(Image.FORMAT_RGB8)
	var d := img.get_data()
	var soma := 0.0
	var pretos := 0
	var brancos := 0
	var n := d.size() / 3
	for i in n:
		var l := (0.2126 * d[i * 3] + 0.7152 * d[i * 3 + 1] + 0.0722 * d[i * 3 + 2]) / 255.0
		soma += l
		if l < 0.03:
			pretos += 1
		elif l > 0.98:
			brancos += 1
	return Vector3(soma / n, float(pretos) / n, float(brancos) / n)

# teleporta e olha para o vizinho mais distante do grafo
func _ir(t: Node, p: Vector3) -> void:
	var j: Player = g.jogador
	var id: int = g.grafo.get_closest_point(p)
	var alvo: Vector3 = p + Vector3.FORWARD
	var melhor := 0.0
	for v: int in g.grafo.get_point_connections(id):
		var q: Vector3 = g.grafo.get_point_position(v)
		if p.distance_to(q) > melhor:
			melhor = p.distance_to(q)
			alvo = q
	j.global_position = p + Vector3.UP * 0.1
	j.velocity = Vector3.ZERO
	j.reset_physics_interpolation()
	var d := alvo - p
	j.giro = atan2(-d.x, -d.z)
	j.inclina = 0.0
	await t.seg(0.8)

func _avaliar(t: Node, nome: String, foto: bool) -> void:
	if not t.fotos:
		return
	var m: Vector3 = await _medir(t)
	print("DIAG %s media=%.3f pretos=%.1f%% estourados=%.2f%%" % [nome, m.x, m.y * 100.0, m.z * 100.0])
	t.confere(nome + " media entre 0,18 e 0,35", m.x >= 0.18 and m.x <= 0.35)
	t.confere(nome + " menos de 25% pretos", m.y < 0.25)
	t.confere(nome + " ate 3% estourados", m.z <= 0.03)
	if foto:
		await t.foto(nome)

# confere de perto a primeira placa que tiver piso e visão livre na frente
func _foto_placa(t: Node) -> void:
	var j: Player = g.jogador
	var esp: PhysicsDirectSpaceState3D = g.mundo.get_world_3d().direct_space_state
	for placa: Node3D in placas.get_children():
		var c: Dictionary = g.chao(placa.global_position + placa.global_basis.z * 3.5, 0.5)
		if c.is_empty() or not g.livre(c.position, 0.6):
			continue
		var olho: Vector3 = c.position + Vector3.UP * 1.65
		if not esp.intersect_ray(PhysicsRayQueryParameters3D.create(olho, placa.global_position + placa.global_basis.z * 0.1, 1)).is_empty():
			continue
		j.global_position = c.position + Vector3.UP * 0.1
		j.velocity = Vector3.ZERO
		j.reset_physics_interpolation()
		var lado := olho - placa.global_position
		j.giro = atan2(lado.x, lado.z) + 0.25
		j.inclina = atan2(-lado.y, Vector2(lado.x, lado.z).length()) - 0.08
		await t.seg(0.5)
		await t.foto("placa")
		return
	print("DIAG sem placa com vista de frente")

func testar(t) -> void:
	var antes := int(Dados.d.qualidade)
	Dados.d.qualidade = 2
	g.aplicar_ajustes()
	var j: Player = await t.partida("operacao")
	g.pausa_onda = 999.0
	t.confere("ambiente da partida aplicado", g.cenario.world_environment.environment == ambiente)
	t.confere("placas em paredes (4 ou mais)", placas.total >= 4)
	print("DIAG placas ", placas.total)
	t.confere("poeira ate 30", poeira.amount <= 30 and poeira.emitting)
	await t.seg(0.5)
	await _avaliar(t, "entrada", true)
	j = await t.partida()
	g.pausa_onda = 999.0
	await t.seg(0.5)
	await _avaliar(t, "reator", true)
	# três pontos da rota bem separados entre si e dos começos
	var vistos: Array[Vector3] = [Dados.modos.operacao.inicio, Dados.modos.sobrevivencia.inicio]
	for i in 3:
		var longe := Vector3.ZERO
		var dist := 0.0
		for p: Vector3 in g.rota:
			var d := 1e9
			for v in vistos:
				d = minf(d, p.distance_to(v))
			if d > dist and g.livre(p):
				dist = d
				longe = p
		vistos.append(longe)
		await _ir(t, longe)
		await _avaliar(t, "ponto%d" % (i + 1), i == 0 or i == 2)
	t.confere("luzes de apoio acesas", pool.any(func(o: OmniLight3D) -> bool: return o.visible))
	j.vida = 100.0
	var r: Node3D = await t.arena("robo", 9.0)
	t.confere("inimigo com recorte", malhas_inimigo(r).any(func(m: MeshInstance3D) -> bool: return m.material_overlay == recorte))
	_alarme(1)
	await t.seg(0.3)
	t.confere("alerta gira na onda", alerta[0].visible)
	t.mirar(r)
	await t.quadros(2)
	await _avaliar(t, "inimigo9m", true)
	if t.fotos:
		await _foto_placa(t)
	for q in 3:
		Dados.d.qualidade = q
		g.aplicar_ajustes()
		await t.seg(0.6)
		if q == 0:
			await _avaliar(t, "leve", false)
		t.confere("qualidade %d coerente" % q, ambiente.glow_enabled == (q > 0) and poeira.emitting == (q > 0) and camada.visible == (q == 2) and pool.filter(func(o: OmniLight3D) -> bool: return o.visible).size() <= LUZES[q])
	Dados.d.qualidade = antes
	g.aplicar_ajustes()
	g.ir_lobby()
	await t.quadros(3)
	t.confere("lobby volta ao ambiente original", g.cenario.world_environment.environment == ambiente_original and not camada.visible)

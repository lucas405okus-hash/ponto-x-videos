extends Node
# Núcleo Zero: carregamento, lobby, partida, pausa e resultado.
const ROBO: PackedScene = preload("res://enemies/red_robot/red_robot.tscn")
const BRACOS: PackedScene = preload("res://fps/recursos/armas/armas.glb")
const FONTE: Font = preload("res://menu/font/PT_Sans-Web-Bold.ttf")
const Hud := preload("res://fps/hud.gd")
const Lobby := preload("res://fps/lobby.gd")
const TOTAL_ONDAS := 5
const ENTRADA := Vector3(64.8, -1.0, 78.8)

# sinais para os módulos de res://fps/mods (ver CONTRATO.md)
signal pronto
signal lobby_abriu(lobby: Control)
signal partida_comecou(jogador: Player)
signal partida_acabou(venceu: bool, resumo: Dictionary)
signal onda_comecou(n: int)
signal onda_venceu(n: int)
signal inimigo_nasceu(r: Node3D)
signal inimigo_morreu(r: Node3D)
signal item_pego(tipo: String)
signal ajustes_mudaram

var mods := {}
# nome -> {cena: PackedScene, peso: float, desde: int (onda), cobra: int (vagas da onda)}
var inimigos := {}
# módulo que cuida das regras do modo atual (null = ondas comuns)
var regra: Node = null

var estado := "carregando"
var modo := "operacao"
var dificuldade := 0
var onda := 0
var a_nascer := 0
var nasce_t := 0.0
var pausa_onda := 0.0
var pontos := 0
var abates := 0
var criticos := 0
var tempo := 0.0

var tela := CanvasLayer.new()
var mundo := Node3D.new()
var partida: Node3D
var cenario: Node3D
var jogador: Player
var hud: Control
var lobby: Control
var cobre: ColorRect
var barra: ProgressBar
var dica: Label
var janela: Control
var vitrine := Node3D.new()
var cam_lobby := Camera3D.new()
var operador: Node3D
var expo := Node3D.new()
var rota: Array[Vector3] = []
var grafo := AStar3D.new()
var escala := 0.8
var fps_t := 0.0
var itens: Array[Node3D] = []

func _ready() -> void:
	add_child(mundo)
	add_child(tela)
	for a: Array in [["esq", KEY_A], ["dir", KEY_D], ["frente", KEY_W], ["tras", KEY_S]]:
		if not InputMap.has_action(a[0]):
			InputMap.add_action(a[0])
			var k := InputEventKey.new()
			k.physical_keycode = a[1]
			InputMap.action_add_event(a[0], k)
	cobre = ColorRect.new()
	cobre.color = Color(0.02, 0.025, 0.03)
	cobre.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tela.add_child(cobre)
	dica = Label.new()
	dica.text = "NÚCLEO ZERO"
	dica.add_theme_font_override("font", FONTE)
	dica.add_theme_font_size_override("font_size", 64)
	dica.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	dica.grow_horizontal = Control.GROW_DIRECTION_BOTH
	dica.position.y -= 60
	cobre.add_child(dica)
	barra = ProgressBar.new()
	barra.show_percentage = false
	barra.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	barra.offset_left = -300
	barra.offset_right = 300
	barra.offset_top = -120
	barra.offset_bottom = -108
	cobre.add_child(barra)
	ResourceLoader.load_threaded_request("res://level/level.tscn", "", true)
	Dados.mudou.connect(aplicar_ajustes)
	inimigos["robo"] = {cena = ROBO, peso = 1.0, desde = 1, cobra = 1}
	for a in ResourceLoader.list_directory("res://fps/mods/"):
		if a.ends_with(".gd"):
			var m: Node = load("res://fps/mods/" + a).new()
			m.name = a.get_basename()
			m.set("g", self)
			mods[a.get_basename()] = m
			add_child(m)

func _process(dt: float) -> void:
	match estado:
		"carregando":
			var p: Array = []
			var s := ResourceLoader.load_threaded_get_status("res://level/level.tscn", p)
			barra.value = p[0] * 100.0 if p.size() else 0.0
			if s == ResourceLoader.THREAD_LOAD_LOADED:
				estado = "montando"
				_montar(ResourceLoader.load_threaded_get("res://level/level.tscn"))
			elif s == ResourceLoader.THREAD_LOAD_FAILED:
				estado = "erro"
				dica.text = "Não consegui abrir o cenário"
		"lobby":
			var t := Time.get_ticks_msec() * 0.001
			cam_lobby.h_offset = 0.12 + sin(t * 0.35) * 0.03
			cam_lobby.v_offset = sin(t * 0.27) * 0.02
			expo.rotate_y(dt * 0.5)
		"partida":
			_partida(dt)
	_adaptar(dt)

func _montar(cena: PackedScene) -> void:
	cenario = cena.instantiate()
	mundo.add_child(cenario)
	var am: Environment = cenario.world_environment.environment
	if ResourceLoader.exists("res://fps/recursos/ceu.hdr"):
		var ceu := Sky.new()
		var pm := PanoramaSkyMaterial.new()
		pm.panorama = load("res://fps/recursos/ceu.hdr")
		ceu.sky_material = pm
		ceu.radiance_size = Sky.RADIANCE_SIZE_128
		am.sky = ceu
		am.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	await get_tree().physics_frame
	await get_tree().physics_frame
	_rotas()
	_vitrine()
	aplicar_ajustes()
	pronto.emit()
	ir_lobby()
	if testando():
		add_child(load("res://fps/teste.gd").new())

func testando() -> bool:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--teste"):
			return true
	return false

# troca de mapa: "mapa" do modo é o módulo que sabe montar(); sem ele vale o reator
var mapa: Node = null
var mapa_no: Node3D = null
var rota_reator: Array[Vector3] = []
var grafo_reator: AStar3D

func _usar_mapa(m: Node) -> void:
	if mapa_no and is_instance_valid(mapa_no):
		mundo.remove_child(mapa_no)
		mapa_no.queue_free()
	mapa_no = null
	mapa = m
	if grafo_reator == null:
		rota_reator = rota
		grafo_reator = grafo
	if m == null:
		rota = rota_reator
		grafo = grafo_reator
		if not cenario.is_inside_tree():
			mundo.add_child(cenario)
		return
	if cenario.is_inside_tree():
		mundo.remove_child(cenario)
	mapa_no = m.montar()
	mundo.add_child(mapa_no)
	rota = m.rota
	grafo = m.grafo

func chao(p: Vector3, acima := 0.5) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * acima, p + Vector3.DOWN * 6.0, 1)
	return mundo.get_world_3d().direct_space_state.intersect_ray(q)

func livre(p: Vector3, r := 0.95) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	var e := SphereShape3D.new()
	e.radius = r
	q.shape = e
	q.transform.origin = p + Vector3.UP * (r + 0.25)
	q.collision_mask = 3
	return mundo.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty()

# malha de caminhos feita a partir dos pontos de luz do cenário
func _rotas() -> void:
	for p: Vector3 in cenario.pontos():
		var c := chao(p)
		if not c.is_empty() and c.normal.y > 0.8:
			rota.append(c.position)
	var esp := mundo.get_world_3d().direct_space_state
	for i in rota.size():
		grafo.add_point(i, rota[i])
	for i in rota.size():
		for k in range(i + 1, rota.size()):
			if rota[i].distance_to(rota[k]) < 30.0:
				var q := PhysicsRayQueryParameters3D.create(rota[i] + Vector3.UP * 1.3, rota[k] + Vector3.UP * 1.3, 1)
				if esp.intersect_ray(q).is_empty():
					grafo.connect_points(i, k)
	print("ROTAS ", rota.size(), " pontos")

func proximo_passo(de: Vector3, ate: Vector3) -> Vector3:
	if rota.is_empty():
		return ate
	var a := grafo.get_closest_point(de)
	var b := grafo.get_closest_point(ate)
	var c := grafo.get_point_path(a, b)
	if c.size() == 0:
		return ate
	if c.size() > 1 and (de.distance_to(c[0]) < 3.5 or de.distance_to(c[1]) < c[0].distance_to(c[1])):
		return c[1]
	if c.size() == 1 and de.distance_to(c[0]) < 3.5:
		return ate
	return c[0]

func _vitrine() -> void:
	mundo.add_child(vitrine)
	var c := chao(ENTRADA)
	var piso: Vector3 = c.position if not c.is_empty() else ENTRADA
	var frente := Vector3(-0.818, 0, -0.576)
	cam_lobby.fov = 40
	cam_lobby.far = 260
	vitrine.add_child(cam_lobby)
	cam_lobby.look_at_from_position(piso + Vector3.UP * 1.25, piso + Vector3.UP * 1.2 + frente * 4.0)
	_trocar_operador()
	vitrine.add_child(expo)
	expo.global_position = piso + frente * 1.9 + Vector3.UP * 1.25
	for l: Array in [[Vector3(-1.6, 1.4, 0.6), Color(1.0, 0.62, 0.32), 3.0], [Vector3(1.7, 1.2, 0.2), Color(0.35, 0.8, 1.0), 2.4], [Vector3(0.2, 0.6, 1.2), Color(1, 0.94, 0.85), 0.8]]:
		var o := OmniLight3D.new()
		o.light_color = l[1]
		o.light_energy = l[2]
		o.omni_range = 5.0
		o.light_bake_mode = Light3D.BAKE_DISABLED
		vitrine.add_child(o)
		o.global_position = cam_lobby.global_position + cam_lobby.global_basis * (l[0] + Vector3(0, 0, -2.6))

var qual_operador := ""
var giro_base := 0.0

func _trocar_operador() -> void:
	var nome: String = Dados.extra("personagens", "operador", "lince")
	var skin: String = mods.personagens.skin_de(nome)
	if nome + ":" + skin == qual_operador:
		return
	vestir_operador(nome, skin)
	var frente := Vector3(-0.818, 0, -0.576)
	var piso := cam_lobby.global_position - Vector3.UP * 1.25
	operador.global_position = piso + frente * 2.95
	operador.look_at(operador.global_position + (piso - operador.global_position).rotated(Vector3.UP, -0.3), Vector3.UP, true)
	giro_base = operador.rotation.y
	mods.personagens.tocar(operador, "exibir", 0.0)

func vestir_operador(nome: String, skin: String) -> void:
	qual_operador = nome + ":" + skin
	var vis := true
	if operador:
		vis = operador.visible
		operador.queue_free()
	operador = mods.personagens.criar(nome, skin)
	operador.visible = vis
	vitrine.add_child(operador)

func mostrar(o_que: String, valor: String) -> void:
	if lobby == null or lobby.aba != "operador":
		_trocar_operador()
	operador.visible = o_que == "operador"
	expo.visible = o_que == "arma"
	for c in expo.get_children():
		c.queue_free()
	if o_que == "arma":
		var b := BRACOS.instantiate()
		var nome: String = Dados.ARMAS[valor].no
		var mat := Player.material_arma(true, nome)
		var caixa := AABB()
		for q: String in [nome, nome + "_ammo"]:
			var o: MeshInstance3D = b.find_child(q, true, false)
			if o == null:
				continue
			var m := MeshInstance3D.new()
			m.mesh = o.mesh
			m.material_override = mat
			m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			expo.add_child(m)
			if q == nome:
				caixa = m.mesh.get_aabb()
			elif nome == "assualt":
				m.position.z = 0.012
		var f := 0.95 / maxf(caixa.size.z, 0.6)
		expo.scale = Vector3.ONE * f
		for m: Node3D in expo.get_children():
			m.position -= caixa.get_center()
		b.free()
		expo.rotation = Vector3(0, cam_lobby.global_rotation.y + PI * 0.5 + 0.35, 0)

func ir_lobby() -> void:
	estado = "lobby"
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = false
	if partida:
		partida.queue_free()
		partida = null
	jogador = null
	itens.clear()
	if mapa:
		_usar_mapa(null)
	for n: Node in [hud, janela, lobby]:
		if n:
			n.queue_free()
	hud = null
	janela = null
	vitrine.visible = true
	cam_lobby.current = true
	lobby = Lobby.new()
	lobby.ver.connect(mostrar)
	lobby.jogar.connect(comecar)
	tela.add_child(lobby)
	_revelar()
	lobby_abriu.emit(lobby)

func _revelar() -> void:
	tela.move_child(cobre, -1)
	cobre.modulate.a = 1.0
	cobre.visible = true
	dica.visible = false
	barra.visible = false
	var tw := create_tween()
	tw.tween_property(cobre, "modulate:a", 0.0, 0.6)
	tw.tween_callback(cobre.hide)

func comecar(m: String, dif: int) -> void:
	modo = m
	dificuldade = dif
	lobby.queue_free()
	lobby = null
	vitrine.visible = false
	onda = 0
	a_nascer = 0
	pausa_onda = 3.0
	pontos = 0
	abates = 0
	criticos = 0
	tempo = 0.0
	if Dados.modos[modo].get("mapa", "") != "":
		_usar_mapa(mods[Dados.modos[modo].mapa])
		await get_tree().physics_frame
		await get_tree().physics_frame
	partida = Node3D.new()
	mundo.add_child(partida)
	jogador = Player.new()
	jogador.arma = Dados.d.primaria
	partida.add_child(jogador)
	var ini: Vector3 = Dados.modos[modo].inicio
	var mira: Vector3 = Dados.modos[modo].mira
	regra = mods.get(Dados.modos[modo].get("dono", ""))
	var c := chao(ini)
	jogador.global_position = (c.position if not c.is_empty() else ini) + Vector3.UP * 0.1
	var v := mira - jogador.global_position
	jogador.giro = atan2(-v.x, -v.z)
	jogador.reset_physics_interpolation()
	jogador.camera.current = true
	jogador.preparar(partida)
	jogador.morreu.connect(func() -> void:
		await get_tree().create_timer(1.8).timeout
		terminar(false))
	jogador.acertou.connect(_acerto)
	hud = Hud.new()
	hud.jogo = self
	tela.add_child(hud)
	hud.ligar(jogador)
	hud.pausar.connect(pausar)
	if mapa == null:
		_objetos()
	estado = "partida"
	if not DisplayServer.is_touchscreen_available():
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	_revelar()
	partida_comecou.emit(jogador)

# caixas e barris do Poly Haven, tratados no Blender e no glTF Transform, servem de cobertura
func _objetos() -> void:
	var cenas: Array[PackedScene] = []
	for i in 6:
		var arq := "res://fps/recursos/objeto_%d.glb" % i
		if ResourceLoader.exists(arq):
			cenas.append(load(arq))
	if cenas.is_empty():
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i in rota.size():
		if rota[i].distance_to(jogador.global_position) < 6.0:
			continue
		var p := rota[i] + Vector3(rng.randf_range(-3.5, 3.5), 0, rng.randf_range(-3.5, 3.5))
		var c := chao(p, 1.5)
		if c.is_empty() or c.normal.y < 0.95 or absf(c.position.y - rota[i].y) > 0.4 or not livre(c.position, 0.7):
			continue
		var o: Node3D = cenas[i % cenas.size()].instantiate()
		var corpo := StaticBody3D.new()
		partida.add_child(corpo)
		corpo.global_position = c.position
		corpo.rotation.y = rng.randf() * TAU
		corpo.add_child(o)
		var caixa := AABB()
		var primeira := true
		for m: MeshInstance3D in o.find_children("*", "MeshInstance3D", true, false):
			var b := corpo.global_transform.affine_inverse() * m.global_transform * m.get_aabb()
			caixa = b if primeira else caixa.merge(b)
			primeira = false
		var f := CollisionShape3D.new()
		var s := BoxShape3D.new()
		s.size = caixa.size
		f.shape = s
		f.position = caixa.get_center()
		corpo.add_child(f)

func vivos() -> int:
	var n := 0
	for r in get_tree().get_nodes_in_group("robos"):
		if not r.dead:
			n += 1
	return n

func _partida(dt: float) -> void:
	tempo += dt
	if not jogador.ativo:
		return
	_pegar()
	if regra:
		return
	if a_nascer > 0:
		nasce_t -= dt
		if nasce_t <= 0.0 and vivos() < 5:
			nasce_t = 2.2
			nascer()
		return
	if vivos() > 0:
		return
	if onda > 0 and pausa_onda <= 0.0:
		Dados.d.ondas = int(Dados.d.ondas) + 1
		pontos += 250 * onda
		onda_venceu.emit(onda)
		if modo == "operacao" and onda >= TOTAL_ONDAS:
			terminar(true)
			return
		pausa_onda = 7.0
		jogador.granadas = mini(jogador.granadas + 1, 4)
		jogador.kits = mini(jogador.kits + 1, 3)
		hud.anunciar("Onda %d vencida" % onda)
	pausa_onda -= dt
	if pausa_onda <= 0.0:
		onda += 1
		a_nascer = 2 + onda + dificuldade
		nasce_t = 0.0
		hud.anunciar("Onda %d" % onda)
		onda_comecou.emit(onda)

func sortear() -> String:
	var soma := 0.0
	for k: String in inimigos:
		if onda >= int(inimigos[k].desde):
			soma += float(inimigos[k].peso)
	var s := randf() * soma
	for k: String in inimigos:
		if onda >= int(inimigos[k].desde):
			s -= float(inimigos[k].peso)
			if s <= 0.0:
				return k
	return "robo"

func nascer(perto := Vector3.INF, tipo := "") -> Node3D:
	var lugar := perto
	if lugar == Vector3.INF:
		var bons: Array[Vector3] = []
		for p in rota:
			var dist := p.distance_to(jogador.global_position)
			if dist > 14.0 and dist < 55.0:
				bons.append(p)
		if bons.is_empty():
			bons = rota.duplicate()
		if bons.is_empty():
			return null
		bons.shuffle()
		lugar = bons[0]
		for tent in 20:
			var b: Vector3 = bons[tent % bons.size()]
			var c := chao(b + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2)), 1.5)
			if not c.is_empty() and c.normal.y > 0.95 and absf(c.position.y - b.y) < 0.6 and livre(c.position, 1.1):
				lugar = c.position
				break
	if tipo == "" or not inimigos.has(tipo):
		tipo = sortear()
	a_nascer = maxi(a_nascer - int(inimigos[tipo].cobra), 0)
	var r: Node3D = inimigos[tipo].cena.instantiate()
	r.set_meta("tipo", tipo)
	r.configurar(onda, dificuldade)
	r.rota = proximo_passo
	r.add_to_group("robos")
	var v := jogador.global_position - lugar
	r.transform = Transform3D(Basis(Vector3.UP, atan2(v.x, v.z)), lugar + Vector3.UP * 0.05)
	partida.add_child(r)
	r.exploded.connect(func() -> void:
		inimigo_morreu.emit(r)
		_largar(r.global_position))
	r.perdido.connect(func(q: Node3D) -> void:
		q.queue_free()
		q.remove_from_group("robos")
		a_nascer += 1)
	r.cacar(jogador)
	inimigo_nasceu.emit(r)
	return r

func _acerto(critico: bool, matou: bool, _v: float, _p: Vector3) -> void:
	pontos += 10 + (15 if critico else 0)
	if critico:
		criticos += 1
	if matou:
		abates += 1
		pontos += 100
		hud.avisar("Robô destruído  +100")

func _largar(p: Vector3) -> void:
	if not partida:
		return
	var tipo := "vida" if randf() < 0.35 else "municao"
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(0.34, 0.2, 0.22)
	m.mesh = b
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.1, 0.12, 0.12)
	mt.metallic = 0.6
	mt.roughness = 0.4
	mt.emission_enabled = true
	mt.emission = Color(0.2, 1.0, 0.45) if tipo == "vida" else Color(1.0, 0.55, 0.12)
	mt.emission_energy_multiplier = 0.7
	m.material_override = mt
	m.set_meta("tipo", tipo)
	partida.add_child(m)
	m.global_position = p + Vector3.UP * 0.35
	m.reset_physics_interpolation()
	itens.append(m)

func _pegar() -> void:
	for i in range(itens.size() - 1, -1, -1):
		var m := itens[i]
		m.rotate_y(0.03)
		if m.global_position.distance_to(jogador.global_position + Vector3.UP * 0.3) < 1.9:
			if m.get_meta("tipo") == "vida":
				jogador.vida = minf(jogador.vida + 30.0, 100.0)
				jogador.colete = minf(jogador.colete + 25.0, 100.0)
				hud.avisar("+30 de vida e +25 de colete")
			else:
				for k: String in [Dados.d.primaria, "pistola"]:
					var a: Dictionary = Dados.ARMAS[k]
					jogador.reservas[k] = mini(int(jogador.reservas[k]) + int(a.pente) * 2, int(a.reserva))
				hud.avisar("Munição")
			jogador.sons.troca.play()
			item_pego.emit(m.get_meta("tipo"))
			itens.remove_at(i)
			m.queue_free()

func _janela(titulo: String, linhas: Array, botoes: Array) -> void:
	if janela:
		janela.queue_free()
	janela = ColorRect.new()
	janela.color = Color(0.01, 0.015, 0.02, 0.72)
	janela.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	janela.process_mode = Node.PROCESS_MODE_ALWAYS
	var modelo := Lobby.new()
	janela.theme = modelo._tema()
	modelo.free()
	tela.add_child(janela)
	var meio := CenterContainer.new()
	meio.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	janela.add_child(meio)
	var p := PanelContainer.new()
	p.custom_minimum_size.x = 620
	meio.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	p.add_child(v)
	var t := Label.new()
	t.text = titulo
	t.add_theme_font_size_override("font_size", 44)
	v.add_child(t)
	for l: Array in linhas:
		var h := HBoxContainer.new()
		var a := Label.new()
		a.text = l[0]
		a.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(a)
		var b := Label.new()
		b.text = str(l[1])
		b.add_theme_color_override("font_color", Color(1.0, 0.62, 0.25))
		h.add_child(b)
		v.add_child(h)
	for b: Array in botoes:
		var q := Button.new()
		q.text = b[0]
		q.custom_minimum_size.y = 66
		q.pressed.connect(b[1])
		v.add_child(q)

func pausar() -> void:
	if estado != "partida":
		return
	estado = "pausa"
	hud.soltar_tudo()
	hud.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = true
	_janela("Pausa", regra.linhas_pausa() if regra and regra.has_method("linhas_pausa") else [["Onda", onda], ["Pontos", pontos]], [["Continuar", continuar], ["Sair para o lobby", ir_lobby]])

func continuar() -> void:
	get_tree().paused = false
	estado = "partida"
	janela.queue_free()
	janela = null
	hud.visible = true
	if not DisplayServer.is_touchscreen_available():
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func terminar(venceu: bool) -> void:
	if estado != "partida":
		return
	estado = "fim"
	jogador.ativo = false
	hud.soltar_tudo()
	hud.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var mult: float = [1.0, 1.5, 2.0][dificuldade]
	var cred := int((pontos * 0.12 + (300 if venceu else 40)) * mult)
	var xp := int(pontos * 0.25 * mult)
	var recorde := pontos > int(Dados.d.recorde)
	Dados.d.creditos = int(Dados.d.creditos) + cred
	Dados.d.xp = int(Dados.d.xp) + xp
	Dados.d.abates = int(Dados.d.abates) + abates
	Dados.d.criticos = int(Dados.d.criticos) + criticos
	Dados.d.partidas = int(Dados.d.partidas) + 1
	if venceu:
		Dados.d.vitorias = int(Dados.d.vitorias) + 1
	Dados.d.recorde = maxi(int(Dados.d.recorde), pontos)
	Dados.salvar()
	partida_acabou.emit(venceu, {pontos = pontos, abates = abates, criticos = criticos, ondas = onda, tempo = tempo, modo = modo, dificuldade = dificuldade, creditos = cred, xp = xp})
	var prec := 100 * jogador.acertos / maxi(jogador.tiros, 1)
	_janela("Reator salvo" if venceu else "Você caiu na onda %d" % maxi(onda, 1), [
		["Pontos" + (" (novo recorde)" if recorde else ""), pontos], ["Robôs destruídos", abates], ["Pontos fracos", criticos],
		["Precisão", str(prec) + "%"], ["Experiência", "+" + str(xp)], ["Créditos", "+" + str(cred)],
	], [["Jogar de novo", _repetir], ["Voltar ao lobby", ir_lobby]])

func _repetir() -> void:
	var m := modo
	var dif := dificuldade
	ir_lobby()
	comecar(m, dif)

func _notification(q: int) -> void:
	if q == NOTIFICATION_APPLICATION_PAUSED or q == NOTIFICATION_WM_GO_BACK_REQUEST:
		pausar()

func aplicar_ajustes() -> void:
	var q := int(Dados.d.qualidade)
	escala = [0.6, 0.8, 1.0][q]
	var j := get_viewport()
	j.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	j.scaling_3d_scale = escala
	j.msaa_3d = Viewport.MSAA_DISABLED if q == 0 else (Viewport.MSAA_2X if q == 1 else Viewport.MSAA_4X)
	j.mesh_lod_threshold = [4.0, 2.0, 1.0][q]
	Engine.max_fps = 60
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(float(Dados.d.volume), 0.0001)))
	if cenario:
		cenario.world_environment.environment.glow_enabled = q > 0
		var m: AudioStreamPlayer = cenario.get_node("Music")
		m.volume_db = linear_to_db(maxf(float(Dados.d.musica), 0.0001)) - 8.0
	ajustes_mudaram.emit()

# se o celular não acompanhar, baixa a resolução 3D sozinho
func _adaptar(dt: float) -> void:
	fps_t += dt
	if fps_t < 2.0:
		return
	fps_t = 0.0
	if estado != "partida" or testando():
		return
	var f := Engine.get_frames_per_second()
	var j := get_viewport()
	if f < 45 and j.scaling_3d_scale > 0.46:
		j.scaling_3d_scale = maxf(j.scaling_3d_scale - 0.07, 0.45)
	elif f > 57 and j.scaling_3d_scale < escala:
		j.scaling_3d_scale = minf(j.scaling_3d_scale + 0.03, escala)

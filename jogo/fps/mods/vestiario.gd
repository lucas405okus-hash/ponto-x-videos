extends Node
# Vestiário: sala para escolher personagem e provar skins, e o giro com o dedo no lobby.
const Sala := preload("res://fps/mods/vestiario/sala.gdshader")
const Editor := preload("res://fps/mods/vestiario/editor_hud.gd")
const LUGAR := Vector3(0, 320, 0)
const ANIMAS := [["parado", "Parado"], ["andar", "Andar"], ["correr", "Correr"], ["atirar", "Atirar"], ["exibir", "Pose"]]
var g: Node
var sala: Node3D
var cam := Camera3D.new()
var pecas: Array[ShaderMaterial] = []
var dentro := false
var nome := ""
var skin := ""
var anima := "exibir"
var dedos := {}
var giro := 0.0
var inercia := 0.0
var perto := 0.0
var aperto := 0.0
var editor: Control
var _exposto := -1.0
var _quem: Node3D

func _ready() -> void:
	g.lobby_abriu.connect(func(l: Control) -> void:
		dentro = false
		l.ver.connect(_ver))
	if g.lobby:
		g.lobby.ver.connect(_ver)

func _fazer_sala() -> void:
	sala = Node3D.new()
	g.vitrine.add_child(sala)
	sala.global_position = LUGAR
	var formas: Array = []
	var chao := PlaneMesh.new()
	chao.size = Vector2(12, 12)
	var parede := CylinderMesh.new()
	parede.top_radius = 5.0
	parede.bottom_radius = 5.0
	parede.height = 4.2
	parede.radial_segments = 44
	parede.rings = 0
	var podio := CylinderMesh.new()
	podio.top_radius = 0.9
	podio.bottom_radius = 0.95
	podio.height = 0.1
	podio.radial_segments = 48
	podio.rings = 0
	formas = [[chao, Vector3.ZERO], [parede, Vector3(0, 2.1, 0)], [podio, Vector3(0, 0.05, 0)]]
	for i in 3:
		var m := MeshInstance3D.new()
		m.mesh = formas[i][0]
		m.position = formas[i][1]
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		var mt := ShaderMaterial.new()
		mt.shader = Sala
		mt.set_shader_parameter("parte", i)
		m.material_override = mt
		pecas.append(mt)
		sala.add_child(m)
	cam.fov = 34
	cam.far = 40
	sala.add_child(cam)

func _ver(o_que: String, _v: String) -> void:
	if g.lobby.aba != "operador":
		if dentro:
			dentro = false
			g.cam_lobby.current = true
			g.qual_operador = ""
			g._trocar_operador()
			g.operador.visible = o_que == "operador"
		perto = 0.0
		return
	if not sala:
		_fazer_sala()
	if not dentro:
		dentro = true
		nome = Dados.extra("personagens", "operador", "lince")
		skin = g.mods.personagens.skin_de(nome)
		anima = "exibir"
		giro = 0.0
		inercia = 0.0
	cam.current = true
	provar()

func provar() -> void:
	if g.qual_operador != nome + ":" + skin or g.operador.global_position.y < 200.0:
		g.vestir_operador(nome, skin)
		g.operador.global_position = LUGAR + Vector3.UP * 0.1
		for m: SpringBoneSimulator3D in g.operador.find_children("*", "SpringBoneSimulator3D", true, false):
			m.reset()
	g.mods.personagens.tocar(g.operador, anima, 0.15)
	var s: Dictionary = g.mods.personagens.SKINS[skin]
	for p in pecas:
		p.set_shader_parameter("luz", s.get("borda", Color(1.0, 0.52, 0.13)) if skin != "sakura" else Color("ff6fa5"))

# painel da aba, chamado pelo lobby
func desenhar(l: Control) -> void:
	var ps: Node = g.mods.personagens
	var h: HBoxContainer = l._linha()
	for k: String in ps.NOMES:
		if not ps.NOMES[k].inimigo:
			l._bot(h, ps.NOMES[k].nome, func() -> void:
				nome = k
				skin = ps.skin_de(k)
				l.abrir("operador"), k == nome)
	var gr := GridContainer.new()
	gr.columns = 3
	gr.add_theme_constant_override("h_separation", 8)
	gr.add_theme_constant_override("v_separation", 8)
	l.painel.add_child(gr)
	for k: String in ps.SKINS:
		var s: Dictionary = ps.SKINS[k]
		var tem: bool = ps.tem_skin(nome, k)
		var b: Button = l._bot(gr, s.nome + ("" if tem else "\n%d créditos" % int(s.preco)), func() -> void:
			skin = k
			l.abrir("operador"), k == skin)
		b.custom_minimum_size = Vector2(150, 68)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.add_theme_font_size_override("font_size", 21)
		if s.has("borda"):
			var amostra := HBoxContainer.new()
			amostra.mouse_filter = Control.MOUSE_FILTER_IGNORE
			amostra.add_theme_constant_override("separation", 0)
			amostra.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
			amostra.offset_top = -7
			b.add_child(amostra)
			for c: Color in [s.cor, s.forro, s.borda]:
				var q := ColorRect.new()
				q.color = c
				q.mouse_filter = Control.MOUSE_FILTER_IGNORE
				q.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				q.custom_minimum_size.y = 7
				amostra.add_child(q)
	var usando: bool = nome == Dados.extra("personagens", "operador", "lince") and skin == ps.skin_de(nome)
	if ps.tem_skin(nome, skin):
		l._bot(l.painel, "Em uso" if usando else "Usar no jogo", func() -> void:
			_usar()
			l.abrir("operador"), usando)
	else:
		var preco := int(ps.SKINS[skin].preco)
		l._bot(l.painel, "Comprar e usar por %d créditos" % preco if int(Dados.d.creditos) >= preco else "Faltam %d créditos (ganhe jogando)" % (preco - int(Dados.d.creditos)), func() -> void:
			if ps.comprar_skin(nome, skin):
				_usar()
			l.abrir("operador"), false, int(Dados.d.creditos) >= preco)
	h = l._linha()
	for a: Array in ANIMAS:
		var b: Button = l._bot(h, a[1], func() -> void:
			anima = a[0]
			l.abrir("operador"), a[0] == anima)
		b.add_theme_font_size_override("font_size", 20)
	l._texto("%s, %s. " % [ps.NOMES[nome].nome, ps.NOMES[nome].papel.to_lower()] + "Arraste o personagem para girar. Dois dedos aproximam.")

func _usar() -> void:
	Dados.guardar("personagens", "operador", nome)
	Dados.guardar("personagens", "skin_" + nome, skin)
	Dados.salvar()

func abrir_editor() -> void:
	if editor or g.lobby == null:
		return
	editor = Editor.new()
	editor.theme = g.lobby.theme
	g.tela.add_child(editor)
	g.lobby.visible = false
	editor.fechou.connect(func() -> void:
		editor.queue_free()
		editor = null
		g.lobby.visible = true)

# ---------- girar com o dedo ----------
func _pode() -> bool:
	return g.estado == "lobby" and g.lobby and g.lobby.visible and editor == null

func _livre(p: Vector2) -> bool:
	return p.x > 310.0 and p.x < g.lobby.size.x - 610.0 and p.y > 100.0

func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed and _pode() and _livre(e.position):
			dedos[e.index] = e.position
			inercia = 0.0
			aperto = _vao()
		elif not e.pressed:
			dedos.erase(e.index)
			aperto = _vao()
	elif e is InputEventScreenDrag and dedos.has(e.index):
		dedos[e.index] = e.position
		if dedos.size() == 1:
			giro += e.relative.x * 0.011
			inercia = clampf(e.relative.x * 0.011 * 60.0, -9.0, 9.0)
		else:
			var v := _vao()
			if aperto > 0.0:
				perto = clampf(perto + (v - aperto) / 380.0, 0.0, 1.0)
			aperto = v

func _vao() -> float:
	var v := dedos.values()
	return v[0].distance_to(v[1]) if v.size() > 1 else 0.0

func _process(dt: float) -> void:
	if g.estado != "lobby" or g.operador == null:
		dedos.clear()
		return
	if g.operador != _quem:
		_quem = g.operador
		_exposto = -1.0
		if not dentro:
			giro = 0.0
	var am: Environment = g.vitrine.get_world_3d().environment
	var e := clampf(2.8 / am.tonemap_exposure, 0.2, 1.0) if am else 1.0
	if not is_equal_approx(e, _exposto):
		_exposto = e
		g.mods.personagens.expor(g.operador, e)
		for p in pecas:
			p.set_shader_parameter("expo", e)
	if dedos.is_empty():
		giro += inercia * dt
		inercia = move_toward(inercia * exp(-2.4 * dt), 0.0, dt * 0.15)
	if g.expo.visible and g.expo.get_child_count() > 0:
		if not dedos.is_empty() or absf(inercia) > 0.01:
			g.expo.rotate_y(giro)
		giro = 0.0
		return
	if dentro:
		g.operador.rotation.y = giro + 0.25
		var frente: Vector3 = g.operador.global_basis.z
		var v: float = {"andar": 0.45, "correr": 1.15}.get(anima, 0.0)
		g.mods.personagens.vento(g.operador, -frente * v)
		var d := lerpf(3.7, 1.55, perto)
		var alvo := Vector3(0, lerpf(1.02, 1.55, perto), 0)
		# o painel ocupa a direita: a câmera desloca o personagem para o vão livre
		var tela: Vector2 = g.lobby.size
		var desvio := (310.0 + tela.x - 610.0) * 0.5 / tela.x - 0.5
		cam.position = alvo + Vector3(0, 0.12, d)
		cam.rotation.x = -0.12 / d
		cam.h_offset = -desvio * 2.0 * d * tan(deg_to_rad(cam.fov * 0.5)) * tela.x / tela.y
	else:
		g.operador.rotation.y = g.giro_base + giro

func testar(t: Node) -> void:
	var ps: Node = g.mods.personagens
	Dados.d.creditos = 5000
	Dados.d.extras.erase("personagens.compradas")
	Dados.guardar("personagens", "operador", "lince")
	Dados.guardar("personagens", "skin_lince", "padrao")
	g.lobby.abrir("jogar")
	await _esperar(0.5)
	await t.foto("lobby")
	var y0: float = g.operador.rotation.y
	var meio := Vector2((310.0 + g.lobby.size.x - 610.0) * 0.5, 400)
	_dedo(meio, true)
	for i in 10:
		var d := InputEventScreenDrag.new()
		d.relative = Vector2(12, 0)
		d.position = meio + d.relative * (i + 1)
		_input(d)
		await get_tree().process_frame
	t.confere("arrastar gira o personagem", absf(angle_difference(y0, g.operador.rotation.y)) > 0.8)
	_dedo(meio, false)
	var y1: float = g.operador.rotation.y
	await _esperar(0.2)
	t.confere("gira mais um pouco ao soltar", absf(angle_difference(y1, g.operador.rotation.y)) > 0.05)
	_dedo(Vector2(g.lobby.size.x - 200, 400), true)
	t.confere("toque no painel nao gira", dedos.is_empty())
	g.lobby.abrir("operador")
	await _esperar(0.3)
	t.confere("vestiario abre a sala", cam.current and g.operador.global_position.y > 200)
	for k: String in ps.NOMES:
		if ps.NOMES[k].inimigo:
			continue
		for s: String in ps.SKINS:
			nome = k
			skin = s
			anima = "exibir" if s in ["padrao", "sakura"] else "correr"
			giro = {"noite": 0.9, "imperial": 2.4, "deserto": 2.6}.get(s, 0.0)
			inercia = 0.0
			g.lobby.abrir("operador")
			await _esperar(1.3)
			var molas: Array = g.operador.find_children("*", "SpringBoneSimulator3D", true, false)
			t.confere("%s %s roupa solta" % [k, s], molas.size() == (0 if ps.SKINS[s].roupa == "" else 1))
			if not molas.is_empty():
				var esq: Skeleton3D = molas[0].get_parent()
				var longe := 0.0
				var mexeu := 0.0
				for b in esq.get_bone_count():
					if esq.get_bone_name(b).begins_with("pano"):
						var p := esq.get_bone_global_pose(b).origin
						longe = maxf(longe, p.distance_to(Vector3(0, 1, 0)) if p.is_finite() else 99.0)
						mexeu = maxf(mexeu, p.distance_to(esq.get_bone_global_rest(b).origin))
				t.confere("%s %s roupa balanca e nao foge (%.2f, %.2f)" % [k, s, mexeu, longe], longe < 1.9 and mexeu > 0.02)
			await t.foto("%s_%s" % [k, s])
	nome = "lince"
	skin = "noite"
	t.confere("skin paga comeca trancada", not ps.tem_skin(nome, skin))
	t.confere("compra a skin", ps.comprar_skin(nome, skin) and ps.tem_skin(nome, skin) and int(Dados.d.creditos) == 3800)
	_usar()
	g.lobby.abrir("jogar")
	await _esperar(0.4)
	t.confere("lobby volta com a skin escolhida", g.cam_lobby.current and g.qual_operador == "lince:noite" and g.operador.global_position.y < 200)
	await t.foto("lobby_skin")
	# editor do HUD
	abrir_editor()
	await _esperar(0.2)
	await editor.testar(t)
	await _esperar(0.1)
	t.confere("editor fecha e volta ao lobby", editor == null and g.lobby.visible)
	Dados.d.extras.erase("hud.lugares")
	Dados.d.extras.erase("hud.opaco")

func _dedo(p: Vector2, liga: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.position = p
	e.pressed = liga
	_input(e)

# desenha só o fim da espera: sem placa de vídeo cada quadro custa caro (precisa de --fixed-fps)
func _esperar(s: float) -> void:
	RenderingServer.render_loop_enabled = false
	for i in int(s * 60.0):
		await get_tree().process_frame
	RenderingServer.render_loop_enabled = true
	for i in 4:
		await get_tree().process_frame

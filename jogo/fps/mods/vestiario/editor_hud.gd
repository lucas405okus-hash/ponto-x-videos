extends "res://fps/hud.gd"
# Editor do HUD: mostra os botões de verdade; arrastar muda o lugar, Menor/Maior muda o tamanho.
signal fechou
const ROTULOS := {"tiro": "Atirar", "tiro2": "Atirar (esquerda)", "mira": "Mirar", "pulo": "Pular", "agacha": "Abaixar", "recarga": "Recarregar", "granada": "Granada", "kit": "Kit de vida", "corre": "Correr", "pausa": "Pausa"}
var escolhido := ""
var dedo := -1
var folga := Vector2.ZERO
var caixa := PanelContainer.new()
var aviso := Label.new()
var bt_opaco: Button
var bt_menor: Button
var bt_maior: Button
var guardado := {}

func _ready() -> void:
	super()
	mouse_filter = MOUSE_FILTER_STOP
	j = Player.new()
	for a: String in Dados.ARMAS:
		j.municao[a] = int(Dados.ARMAS[a].pente)
		j.reservas[a] = 90
	guardado = Dados.extra("hud", "lugares", {}).duplicate(true)
	add_child(caixa)
	caixa.set_anchors_and_offsets_preset(PRESET_CENTER)
	caixa.grow_horizontal = GROW_DIRECTION_BOTH
	caixa.grow_vertical = GROW_DIRECTION_BOTH
	caixa.offset_top = -110
	caixa.offset_bottom = -110
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	caixa.add_child(v)
	aviso.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(aviso)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	v.add_child(h)
	bt_menor = _bt(h, "Menor", tamanho.bind(-0.1))
	bt_maior = _bt(h, "Maior", tamanho.bind(0.1))
	bt_opaco = _bt(h, "", _transparencia)
	h = HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	v.add_child(h)
	_bt(h, "Voltar ao padrão", _padrao)
	_bt(h, "Cancelar", func() -> void:
		Dados.guardar("hud", "lugares", guardado)
		fechou.emit())
	_bt(h, "Salvar", func() -> void:
		Dados.salvar()
		fechou.emit())
	_mostrar()

func _exit_tree() -> void:
	if j:
		j.free()
		j = null

func _bt(pai: Node, s: String, f: Callable) -> Button:
	var b := Button.new()
	b.text = s
	b.custom_minimum_size = Vector2(130, 56)
	b.size_flags_horizontal = SIZE_EXPAND_FILL
	b.pressed.connect(f)
	pai.add_child(b)
	return b

func _mostrar() -> void:
	montar_botoes()
	aviso.text = "Arraste os botões para onde quiser" if escolhido == "" else ROTULOS.get(escolhido, escolhido) + ": arraste ou mude o tamanho"
	bt_menor.disabled = escolhido == ""
	bt_maior.disabled = escolhido == ""
	bt_opaco.text = "Visível %d%%" % roundi(opaco * 100)
	queue_redraw()

func _transparencia() -> void:
	Dados.guardar("hud", "opaco", 1.0 if opaco < 0.45 else snappedf(opaco - 0.2, 0.1))
	_mostrar()

func _padrao() -> void:
	Dados.guardar("hud", "lugares", {})
	Dados.guardar("hud", "opaco", 1.0)
	escolhido = ""
	_mostrar()

func _por(k: String, p: Vector2, esc: float) -> void:
	var l: Dictionary = Dados.extra("hud", "lugares", {}).duplicate(true)
	var a := size - Vector2(margem.x + margem.z, margem.y + margem.w)
	l[k] = [(p.x - margem.x) / a.x, (p.y - margem.y) / a.y, clampf(esc, 0.6, 1.8)]
	Dados.guardar("hud", "lugares", l)
	_mostrar()

func tamanho(d: float) -> void:
	if escolhido != "":
		_por(escolhido, botoes[escolhido][0], botoes[escolhido][2] + d)

func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if not e.pressed:
			if e.index == dedo:
				dedo = -1
		elif dedo < 0 and not caixa.get_global_rect().has_point(e.position):
			var melhor := 1.25
			for k: String in botoes:
				if k == "troca":
					continue
				var d: float = e.position.distance_to(botoes[k][0]) / float(botoes[k][1])
				if d < melhor:
					melhor = d
					escolhido = k
					dedo = e.index
					folga = botoes[k][0] - e.position
			_mostrar()
	elif e is InputEventScreenDrag and e.index == dedo:
		_por(escolhido, e.position + folga, botoes[escolhido][2])

func _process(_dt: float) -> void:
	if size != _tam:
		_mostrar()

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.045, 0.055, 0.075))
	for x in range(0, int(size.x), 80):
		draw_line(Vector2(x, 0), Vector2(x, size.y), Color(1, 1, 1, 0.035), 1.0)
	for y in range(0, int(size.y), 80):
		draw_line(Vector2(0, y), Vector2(size.x, y), Color(1, 1, 1, 0.035), 1.0)
	var guia := Color(1, 1, 1, 0.3)
	for r: Array in [[area_mapa(), "Mapa"], [_area_troca(), "Arma"], [Rect2(size.x * 0.5 - 190, size.y - margem.w - 62, 380, 44), "Vida"]]:
		draw_rect(r[0], guia, false, 2.0)
		txt(r[0].get_center() + Vector2(0, 8), r[1], 22, guia, HORIZONTAL_ALIGNMENT_CENTER)
	_toques()
	if escolhido != "":
		draw_arc(botoes[escolhido][0], float(botoes[escolhido][1]) + 8.0, 0, TAU, 48, LARANJA, 4.0)

func testar(t: Node) -> void:
	var p0: Vector2 = botoes.pulo[0]
	var alvo := size * Vector2(0.62, 0.8)
	_dedo(p0, true)
	var d := InputEventScreenDrag.new()
	d.position = alvo
	_input(d)
	_dedo(alvo, false)
	t.confere("arrastar move o botao", botoes.pulo[0].distance_to(alvo) < 3.0)
	var r0: float = botoes.pulo[1]
	tamanho(0.3)
	t.confere("maior aumenta o botao", botoes.pulo[1] > r0 * 1.25)
	_dedo(botoes.corre[0], true)
	d.position = Vector2(-200, 5000)
	_input(d)
	_dedo(d.position, false)
	var b: Array = botoes.corre
	t.confere("nao sai da tela", b[0].x >= b[1] - 1 and b[0].y <= size.y - b[1] + 1)
	await t.foto("editor")
	var h: Control = load("res://fps/hud.gd").new()
	g_pai().add_child(h)
	h.size = size
	h.montar_botoes()
	t.confere("o jogo usa o lugar escolhido", h.botoes.pulo[0].distance_to(alvo) < 3.0 and h.botoes.pulo[1] > r0 * 1.25)
	h.queue_free()
	_padrao()
	t.confere("volta ao padrao", botoes.pulo[0].distance_to(p0) < 1.0)
	_transparencia()
	t.confere("transparencia", is_equal_approx(opaco, 0.8))
	fechou.emit.call_deferred()

func g_pai() -> Node:
	return get_parent()

func _dedo(p: Vector2, liga: bool) -> void:
	var e := InputEventScreenTouch.new()
	e.position = p
	e.pressed = liga
	_input(e)

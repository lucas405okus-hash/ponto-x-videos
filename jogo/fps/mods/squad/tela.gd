extends Control
# Tela do Contra Squad: placar, dinheiro, feed, nomes, loja da base, observador e resultado.
const LobbyTela := preload("res://fps/lobby.gd")
const AZUL := Color(0.3, 0.72, 1.0)
const RUBRO := Color(1.0, 0.27, 0.2)
const VERDE := Color(0.4, 1.0, 0.55)
const FUNDO := Color(0.02, 0.03, 0.04, 0.6)
const CENTRO := HORIZONTAL_ALIGNMENT_CENTER
const DIREITA := HORIZONTAL_ALIGNMENT_RIGHT

var sq: Node
var loja: PanelContainer
var titulo: Label
var botoes := {}
var olhar: HBoxContainer
var olhado: Label

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	var modelo := LobbyTela.new()
	theme = modelo._tema()
	modelo.free()
	_montar_loja()
	olhar = HBoxContainer.new()
	olhar.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
	olhar.offset_left = -330
	olhar.offset_right = 330
	olhar.offset_top = -96
	olhar.offset_bottom = -30
	olhar.add_theme_constant_override("separation", 14)
	add_child(olhar)
	olhado = Label.new()
	olhado.size_flags_horizontal = SIZE_EXPAND_FILL
	olhado.horizontal_alignment = CENTRO
	olhado.add_theme_stylebox_override("normal", modelo_fundo())
	olhar.add_child(olhado)
	_botao(olhar, "Trocar aliado", func() -> void: sq.observar(null))
	_botao(olhar, "Pausa", sq.g.pausar)
	olhar.visible = false

func modelo_fundo() -> StyleBoxFlat:
	var f := StyleBoxFlat.new()
	f.bg_color = FUNDO
	f.set_corner_radius_all(6)
	f.set_content_margin_all(16)
	return f

func _botao(pai: Node, s: String, f: Callable) -> Button:
	var b := Button.new()
	b.text = s
	b.custom_minimum_size = Vector2(150, 64)
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(f)
	pai.add_child(b)
	return b

func _montar_loja() -> void:
	loja = PanelContainer.new()
	loja.set_anchors_and_offsets_preset(PRESET_CENTER)
	loja.offset_left = -520
	loja.offset_right = 520
	loja.offset_top = -218
	loja.offset_bottom = 310
	add_child(loja)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	loja.add_child(v)
	var topo := HBoxContainer.new()
	v.add_child(topo)
	titulo = Label.new()
	titulo.size_flags_horizontal = SIZE_EXPAND_FILL
	titulo.add_theme_font_size_override("font_size", 32)
	topo.add_child(titulo)
	_botao(topo, "Pronto", func() -> void: abrir_loja(false))
	for grupo: Array in [sq.PRECOS.keys(), sq.ITENS.keys()]:
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 10)
		h.size_flags_vertical = SIZE_EXPAND_FILL
		v.add_child(h)
		for o: String in grupo:
			var b := _botao(h, "", _compra.bind(o))
			b.size_flags_horizontal = SIZE_EXPAND_FILL
			b.size_flags_vertical = SIZE_EXPAND_FILL
			b.add_theme_font_size_override("font_size", 21)
			b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			var fundo := StyleBoxFlat.new()
			fundo.bg_color = Color(0.1, 0.15, 0.2, 0.95)
			fundo.border_color = Color(AZUL, 0.55)
			fundo.set_border_width_all(2)
			fundo.set_corner_radius_all(6)
			fundo.set_content_margin_all(8)
			b.add_theme_stylebox_override("normal", fundo)
			botoes[o] = b

func _compra(o: String) -> void:
	if not sq.comprar(o):
		sq.g.hud.avisar("Não dá: " + sq.impede(o))
	_atualizar()

func _atualizar() -> void:
	if sq.eu == null:
		return
	titulo.text = "Loja da base    $ %d" % sq.eu.dinheiro
	for o: String in botoes:
		var b: Button = botoes[o]
		var porque: String = sq.impede(o)
		var nome: String = Dados.ARMAS[o].nome if Dados.ARMAS.has(o) else sq.ITENS[o].nome
		var que: String = Dados.ARMAS[o].tipo if Dados.ARMAS.has(o) else sq.ITENS[o].texto
		b.text = "%s\n%s\n%s" % [nome, que, "$ %d" % sq.preco(o) if porque in ["", "falta dinheiro"] else porque]
		b.disabled = porque != ""

func loja_aberta() -> bool:
	return loja.visible

func abrir_loja(sim: bool) -> void:
	sim = sim and sq.fase == "compra" and not sq.so_bots
	loja.visible = sim
	if sq.fase == "compra" or not sim:
		sq.g.hud.so_camadas = sim or sq.observado != null
	if sim:
		sq.g.hud.soltar_tudo()
		_atualizar()
	if not DisplayServer.is_touchscreen_available():
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if sim or sq.observado != null else Input.MOUSE_MODE_CAPTURED

func nova_fase() -> void:
	abrir_loja(sq.fase == "compra")
	olhar.visible = sq.observado != null and not sq.so_bots
	if sq.observado:
		olhado.text = "Observando " + sq.observado.nome
	if sq.fase == "compra" and not sq.g.hud.extras.has("loja"):
		sq.g.hud.extras["loja"] = {lugar = func(h: Control) -> Array: return [Vector2(h.size.x * 0.5, h.margem.y + 176), 40.0], acao = abrir_loja.bind(true), desenha = _icone_loja}
		sq.g.hud.montar_botoes()
	elif sq.fase != "compra" and sq.g.hud.extras.has("loja"):
		sq.g.hud.extras.erase("loja")
		sq.g.hud.montar_botoes()

func _process(_dt: float) -> void:
	# a pausa devolve o cursor ao jogo; com a loja aberta ele precisa ficar solto
	if (loja.visible or olhar.visible) and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and sq.g.estado == "partida":
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE

# ---------- ícones dos botões ----------
func icone_parede(h: Control) -> void:
	var b := Color(1, 1, 1, 0.92)
	h.draw_rect(Rect2(-20, -15, 40, 30), Color(AZUL, 0.55))
	h.draw_rect(Rect2(-20, -15, 40, 30), b, false, 3.0)
	h.draw_line(Vector2(-20, 0), Vector2(20, 0), b, 2.0)
	h.draw_line(Vector2(0, -15), Vector2(0, 0), b, 2.0)
	h.draw_line(Vector2(-9, 0), Vector2(-9, 15), b, 2.0)
	h.draw_line(Vector2(9, 0), Vector2(9, 15), b, 2.0)
	h._contador(Vector2(28, -28), sq.eu.paredes if sq.eu else 0)

func _icone_loja(h: Control) -> void:
	h.txt(Vector2(0, 8), "Loja", 24, Color.WHITE, CENTRO)

# ---------- desenho ----------
func desenhar(h: Control) -> void:
	if sq.eu == null:
		return
	var c := Vector2(h.size.x * 0.5, h.margem.y)
	_placar(h, c)
	_nomes(h)
	_radar(h)
	_feed(h)
	if not loja.visible:
		h.txt(Vector2(h.size.x - h.margem.z - 96, h.margem.y + 56), "$ %d" % sq.eu.dinheiro, 28, Color(1.0, 0.82, 0.3), DIREITA)
	var meio: Vector2 = h.size * 0.5
	match sq.fase:
		"compra":
			if not loja.visible:
				h.txt(c + Vector2(0, 112), "O combate começa em %d" % ceili(maxf(sq.resta, 0.0)), 26, AZUL, CENTRO)
			else:
				h.txt(c + Vector2(0, 112), "Rodada %d   %s" % [sq.rodada, sq.recado], 26, AZUL, CENTRO)
		"fim_rodada":
			var ganhou: bool = sq.ultimo_vencedor == 0
			h.draw_rect(Rect2(0, meio.y - 120, h.size.x, 130), Color(0, 0, 0, 0.55))
			h.txt(Vector2(meio.x, meio.y - 58), "Rodada vencida" if ganhou else "Rodada perdida", 56, AZUL if ganhou else RUBRO, CENTRO)
			h.txt(Vector2(meio.x, meio.y - 16), sq.recado, 26, Color(1, 1, 1, 0.85), CENTRO)
		"combate":
			_combate(h, c, meio)

func _placar(h: Control, c: Vector2) -> void:
	h.draw_rect(Rect2(c.x - 176, c.y + 10, 352, 56), FUNDO)
	h.draw_rect(Rect2(c.x - 176, c.y + 64, 176, 3), AZUL)
	h.draw_rect(Rect2(c.x, c.y + 64, 176, 3), RUBRO)
	var s := ceili(maxf(sq.resta, 0.0))
	h.txt(c + Vector2(0, 44), "%d:%02d" % [s / 60, s % 60], 30, Color(1.0, 0.55, 0.16) if sq.zona_t > 0.0 else Color.WHITE, CENTRO)
	h.txt(c + Vector2(0, 61), "rodada %d" % sq.rodada, 15, Color(1, 1, 1, 0.7), CENTRO)
	for t in 2:
		var lado := -1.0 if t == 0 else 1.0
		h.txt(c + Vector2(66 * lado, 53), str(sq.placar[t]), 40, AZUL if t == 0 else RUBRO, CENTRO)
		var i := 0
		for m: RefCounted in sq.membros_de(t):
			var p := c + Vector2((98 + i * 21) * lado, 38)
			var cor := AZUL if t == 0 else RUBRO
			if not m.vivo:
				h.draw_circle(p, 7.0, Color(1, 1, 1, 0.16))
			elif m.caido:
				h.draw_arc(p, 6.5, 0, TAU, 16, Color(1.0, 0.7, 0.2), 3.0)
			else:
				h.draw_circle(p, 7.5, cor)
			i += 1

func _combate(h: Control, c: Vector2, meio: Vector2) -> void:
	var eu: RefCounted = sq.eu
	var onde: Vector3 = sq.j.global_position
	if sq.zona_t > 0.0 and (eu.vivo or sq.so_bots):
		var d := Vector2(onde.x - sq.zona_c.x, onde.z - sq.zona_c.z).length()
		if d > sq.zona_r:
			h.txt(c + Vector2(0, 132), "Fora da zona: volte %d m" % ceili(d - sq.zona_r), 28, RUBRO, CENTRO)
	if eu.caido:
		h.draw_rect(Rect2(meio.x - 250, meio.y - 46, 500, 96), FUNDO)
		if eu.levanta_t > 0.0:
			h.txt(meio + Vector2(0, -6), "Um aliado está levantando você", 26, VERDE, CENTRO)
			h.barra(meio + Vector2(-200, 16), 400, 14, eu.levanta_t / sq.TEMPO_LEVANTAR, VERDE)
		else:
			h.txt(meio + Vector2(0, -6), "Você caiu. Espere um aliado: %d s" % ceili(eu.caido_t), 26, Color(1.0, 0.75, 0.3), CENTRO)
			h.barra(meio + Vector2(-200, 16), 400, 14, eu.caido_t / sq.TEMPO_CAIDO, Color(1.0, 0.6, 0.2))
		return
	if not eu.de_pe() or sq.so_bots:
		return
	for m: RefCounted in sq.membros_de(0):
		if m.caido and m != eu and m.corpo.global_position.distance_to(onde) < 1.9:
			h.txt(meio + Vector2(0, 148), "Levantando " + m.nome, 24, VERDE, CENTRO)
			h.barra(meio + Vector2(-130, 160), 260, 12, m.levanta_t / sq.TEMPO_LEVANTAR, VERDE)
			return

func _nomes(h: Control) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	for m: RefCounted in sq.membros:
		if not m.vivo or m.corpo is Player or m == sq.observado:
			continue
		if m.time == 1 and not m.caido:
			continue
		if m.time == 1 and m.corpo.get_meta("oculto", false):
			continue
		var p: Vector3 = m.corpo.global_position + Vector3.UP * (0.9 if m.caido else 2.05)
		if cam.is_position_behind(p):
			continue
		var t := cam.unproject_position(p)
		var d := cam.global_position.distance_to(p)
		var tam := clampi(roundi(26.0 - d * 0.35), 16, 24)
		var cor := RUBRO if m.time == 1 else AZUL
		if m.caido:
			h.txt(t, ("%s caído %d s" % [m.nome, ceili(m.caido_t)]) if m.time == 0 else "caído", tam, Color(1.0, 0.72, 0.25), CENTRO)
			continue
		h.txt(t, m.nome, tam, cor, CENTRO)
		var l := 54.0 if d < 25.0 else 36.0
		h.barra(t + Vector2(-l * 0.5, 5), l, 5, m.vida() / 100.0, cor)

func _radar(h: Control) -> void:
	var c := Vector2(112 + h.margem.x, 112 + h.margem.y)
	if h.so_camadas and sq.observado:
		h._radar(c, 82.0)
	elif h.so_camadas:
		return
	var o: Vector3 = sq.j.global_position
	for m: RefCounted in sq.membros_de(0):
		if m.corpo is Player or not m.vivo or m == sq.observado:
			continue
		var v: Vector3 = m.corpo.global_position - o
		var p := c + (Vector2(v.x, v.z).rotated(sq.j.giro) * 82.0 / 45.0).limit_length(72.0)
		if m.caido:
			h.draw_arc(p, 6.0, 0, TAU, 14, Color(1.0, 0.72, 0.25), 3.0)
		else:
			h.draw_circle(p, 5.5, AZUL)
	if sq.zona_t > 0.0:
		var v: Vector3 = sq.zona_c - o
		var p := c + (Vector2(v.x, v.z).rotated(sq.j.giro) * 82.0 / 45.0).limit_length(74.0)
		h.draw_arc(p, 5.0, 0, TAU, 14, Color(1.0, 0.5, 0.15), 2.0)

func _feed(h: Control) -> void:
	var y: float = h.margem.y + 92.0
	for i in range(sq.feed.size() - 1, -1, -1):
		var f: Dictionary = sq.feed[i]
		var alfa := minf(f.t * 2.0, 1.0)
		var x: float = h.size.x - h.margem.z - 24.0
		var lp: float = h.FONTE.get_string_size(f.para, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
		var lv: float = h.FONTE.get_string_size(f.verbo, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		var ld: float = h.FONTE.get_string_size(f.de, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x
		var l := lp + lv + ld + 40.0
		h.draw_rect(Rect2(x - l + 8, y, l, 30), Color(0.3, 0.2, 0.05, 0.7 * alfa) if f.meu else Color(FUNDO, 0.6 * alfa))
		h.txt(Vector2(x, y + 22), f.para, 20, Color(f.cor_para, alfa), DIREITA)
		h.txt(Vector2(x - lp - 10, y + 21), f.verbo, 16, Color(1, 1, 1, 0.8 * alfa), DIREITA)
		h.txt(Vector2(x - lp - lv - 20, y + 22), f.de, 20, Color(f.cor_de, alfa), DIREITA)
		y += 34.0

# ---------- resultado ----------
func resultado(janela: Control, mvp: RefCounted, cred: int, xp: int) -> void:
	var caixa: VBoxContainer = janela.find_children("*", "VBoxContainer", true, false)[0]
	(caixa.get_parent() as PanelContainer).custom_minimum_size.x = 1040
	var topo := Label.new()
	topo.text = "%d a %d     Destaque: %s, com %s     +%d créditos  +%d de experiência" % [sq.placar[0], sq.placar[1], mvp.nome, "1 eliminação" if mvp.abates == 1 else "%d eliminações" % mvp.abates, cred, xp]
	topo.add_theme_color_override("font_color", Color(1.0, 0.82, 0.3))
	caixa.add_child(topo)
	caixa.move_child(topo, 1)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 40)
	caixa.add_child(h)
	caixa.move_child(h, 2)
	for t in 2:
		var gr := GridContainer.new()
		gr.columns = 5
		gr.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		gr.add_theme_constant_override("h_separation", 18)
		gr.add_theme_constant_override("v_separation", 8)
		h.add_child(gr)
		var cor := AZUL if t == 0 else RUBRO
		for s: String in ["Seu time" if t == 0 else "Rivais", "Elim.", "Quedas", "Dano", "Resg."]:
			_celula(gr, s, cor, 19, gr.get_child_count() == 0)
		var l: Array = sq.membros_de(t).duplicate()
		l.sort_custom(func(a: RefCounted, b: RefCounted) -> bool: return a.nota() > b.nota())
		for m: RefCounted in l:
			var cm := Color(1.0, 0.82, 0.3) if m == mvp else Color.WHITE
			_celula(gr, m.nome + (" (você)" if m == sq.eu else ""), cm, 22, true)
			for v: int in [m.abates, m.mortes, roundi(m.dano), m.resgates]:
				_celula(gr, str(v), cm, 22, false)
	# os dois botões lado a lado, para caber em telas baixas
	var linha := HBoxContainer.new()
	linha.add_theme_constant_override("separation", 14)
	for b: Button in caixa.find_children("*", "Button", false, false):
		caixa.remove_child(b)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		linha.add_child(b)
	caixa.add_child(linha)

func _celula(pai: Node, s: String, cor: Color, tam: int, larga: bool) -> void:
	var l := Label.new()
	l.text = s
	l.add_theme_color_override("font_color", cor)
	l.add_theme_font_size_override("font_size", tam)
	if larga:
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	else:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	pai.add_child(l)

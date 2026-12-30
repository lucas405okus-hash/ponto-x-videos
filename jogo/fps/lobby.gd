extends Control
# Lobby: operador em 3D, modos, arsenal, missões, operador e ajustes.
signal jogar(modo: String, dificuldade: int)
signal ver(o_que: String, valor: String)

const FONTE: Font = preload("res://menu/font/PT_Sans-Web-Bold.ttf")
const LARANJA := Color(1.0, 0.55, 0.16)
const ESCURO := Color(0.035, 0.045, 0.055, 0.86)
const DIFICULDADES := ["Recruta", "Veterano", "Lenda"]

var aba := "jogar"
var modo := "operacao"
var dificuldade := 0
var olhando := "fuzil"
var painel: VBoxContainer
var abas := {}
var menu: VBoxContainer
var extras := {}
var topo_creditos: Label
var topo_nivel: Label
var topo_barra: ProgressBar
var rodape: Label

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	theme = _tema()
	olhando = Dados.d.primaria
	var titulo := _rotulo("NÚCLEO ZERO", 58)
	titulo.position = Vector2(48, 22)
	add_child(titulo)
	var lista := VBoxContainer.new()
	lista.position = Vector2(48, 122)
	lista.custom_minimum_size.x = 250
	lista.add_theme_constant_override("separation", 8)
	add_child(lista)
	menu = lista
	for k: Array in [["jogar", "Jogar"], ["arsenal", "Arsenal"], ["missoes", "Missões"], ["operador", "Operador"], ["ajustes", "Ajustes"], ["creditos", "Créditos"]]:
		_item(k[0], k[1])
	# progresso no topo
	var t := PanelContainer.new()
	t.set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
	t.offset_left = -600
	t.offset_right = -40
	t.offset_top = 22
	t.offset_bottom = 96
	add_child(t)
	var th := HBoxContainer.new()
	th.add_theme_constant_override("separation", 18)
	t.add_child(th)
	topo_nivel = _rotulo("", 24)
	th.add_child(topo_nivel)
	topo_barra = ProgressBar.new()
	topo_barra.show_percentage = false
	topo_barra.max_value = 1.0
	topo_barra.size_flags_horizontal = SIZE_EXPAND_FILL
	topo_barra.size_flags_vertical = SIZE_SHRINK_CENTER
	topo_barra.custom_minimum_size.y = 12
	th.add_child(topo_barra)
	topo_creditos = _rotulo("", 26, LARANJA)
	th.add_child(topo_creditos)
	# painel da direita
	var fundo := PanelContainer.new()
	fundo.set_anchors_and_offsets_preset(PRESET_RIGHT_WIDE)
	fundo.offset_left = -600
	fundo.offset_right = -40
	fundo.offset_top = 112
	fundo.offset_bottom = -148
	add_child(fundo)
	var rola := ScrollContainer.new()
	rola.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	fundo.add_child(rola)
	painel = VBoxContainer.new()
	painel.size_flags_horizontal = SIZE_EXPAND_FILL
	painel.add_theme_constant_override("separation", 10)
	rola.add_child(painel)
	# botão principal
	var go := Button.new()
	go.text = "JOGAR"
	go.set_anchors_and_offsets_preset(PRESET_BOTTOM_RIGHT)
	go.offset_left = -600
	go.offset_right = -40
	go.offset_top = -132
	go.offset_bottom = -36
	go.add_theme_font_size_override("font_size", 46)
	for s: Array in [["normal", LARANJA], ["hover", LARANJA.lightened(0.12)], ["pressed", LARANJA.darkened(0.2)]]:
		go.add_theme_stylebox_override(s[0], _caixa(s[1]))
	for c: String in ["font_color", "font_hover_color", "font_pressed_color"]:
		go.add_theme_color_override(c, Color(0.1, 0.05, 0.01))
	go.pressed.connect(func() -> void: jogar.emit(modo, dificuldade))
	add_child(go)
	rodape = _rotulo("", 20, Color(1, 1, 1, 0.8))
	rodape.set_anchors_and_offsets_preset(PRESET_BOTTOM_LEFT)
	rodape.offset_left = 48
	rodape.offset_top = -62
	rodape.offset_right = 900
	add_child(rodape)
	Dados.mudou.connect(_topo)
	abrir("jogar")

func _item(chave: String, nome: String) -> void:
	var b := Button.new()
	b.text = nome
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.custom_minimum_size = Vector2(250, 56)
	b.toggle_mode = true
	b.pressed.connect(abrir.bind(chave))
	menu.add_child(b)
	abas[chave] = b

# um módulo soma a própria aba: desenha(lobby) enche lobby.painel
func somar_aba(chave: String, nome: String, desenha: Callable) -> void:
	extras[chave] = desenha
	_item(chave, nome)

func _caixa(c: Color, m := 14.0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = c
	s.set_corner_radius_all(6)
	s.set_content_margin_all(m)
	return s

func _tema() -> Theme:
	var t := Theme.new()
	t.default_font = FONTE
	t.default_font_size = 24
	t.set_stylebox("normal", "Button", _caixa(Color(0.05, 0.065, 0.08, 0.8)))
	t.set_stylebox("hover", "Button", _caixa(Color(0.11, 0.14, 0.17, 0.9)))
	var p := _caixa(Color(0.2, 0.13, 0.07, 0.95))
	p.border_color = LARANJA
	p.set_border_width_all(2)
	t.set_stylebox("pressed", "Button", p)
	t.set_stylebox("disabled", "Button", _caixa(Color(0.05, 0.06, 0.07, 0.6)))
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_color("font_pressed_color", "Button", LARANJA)
	t.set_color("font_disabled_color", "Button", Color(1, 1, 1, 0.35))
	t.set_stylebox("panel", "PanelContainer", _caixa(ESCURO, 18.0))
	t.set_stylebox("background", "ProgressBar", _caixa(Color(1, 1, 1, 0.14), 0))
	t.set_stylebox("fill", "ProgressBar", _caixa(LARANJA, 0))
	return t

func _rotulo(s: String, tam := 24, cor := Color.WHITE) -> Label:
	var l := Label.new()
	l.text = s
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.6))
	return l

func _texto(s: String, tam := 20) -> Label:
	var l := _rotulo(s, tam, Color(1, 1, 1, 0.78))
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	painel.add_child(l)
	return l

func _linha() -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	painel.add_child(h)
	return h

func _bot(pai: Node, s: String, f: Callable, ligado := false, pode := true) -> Button:
	var b := Button.new()
	b.text = s
	b.toggle_mode = ligado
	b.button_pressed = ligado
	b.disabled = not pode
	b.custom_minimum_size.y = 56
	b.size_flags_horizontal = SIZE_EXPAND_FILL
	b.pressed.connect(f)
	pai.add_child(b)
	return b

func _medidor(nome: String, v: float) -> void:
	var h := _linha()
	var l := _rotulo(nome, 20, Color(1, 1, 1, 0.8))
	l.custom_minimum_size.x = 130
	h.add_child(l)
	var p := ProgressBar.new()
	p.max_value = 1.0
	p.step = 0.0
	p.value = v
	p.show_percentage = false
	p.custom_minimum_size.y = 12
	p.size_flags_horizontal = SIZE_EXPAND_FILL
	p.size_flags_vertical = SIZE_SHRINK_CENTER
	h.add_child(p)

func _topo() -> void:
	topo_nivel.text = "Nível " + str(Dados.nivel())
	topo_barra.value = Dados.progresso()
	topo_creditos.text = str(int(Dados.d.creditos)) + " créditos"
	rodape.text = "%s  |  %s" % [Dados.ARMAS[Dados.d.primaria].nome, Dados.modos[modo].nome + ", " + DIFICULDADES[dificuldade]]

func abrir(qual: String) -> void:
	aba = qual
	for k: String in abas:
		abas[k].button_pressed = k == qual
	for c in painel.get_children():
		painel.remove_child(c)
		c.queue_free()
	_topo()
	ver.emit("arma" if qual == "arsenal" else "operador", olhando)
	if extras.has(qual):
		extras[qual].call(self)
	else:
		call("_aba_" + qual)

func _aba_jogar() -> void:
	for k: String in Dados.modos:
		_bot(painel, Dados.modos[k].nome, func() -> void:
			modo = k
			abrir("jogar"), k == modo)
	_texto(Dados.modos[modo].texto)
	painel.add_child(_rotulo("Dificuldade", 22))
	var h := _linha()
	for i in 3:
		_bot(h, DIFICULDADES[i], func() -> void:
			dificuldade = i
			abrir("jogar"), i == dificuldade)
	_texto(["Robôs mais fracos e lentos para atirar.", "Mais robôs, mais dano. Paga 50% a mais.", "Sem perdão. Paga o dobro."][dificuldade])
	if int(Dados.d.recorde) > 0:
		_texto("Seu recorde: %d pontos" % int(Dados.d.recorde))

func _aba_arsenal() -> void:
	var a: Dictionary = Dados.ARMAS[olhando]
	var tem: bool = Dados.d.compradas.has(olhando)
	var nav := _linha()
	var ks := Dados.ARMAS.keys()
	var i := ks.find(olhando)
	var ant := _bot(nav, "<", func() -> void:
		olhando = ks[(i - 1 + ks.size()) % ks.size()]
		abrir("arsenal"))
	ant.size_flags_horizontal = SIZE_FILL
	ant.custom_minimum_size.x = 62
	var n := _rotulo(a.nome, 30)
	n.size_flags_horizontal = SIZE_EXPAND_FILL
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	nav.add_child(n)
	var prox := _bot(nav, ">", func() -> void:
		olhando = ks[(i + 1) % ks.size()]
		abrir("arsenal"))
	prox.size_flags_horizontal = SIZE_FILL
	prox.custom_minimum_size.x = 62
	_medidor("Dano", clampf(Dados.dano(olhando) * int(a.projeteis) / 190.0, 0.05, 1))
	_medidor("Cadência", clampf(0.09 / float(a.cad), 0.05, 1))
	_medidor("Controle", clampf(1.0 - Dados.coice(olhando) / 3.0, 0.05, 1))
	_medidor("Pente", clampf(int(a.pente) / 100.0, 0.05, 1))
	if not tem:
		_bot(painel, "Comprar por %d créditos" % int(a.preco), func() -> void:
			if Dados.gastar(int(a.preco)):
				Dados.d.compradas.append(olhando)
				Dados.d.primaria = olhando if olhando != "pistola" else Dados.d.primaria
				Dados.salvar()
			abrir("arsenal"), false, int(Dados.d.creditos) >= int(a.preco))
		return
	if olhando == "pistola":
		_texto("Arma secundária: vai com você em toda partida.")
	else:
		_bot(painel, "Equipada" if Dados.d.primaria == olhando else "Equipar", func() -> void:
			Dados.d.primaria = olhando
			Dados.salvar()
			abrir("arsenal"), Dados.d.primaria == olhando)
	var h := _linha()
	for q: String in Dados.MELHORIAS:
		var nv: int = Dados.melhoria(olhando, q)
		var pr: int = Dados.preco_melhoria(olhando, q)
		var b := _bot(h, "%s %d/5\n%s" % [Dados.MELHORIAS[q], nv, "máximo" if nv >= 5 else str(pr)], func() -> void:
			Dados.melhorar(olhando, q)
			abrir("arsenal"), false, nv < 5 and int(Dados.d.creditos) >= pr)
		b.add_theme_font_size_override("font_size", 20)

func _aba_missoes() -> void:
	for m: Dictionary in Dados.MISSOES:
		var alvo: int = Dados.meta(m)
		var tem: int = mini(int(Dados.d[m.id]), alvo)
		painel.add_child(_rotulo(String(m.texto) % alvo, 24))
		_medidor("%d de %d" % [tem, alvo], float(tem) / alvo)
		_bot(painel, "Receber %d créditos" % int(m.premio) if tem >= alvo else "Vale %d créditos" % int(m.premio), func() -> void:
			Dados.d.coletadas[m.id] = int(Dados.d.coletadas[m.id]) + 1
			Dados.d.creditos = int(Dados.d.creditos) + int(m.premio)
			Dados.salvar()
			abrir("missoes"), false, tem >= alvo)

func _aba_operador() -> void:
	painel.add_child(_rotulo("Pintura da armadura", 24))
	for i in Dados.CORES.size():
		var c: Dictionary = Dados.CORES[i]
		var tem: bool = Dados.d.cores.any(func(v: Variant) -> bool: return int(v) == i)
		var usa := int(Dados.d.cor) == i
		_bot(painel, "%s%s" % [c.nome, " (em uso)" if usa else ("" if tem else "  |  %d créditos" % int(c.preco))], func() -> void:
			if not tem:
				if not Dados.gastar(int(c.preco)):
					return
				Dados.d.cores.append(i)
			Dados.d.cor = i
			Dados.salvar()
			abrir("operador"), usa, tem or int(Dados.d.creditos) >= int(c.preco))
	_texto("Partidas: %d   Vitórias: %d   Robôs destruídos: %d" % [int(Dados.d.partidas), int(Dados.d.vitorias), int(Dados.d.abates)])

func _opcao(nome: String, chave: String, opcoes: Array) -> void:
	painel.add_child(_rotulo(nome, 22))
	var h := _linha()
	for o: Array in opcoes:
		_bot(h, o[0], func() -> void:
			Dados.d[chave] = o[1]
			Dados.salvar()
			abrir("ajustes"), is_equal_approx(float(Dados.d[chave]), float(o[1])))

func _aba_ajustes() -> void:
	_opcao("Gráficos", "qualidade", [["Leve", 0], ["Médio", 1], ["Alto", 2]])
	_opcao("Sensibilidade da mira", "sens", [["Lenta", 0.65], ["Média", 1.0], ["Rápida", 1.5]])
	_opcao("Sons", "volume", [["Mudo", 0.0], ["Baixo", 0.4], ["Alto", 0.8]])
	_opcao("Música", "musica", [["Sem", 0.0], ["Baixa", 0.5], ["Alta", 1.0]])
	_opcao("Contador de quadros", "fps", [["Não", 0], ["Sim", 1]])

func _aba_creditos() -> void:
	_texto("Feito com Godot Engine.\n\nCenário, robôs, operador, efeitos e música do Third Person Shooter Demo: Juan Linietsky, Fernando Miguel Calabró e Christian Fernando Perucchi, licença CC BY 3.0. Materiais originais cedidos por GameTextures.com. Foram feitas adaptações.\n\nArmas e braços animados: bukkbeek, Godot FPS Template, licença MIT. Sons de Pixabay.\n\nMateriais, objetos e céu: Poly Haven, licença CC0.\n\nFonte PT Sans: ParaType, licença OFL.\n\nTratamento dos modelos: Blender, glTF Transform e meshoptimizer.", 18)

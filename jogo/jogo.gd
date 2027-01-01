extends Node3D
# Fluxo: garagem -> lista -> acordo -> corrida -> resultado
var G := {}
var tela := "ini"
var vit := "caixote"
var alvo := {}
var acordo := 0
var R = null
var T := 0.0
var dt := 0.0
var F: Font
var FB: Font
var FC: Font
var som := Som.new()
var ui := Control.new()
var hud := Hud.new()
var mundo: Mundo
var oficina: Mundo
var pista: Mundo
var meu := Carro.new()
var rival := Carro.new()
var lanterneiro := Pessoa.new()
var rp: RP
var avatar := Pessoa.new()
var soltas: Array = []
var pegos := false
var antes_res := false
var cam := Camera3D.new()
var we := WorldEnvironment.new()
var espelho := SubViewport.new()
var cam2 := Camera3D.new()
var piso := ShaderMaterial.new()
var tela_fx := ColorRect.new()
var parts := MultiMesh.new()
var spr: Array = []
var fum: Array = []
var olho := Vector3(4,1.5,5)
var mira := Vector3.ZERO
var fov := 50.0
var corte_cam := ""
var treme := 0.0
var luz_lant := OmniLight3D.new()
var luz_nit := OmniLight3D.new()
var media := 16.0
var nq := 0
var teste := false
var arquivo := "user://alista.json"

func _ready() -> void:
	F = load("res://fontes/BarlowCondensed-ExtraBoldItalic.ttf") if ResourceLoader.exists("res://fontes/BarlowCondensed-ExtraBoldItalic.ttf") else ThemeDB.fallback_font
	FB = load("res://fontes/Barlow-SemiBold.ttf") if ResourceLoader.exists("res://fontes/Barlow-SemiBold.ttf") else ThemeDB.fallback_font
	FC = load("res://fontes/BarlowCondensed-Bold.ttf") if ResourceLoader.exists("res://fontes/BarlowCondensed-Bold.ttf") else FB
	teste = "--fotos" in OS.get_cmdline_user_args() or "--teste" in OS.get_cmdline_user_args()
	G = {"din":1500.0,"pos":11,"car":"caixote","corte":85.0,"cars":{"caixote":{"cor":0,"up":Dados.zerado()}},"rec":{},"rep":0,"lanche":false,"pers":{"novo":true,"m":"p_eu_h","c":1}}
	if not teste and FileAccess.file_exists(arquivo):
		var s = JSON.parse_string(FileAccess.get_file_as_string(arquivo))
		if s is Dictionary and s.has("cars") and s.cars.has(s.get("car","")):
			if not s.get("pers",{}).get("m","").begins_with("p_"): # personagem da versão antiga
				s.erase("pers")
			G.merge(s, true)
	vit = G.car
	add_child(som)
	piso.shader = load("res://sombra/asfalto.gdshader")
	for p in [["cor","asfalto_cor"],["nor","asfalto_nor"],["rug","asfalto_rug"],["piso","piso_cor"],["terra","terra_cor"],["terran","terra_nor"],["grama","grama_cor"]]:
		if Pecas.tex(p[1]):
			piso.set_shader_parameter(p[0], Pecas.tex(p[1]))
	espelho.size = Vector2i(256,256)
	espelho.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	espelho.use_hdr_2d = true
	espelho.msaa_3d = Viewport.MSAA_DISABLED
	espelho.positional_shadow_atlas_size = 0
	add_child(espelho)
	espelho.add_child(cam2)
	cam2.cull_mask = 1
	cam2.far = 260
	piso.set_shader_parameter("reflexo", espelho.get_texture())
	add_child(we)
	add_child(cam)
	cam.far = 1500
	cam.near = .08
	cam.current = true
	for c in [meu, rival]:
		add_child(c)
	add_child(lanterneiro)
	lanterneiro.monta("p_cida")
	lanterneiro.toca("torce", 0)
	lanterneiro.position = Vector3(0,0,6.5)
	lanterneiro.rotation.y = PI
	add_child(avatar)
	var la := OmniLight3D.new() # luz de retrato do piloto
	avatar.add_child(la)
	la.position = Vector3(1.3,2.1,2.4)
	la.light_color = Color(1,.93,.85)
	la.light_energy = 2.0
	la.omni_range = 5
	rp = RP.new(self)
	add_child(rp)
	for l in [luz_lant, luz_nit]:
		add_child(l)
		l.omni_range = 11
		l.visible = false
	luz_lant.light_color = Color(.88,1,.7)
	luz_lant.light_energy = 2.4
	luz_nit.light_color = Color(.4,.65,1)
	var q := QuadMesh.new()
	q.size = Vector2(2,2)
	var pm := ShaderMaterial.new()
	pm.shader = load("res://sombra/particula.gdshader")
	q.material = pm
	parts.transform_format = MultiMesh.TRANSFORM_3D
	parts.use_colors = true
	parts.use_custom_data = true
	parts.mesh = q
	parts.instance_count = 800
	parts.visible_instance_count = 0
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = parts
	mi.custom_aabb = AABB(Vector3(-900,-50,-900), Vector3(1800,200,2400))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	var cl := CanvasLayer.new()
	cl.layer = 1
	add_child(cl)
	tela_fx.set_anchors_preset(Control.PRESET_FULL_RECT)
	var tm := ShaderMaterial.new()
	tm.shader = load("res://sombra/tela.gdshader")
	tela_fx.material = tm
	tela_fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cl.add_child(tela_fx)
	var c2 := CanvasLayer.new()
	c2.layer = 2
	add_child(c2)
	ui.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.theme = tema()
	c2.add_child(ui)
	hud.j = self
	hud.F = F
	hud.FB = FB
	hud.visible = false
	c2.add_child(hud)
	hud.acao.connect(botao)
	c2.add_child(rp.painel)
	oficina = Mundo.new(F, piso).garagem()
	get_viewport().size_changed.connect(func(): if not tela in ["hud","rp","res"]: ir(tela))
	ir("ini")
	if teste:
		var t = load("res://teste.gd").new()
		t.j = self
		add_child(t)

func salvar() -> void:
	if not teste:
		var a := FileAccess.open(arquivo, FileAccess.WRITE)
		if a:
			a.store_string(JSON.stringify(G))

func area() -> Rect2:
	var v := get_viewport().get_visible_rect().size
	var w := Vector2(DisplayServer.window_get_size())
	var s := Rect2(DisplayServer.get_display_safe_area())
	if s.size.x < 10 or OS.get_name() != "Android":
		return Rect2(Vector2.ZERO, v)
	var k := v/w
	return Rect2(s.position*k, s.size*k).intersection(Rect2(Vector2.ZERO, v))

func limpa_soltas() -> void:
	for s in soltas:
		s.n.queue_free()
	soltas.clear()

func troca_mundo(m: Mundo) -> void:
	if mundo == m:
		return
	if mundo:
		remove_child(mundo)
	mundo = m
	add_child(m)
	we.environment = m.ambiente
	m.aplica()
	var e: Environment = m.ambiente.duplicate()
	e.glow_enabled = false
	e.adjustment_enabled = false
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.tonemap_exposure = 1.0
	cam2.environment = e
# ---------- telas ----------

const CLARO := Color(.93,.91,.86)
const SINAL := Color(.89,.23,.17)

func caixa_cor(c: Color, m := 16) -> StyleBoxFlat:
	var b := StyleBoxFlat.new()
	b.bg_color = c
	b.set_corner_radius_all(3)
	b.content_margin_left = m
	b.content_margin_right = m
	b.content_margin_top = 8
	b.content_margin_bottom = 8
	return b

func risco(a: float, fundo := .30) -> StyleBoxFlat: # botão discreto: fundo fumê e um traço embaixo
	var b := caixa_cor(Color(.02,.025,.03,fundo), 18)
	b.border_width_bottom = 2
	b.border_color = Color(CLARO, a)
	return b

func tema() -> Theme:
	var t := Theme.new()
	t.default_font = FB
	t.default_font_size = 26
	for e in [["normal",risco(.35)],["hover",risco(.6)],["pressed",risco(1,.6)],["disabled",risco(.1,.15)]]:
		t.set_stylebox(e[0], "Button", e[1])
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_font("font", "Button", FC)
	t.set_font_size("font_size", "Button", 31)
	for e in ["font_color","font_hover_color","font_pressed_color","font_focus_color"]:
		t.set_color(e, "Button", CLARO)
	t.set_color("font_disabled_color", "Button", Color(CLARO,.32))
	t.set_color("font_outline_color", "Label", Color(0,0,0,.5))
	t.set_constant("outline_size", "Label", 5)
	return t

func lab(t: String, tam := 27, f: Font = null, cor := Color(.95,.96,.94)) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_font_override("font", f if f else FB)
	l.add_theme_color_override("font_color", cor)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l

func bot(t: String, f: Callable, forte := false, alt := 84) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size.y = alt
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.clip_text = true
	b.pressed.connect(func(): som.toca("clique", .5); f.call())
	if forte:
		for e in ["normal","hover","pressed","disabled"]:
			b.add_theme_stylebox_override(e, caixa_cor(Color(CLARO, .25 if e == "disabled" else 1.0) if e != "pressed" else SINAL))
		for e in ["font_color","font_hover_color","font_pressed_color","font_focus_color"]:
			b.add_theme_color_override(e, Color(.06,.06,.065))
		b.add_theme_font_size_override("font_size", 37)
		b.size_flags_stretch_ratio = 2
	return b

func lin(ns: Array) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	for n in ns:
		h.add_child(n)
	return h

func dinheiro(v: float) -> String:
	var s := str(roundi(absf(v)))
	var o := ""
	for i in s.length():
		o += s[i]
		if (s.length()-i-1) % 3 == 0 and i < s.length()-1:
			o += "."
	return ("-" if v < 0 else "")+"R$ "+o

func vg(v: float, d := 2) -> String:
	return (("%."+str(d)+"f") % v).replace(".", ",")

func ordem() -> Array:
	var o := []
	var i := 0
	for p in range(1,12):
		if p == int(G.pos):
			o.append(null)
		else:
			o.append(Dados.LISTA[i])
			i += 1
	return o

func proximo() -> Dictionary:
	return ordem()[1 if int(G.pos) == 1 else int(G.pos)-2]

func base(topo: Array, baixo: Array, escuro := 0.0) -> void:
	for c in ui.get_children():
		c.queue_free()
	if escuro:
		var f := ColorRect.new()
		f.color = Color(.027,.035,.04,escuro)
		f.set_anchors_preset(Control.PRESET_FULL_RECT)
		f.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ui.add_child(f)
	for h in [0,1]: # escurece as bordas para o texto respirar
		var gr := Gradient.new()
		gr.colors = PackedColorArray([Color(.01,.012,.016,.75 if tela in ["ini","lista"] else .0 if h == 0 else .5),Color(0,0,0,0)])
		var tx := GradientTexture2D.new()
		tx.gradient = gr
		tx.fill_to = Vector2(1-h,h)
		var t := TextureRect.new()
		t.texture = tx
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.set_anchors_preset(Control.PRESET_FULL_RECT)
		if h:
			t.anchor_bottom = .42
		else:
			t.anchor_right = .6
		t.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ui.add_child(t)
	var v := get_viewport().get_visible_rect().size
	var a := area()
	var pai := MarginContainer.new()
	pai.set_anchors_preset(Control.PRESET_FULL_RECT)
	pai.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui.add_child(pai)
	for m in [["left",a.position.x+24],["top",a.position.y+20],["right",v.x-a.end.x+24],["bottom",v.y-a.end.y+24]]:
		pai.add_theme_constant_override("margin_"+m[0], int(m[1]))
	var deit := v.x > v.y
	var c := VBoxContainer.new()
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.add_theme_constant_override("separation", 12)
	pai.add_child(c)
	for n in topo:
		c.add_child(n)
	if baixo:
		var e := Control.new()
		e.size_flags_vertical = Control.SIZE_EXPAND_FILL
		e.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.add_child(e)
		var p := PanelContainer.new()
		var s := caixa_cor(Color(.02,.024,.028,.66), 22)
		s.content_margin_top = 16
		s.content_margin_bottom = 16
		s.set_corner_radius_all(2)
		p.add_theme_stylebox_override("panel", s)
		c.add_child(p)
		if deit:
			p.size_flags_horizontal = Control.SIZE_SHRINK_END
			p.custom_minimum_size.x = minf(v.x*.5, 700)
		var q := VBoxContainer.new()
		q.add_theme_constant_override("separation", 12)
		p.add_child(q)
		for n in baixo:
			q.add_child(n)

func num(a: Array) -> HBoxContainer:
	return lin(a.map(func(x): var q := VBoxContainer.new(); q.size_flags_horizontal = Control.SIZE_EXPAND_FILL; q.add_theme_constant_override("separation", -6); q.add_child(lab(x[0], 42, F)); q.add_child(lab(x[1], 21, FB, Color(.66,.7,.71))); return q))

func ir(t: String) -> void:
	antes_res = tela == "res"
	tela = t
	hud.visible = t == "hud"
	ui.visible = not t in ["hud","rp"]
	rp.visible = t == "rp"
	rp.painel.visible = t == "rp"
	if t != "hud":
		som.cala()
		hud.dedos.clear()
	som.vol("trilha", .30 if t in ["ini","gar","lista","pers"] else 0.0)
	match t:
		"ini":
			var q := lab("Longe da cidade, sem lei. Dez nomes mandam na estrada. Você é o décimo primeiro.", 30, FC)
			q.custom_minimum_size.x = 520
			q.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
			var e := Control.new()
			e.size_flags_vertical = Control.SIZE_EXPAND_FILL
			var b := bot("Criar seu piloto" if G.pers.get("novo") else "Continuar", func(): ir("pers" if G.pers.get("novo") else "gar"), true, 88)
			b.custom_minimum_size.x = 360
			b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
			var g := Control.new()
			g.custom_minimum_size.y = 26
			base([e, lab("A Lista", 170, F, CLARO), q, g, b], [])
		"gar":
			ui_gar()
		"lista":
			ui_lista()
		"pers":
			ui_pers()
	cena_menu()

func ui_gar() -> void:
	var l := Dados.carro(vit)
	var c = G.cars.get(vit)
	var f := Dados.ficha(l, c.up if c else Dados.zerado())
	var fat: float = 1+Dados.LOJA.find(l)*.9
	var d := lab(dinheiro(G.din), 42, F, CLARO)
	d.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	var ns := [num([[str(roundi(f.hp)),"cavalos"],[str(roundi(f.kg)),"quilos"],[vg(f.mu),"aderência"],[vg(G.rec[vit]) if G.rec.has(vit) else "–","recorde (s)"]])]
	if c:
		var cs := []
		for i in 11:
			var b := Button.new()
			var s := caixa_cor(Dados.CORES[i], 2)
			s.set_corner_radius_all(30)
			if int(c.cor) == i:
				s.set_border_width_all(6)
				s.border_color = CLARO
			for e in ["normal","hover","pressed"]:
				b.add_theme_stylebox_override(e, s)
			b.custom_minimum_size = Vector2(0,54)
			b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			b.pressed.connect(func(): c.cor = i; salvar(); ir("gar"))
			cs.append(b)
		var h := lin(cs)
		h.add_theme_constant_override("separation", 6)
		ns.append(h)
		var g := GridContainer.new()
		g.columns = 3
		g.add_theme_constant_override("h_separation", 10)
		g.add_theme_constant_override("v_separation", 10)
		for p in Dados.PECAS:
			var n := int(c.up[p[0]])
			var pr: float = roundf(450*(n+1)*(1+n*.35)*fat/50)*50
			var b := bot("", func(): G.din -= pr; c.up[p[0]] = n+1; som.toca("peca"); salvar(); ir("gar"), false, 112)
			b.disabled = n > 4 or G.din < pr
			var q := VBoxContainer.new()
			q.set_anchors_preset(Control.PRESET_FULL_RECT)
			q.offset_left = 14
			q.offset_right = -14
			q.offset_top = 8
			q.mouse_filter = Control.MOUSE_FILTER_IGNORE
			q.add_theme_constant_override("separation", 3)
			var t := lab(p[1], 29, F)
			t.autowrap_mode = TextServer.AUTOWRAP_OFF
			t.clip_text = true
			q.add_child(t)
			var ba := []
			for i in 5:
				var r := ColorRect.new()
				r.color = CLARO if i < n else Color(1,1,1,.16)
				r.custom_minimum_size.y = 8
				r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				r.mouse_filter = Control.MOUSE_FILTER_IGNORE
				ba.append(r)
			var hb := lin(ba)
			hb.add_theme_constant_override("separation", 4)
			hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
			q.add_child(hb)
			q.add_child(lab("no máximo" if n > 4 else dinheiro(pr), 23, FB, Color(.7,.74,.75) if G.din >= pr else Color(.9,.5,.42)))
			b.add_child(q)
			g.add_child(b)
		ns.append(g)
	var gira := func(k):
		vit = Dados.LOJA[(Dados.LOJA.find(l)+k+5) % 5].k
		ir("gar")
	var b := bot(("Este é o seu carro" if vit == G.car else "Usar este carro") if c else "Comprar por "+dinheiro(l.preco), usa_carro.bind(c, l))
	b.disabled = vit == G.car if c else G.din < l.preco
	b.size_flags_stretch_ratio = 4
	var tr := bot("A lista", func(): ir("lista"))
	var li := bot("Ir pro encontro", func(): ir("rp"), true)
	tr.disabled = vit != G.car
	li.disabled = vit != G.car
	ns.append_array([lin([bot("<", gira.bind(-1)), b, bot(">", gira.bind(1))]), lin([tr, li])])
	base([lin([lab(l.nome, 58, F), d])], ns)

func usa_carro(c, l: Dictionary) -> void:
	if not c:
		G.din -= l.preco
		G.cars[vit] = {"cor":Dados.LOJA.find(l)*2,"up":Dados.zerado()}
		som.toca("peca")
	G.car = vit
	salvar()
	ir("gar")

func prepara_treino(r = null) -> void:
	var f := Dados.ficha(Dados.carro(G.car), G.cars[G.car].up)
	alvo = (r if r else Dados.LISTA.pick_random()).duplicate()
	acordo = 0
	alvo.merge({"treino":true,"et":maxf(5.8, 8.7-log(f.hp/f.kg*f.mu/.283)*1.75),"aposta":0,"dist":pista.dist if pista else 201,"pista":pista.chave if pista else "canavial"}, true)

func prepara_pista() -> void:
	if pista and pista.chave == alvo.pista and pista.dist == alvo.dist:
		return
	if pista:
		if pista == mundo:
			troca_mundo(oficina)
		pista.queue_free()
	pista = Mundo.new(F, piso).pista(alvo.pista, alvo.dist)

const CAMISAS := [Color(.16,.17,.19),Color(.93,.92,.88),Color(.45,.16,.13),Color(.20,.28,.38),Color(.32,.34,.24),Color(.62,.46,.22)]

func ui_pers() -> void:
	var p: Dictionary = G.pers
	var ms := []
	for m in [["p_eu_h","Rafa"],["p_eu_n","Dudu"],["p_eu_m","Lia"]]:
		var b := bot(m[1], func(): p.m = m[0]; ir("pers"))
		if p.m == m[0]:
			b.add_theme_stylebox_override("normal", risco(1,.7))
		ms.append(b)
	var cs := []
	for i in CAMISAS.size():
		var b := Button.new()
		var e := caixa_cor(CAMISAS[i], 2)
		if int(p.c) == i:
			e.set_border_width_all(4)
			e.border_color = CLARO
		for q in ["normal","hover","pressed"]:
			b.add_theme_stylebox_override(q, e)
		b.custom_minimum_size.y = 62
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(func(): p.c = i; ir("pers"))
		cs.append(b)
	base([lab("Quem chega na estrada?", 54, F)], [lin(ms), lab("Camisa", 24, FB, Color(CLARO,.7)), lin(cs), bot("É esse", func(): p.erase("novo"); salvar(); ir("gar"), true)])

func ui_lista() -> void:
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 7)
	var o := ordem()
	var px := proximo()
	var foco: Control
	for i in 11:
		var r = o[i]
		var eu := r == null
		var b := bot("", func(): if r and r.nome == px.nome: ir("rp"), false, 86)
		b.disabled = not eu and r.nome != px.nome
		var cr := Color(.05,.07,.02) if eu else Color(.95,.96,.94, 1.0 if not b.disabled else .6)
		if eu:
			for e in ["normal","hover","pressed"]:
				b.add_theme_stylebox_override(e, caixa_cor(CLARO))
		if not eu and r.nome == px.nome:
			var s := caixa_cor(Color(.02,.025,.03,.6))
			s.border_width_left = 5
			s.border_color = SINAL
			b.add_theme_stylebox_override("normal", s)
			foco = b
		var h := HBoxContainer.new()
		h.set_anchors_preset(Control.PRESET_FULL_RECT)
		h.offset_left = 18
		h.offset_right = -18
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var ls := [lab(str(i+1), 50, F, cr), lab("Você" if eu else r.nome, 40, F, cr), lab(Dados.carro(G.car if eu else r.k).nome if eu else dinheiro(r.aposta), 25, FB, cr)]
		ls[0].custom_minimum_size.x = 70
		ls[0].size_flags_horizontal = 0
		ls[2].size_flags_horizontal = Control.SIZE_SHRINK_END
		ls[2].autowrap_mode = TextServer.AUTOWRAP_OFF
		ls[1].autowrap_mode = TextServer.AUTOWRAP_OFF
		for l in ls:
			l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			l.add_theme_constant_override("outline_size", 0)
			h.add_child(l)
		b.add_child(h)
		v.add_child(b)
	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.add_child(v)
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var esp := Control.new()
	esp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	esp.size_flags_stretch_ratio = .95
	esp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var li := lin([s, esp])
	li.size_flags_vertical = Control.SIZE_EXPAND_FILL
	base([lab("Quem manda na rua", 58, F), li, lin([bot("Voltar", func(): ir("gar")), bot("Desafiar "+px.nome, func(): ir("rp"), true)])], [])
	await get_tree().process_frame
	if is_instance_valid(foco) and is_instance_valid(s):
		s.ensure_control_visible(foco)

func visual(c: Carro, k: String, r = null) -> void:
	if r:
		c.monta(r.k, r.cor, r.get("cor2", Color.WHITE), r.faixa)
		c.numero(0 if r.get("treino") else ordem().find(ordem().filter(func(o): return o and o.nome == r.nome)[0])+1)
	else:
		var g = G.cars.get(k)
		c.monta(k, Dados.CORES[int(g.cor) if g else [0,2,5,7,9][Dados.LOJA.find(Dados.carro(k))]], Color(.9,.9,.9), 1 if k in ["bravo","trovao"] else 0)
		c.numero(int(G.pos))

func cena_menu() -> void:
	limpa_soltas()
	avatar.visible = tela in ["pers","lista","ini"]
	fum.clear()
	R = null
	rival.visible = false
	lanterneiro.visible = false
	if tela == "rp":
		rp.entra(pegos, antes_res)
		pegos = false
		return
	if tela == "ini": # abertura na beira da estrada
		alvo = proximo().duplicate()
		prepara_pista()
		troca_mundo(pista)
		visual(meu, vit)
		meu.position = Vector3(-1.1,0,-37.5)
		meu.rotation = Vector3(0,PI-.42,0)
		meu.pose(0,0,0,0,.3)
		meu.luz(true)
		rp.veste_eu(avatar)
		avatar.position = Vector3(-2.55,0,-39.7)
		avatar.rotation.y = PI+.25
		avatar.anima(0, 0)
		return
	troca_mundo(oficina)
	visual(meu, vit, proximo() if tela == "lista" else null)
	meu.position = Vector3.ZERO
	meu.rotation = Vector3.ZERO
	meu.pose(0,0,0,0,.35)
	meu.freio(.9)
	meu.luz(false)
	if tela == "lista": # quem você vai desafiar, ao lado do carro dele
		avatar.monta(RP.MODELO.get(proximo().nome, "p_eu_h"))
		avatar.position = Vector3(.55,0,3.1)
		avatar.rotation.y = .1
		avatar.anima(0, 0)
		meu.position = Vector3(2.3,0,0)
		meu.rotation.y = -.45
		return
	rp.veste_eu(avatar)
	avatar.position = Vector3(0,0,3.6) if tela == "pers" else Vector3(2.1,0,.9)
	avatar.rotation.y = 0.0 if tela == "pers" else .8
	avatar.anima(0, 0)
# ---------- corrida ----------

func msg(a: String, b := "", t := 0.0) -> void:
	hud.titulo = a
	hud.sub = b
	if R:
		R.tm = t

func iniciar() -> void:
	var f := Dados.ficha(Dados.carro(G.car), G.cars[G.car].up, alvo.dist)
	ir("hud")
	visual(meu, G.car)
	visual(rival, "", alvo)
	rival.visible = true
	lanterneiro.visible = true
	prepara_pista()
	troca_mundo(pista)
	avatar.visible = false
	limpa_soltas()
	meu.luz(true)
	rival.luz(true)
	fum.clear()
	R = {"f":f,"c":Dados.Motor.new(f, G.corte/100.0),"aposta":minf(alvo.aposta, G.din),"fase":"intro","t":0.0,"zc":-13.0,"x":-2.4,"yaw":0.0,"vl":0.0,"gd":0.0,"gt":0.0,"emp":0.0,"bs":0.0,"luz":false,"tl":0.0,"arma":0.0,"D":float(alvo.dist),"tv":0.0,"tm":0.0,"bat":false,"queimou":false,"reac":-1.0,"venci":false,"et":0.0,"vf":0.0,"dif":0.0,"ruido":randf()*99,"rol":0.0,"giro":0.0,"sobe":0.0,"v0":0.0,"lado":1.0,"rec":[],"rt":0.0,"mk":-99.0,"omk":-99.0,"zs":-13.0,
		"oz":-13.0,"ox":2.4,"ov":0.0,"ogd":0.0,"ogt":0.0,"orpm":1200.0,"obs":0.0,"oemp":0.0,"oet":Dados.et_de(alvo)*(1+randf_range(-.009,.009)),"ore":.12+randf()*.16,"osai":-1.0,"ofim":-1.0}
	R.c.temp = .25
	hud.bs = "Pular"
	hud.bs_ok = false
	msg("", "")

func fase(f: String) -> void:
	R.fase = f
	R.t = 0.0

func botao() -> void:
	if tela != "hud" or not R:
		return
	var c: Dados.Motor = R.c
	match R.fase:
		"replay":
			resultado()
		"intro":
			fase("burn")
		"burn":
			if c.temp > .45:
				fase("rola")
		"alinha":
			if c.rpm > 2200:
				largada()
		"vai":
			var era := c.rpm
			var q := c.trocar()
			if q >= 0:
				treme = maxf(treme, .5)
				som.toca("troca", .8)
				if R.f.turbo > 0:
					som.toca("alivio", .22)
					Input.vibrate_handheld(25)
			if q >= 0:
				msg("Troca perfeita" if q > .8 else "Boa" if q > .45 else "Tarde" if era > Dados.RED*.95 else "Cedo", "", .7)

func largada() -> void:
	R.c.largar()
	R.fase = "vai"
	R.tv = 0.0
	hud.bs = "Troca"
	hud.bs_ok = false
	treme = .8
	som.toca("troca", .9, .8)
	Input.vibrate_handheld(40)
	if not R.luz:
		R.queimou = true
		msg("Queimou a largada!", "", 2)
		if R.osai < 0:
			R.osai = T+.3
	else:
		R.reac = T-R.tl
		msg("Reação de rei" if R.reac < .2 else "Boa saída" if R.reac < .35 else "Dormiu na lanterna", vg(R.reac,3)+" s", 1.1)

func corre(gas: bool, nitro: bool, vol: float) -> void:
	var c: Dados.Motor = R.c
	R.t += dt
	if R.tm > 0:
		R.tm -= dt
		if R.tm <= 0:
			msg("")
	match R.fase:
		"intro":
			msg(alvo.nome, "%s, %d metros" % [Mundo.AMB[alvo.pista].nome, alvo.dist])
			c.rpm = 1100+sin(T*9)*70
			if R.t > 5.2:
				fase("burn")
		"burn":
			hud.bs = "Alinhar"
			hud.bs_ok = c.temp > .75
			c.rpm += ((6300.0 if gas else 1100.0)+sin(T*31)*160-c.rpm)*dt*5
			var k := clampf((c.rpm-2500)/3500,0,1)
			c.temp = clampf(c.temp+(dt*.24*k if gas else -dt*.015),0,1.5)
			R.gt += k*70*dt
			R.bs = k
			if c.temp < .75:
				msg("Aqueça os pneus", "Segure Acelera até a faixa verde")
			elif c.temp < 1.02:
				msg("No ponto!", "Toque em Alinhar")
			else:
				msg("Pneu passando do ponto", "Toque em Alinhar")
			if c.temp > 1.4:
				fase("rola")
		"rola":
			msg("Alinhando")
			var z := lerpf(-13,0,smoothstep(0,1.9,R.t))
			R.gd += (z-R.zc)/.315
			R.gt += (z-R.zc)/.36
			R.zc = z
			c.rpm = 1700+500*sin(R.t*3)
			R.bs = 0.0
			if R.t > 2:
				fase("alinha")
				hud.bs = "Largar"
				hud.bs_ok = false
				c.rpm = 1500
		"alinha":
			c.passo(dt, gas, false)
			var bom := c.rpm > Dados.FAIXA[0] and c.rpm < Dados.FAIXA[1]
			if R.arma == 0 and c.rpm > 2600:
				R.arma = T+1.5+randf()*2.1
			if not R.luz:
				if c.rpm < 2600:
					msg("Suba o giro", "Segure Acelera e mantenha no verde")
				else:
					msg("Espere a lanterna", "Giro bom" if bom else "Giro alto: vai patinar" if c.rpm > Dados.FAIXA[1] else "Giro baixo: vai morrer na saída")
				if R.arma > 0 and T > R.arma:
					R.luz = true
					R.tl = T
					var ad: float = Dados.ACORDOS[acordo][2]
					R.osai = T+maxf(.02, R.ore+ad)
					msg("Vai!")
					hud.bs_ok = true
					Input.vibrate_handheld(30)
			elif T-R.tl > 3:
				largada()
	if R.fase == "vai":
		R.tv += dt
		c.passo(dt, gas, nitro)
		R.bs = clampf((c.slip-.28)*1.1,0,1)
		var tr: float = R.bs
		var n: float = sin(T*2.1+R.ruido)+.7*sin(T*4.7+R.ruido*2)
		var r0 := minf(1, c.v/8)
		R.vl += ((-vol*3.3+n*tr*(1.5 if G.get("lanche") else 2.1)-(R.x+2.4)*(1-tr)*.4)*r0-R.vl)*minf(1, dt*4)
		R.x += R.vl*dt
		if not R.bat:
			R.yaw += (clampf(R.vl/maxf(c.v,11)*1.1+n*tr*.07*r0,-.3,.3)-R.yaw)*minf(1,dt*7)
		if not R.bat and (R.x < -5.15 or R.x > 5.15 or (R.x > -.75 and absf(R.x-R.ox) < 1.95 and absf(c.x-R.oz) < 4.6)):
			bate()
		if R.bat:
			rola_batida()
		R.gd += c.v/.315*dt
		R.gt += c.w/.36*dt
		R.emp += ((clampf((c.a-9.2)*.028,0,.16) if c.v < 34 else 0.0)+c.a*.0022-R.emp)*dt*5
		R.zc = c.x
		grava()
		hud.bs_ok = c.g < 4 and c.rpm > Dados.RED*.9
	# adversário
	if R.fase == "replay":
		if not toca_replay():
			return
	elif R.fase in ["intro","burn"]:
		var k := 1.0 if R.fase == "burn" and R.t < 4.5 else 0.0
		R.ogt += k*60*dt
		R.obs = k
		R.orpm += ((6000.0 if k else 1200.0)-R.orpm)*dt*4
	elif R.osai < 0:
		R.obs = 0.0
		var z := lerpf(-13,0,smoothstep(.3,2.1,R.t if R.fase == "rola" else 9.0))
		R.ogd += (z-R.oz)/.315
		R.ogt += (z-R.oz)/.36
		R.oz = z
		R.orpm += ((1900.0 if R.fase == "rola" else 4900+300*sin(T*8))-R.orpm)*dt*4
	elif R.ofim < 0:
		var t: float = T-R.osai
		if t > 0:
			var vm := Dados.curva_v(R.oet, R.oet, R.D)
			R.ov = Dados.curva_v(t, R.oet, R.D)
			R.oz = Dados.curva_x(t, R.oet, R.D)
			R.obs = clampf(1.1-t*.75,0,1)
			R.ogd += R.ov/.315*dt
			R.ogt += (R.ov+R.obs*14)/.36*dt
			var q: float = R.ov/vm
			var gv := [0.0,.2,.42,.62,.82,1.1]
			var g := 0
			while g < 4 and q > gv[g+1]:
				g += 1
			R.orpm = lerpf(4300,7100,clampf((q-gv[g])/(gv[g+1]-gv[g]),0,1))
			R.oemp += ((.05 if t < 1.3 else .012)-R.oemp)*dt*4
			R.ox = 2.4+sin(t*1.3+R.ruido)*.16*minf(1,t)
			if R.oz >= R.D:
				R.ofim = T
	else:
		R.ov = maxf(0, R.ov-15*dt)
		R.oz += R.ov*dt
		R.ogd += R.ov/.315*dt
		R.ogt += R.ov/.36*dt
		R.orpm += (1500-R.orpm)*dt
		R.oemp *= .95
		R.obs = 0.0
	if R.fase == "vai" and ((c.x >= R.D and not R.bat) or (R.bat and c.v < 1) or (R.ofim > 0 and T-R.ofim > 4)):
		var ch: bool = c.x >= R.D and not R.bat
		R.venci = ch and not R.queimou and not R.bat and R.ofim < 0
		R.et = R.tv-(c.x-R.D)/maxf(c.v,1) if ch else 0.0
		R.vf = c.v
		R.dif = T-R.ofim if R.ofim > 0 else (R.D-R.oz)/maxf(R.ov,8)
		fase("fim")
		hud.bs_ok = false
		msg("Ganhou!" if R.venci else "Largada queimada" if R.queimou else "Bateu!" if R.bat else "Perdeu")
	if R.fase == "fim":
		c.v = maxf(0, c.v-13*dt)
		c.w = c.v
		c.x += c.v*dt
		R.zc = c.x
		if not R.bat:
			R.x += (-2.4-R.x)*dt*.8
			R.yaw *= 1-minf(1,dt*3)
		R.gd += c.v/.315*dt
		R.gt += c.v/.36*dt
		R.bs = 0.0
		R.emp += (-.012-R.emp)*dt*4
		c.rpm += (1500-c.rpm)*dt*1.5
		if R.t < .5:
			grava()
		if R.t > (3.4 if R.bat else 2.4):
			if R.rec.size() > 60 and not R.bat:
				fase("replay")
				R.rt = 0.0
				fum.clear()
				hud.bs = "Pular"
				msg("Replay")
				R.tm = 99.0
			else:
				resultado()
				return
	for q in [[R.x,R.zc+meu.m.zr,R.bs,c.v],[R.ox,R.oz+rival.m.zr,R.obs,R.ov]]:
		if q[2] > .05:
			for s in [-1,1]:
				if randf() < q[2]*dt*38:
					fum.append({"p":Vector3(q[0]+s*.7,.22,q[1]),"v":Vector3(randf_range(-.7,.7)+s*.7,.5+randf()*.9,-2.2-randf()*2+q[3]*.25),"r":.35,"g":1.5+randf(),"t":0.0,"d":2+randf()*1.4,"k":0,"s":randf()*6})
	som.motor(c.rpm, (1.0 if gas else .1) if c.solto or R.fase == "burn" else .7 if gas else 0.0, .45 if R.fase == "intro" else .9)
	var di := absf(R.oz-R.zc)
	som.outro(R.orpm, (.8 if R.osai > 0 and R.ofim < 0 else .3)*.5/(1+di*.07))
	som.vol("pneu", clampf(R.bs*.9,0,1)*.45, .9+R.bs*.25)
	som.vol("nitro", .5 if c.nit else 0.0)
	som.vol("povo", .7 if R.fase == "fim" else .45*smoothstep(60,0,minf(absf(R.zc),absf(R.zc-R.D))))
	som.vol("vento", clampf(c.v/90,0,1)*.5)
	som.vol("turbo", c.turbo*minf(1,R.f.turbo*.35)*.07, .8+c.turbo*2.0)
	var j_: float = sin(T*90)*.004*R.bs
	if R.bs > .15 and R.fase == "vai":
		R.mk = R.zc+meu.m.zr
	if R.obs > .15 and R.osai > 0:
		R.omk = maxf(R.omk, R.oz+rival.m.zr)
	piso.set_shader_parameter("marca", Vector2(R.mk, R.omk))
	var quique: float = (sin(T*23+R.zc*.9)+sin(T*37))*.0035*clampf(c.v/40,0,1)
	meu.position = Vector3(R.x,absf(j_)+R.sobe,R.zc)
	meu.rotation = Vector3(0,R.yaw,R.rol)
	meu.pose(R.emp+quique, clampf(-R.vl*.012,-.05,.05)+j_, R.gd, R.gt, clampf(-R.yaw*1.1-vol*.12,-.4,.4))
	rival.position = Vector3(R.ox,0,R.oz)
	rival.pose(R.oemp,0,R.ogd,R.ogt,0)
	meu.freio(3.2 if R.fase == "fim" else .7 if R.fase == "vai" else 2.0)
	rival.freio(3.2 if R.ofim > 0 else .7)

func grava() -> void:
	var c: Dados.Motor = R.c
	R.rec.append([R.tv+(R.t if R.fase == "fim" else 0.0), R.x, c.x, R.yaw, R.emp, R.gd, R.gt, R.bs, c.rpm, c.v, R.ox, R.oz, R.oemp, R.ogd, R.ogt, R.obs, R.ov])

func toca_replay() -> bool: # largada e chegada em câmera lenta
	var r: Array = R.rec
	var fim: float = r[-1][0]
	R.rt += dt*.62
	var t: float = R.rt if R.rt < 1.7 else fim-1.55+(R.rt-1.7)*.8
	if t >= fim:
		resultado()
		return false
	var i: int = r.bsearch_custom([t], func(a, b): return a[0] < b[0])
	i = clampi(i, 1, r.size()-1)
	var k := clampf((t-r[i-1][0])/maxf(r[i][0]-r[i-1][0], .0001), 0, 1)
	var q := []
	for n in r[i].size():
		q.append(lerpf(r[i-1][n], r[i][n], k))
	var c: Dados.Motor = R.c
	R.x = q[1]; c.x = q[2]; R.zc = q[2]; R.yaw = q[3]; R.emp = q[4]; R.gd = q[5]; R.gt = q[6]; R.bs = q[7]; c.rpm = q[8]; c.v = q[9]
	R.ox = q[10]; R.oz = q[11]; R.oemp = q[12]; R.ogd = q[13]; R.ogt = q[14]; R.obs = q[15]; R.ov = q[16]
	return true

func solta(malha: Mesh, p: Vector3, v: Vector3, alt := .06, tinta: Material = null) -> void:
	var n := MeshInstance3D.new()
	n.mesh = malha
	if tinta:
		for i in malha.get_surface_count():
			if malha.surface_get_material(i) == Pecas.mat("pintura") or (malha.surface_get_material(i) and malha.surface_get_material(i).resource_name.begins_with("pintura")):
				n.set_surface_override_material(i, tinta)
	add_child(n)
	n.position = p
	n.rotation = Vector3(randf()*6, randf()*6, randf()*6)
	soltas.append({"n":n,"v":v,"w":Vector3(randf_range(-9,9),randf_range(-6,6),randf_range(-9,9)),"h":alt})

func bate() -> void:
	var c: Dados.Motor = R.c
	var no_rival: bool = R.x > -.8 and R.x < 5
	R.bat = true
	R.v0 = c.v
	R.lado = 1.0 if R.x > -1.2 else -1.0
	R.giro = -R.lado*randf_range(1.2,2.2)
	R.vl = -R.lado*(2.5+c.v*.06)
	treme = 2.5
	som.toca("batida")
	Input.vibrate_handheld(300)
	msg("Bateu!", "", 99)
	var f := clampf(c.v/45, .35, 1.15)
	var m: Dictionary = meu.m
	meu.amassa(Vector3(R.lado*m.wF*.75,.62,m.F-.15), Vector3(-R.lado*.34,-.10,-.72)*f, 1.15+.75*f)
	var b := Basis(Vector3.UP, R.yaw)
	var p: Vector3 = Vector3(R.x,0,c.x)
	var v := Vector3(0,0,c.v*.8)
	var voa := func(ix: float, iy: float) -> Vector3: return v*randf_range(.55,1.05)+Vector3(-R.lado*randf_range(0,ix), randf_range(iy*.5,iy), 0)
	solta(Pecas.peca("solta_capo"), p+b*Vector3(0,1.05,m.F-1.0), voa.call(4,9), .08, meu.tinta)
	solta(Pecas.peca("solta_choque"), p+b*Vector3(0,.4,m.F+.2), voa.call(5,4), .07)
	for i in 9:
		solta(Pecas.peca("solta_caco"), p+b*Vector3(R.lado*randf()*m.wF,.3+randf()*.6,m.F-randf()*.8), voa.call(7,7), .03, meu.tinta)
	if c.v > 26:
		var r := 2 if R.lado > 0 else 3
		meu.rodas[r].visible = false
		solta(meu.rodas[r].mesh, p+b*Vector3(R.lado*m.xF,.4,m.zf), voa.call(4,7)+v*.25, m.RF)
	if no_rival:
		rival.amassa(Vector3(-rival.m.wB*.8,.6,rival.m.B+.3), Vector3(.3,0,.3), 1.1)
	for i in 70:
		faisca(Vector3(R.x+R.lado*.8,.3+randf()*.5,c.x+m.F-.3), 6)

func rola_batida() -> void: # gira, capota se vier rápido e para
	var c: Dados.Motor = R.c
	c.v = maxf(0, c.v-(13.0 if c.v > 14 else 9.0)*dt)
	c.w = c.v
	R.yaw += R.giro*dt*clampf(c.v/20,0,1)
	if absf(R.x) > 5.0:
		R.x = signf(R.x)*5.0
		if absf(R.vl) > .8:
			som.toca("batida", .5, 1.2)
			treme = maxf(treme, 1.0)
			for i in 16:
				faisca(Vector3(R.x+signf(R.x)*.8,.4,c.x), 5)
		R.vl *= -.45
	var alvo_r := signf(-R.lado)*roundf(absf(R.rol)/PI)*PI
	if R.v0 > 38 and c.v > 11:
		R.rol -= R.lado*dt*clampf(c.v*.13, 1.5, 6.0)
	else:
		R.rol += (alvo_r-R.rol)*minf(1, dt*5)
	var baixo := 0.0
	for x in [-.95,.95]:
		for y in [0.0,1.28]:
			baixo = minf(baixo, x*sin(R.rol)+y*cos(R.rol))
	R.sobe = -baixo
	if c.v > 3 and randf() < .7:
		faisca(Vector3(R.x+randf_range(-.9,.9),.08,c.x+randf_range(-2,2)), 3.5)

func anda_soltas() -> void:
	for s in soltas:
		s.v.y -= 9.8*dt
		s.n.position += s.v*dt
		if s.w.length() > .01:
			s.n.global_rotate(s.w.normalized(), s.w.length()*dt)
		if s.n.position.y < s.h and s.v.y < 0:
			s.n.position.y = s.h
			if s.v.length() > 6 and randf() < .5:
				faisca(s.n.position, 2.5)
			s.v = Vector3(s.v.x*.72, -s.v.y*.38 if s.v.y < -1 else 0.0, s.v.z*.78)
			s.w *= .6
		if absf(s.n.position.x) > 5.9 and s.n.position.y < 1:
			s.n.position.x = signf(s.n.position.x)*5.9
			s.v.x *= -.4

func faisca(p: Vector3, f: float) -> void:
	fum.append({"p":p,"v":Vector3(randf_range(-.3,.7)*f,randf()*f*.8,randf_range(-.2,.8)*f*2.5),"r":.05,"g":0.0,"t":0.0,"d":.5+randf()*.4,"k":1,"s":0.0})

func resultado() -> void:
	var pr := 0.0
	var tx := ""
	var n: String = alvo.nome
	var vp: float = Dados.ACORDOS[acordo][1]
	if alvo.get("treino"):
		pr = 600*vp if R.venci else 200.0
		tx = "Treino pago. Dá pra comprar peça." if R.venci else "Perdeu, mas a galera passou o chapéu pra você."
	elif R.venci:
		pr = alvo.aposta*vp
		if int(G.pos) > 1:
			G.pos = int(G.pos)-1
			tx = n+" caiu. A rua é sua: você é o número 1 da lista!" if G.pos == 1 else "%s caiu. Você agora é o número %d da lista." % [n, G.pos]
		else:
			tx = n+" veio buscar o topo e voltou sem nada."
	else:
		pr = -R.aposta
		tx = "Você saiu antes da lanterna. Na rua isso é derrota." if R.queimou else "Carro na mureta. Com a traseira solta, alivie o pé e corrija no volante." if R.bat else "%s chegou %s s na frente." % [n, vg(R.dif)]
		if int(G.pos) == 1:
			G.pos = 2
			tx += " Você caiu para a posição 2."
	G.din = maxf(0, G.din+pr)
	if R.et > 0 and not R.queimou and not R.bat and R.D == 201 and R.et < G.rec.get(G.car, 99.0):
		G.rec[G.car] = R.et
		tx += " Novo recorde do carro!"
	G.lanche = false
	G.rep = maxi(0, int(G.rep)+(1 if R.venci else 0))
	pegos = not teste and randf() < .35
	salvar()
	var v: bool = R.venci
	tela = "res"
	hud.visible = false
	ui.visible = true
	som.cala()
	base([lab("Vitória" if v else "Derrota", 120, F), lab(tx, 31)], [num([[vg(R.et) if R.et > 0 else "–","tempo (s)"],[vg(R.reac,3) if R.reac >= 0 else "queimou","reação (s)"],[str(roundi(R.vf*3.6)),"km/h no fim"],[("+" if pr >= 0 else "−")+dinheiro(absf(pr)).substr(3),"reais"]]), lin([bot("Garagem", func(): vit = G.car; ir("gar")), bot("Voltar pro encontro", func(): ir("rp"), true)])])
# ---------- câmera, partículas e reflexo ----------

func longe() -> bool:
	return R.zc > R.D+9 or R.zc < R.D-25

func camera() -> void:
	var v := get_viewport().get_visible_rect().size
	var ret := v.y > v.x
	var e := Vector3.ZERO
	var a := Vector3.ZERO
	var f := 57.0 if ret else 41.0
	var k := 9.0
	var ch := tela
	if tela == "ini":
		e = Vector3(-.5+.35*sin(T*.13),.95+.1*sin(T*.1),-45.2)
		a = Vector3(1.5,1.25,-38)
		f = 42.0
	elif tela == "lista":
		e = Vector3(.1+.25*sin(T*.15),1.3,7.0)
		a = Vector3(-.75,1.0,2.5)
		f = 40.0
	elif tela == "gar":
		var g := T*.16+.6
		var d := 8.2 if ret else 6.6
		e = Vector3(clampf(sin(g)*d*.9,-6.3,6.3),1.35+.3*sin(T*.11),cos(g)*d)
		a = Vector3(0,(-.75 if tela == "gar" else .5)+(.1 if ret else .3),0)
		f = 57+21*absf(sin(g)) if ret else 42.0
		if not ret:
			a += Vector3(cos(g),0,-sin(g))*1.5
	elif tela == "pers":
		e = Vector3(.2,1.3,7.1)
		a = Vector3(.95,1.02,3.6)
		f = 38.0
	elif tela == "rp":
		var c: Array = rp.camera()
		e = c[0]
		a = c[1]
		f = c[2]
		k = c[3]
		ch = c[4]
	elif R:
		var z: float = R.zc
		var x: float = R.x
		if R.fase == "intro":
			var s: float = R.t
			k = 99
			f *= .85
			if s < 1.8:
				ch += "a"
				e = Vector3(x-2.6+s*.4,.55,z+5.4-s*.5)
				a = Vector3(x,.6,z+1)
			elif s < 3.5:
				ch += "b"
				e = Vector3(R.ox+2.5,.6+(s-1.8)*.2,R.oz+5.2)
				a = Vector3(R.ox,.6,R.oz+.5)
			else:
				ch += "c"
				e = Vector3(0,3.4-(s-3.5)*.5,z-13+(s-3.5)*1.5)
				a = Vector3(0,1,z+9)
		elif R.fase == "burn":
			ch += "d"
			e = Vector3(x-2.7+sin(T*.4)*.3,1.0,z+(6.8 if ret else 5.2))
			a = Vector3(x+.45,.65,z-1.2)
			k = 99
		elif R.fase == "replay":
			k = 99
			if R.rt < 1.0:
				ch += "r1"
				e = Vector3(x-2.2,.55,z+meu.m.zr-3.1)
				a = Vector3(x+.1,.5,z+.6)
			elif R.rt < 1.7:
				ch += "r2"
				e = Vector3(x-2.9,.5,z+5.5)
				a = Vector3(x+.9,.55,z)
			else:
				ch += "r3"
				e = Vector3(-5.4,.75,R.D+5.5)
				a = Vector3(-.4,.7,minf(maxf(z,R.oz), R.D+1))
				f *= .8
		elif R.bat and R.fase == "vai":
			ch += "g"
			e = Vector3(clampf(x-R.lado*4.6,-4.6,4.6),1.15,z+6.2)
			a = Vector3(x,.75,z)
			k = 99
		elif R.fase == "fim" or tela == "res":
			var s: float = R.t
			k = 99
			if longe():
				ch += "e"
				e = Vector3(x+2.6,1,z+7.5)
				a = Vector3(x,.6,z)
			else:
				ch += "f"
				e = Vector3(-5.6,.8+s*.1,R.D+13+s*4)
				a = Vector3(-1.2,.7,maxf(z,R.D-4))
				f *= .85
		else:
			var p := clampf(R.c.v/75,0,1)
			var st := 1.0 if R.fase == "vai" else 0.0
			e = Vector3(x*.86-.1,1.68-.28*p,z-(6.6 if ret else 5.9)-1.1*st*p-clampf(R.c.a,-5,15)*.06*st)
			a = Vector3(x*.62+R.yaw*3,.95,z+9)
			f *= 1+.34*p+(.1 if R.c.nit else 0.0)
			k = 14
	var novo := ch != corte_cam
	corte_cam = ch
	var q := 1.0 if novo else 1-exp(-dt*k)
	olho = olho.lerp(e, q)
	mira = mira.lerp(a, q)
	fov = lerpf(fov, f, 1.0 if novo else 1-exp(-dt*6))
	if R and R.fase == "vai":
		olho.z = e.z
	treme *= exp(-dt*3.5)
	var s := 0.0
	var rola := 0.0
	if tela == "hud" and R:
		s = treme*.05+(R.c.v*.00016+(.008 if R.c.nit else 0.0) if R.fase == "vai" else R.bs*.006)
		rola = 0.0 if R.bat or R.fase == "replay" else R.yaw*.12
	var j := func(n: float) -> float: return (sin(T*n)+sin(T*n*1.7+2))*s
	cam.look_at_from_position(olho+Vector3(j.call(47),absf(j.call(53))*.7,0), mira+Vector3(j.call(41)*1.5,j.call(59)*1.5,0), Vector3(sin(rola),cos(rola),0))
	cam.fov = clampf(fov,20,110)
	var b := cam.global_transform
	var m := func(p: Vector3) -> Vector3: return Vector3(p.x,-p.y,p.z)
	cam2.global_transform = Transform3D(Basis(-m.call(b.basis.x), m.call(b.basis.y), m.call(b.basis.z)), m.call(b.origin))
	cam2.fov = cam.fov
	var w := Vector2(get_viewport().size)*(.42 if get_viewport().scaling_3d_scale > .7 else .3)
	var t := Vector2i(maxi(64,int(w.x)),maxi(64,int(w.y)))
	if (espelho.size-t).length() > 8:
		espelho.size = t
	(tela_fx.material as ShaderMaterial).set_shader_parameter("borrao", clampf((R.c.v-22)/75,0,1)*.09+(.035 if R.c.nit else 0.0) if R and tela == "hud" else 0.0)

func sp(p: Vector3, tam: float, c: Color, tipo := 1.0, rot := 0.0, ex := 1.0) -> void:
	if spr.size() < 800:
		spr.append([p,tam,c,tipo,rot,ex])

func brilhos() -> void:
	spr.clear()
	var a := mundo.amb
	var L := Color(a.lampc.x,a.lampc.y,a.lampc.z,0)
	var ez := olho.z
	if mundo != oficina:
		for z in [1.0, mundo.dist+1.0]:
			for s in [-1,1]:
				var q: float = (.5 if a.dia < .5 else .22)/(1+maxf(0,z-ez)*.03)
				sp(Vector3(s*(a.lx-1.78),a.lh-.1,z), 1.5, L*q)
				if a.dia < .5:
					sp(Vector3(s*(a.lx-1.78),a.lh*.5,z), 3.1, L*(.07*q), 2, 0, a.lh*.5/3.1)
		for c in ([] if tela == "rp" else [rival] if R and R.bat else [meu, rival] if rival.visible else [meu]):
			for s in [-1,1]:
				var x: float = s*c.m.wF*.76
				sp(c.giro.to_global(Vector3(x,c.m.yFarol,c.m.F+.2)-c.giro.position), .36, Color(.8,.74,.62,0)*(.9 if tela == "hud" else .6))
				sp(c.giro.to_global(Vector3(s*c.m.wB*.7,c.m.yLant,c.m.B-.2)-c.giro.position), .34, Color(.35,.02,.01,0)*(2.5 if R and R.fase != "vai" else .8))
		for p in mundo.parados:
			if p[1] and absf(p[0].position.z-ez) < 70:
				for s in [-1,1]:
					sp(p[0].to_global(Vector3(s*.62,p[0].m.yFarol,p[0].m.F+.2)), .5, Color(.7,.62,.5,0))
		if tela == "rp":
			rp.brilhos()
	luz_lant.visible = false
	luz_nit.visible = false
	if R and R.fase in ["alinha","vai","fim","replay"]: # flashes dos celulares
		for i in 2:
			if randf() < .22:
				sp(Vector3((1 if randf() < .5 else -1)*randf_range(7.3,10), 1.5, randf_range(-20,28) if R.zc < R.D*.6 else R.D+randf_range(-8,12)), randf_range(.25,.6), Color(2.6,2.8,3.2,0))
	if R and R.bat:
		var mo: Vector3 = meu.to_global(Vector3(0,.95,meu.m.F-.9))
		if randf() < dt*22:
			fum.append({"p":mo,"v":Vector3(randf_range(-.4,.4),1.6+randf(),R.c.v*.5),"r":.3,"g":1.2,"t":0.0,"d":2.4,"k":2,"s":randf()*6})
		if R.v0 > 34:
			for i in 3:
				sp(mo+Vector3(randf_range(-.3,.3),randf()*.45,randf_range(-.3,.3)), randf_range(.25,.5), Color(2.4,.9,.18,0))
	if R and tela == "hud":
		var p: Vector3 = lanterneiro.esq.global_transform*lanterneiro.esq.get_bone_global_pose(lanterneiro.esq.find_bone("RightHand")).origin
		lanterneiro.visible = R.zc < 3.2
		if lanterneiro.visible:
			if R.luz:
				sp(p, .40, Color(1.5,2,.9,0))
				luz_lant.visible = true
				luz_lant.position = p
			else:
				sp(p, .22, Color(1.4,.1,.05,0))
		if R.c.nit:
			luz_nit.visible = true
			luz_nit.position = Vector3(R.x,.35,R.zc+meu.m.B-.4)
			luz_nit.light_energy = 5+randf()*3
			for s in [-1,1]:
				for i in 5:
					sp(Vector3(R.x+s*.44,.36,R.zc+meu.m.B-.15-i*.17), .3-i*.04, Color(.9,1.5,2.6,0) if i < 3 else Color(1.6,.8,.35,0))
		if R.fase == "vai" and R.c.cut > R.f.troca*.5:
			for s in [-1,1]:
				sp(Vector3(R.x+s*.44,.36,R.zc+meu.m.B-.25), .42, Color(3,1.4,.4,0))
	var lum := Color(a.horiz.srgb_to_linear())*1.1+L*.16+Color(.10,.10,.10,0)
	for p in fum:
		p.t += dt
		if p.k == 1:
			p.v.y -= 9*dt
		else:
			p.v *= Vector3(1-dt*1.4,1-dt*.5,1-dt*1.4)
		p.p += p.v*dt
		p.r += p.g*dt
		p.p.y = maxf(p.p.y,.03)
		var q: float = p.t/p.d
		if q < 1:
			if p.k == 1:
				sp(p.p, p.r, Color(6*(1-q),3*(1-q),1,0))
			elif p.k == 2:
				sp(p.p, p.r, Color(.03,.03,.032,.4*minf(1,p.t*5)*(1-q)), 0, p.s+p.t*.5, p.s)
			elif p.k == 3:
				sp(p.p, p.r, Color(lum.r*1.5+.05,lum.g*1.1+.03,lum.b*.9+.02,.20*minf(1,p.t*5)*(1-q)), 0, p.s+p.t*.3, p.s)
			else:
				var lz: float = (.50 if mundo.amb.dia < .5 else .8)*clampf(1.15-p.p.y*.30,.35,1)*(.7+.3*sin(p.s*7)) # mais escura no alto, com volume
				sp(p.p, p.r, Color(lum.r*lz,lum.g*lz,lum.b*lz,.19*minf(1,p.t*6)*(1-q)*(1-q*.4)), 0, p.s+p.t*.4, p.s)
	fum = fum.filter(func(p): return p.t < p.d)
	if fum.size() > 260:
		fum = fum.slice(fum.size()-260)
	if a.get("chuva"):
		var d := (mira-olho).normalized()
		var lado := Vector3(-d.z,0,d.x).normalized()
		for i in 230:
			var h := func(n: float) -> float: return fposmod(sin(i*n)*43758.5, 1.0)
			sp(olho+d*(3.5+h.call(12.9)*22)+lado*(h.call(39.4)-.5)*22+Vector3(0, fposmod(h.call(78.2)*9-T*13,9.0)-3-d.y*8, 0), .012+h.call(5.1)*.006, Color(.17,.20,.22,0), 3, 0, 20)
	var b := PackedFloat32Array()
	b.resize(800*20)
	var o := 0
	for q in spr:
		var p: Vector3 = q[0]
		var c: Color = q[2]
		b[o] = 1
		b[o+3] = p.x
		b[o+5] = 1
		b[o+7] = p.y
		b[o+10] = 1
		b[o+11] = p.z
		b[o+12] = c.r
		b[o+13] = c.g
		b[o+14] = c.b
		b[o+15] = c.a
		b[o+16] = q[1]
		b[o+17] = q[3]
		b[o+18] = q[4]
		b[o+19] = q[5]
		o += 20
	parts.buffer = b
	parts.visible_instance_count = spr.size()
	for i in 2:
		var c: Carro = meu if i == 0 else rival
		piso.set_shader_parameter("carro%d" % (i+1), Vector4(c.position.x,c.position.z,c.rotation.y,c.m.L/2) if c.visible and not c.m.is_empty() else Vector4(99,99,0,2))
var piloto = null

func _process(d: float) -> void:
	dt = minf(d,.05)
	if R and ((R.fase == "fim" and R.t < .9 and not R.bat) or (R.fase == "vai" and R.bat and R.c.v > R.v0-9)):
		dt *= .4
	T += dt
	if tela == "hud" and R:
		if piloto:
			piloto.call()
		if R:
			corre(hud.aperta("gas"), hud.aperta("nitro"), (1.0 if hud.aperta("dir") else 0.0)-(1.0 if hud.aperta("esq") else 0.0))
	if tela == "rp":
		rp.tick(dt)
	elif avatar.visible:
		avatar.anima(dt, 0)
	if DisplayServer.get_name() == "headless":
		return
	anda_soltas()
	camera()
	brilhos()
	if teste:
		return
	media += (d*1000-media)*.05
	nq += 1
	if nq > 70:
		nq = 0
		var v := get_viewport()
		if media > 21 and v.scaling_3d_scale > .5:
			v.scaling_3d_scale = maxf(.5, v.scaling_3d_scale*.87)
			if v.scaling_3d_scale < .7:
				v.msaa_3d = Viewport.MSAA_2X
		elif media < 17.2 and v.scaling_3d_scale < 1:
			v.scaling_3d_scale = minf(1, v.scaling_3d_scale*1.05)
			nq = -200

func _notification(w: int) -> void:
	if w == NOTIFICATION_WM_GO_BACK_REQUEST:
		if tela in ["lista","rp","res"]:
			ir("gar")
		elif tela in ["ini","gar"]:
			salvar()
			OS.kill(OS.get_process_id()) if OS.get_name() == "Android" else get_tree().quit() # a saída normal pode travar o Vulkan
	if w == NOTIFICATION_APPLICATION_PAUSED:
		salvar()

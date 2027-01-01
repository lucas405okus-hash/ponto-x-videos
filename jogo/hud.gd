class_name Hud extends Control
# Painel da corrida: desenha mostrador e botões e lê vários dedos ao mesmo tempo
signal acao
var j
var F: Font
var FB: Font
var dedos := {}
var R := {}
var verde := Color(.56,.80,.36)
var sinal := Color(.89,.23,.17)
var tinta := Color(.93,.91,.86)
var fraco := Color(.93,.91,.86,.6)
var titulo := ""
var sub := ""
var bs := "Troca"
var bs_ok := false

func aperta(n: String) -> bool:
	return n in dedos.values()

func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	get_viewport().size_changed.connect(arruma)

func vs() -> Vector2:
	return get_viewport().get_visible_rect().size

func arruma() -> void:
	var a: Rect2 = j.area()
	var g := 12.0
	var W := a.size.x
	var b := a.end.y-g
	R = {}
	if vs().y > vs().x*1.05:
		var u := (W-g*5)/10
		R.esq = Rect2(a.position.x+g, b-232, u*1.75, 132)
		R.dir = Rect2(R.esq.end.x+g, b-232, u*1.75, 132)
		R.meio = Rect2(R.dir.end.x+g, b-232, u*3.4, 132)
		R.nitro = Rect2(a.position.x+g, b-90, u*6.9+g*2, 90)
		R.gas = Rect2(R.meio.end.x+g, b-232, a.end.x-g-R.meio.end.x-g, 232)
		R.rel = Vector3(vs().x/2, b-250, minf(W*.36, 250))
	else:
		R.esq = Rect2(a.position.x+g, b-176, 125, 168)
		R.dir = Rect2(R.esq.end.x+g, b-176, 125, 168)
		R.gas = Rect2(a.end.x-g-170, b-214, 170, 206)
		R.meio = Rect2(R.gas.position.x-g-170, b-214, 170, 112)
		R.nitro = Rect2(R.gas.position.x-g-170, b-90, 170, 82)
		R.rel = Vector3(vs().x/2, b-4, 158)

func _input(e: InputEvent) -> void:
	if not visible:
		return
	if e is InputEventScreenTouch:
		if e.pressed:
			for n in ["esq","dir","meio","nitro","gas"]:
				if R[n].grow(8).has_point(e.position):
					dedos[e.index] = n
					if n == "meio":
						acao.emit()
				if dedos.has(e.index):
					break
		else:
			dedos.erase(e.index)
	elif e is InputEventScreenDrag and dedos.has(e.index) and dedos[e.index] in ["esq","dir"]:
		for n in ["esq","dir"]:
			if R[n].grow(8).has_point(e.position):
				dedos[e.index] = n
	elif e is InputEventKey and not e.echo:
		var n: String = {KEY_UP:"gas",KEY_W:"gas",KEY_LEFT:"esq",KEY_A:"esq",KEY_RIGHT:"dir",KEY_D:"dir",KEY_N:"nitro",KEY_SHIFT:"nitro"}.get(e.keycode, "")
		if e.keycode == KEY_SPACE and e.pressed:
			acao.emit()
		if n:
			if e.pressed:
				dedos["k"+n] = n
			else:
				dedos.erase("k"+n)

func texto(t: String, c: Vector2, tam: int, cor := Color.WHITE, f: Font = null, borda := 0) -> void:
	f = f if f else F
	var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	var p := c+Vector2(-w/2, tam*.34)
	if borda:
		draw_string_outline(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, borda, Color(0,0,0,.55))
	draw_string(f, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)

func bloco(r: Rect2, cor: Color) -> void:
	var s := StyleBoxFlat.new()
	s.bg_color = cor
	s.set_corner_radius_all(3)
	draw_style_box(s, r)

func _process(_d: float) -> void:
	if visible:
		queue_redraw()

func _draw() -> void:
	if R.is_empty():
		arruma()
	var r = j.R
	if not r:
		return
	var c: Dados.Motor = r.c
	var a: Rect2 = j.area()
	var esc := Color(.02,.025,.03,.36)
	var y := a.position.y+34
	var x0 := a.position.x+30
	var L := a.size.x-60
	draw_line(Vector2(x0,y), Vector2(x0+L,y), Color(tinta,.28), 2, true)
	draw_rect(Rect2(x0+L*clampf(r.oz/r.D,0,1)-3, y-11, 6, 22), sinal)
	draw_rect(Rect2(x0+L*clampf(r.zc/r.D,0,1)-3, y-15, 6, 30), tinta)
	var ty := vs().y*(.19 if vs().y > vs().x else .2)
	if titulo:
		texto(titulo, Vector2(vs().x/2, ty), 72, tinta, F, 7)
	if sub:
		texto(sub, Vector2(vs().x/2, ty+56), 29, tinta, j.FC, 6)
	if r.bat or r.fase in ["replay","fim"]: # cena limpa na batida, na chegada e no replay
		if r.fase == "replay":
			bloco(R.meio, esc)
			texto(bs, R.meio.get_center(), 48, tinta)
		return
	for n in ["esq","dir"]:
		bloco(R[n], Color(tinta,.3) if aperta(n) else esc)
		var m: Vector2 = R[n].get_center()
		var s := -1 if n == "esq" else 1
		draw_colored_polygon(PackedVector2Array([m+Vector2(s*14,0),m+Vector2(-s*10,-16),m+Vector2(-s*10,16)]), tinta)
	bloco(R.meio, tinta if bs_ok else esc)
	texto(bs, R.meio.get_center(), 40, Color(.06,.06,.065) if bs_ok else tinta, j.FC)
	bloco(R.nitro, esc)
	if r.f.nt > 0:
		var q: Rect2 = R.nitro
		q.size.x *= c.nos/r.f.nt
		if q.size.x > 20:
			bloco(q, Color(.45,.62,.72,.8 if c.nit else .38))
	texto("Nitro" if r.f.nt > 0 else "Sem nitro", R.nitro.get_center(), 31, tinta if r.f.nt > 0 else Color(tinta,.35), j.FC)
	bloco(R.gas, Color(tinta,.34) if aperta("gas") else esc)
	draw_rect(Rect2(R.gas.position.x, R.gas.end.y-3, R.gas.size.x, 3), tinta)
	texto("Acelera", R.gas.get_center(), 36, tinta, j.FC)
	var o := Vector2(R.rel.x, R.rel.y)
	var ra: float = R.rel.z
	var A := func(v: float) -> float: return PI*(1.06+.88*clampf(v,0,8000)/8000)
	var fundo := PackedVector2Array()
	for i in 41:
		fundo.append(o+Vector2.from_angle(PI+PI*i/40)*(ra+20))
	draw_colored_polygon(fundo, Color(.02,.025,.03,.42))
	draw_arc(o, ra, A.call(0.0), A.call(8000.0), 60, Color(tinta,.18), 6, true)
	var alin: bool = r.fase == "alinha"
	var tro: bool = r.fase == "vai" and c.g < 4
	if alin:
		draw_arc(o, ra, A.call(Dados.FAIXA[0]), A.call(Dados.FAIXA[1]), 24, verde, 12, true)
	if tro:
		draw_arc(o, ra, A.call(Dados.RED*.9), A.call(Dados.RED*.99), 16, verde, 12, true)
	draw_arc(o, ra, A.call(Dados.RED), A.call(8000.0), 16, sinal, 6, true)
	var ok: bool = (alin and c.rpm > Dados.FAIXA[0] and c.rpm < Dados.FAIXA[1]) or (tro and c.rpm > Dados.RED*.9)
	draw_arc(o, ra-3, A.call(0.0), A.call(c.rpm), 50, verde if ok else tinta, 6, true)
	for i in 9:
		texto(str(i), o+Vector2.from_angle(A.call(i*1000.0))*ra*.82, int(ra*.105), fraco)
	var ag := Vector2.from_angle(A.call(c.rpm))
	draw_line(o+ag*ra*.66, o+ag*(ra+8), sinal, 4, true)
	if r.fase in ["intro","burn"]:
		var l := ra*.66
		var yb := o.y-ra*.17
		texto("Temperatura dos pneus", Vector2(o.x, yb-22), int(ra*.13), tinta)
		draw_rect(Rect2(o.x-l, yb, l*2, 20), Color(1,1,1,.15))
		draw_rect(Rect2(o.x, yb, l*.36, 20), verde)
		draw_rect(Rect2(o.x-l, yb+5, l*2*minf(1, c.temp/1.5), 10), Color(1,.25,.2) if c.temp > 1.02 else tinta)
	else:
		texto(str(roundi(c.v*3.6)), o+Vector2(-ra*.1,-ra*.3), int(ra*.42), tinta)
		texto("km/h", o+Vector2(-ra*.1,-ra*.06), int(ra*.11), fraco)
		texto(str(c.g+1), o+Vector2(ra*.45,-ra*.29), int(ra*.30), verde if ok and tro else tinta)
		if r.bs > .35 and r.fase == "vai":
			texto("Patinando: alivie", o+Vector2(0,-ra*.62), int(ra*.125), Color(1,.35,.28))

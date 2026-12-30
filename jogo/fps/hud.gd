extends Control
# Tela de jogo: mira, vida, munição, radar e controles de toque.
signal pausar

const FONTE: Font = preload("res://menu/font/PT_Sans-Web-Bold.ttf")
const LARANJA := Color(1.0, 0.55, 0.16)
const CIANO := Color(0.36, 0.86, 0.95)

var j: Player
var jogo: Node
var dedos := {}
var manche := -1
var base := Vector2.ZERO
var pino := Vector2.ZERO
var textos: Array = []
var marca := 0.0
var marca_cor := Color.WHITE
var feridas: Array = []
var msg := ""
var msg_t := 0.0
var titulo := ""
var titulo_t := 0.0
var botoes := {}
# desenhos dos módulos: cada um recebe (hud) e usa hud.txt, hud.barra, hud.draw_*
var camadas: Array[Callable] = []

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	montar_botoes()

func ligar(p: Player) -> void:
	j = p
	montar_botoes()
	j.acertou.connect(func(c: bool, m: bool, v: float, onde: Vector3) -> void:
		marca = 0.32 if m else 0.16
		marca_cor = Color(1, 0.25, 0.15) if m else (Color(1, 0.85, 0.25) if c else Color.WHITE)
		if textos.size() > 10:
			textos.pop_front()
		textos.append([onde + Vector3(randf_range(-0.3, 0.3), 0.2, 0), str(roundi(v)), 0.8, c]))
	j.ferido.connect(func(ang: float) -> void: feridas.append([ang, 1.4]))
	j.aviso.connect(func(t: String) -> void: avisar(t))

func avisar(t: String) -> void:
	msg = t
	msg_t = 2.2

func anunciar(t: String) -> void:
	titulo = t
	titulo_t = 3.0

func montar_botoes() -> void:
	var w := size.x
	var h := size.y
	botoes = {
		"tiro": [Vector2(w - 150, h - 175), 72.0], "tiro2": [Vector2(96, h - 420), 46.0],
		"mira": [Vector2(w - 78, h - 330), 48.0], "pulo": [Vector2(w - 62, h - 92), 44.0],
		"agacha": [Vector2(w - 268, h - 66), 44.0], "recarga": [Vector2(w - 300, h - 190), 44.0],
		"granada": [Vector2(w - 232, h - 300), 42.0], "kit": [Vector2(w - 392, h - 96), 40.0],
		"troca": [Vector2(w * 0.5, h - 62), 0.0], "pausa": [Vector2(w - 48, 48), 30.0],
	}

func _input(e: InputEvent) -> void:
	if not visible or j == null:
		return
	if e is InputEventScreenTouch:
		if e.pressed:
			_toca(e.index, e.position)
		else:
			_solta(e.index)
	elif e is InputEventScreenDrag:
		if e.index == manche:
			var v: Vector2 = e.position - base
			if v.length() > 110.0:
				base += v - v.limit_length(110.0)
			pino = (e.position - base).limit_length(85.0)
			j.mover = pino / 85.0 if pino.length() > 12.0 else Vector2.ZERO
		elif dedos.has(e.index) and dedos[e.index] != "":
			j.olhar(e.relative * (1.0 + minf(e.relative.length() / 60.0, 0.6)))
	elif e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		j.olhar(e.relative * 0.6)
	elif e is InputEventMouseButton and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		if e.button_index == MOUSE_BUTTON_LEFT:
			j.atirando = e.pressed
		elif e.button_index == MOUSE_BUTTON_RIGHT:
			j.mirando = e.pressed
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_SPACE: j.pulo = 0.15
			KEY_C: j.agachado = not j.agachado
			KEY_R: j.recarregar()
			KEY_Q: j.alternar()
			KEY_G: j.jogar_granada()
			KEY_H: j.curar()
			KEY_ESCAPE: pausar.emit()

func _toca(i: int, p: Vector2) -> void:
	var achou := ""
	for k: String in botoes:
		if k == "troca":
			if Rect2(size.x * 0.5 - 130, size.y - 100, 260, 90).has_point(p):
				achou = k
		elif p.distance_to(botoes[k][0]) < float(botoes[k][1]) * 1.12:
			achou = k
	if achou == "" and p.x < size.x * 0.42 and manche < 0:
		manche = i
		base = p
		pino = Vector2.ZERO
		return
	dedos[i] = achou if achou != "" else "olhar"
	match achou:
		"tiro", "tiro2": j.atirando = true
		"mira":
			if j.recarga <= 0.0:
				j.mirando = not j.mirando
		"pulo": j.pulo = 0.15
		"agacha": j.agachado = not j.agachado
		"recarga": j.recarregar()
		"granada": j.jogar_granada()
		"kit": j.curar()
		"troca":
			j.alternar()
			dedos[i] = ""
		"pausa":
			dedos[i] = ""
			pausar.emit()

func _solta(i: int) -> void:
	if i == manche:
		manche = -1
		pino = Vector2.ZERO
		j.mover = Vector2.ZERO
	dedos.erase(i)
	j.atirando = dedos.values().has("tiro") or dedos.values().has("tiro2")

func soltar_tudo() -> void:
	dedos.clear()
	manche = -1
	pino = Vector2.ZERO
	if j:
		j.mover = Vector2.ZERO
		j.atirando = false

func _process(dt: float) -> void:
	if not visible or j == null:
		return
	montar_botoes()
	marca -= dt
	msg_t -= dt
	titulo_t -= dt
	for t: Array in textos:
		t[2] -= dt
		t[0].y += dt * 0.9
	textos = textos.filter(func(t: Array) -> bool: return t[2] > 0.0)
	for f: Array in feridas:
		f[1] -= dt
	feridas = feridas.filter(func(f: Array) -> bool: return f[1] > 0.0)
	queue_redraw()

func txt(p: Vector2, s: String, tam: int, cor := Color.WHITE, alinha := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	var l := FONTE.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
	if alinha == HORIZONTAL_ALIGNMENT_CENTER:
		p.x -= l * 0.5
	elif alinha == HORIZONTAL_ALIGNMENT_RIGHT:
		p.x -= l
	draw_string(FONTE, p + Vector2(0, 2), s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, Color(0, 0, 0, 0.55 * cor.a))
	draw_string(FONTE, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)

func barra(p: Vector2, l: float, a: float, v: float, cor: Color) -> void:
	draw_rect(Rect2(p, Vector2(l, a)), Color(0, 0, 0, 0.5))
	draw_rect(Rect2(p, Vector2(l * clampf(v, 0, 1), a)), cor)

func _draw() -> void:
	if j == null:
		return
	var w := size.x
	var h := size.y
	var c := size * 0.5
	var a: Dictionary = Dados.ARMAS[j.arma]
	# luneta do rifle
	if j.arma == "precisao" and j.mira_t > 0.9:
		var r := h * 0.44
		draw_arc(c, r + w * 0.5, 0, TAU, 96, Color.BLACK, w)
		draw_arc(c, r, 0, TAU, 96, Color(0.1, 0.1, 0.1), 6.0)
		draw_line(c - Vector2(r, 0), c + Vector2(r, 0), Color(0, 0, 0, 0.8), 1.5)
		draw_line(c - Vector2(0, r), c + Vector2(0, r), Color(0, 0, 0, 0.8), 1.5)
		draw_circle(c, 2.5, Color(1, 0.2, 0.1))
	# dano recebido
	var perigo := clampf((45.0 - j.vida) / 45.0, 0.0, 1.0) * (0.55 + 0.2 * sin(Time.get_ticks_msec() * 0.006))
	for f: Array in feridas:
		perigo = maxf(perigo, f[1] * 0.4)
		var ang: float = f[0] - PI * 0.5
		draw_arc(c, 150.0, ang - 0.32, ang + 0.32, 16, Color(1, 0.2, 0.12, minf(f[1], 0.9)), 9.0)
	if perigo > 0.01:
		var cor := Color(0.8, 0.04, 0.0, perigo * 0.7)
		var z := Color(cor, 0.0)
		var b := 150.0
		draw_polygon([Vector2.ZERO, Vector2(w, 0), Vector2(w, b), Vector2(0, b)], [cor, cor, z, z])
		draw_polygon([Vector2(0, h), Vector2(w, h), Vector2(w, h - b), Vector2(0, h - b)], [cor, cor, z, z])
		draw_polygon([Vector2.ZERO, Vector2(0, h), Vector2(b, h), Vector2(b, 0)], [cor, cor, z, z])
		draw_polygon([Vector2(w, 0), Vector2(w, h), Vector2(w - b, h), Vector2(w - b, 0)], [cor, cor, z, z])
	# mira
	if j.mira_t < 0.6 and j.ativo:
		var g := 7.0 + float(a.abre) * 4.0 * (1.0 + j.espalha) + minf(j.velocity.length(), 6.0) * 2.0
		for v: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
			draw_line(c + v * g, c + v * (g + 11.0), Color(0, 0, 0, 0.5), 4.0)
			draw_line(c + v * g, c + v * (g + 11.0), Color(1, 1, 1, 0.95), 2.0)
		draw_circle(c, 1.6, Color.WHITE)
	if marca > 0.0:
		for v: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
			draw_line(c + v * 9.0, c + v * 19.0, marca_cor, 3.0)
	for t: Array in textos:
		if not j.camera.is_position_behind(t[0]):
			var p := j.camera.unproject_position(t[0])
			txt(p, t[1], 30 if t[3] else 22, Color(1, 0.82, 0.2, minf(t[2] * 2.0, 1)) if t[3] else Color(1, 1, 1, minf(t[2] * 2.0, 1)), HORIZONTAL_ALIGNMENT_CENTER)
	# vida e colete
	var x := 40.0
	txt(Vector2(x, h - 44), str(ceili(j.vida)), 40, Color.WHITE if j.vida > 35 else Color(1, 0.3, 0.2))
	barra(Vector2(x + 78, h - 72), 230, 12, j.vida / 100.0, Color(0.95, 0.96, 0.94) if j.vida > 35 else Color(1, 0.28, 0.18))
	barra(Vector2(x + 78, h - 54), 230, 6, j.colete / 100.0, CIANO)
	# arma
	draw_rect(Rect2(c.x - 130, h - 96, 260, 78), Color(0.02, 0.03, 0.04, 0.5))
	draw_rect(Rect2(c.x - 130, h - 96, 4, 78), LARANJA)
	txt(Vector2(c.x - 114, h - 68), a.nome, 19, Color(1, 1, 1, 0.8))
	txt(Vector2(c.x - 114, h - 30), "RECARREGANDO" if j.recarga > 0 else str(j.municao[j.arma]), 22 if j.recarga > 0 else 38, LARANJA if j.recarga > 0 or j.municao[j.arma] <= int(a.pente) / 5 else Color.WHITE)
	if j.recarga <= 0:
		txt(Vector2(c.x - 40, h - 32), "/ " + str(j.reservas[j.arma]), 24, Color(1, 1, 1, 0.6))
	txt(Vector2(c.x + 118, h - 32), "trocar", 17, Color(1, 1, 1, 0.55), HORIZONTAL_ALIGNMENT_RIGHT)
	# topo
	var resta: int = jogo.vivos() + jogo.a_nascer
	draw_rect(Rect2(c.x - 170, 14, 340, 54), Color(0.02, 0.03, 0.04, 0.5))
	txt(Vector2(c.x - 156, 50), "Onda " + str(jogo.onda) + ("" if jogo.modo == "sobrevivencia" else " de " + str(jogo.TOTAL_ONDAS)), 24)
	txt(Vector2(c.x + 156, 50), str(resta) + (" robô" if resta == 1 else " robôs"), 24, LARANJA, HORIZONTAL_ALIGNMENT_RIGHT)
	txt(Vector2(w - 100, 56), str(jogo.pontos), 26, Color.WHITE, HORIZONTAL_ALIGNMENT_RIGHT)
	_radar(Vector2(112, 112), 82.0)
	if msg_t > 0.0:
		txt(Vector2(c.x, h * 0.68), msg, 24, Color(1, 1, 1, minf(msg_t * 2.0, 1)), HORIZONTAL_ALIGNMENT_CENTER)
	if titulo_t > 0.0:
		txt(Vector2(c.x, h * 0.28), titulo, 56, Color(1, 1, 1, minf(titulo_t, 1)), HORIZONTAL_ALIGNMENT_CENTER)
	if Dados.d.fps:
		txt(Vector2(212, 40), str(Engine.get_frames_per_second()) + " fps", 20, Color(1, 1, 1, 0.7))
	for f: Callable in camadas:
		f.call(self)
	_toques()

func _radar(c: Vector2, r: float) -> void:
	draw_circle(c, r, Color(0.02, 0.04, 0.05, 0.55))
	draw_arc(c, r, 0, TAU, 48, Color(1, 1, 1, 0.35), 2.0)
	draw_arc(c, r * 0.5, 0, TAU, 32, Color(1, 1, 1, 0.12), 1.0)
	var t := Time.get_ticks_msec() * 0.002
	draw_line(c, c + Vector2.from_angle(t) * r, Color(CIANO, 0.35), 2.0)
	for q: Node3D in get_tree().get_nodes_in_group("robos"):
		if q.dead:
			continue
		var v := q.global_position - j.global_position
		var p := Vector2(v.x, v.z).rotated(j.giro) * r / 45.0
		p = p.limit_length(r - 6.0)
		draw_circle(c + p, 5.0, Color(1, 0.25, 0.15))
	draw_colored_polygon([c + Vector2(0, -9), c + Vector2(6, 7), c + Vector2(-6, 7)], Color.WHITE)

func _botao(k: String, cheio := false, cor := Color(0.02, 0.03, 0.04, 0.42)) -> void:
	var p: Vector2 = botoes[k][0]
	var r: float = botoes[k][1]
	draw_circle(p, r, Color(LARANJA, 0.75) if cheio else cor)
	draw_arc(p, r, 0, TAU, 40, Color(1, 1, 1, 0.5), 2.0)

func _toques() -> void:
	var b := Color(1, 1, 1, 0.92)
	var p := base if manche >= 0 else Vector2(200, size.y - 230)
	draw_circle(p, 85, Color(0.02, 0.03, 0.04, 0.28))
	draw_arc(p, 85, 0, TAU, 48, Color(1, 1, 1, 0.3), 2.0)
	draw_circle(p + pino, 36, Color(1, 1, 1, 0.55 if manche >= 0 else 0.3))
	for k: String in ["tiro", "tiro2"]:
		_botao(k, dedos.values().has(k), Color(LARANJA, 0.4))
		var q: Vector2 = botoes[k][0]
		var s: float = botoes[k][1] / 72.0
		for v: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
			draw_line(q + v * 14 * s, q + v * 34 * s, b, 5.0 * s)
		draw_arc(q, 24 * s, 0, TAU, 32, b, 4.0 * s)
	_botao("mira", j.mirando)
	var m: Vector2 = botoes.mira[0]
	draw_arc(m, 20, 0, TAU, 32, b, 3.0)
	draw_circle(m, 4, b)
	for v: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
		draw_line(m + v * 20, m + v * 29, b, 3.0)
	_botao("pulo")
	var u: Vector2 = botoes.pulo[0]
	draw_polyline([u + Vector2(-16, 4), u + Vector2(0, -14), u + Vector2(16, 4)], b, 5.0)
	draw_line(u + Vector2(-14, 17), u + Vector2(14, 17), b, 4.0)
	_botao("agacha", j.agachado)
	var g: Vector2 = botoes.agacha[0]
	draw_polyline([g + Vector2(-16, -10), g + Vector2(0, 8), g + Vector2(16, -10)], b, 5.0)
	draw_line(g + Vector2(-14, 17), g + Vector2(14, 17), b, 4.0)
	_botao("recarga", j.recarga > 0)
	var rr: Vector2 = botoes.recarga[0]
	draw_arc(rr, 17, 0.3, TAU - 0.7, 28, b, 4.0)
	draw_colored_polygon([rr + Vector2(8, -18), rr + Vector2(24, -14), rr + Vector2(14, -2)], b)
	_botao("granada")
	var n: Vector2 = botoes.granada[0]
	draw_circle(n + Vector2(0, 4), 13, b)
	draw_rect(Rect2(n + Vector2(-5, -17), Vector2(10, 9)), b)
	draw_line(n + Vector2(5, -15), n + Vector2(15, -6), b, 3.0)
	_contador(n + Vector2(28, -26), j.granadas)
	_botao("kit", j.curando > 0)
	var k2: Vector2 = botoes.kit[0]
	draw_rect(Rect2(k2 + Vector2(-5, -16), Vector2(10, 32)), b)
	draw_rect(Rect2(k2 + Vector2(-16, -5), Vector2(32, 10)), b)
	_contador(k2 + Vector2(26, -26), j.kits)
	_botao("pausa")
	var z: Vector2 = botoes.pausa[0]
	draw_rect(Rect2(z + Vector2(-9, -11), Vector2(6, 22)), b)
	draw_rect(Rect2(z + Vector2(3, -11), Vector2(6, 22)), b)

func _contador(p: Vector2, n: int) -> void:
	draw_circle(p, 13, LARANJA if n > 0 else Color(0.3, 0.3, 0.3))
	txt(p + Vector2(0, 7), str(n), 19, Color(0.08, 0.05, 0.02), HORIZONTAL_ALIGNMENT_CENTER)

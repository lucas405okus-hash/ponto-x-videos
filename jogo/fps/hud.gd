extends Control
# Tela de jogo: mira, vida, munição, radar, avisos de combate e controles de toque.
signal pausar

const FONTE: Font = preload("res://menu/font/PT_Sans-Web-Bold.ttf")
const LARANJA := Color(1.0, 0.55, 0.16)
const CIANO := Color(0.36, 0.86, 0.95)
const VERMELHO := Color(1.0, 0.24, 0.16)
const AMARELO := Color(1.0, 0.82, 0.2)
const FUNDO := Color(0.02, 0.03, 0.04, 0.55)
const EIXOS: Array[Vector2] = [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]
const DIAGONAIS: Array[Vector2] = [Vector2(0.707, 0.707), Vector2(-0.707, 0.707), Vector2(0.707, -0.707), Vector2(-0.707, -0.707)]
const NOMES := {"robo": "Robô", "blindado": "Blindado", "corredor": "Corredor", "drone": "Drone"}
# forma no radar: lados do polígono (0 = círculo) e cor
const FORMAS := {"robo": [0, Color(1.0, 0.27, 0.18)], "blindado": [4, Color(1.0, 0.5, 0.12)], "corredor": [3, Color(1.0, 0.85, 0.2)], "drone": [2, Color(1.0, 0.4, 0.85)]}
const SEQUENCIAS := ["Abate", "Duplo", "Triplo", "Quádruplo", "Quíntuplo", "Imparável"]
const JANELA_SEQ := 4.0
const FOLGA := 1.28
const MAPA := 170.0 # lado do minimapa
const MAPA_METROS := 60.0
# silhuetas das armas em retângulos, numa caixa de 120 x 40
const SILHUETAS := {
	"pistola": [[30, 8, 52, 11], [34, 19, 13, 18], [52, 19, 14, 5]],
	"fuzil": [[0, 12, 26, 12], [26, 9, 50, 12], [76, 12, 30, 5], [106, 11, 12, 7], [30, 4, 30, 4], [34, 21, 9, 14], [54, 21, 11, 17]],
	"metralhadora": [[0, 12, 24, 13], [24, 8, 54, 14], [78, 12, 40, 5], [46, 22, 24, 14], [30, 22, 8, 13], [96, 17, 3, 14], [104, 17, 3, 14]],
	"escopeta": [[0, 13, 28, 11], [28, 10, 36, 10], [64, 10, 54, 5], [66, 17, 34, 7], [32, 20, 9, 13]],
	"precisao": [[0, 13, 30, 12], [30, 12, 38, 9], [68, 14, 52, 4], [38, 3, 34, 6], [46, 9, 4, 3], [62, 9, 4, 3], [36, 21, 9, 13], [52, 21, 12, 9]],
}

var j: Player
var jogo: Node
var dedos := {}
var manche := -1
var base := Vector2.ZERO
var pino := Vector2.ZERO
var corrida := false # corrida travada: corre sozinho até desligar
var planta: ImageTexture # caminhos do mapa vistos de cima
var planta_ini := Vector2.ZERO
var textos: Array = []
var marca := 0.0
var marca_tipo := 0 # 0 acerto, 1 crítico, 2 abate
var feridas: Array = []
var msg := ""
var msg_t := 0.0
var titulo := ""
var titulo_t := 0.0
var botoes := {} # nome -> [centro, raio, escala]
var opaco := 1.0
# desenhos dos módulos: cada um recebe (hud) e usa hud.txt, hud.barra, hud.draw_*
var camadas: Array[Callable] = []
# botões dos módulos: nome -> {lugar: func(hud) -> [centro, raio], acao: Callable, desenha: func(hud)}
var extras := {}
# só os desenhos dos módulos, sem controles (loja aberta, observador)
var so_camadas := false

var feed: Array = [] # [nome, tipo, tempo, crítico, largura]
var seq := 0
var seq_t := 0.0
var seq_pontos := 0.0
var seq_vis := 0.0
var pontos_vis := 0.0
var pulso := 0.0
var vida_atraso := 100.0
var colete_atraso := 50.0
var espera_atraso := 0.0
var ultimo_total := 150.0
var abertura := 14.0
var recarga_total := 1.0
var toques := {}
var granadas_vivas: Array[Node3D] = []
var inimigos_vivos: Array[Node3D] = []
# margens da área segura: x esquerda, y topo, z direita, w base
var margem := Vector4.ZERO
# só para testes: área segura em pixels da janela
var area_teste := Rect2()
var _tam := Vector2.ZERO
var _margem_t := 0.0
var _tri := PackedVector2Array([Vector2.ZERO, Vector2.ZERO, Vector2.ZERO])
var _quad := PackedVector2Array([Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO])
var _cores := PackedColorArray([Color.WHITE, Color.WHITE, Color.WHITE, Color.WHITE])

func _ready() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	montar_botoes()

func ligar(p: Player) -> void:
	j = p
	vida_atraso = j.vida
	colete_atraso = j.colete
	ultimo_total = j.vida + j.colete
	montar_botoes()
	j.acertou.connect(_acertou)
	j.ferido.connect(_ferido)
	j.aviso.connect(avisar)
	j.disparou.connect(_disparou)
	j.recarregou.connect(_recarregou)
	if j.get_parent():
		j.get_parent().child_entered_tree.connect(_novo_no)
	if jogo:
		_fazer_planta()
		pontos_vis = jogo.pontos
		if not jogo.inimigo_morreu.is_connected(_morreu):
			jogo.inimigo_morreu.connect(_morreu)

func avisar(t: String) -> void:
	# o abate já aparece no feed e na sequência
	if t.begins_with("Robô destruído"):
		return
	msg = t
	msg_t = 2.2

func anunciar(t: String) -> void:
	titulo = t
	titulo_t = 3.0

func _acertou(critico: bool, matou: bool, v: float, onde: Vector3) -> void:
	var tipo := 2 if matou else (1 if critico else 0)
	if marca <= 0.0 or tipo >= marca_tipo:
		marca_tipo = tipo
		marca = [0.16, 0.22, 0.45][tipo]
	if matou:
		seq = seq + 1 if seq_t > 0.0 else 1
		if seq == 1:
			seq_pontos = 0.0
			seq_vis = 0.0
		seq_t = JANELA_SEQ
		seq_pontos += 100.0
		pulso = 1.0
		if critico and not feed.is_empty() and feed[-1][2] > 4.4:
			feed[-1][3] = true
	# chumbos da escopeta somam num número só
	if not textos.is_empty():
		var u: Array = textos[-1]
		if u[2] > 0.74 and u[3] == critico and (u[0] as Vector3).distance_to(onde) < 1.2:
			u[1] += v
			u[4] = str(roundi(u[1]))
			return
	if textos.size() > 10:
		textos.pop_front()
	textos.append([onde + Vector3(randf_range(-0.3, 0.3), 0.2, 0), v, 0.8, critico, str(roundi(v))])

func _morreu(r: Node3D) -> void:
	var tipo := String(r.get_meta("tipo", "robo"))
	var nome: String = NOMES.get(tipo, tipo.capitalize())
	if feed.size() >= 4:
		feed.pop_front()
	feed.append([nome, tipo, 4.5, false, FONTE.get_string_size(nome, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x])

func _ferido(ang: float) -> void:
	if feridas.size() >= 4:
		feridas.pop_front()
	feridas.append([ang, 1.4, j.giro])

func _disparou(_arma: String, _origem: Vector3, _fim: Vector3) -> void:
	abertura += 6.0

func _recarregou(arma: String) -> void:
	recarga_total = Dados.tempo_troca(arma)

func _novo_no(n: Node) -> void:
	if n is RigidBody3D and (n.is_in_group("granadas") or (n.collision_layer == 0 and is_equal_approx(n.mass, 0.4))):
		granadas_vivas.append(n)

func _margens() -> Vector4:
	var area := area_teste
	var janela := Vector2(get_window().size)
	if not area.has_area():
		if not OS.has_feature("mobile"):
			return Vector4.ZERO
		area = Rect2(DisplayServer.get_display_safe_area())
		area.position -= Vector2(DisplayServer.window_get_position())
	if not area.has_area() or janela.x <= 0.0 or janela.y <= 0.0:
		return Vector4.ZERO
	var k := size / janela
	var lim := size * 0.1
	return Vector4(clampf(area.position.x * k.x, 0, lim.x), clampf(area.position.y * k.y, 0, lim.y),
		clampf((janela.x - area.end.x) * k.x, 0, lim.x), clampf((janela.y - area.end.y) * k.y, 0, lim.y))

func montar_botoes() -> void:
	margem = _margens()
	_tam = size
	var e := margem.x
	var w := size.x - margem.z
	var h := size.y - margem.w
	botoes = {
		"tiro": [Vector2(w - 215, h - 165), 76.0], "tiro2": [Vector2(e + 90, h - 410), 46.0],
		"mira": [Vector2(w - 70, h - 330), 46.0], "pulo": [Vector2(w - 66, h - 205), 44.0],
		"agacha": [Vector2(w - 66, h - 80), 44.0], "recarga": [Vector2(w - 345, h - 62), 40.0],
		"granada": [Vector2(w - 365, h - 185), 42.0], "kit": [Vector2(size.x * 0.5 - 236, h - 52), 36.0],
		"corre": [Vector2(e + 320, h - 350), 46.0],
		"troca": [Vector2(w - 240, margem.y + 44), 0.0], "pausa": [Vector2(w - 48, margem.y + 48), 30.0],
	}
	for k: String in extras:
		botoes[k] = extras[k].lugar.call(self)
	# lugares e tamanhos escolhidos no editor: fração da área segura, para servir em qualquer tela
	var meus: Dictionary = Dados.extra("hud", "lugares", {})
	opaco = float(Dados.extra("hud", "opaco", 1.0))
	for k: String in botoes:
		var esc := 1.0
		if meus.has(k) and k != "troca":
			esc = clampf(float(meus[k][2]), 0.6, 1.8)
			var r: float = botoes[k][1] * esc
			botoes[k] = [Vector2(clampf(lerpf(e, w, float(meus[k][0])), e + r, w - r), clampf(lerpf(margem.y, h, float(meus[k][1])), margem.y + r, h - r)), r]
		botoes[k].append(esc)

func _input(e: InputEvent) -> void:
	if not visible or j == null:
		return
	if so_camadas and not (e is InputEventKey and e.physical_keycode == KEY_ESCAPE):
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
		if e.device != InputEvent.DEVICE_ID_EMULATION:
			j.olhar(e.relative * 0.6)
	elif e is InputEventMouseButton and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		if e.device == InputEvent.DEVICE_ID_EMULATION:
			return
		if e.button_index == MOUSE_BUTTON_LEFT:
			j.atirando = e.pressed
		elif e.button_index == MOUSE_BUTTON_RIGHT:
			j.mirando = e.pressed
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.physical_keycode:
			KEY_SPACE: j.pulo = 0.15
			KEY_C: j.agachado = not j.agachado
			KEY_SHIFT: correr()
			KEY_R: j.recarregar()
			KEY_Q: j.alternar()
			KEY_G: j.jogar_granada()
			KEY_H: j.curar()
			KEY_ESCAPE: pausar.emit()

func _area_troca() -> Rect2:
	var p: Vector2 = botoes.troca[0]
	return Rect2(p.x - 135, p.y - 30, 270, 128)

func _toca(i: int, p: Vector2) -> void:
	var achou := ""
	# o botão mais perto, em relação ao próprio tamanho, ganha
	var melhor := 1.0
	for k: String in botoes:
		if k == "troca":
			continue
		var d := p.distance_to(botoes[k][0]) / (float(botoes[k][1]) * (1.6 if k == "pausa" else FOLGA))
		if d < melhor:
			melhor = d
			achou = k
	if achou == "" and _area_troca().has_point(p):
		achou = "troca"
	if achou == "" and p.x < size.x * 0.42 and manche < 0:
		manche = i
		base = p
		pino = Vector2.ZERO
		return
	dedos[i] = achou if achou != "" else "olhar"
	if achou != "":
		toques[achou] = 0.22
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
		"corre": correr()
		"troca":
			_trocar_por(p)
			dedos[i] = ""
		"pausa":
			dedos[i] = ""
			pausar.emit()
		_:
			if extras.has(achou):
				extras[achou].acao.call()

# embaixo ficam os dois espaços de arma: toque no que quiser; em cima, alterna
func _trocar_por(p: Vector2) -> void:
	var a := _area_troca()
	var na_pistola := j.arma == "pistola"
	if p.y < a.position.y + 68.0 or (p.x > a.get_center().x) != na_pistola:
		j.alternar()

func correr() -> void:
	corrida = not corrida
	if corrida:
		j.agachado = false
		j.mirando = false
	elif manche < 0:
		j.mover = Vector2.ZERO

# com a corrida travada o jogador vai sozinho para a frente; o manche só desvia, e para trás solta
func _seguir_correndo() -> void:
	var v := pino / 85.0 if manche >= 0 else Vector2.ZERO
	if v.y > 0.45 or j.agachado or not j.ativo:
		corrida = false
		j.mover = v
	elif absf(v.x) > 0.7 and v.y > -0.3:
		j.mover = v
	else:
		j.mover = Vector2(v.x * 0.35, -1.0).normalized()

func _solta(i: int) -> void:
	if i == manche:
		manche = -1
		pino = Vector2.ZERO
		j.mover = Vector2.ZERO
	dedos.erase(i)
	j.atirando = _segurado("tiro") or _segurado("tiro2")

func _segurado(k: String) -> bool:
	for i: int in dedos:
		if dedos[i] == k:
			return true
	return false

func soltar_tudo() -> void:
	corrida = false
	dedos.clear()
	toques.clear()
	manche = -1
	pino = Vector2.ZERO
	if j:
		j.mover = Vector2.ZERO
		j.atirando = false

func _process(dt: float) -> void:
	if not visible or j == null:
		return
	_margem_t -= dt
	if size != _tam or _margem_t <= 0.0:
		_margem_t = 0.5
		if size != _tam or _margens() != margem:
			montar_botoes()
	if corrida:
		_seguir_correndo()
	marca -= dt
	msg_t -= dt
	titulo_t -= dt
	seq_t -= dt
	pulso = maxf(pulso - dt * 3.0, 0.0)
	for i in range(textos.size() - 1, -1, -1):
		var t: Array = textos[i]
		t[2] -= dt
		t[0].y += dt * 0.9
		if t[2] <= 0.0:
			textos.remove_at(i)
	for lista: Array in [feridas, feed]:
		var onde := 1 if lista == feridas else 2
		for i in range(lista.size() - 1, -1, -1):
			lista[i][onde] -= dt
			if lista[i][onde] <= 0.0:
				lista.remove_at(i)
	for k: String in toques:
		toques[k] = maxf(toques[k] - dt, 0.0)
	# a parte perdida da barra espera um pouco antes de encolher
	var total := j.vida + j.colete
	if total < ultimo_total - 0.5:
		espera_atraso = 0.55
	ultimo_total = total
	espera_atraso -= dt
	vida_atraso = maxf(vida_atraso, j.vida) if espera_atraso > 0.0 else maxf(move_toward(vida_atraso, j.vida, dt * 60.0), j.vida)
	colete_atraso = maxf(colete_atraso, j.colete) if espera_atraso > 0.0 else maxf(move_toward(colete_atraso, j.colete, dt * 60.0), j.colete)
	seq_vis = move_toward(seq_vis, seq_pontos, dt * 500.0)
	if jogo:
		pontos_vis = move_toward(pontos_vis, jogo.pontos, dt * maxf(absf(jogo.pontos - pontos_vis) * 6.0, 60.0))
	abertura = lerpf(abertura, _abertura_alvo(), 1.0 - exp(-dt * 14.0))
	inimigos_vivos.clear()
	for q: Node3D in get_tree().get_nodes_in_group("robos"):
		if not q.dead and not q.get_meta("oculto", false):
			inimigos_vivos.append(q)
	for i in range(granadas_vivas.size() - 1, -1, -1):
		if not is_instance_valid(granadas_vivas[i]) or granadas_vivas[i].is_queued_for_deletion():
			granadas_vivas.remove_at(i)
	queue_redraw()

# raio da mira em pixels, pela mesma dispersão do tiro
func _abertura_alvo() -> float:
	var a: Dictionary = Dados.ARMAS[j.arma]
	var graus: float = lerpf(a.abre, a.abre_mira, j.mira_t) * (1.0 + j.espalha) * (1.5 if j.velocity.length() > 2.0 else 1.0) * (0.7 if j.agachado else 1.0)
	return 5.0 + tan(deg_to_rad(graus)) / tan(deg_to_rad(j.camera.fov * 0.5)) * size.y * 0.5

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

func _triangulo(a: Vector2, b: Vector2, c: Vector2, cor: Color) -> void:
	_tri[0] = a
	_tri[1] = b
	_tri[2] = c
	draw_colored_polygon(_tri, cor)

func _faixa(a: Vector2, b: Vector2, c: Vector2, d: Vector2, fora: Color) -> void:
	_quad[0] = a
	_quad[1] = b
	_quad[2] = c
	_quad[3] = d
	_cores[0] = fora
	_cores[1] = fora
	_cores[2] = Color(fora, 0.0)
	_cores[3] = Color(fora, 0.0)
	draw_polygon(_quad, _cores)

func _draw() -> void:
	if j == null:
		return
	if so_camadas:
		for f: Callable in camadas:
			f.call(self)
		return
	var w := size.x
	var h := size.y
	var c := size * 0.5
	if j.arma == "precisao" and j.mira_t > 0.9:
		var r := h * 0.44
		draw_arc(c, r + w * 0.5, 0, TAU, 96, Color.BLACK, w)
		draw_arc(c, r, 0, TAU, 96, Color(0.1, 0.1, 0.1), 6.0)
		draw_line(c - Vector2(r, 0), c + Vector2(r, 0), Color(0, 0, 0, 0.8), 1.5)
		draw_line(c - Vector2(0, r), c + Vector2(0, r), Color(0, 0, 0, 0.8), 1.5)
		draw_circle(c, 2.5, Color(1, 0.2, 0.1))
	_dano(c)
	if j.ativo:
		_ultimos(c)
		_granada(c)
		_mira(c)
		_recarga_e_municao(c)
	_marcador(c)
	for t: Array in textos:
		if not j.camera.is_position_behind(t[0]):
			var alfa := minf(t[2] * 2.0, 1.0)
			txt(j.camera.unproject_position(t[0]), t[4], 30 if t[3] else 22, Color(AMARELO, alfa) if t[3] else Color(1, 1, 1, alfa), HORIZONTAL_ALIGNMENT_CENTER)
	_vida()
	_arma(c)
	_topo(c)
	_radar()
	_feed()
	_sequencia(c)
	if msg_t > 0.0:
		txt(Vector2(c.x, h * 0.74), msg, 24, Color(1, 1, 1, minf(msg_t * 2.0, 1)), HORIZONTAL_ALIGNMENT_CENTER)
	if titulo_t > 0.0:
		txt(Vector2(c.x, h * 0.28), titulo, 56, Color(1, 1, 1, minf(titulo_t, 1)), HORIZONTAL_ALIGNMENT_CENTER)
	if Dados.d.fps:
		txt(Vector2(212 + margem.x, 40 + margem.y), str(Engine.get_frames_per_second()) + " fps", 20, Color(1, 1, 1, 0.7))
	for f: Callable in camadas:
		f.call(self)
	_toques()

func _dano(c: Vector2) -> void:
	var w := size.x
	var h := size.y
	var perigo := clampf((45.0 - j.vida) / 45.0, 0.0, 1.0) * (0.6 + 0.1 * sin(Time.get_ticks_msec() * 0.004))
	for f: Array in feridas:
		perigo = maxf(perigo, f[1] * 0.4)
		var ang: float = f[0] + j.giro - f[2] - PI * 0.5
		var cor := Color(VERMELHO, minf(f[1], 0.9))
		draw_arc(c, 160.0, ang - 0.36, ang + 0.36, 16, cor, 10.0)
		_triangulo(c + Vector2.from_angle(ang) * 186.0, c + Vector2.from_angle(ang - 0.1) * 165.0, c + Vector2.from_angle(ang + 0.1) * 165.0, cor)
	if perigo > 0.01:
		var cor := Color(0.8, 0.04, 0.0, perigo * 0.7)
		var b := 150.0
		_faixa(Vector2.ZERO, Vector2(w, 0), Vector2(w, b), Vector2(0, b), cor)
		_faixa(Vector2(w, h), Vector2(0, h), Vector2(0, h - b), Vector2(w, h - b), cor)
		_faixa(Vector2(0, h), Vector2.ZERO, Vector2(b, 0), Vector2(b, h), cor)
		_faixa(Vector2(w, 0), Vector2(w, h), Vector2(w - b, h), Vector2(w - b, 0), cor)

func _traco(a: Vector2, b: Vector2, l := 2.0) -> void:
	draw_line(a, b, Color(0, 0, 0, 0.5), l + 2.0)
	draw_line(a, b, Color(1, 1, 1, 0.95), l)

func _mira(c: Vector2) -> void:
	if is_instance_valid(j.grude):
		var cor := AMARELO if j.puxa > 0.75 else VERMELHO
		for v in DIAGONAIS:
			draw_arc(c, abertura + 20.0, v.angle() - 0.28, v.angle() + 0.28, 6, cor, 3.0)
	if j.mira_t >= 0.6:
		if j.arma != "precisao":
			draw_circle(c, 2.0, Color(VERMELHO, 0.8))
		return
	var g := abertura
	match j.arma:
		"escopeta":
			for i in 4:
				var m := i * PI * 0.5
				draw_arc(c, g + 4.0, m - 0.55, m + 0.55, 10, Color(0, 0, 0, 0.5), 5.0)
				draw_arc(c, g + 4.0, m - 0.55, m + 0.55, 10, Color(1, 1, 1, 0.95), 2.5)
			draw_circle(c, 2.0, Color.WHITE)
		"pistola":
			for v in EIXOS:
				_traco(c + v * g, c + v * (g + 7.0), 3.0)
			draw_circle(c, 2.0, Color.WHITE)
		"metralhadora":
			for v in EIXOS:
				var p := c + v * (g + 4.0)
				var lado := v.orthogonal()
				_traco(p, p + v * 12.0, 3.0)
				_traco(p - lado * 6.0, p + lado * 6.0, 2.0)
		"precisao":
			for v in EIXOS:
				_traco(c + v * g, c + v * (g + 22.0), 1.5)
		_:
			for v in EIXOS:
				_traco(c + v * g, c + v * (g + 11.0))
			draw_circle(c, 1.6, Color.WHITE)

func _marcador(c: Vector2) -> void:
	if marca <= 0.0:
		return
	match marca_tipo:
		0:
			for v in DIAGONAIS:
				draw_line(c + v * 12.0, c + v * 23.0, Color.WHITE, 2.5)
		1:
			for v in DIAGONAIS:
				draw_line(c + v * 12.0, c + v * 30.0, AMARELO, 4.0)
				draw_circle(c + v * 37.0, 3.0, AMARELO)
		2:
			var f := clampf(marca / 0.45, 0.0, 1.0)
			var s := 1.0 + f * 0.25
			for v in DIAGONAIS:
				draw_line(c + v * 13.0 * s, c + v * 35.0 * s, VERMELHO, 6.0)
			draw_arc(c, 44.0 - f * 14.0, 0, TAU, 32, Color(VERMELHO, f), 3.0)

func _recarga_e_municao(c: Vector2) -> void:
	var a: Dictionary = Dados.ARMAS[j.arma]
	if j.recarga > 0.0:
		var f := clampf(1.0 - j.recarga / maxf(recarga_total, 0.1), 0.0, 1.0)
		draw_arc(c, 46.0, 0, TAU, 48, Color(0, 0, 0, 0.4), 6.0)
		draw_arc(c, 46.0, -PI * 0.5, -PI * 0.5 + TAU * f, 48, LARANJA, 5.0)
		return
	var n: int = j.municao[j.arma]
	if n > ceili(int(a.pente) * 0.25):
		return
	var alfa := 0.85 + 0.15 * sin(Time.get_ticks_msec() * 0.005)
	var aviso := "Munição baixa"
	var cor := LARANJA
	if n <= 0:
		aviso = "Recarregue" if j.reservas[j.arma] > 0 else "Sem munição"
		cor = VERMELHO
	txt(c + Vector2(0, 78), aviso, 22, Color(cor, alfa), HORIZONTAL_ALIGNMENT_CENTER)

func _granada(c: Vector2) -> void:
	for g in granadas_vivas:
		if not is_instance_valid(g) or not g.is_inside_tree():
			continue
		var v := g.global_position - j.global_position
		if v.length() > 9.0:
			continue
		var rel := Vector2(v.x, v.z).rotated(j.giro)
		var dir := rel.normalized() if rel.length() > 0.2 else Vector2.DOWN
		var p := c + dir * 112.0
		var cor := VERMELHO if v.length() < 5.0 else LARANJA
		draw_circle(p, 22.0, FUNDO)
		draw_arc(p, 22.0, 0, TAU, 24, cor, 3.0)
		draw_circle(p + Vector2(0, 3), 8.0, Color.WHITE)
		draw_rect(Rect2(p + Vector2(-4, -12), Vector2(8, 6)), Color.WHITE)
		var lado := dir.orthogonal() * 9.0
		_triangulo(p + dir * 36.0, p + dir * 26.0 + lado, p + dir * 26.0 - lado, cor)
		txt(p + Vector2(0, 46), "Granada", 20, cor, HORIZONTAL_ALIGNMENT_CENTER)

# quando sobram poucos, aponta onde estão
func _ultimos(c: Vector2) -> void:
	if jogo == null or jogo.regra != null or inimigos_vivos.is_empty() or inimigos_vivos.size() + int(jogo.a_nascer) > 2:
		return
	var visivel := Rect2(size * 0.12, size * 0.76)
	for q in inimigos_vivos:
		if not is_instance_valid(q):
			continue
		var alvo := q.global_position + Vector3.UP * 2.3
		var loc := j.camera.global_transform.affine_inverse() * alvo
		if loc.z < 0.0:
			var tela := j.camera.unproject_position(alvo)
			if visivel.has_point(tela):
				_triangulo(tela, tela + Vector2(-9, -13), tela + Vector2(9, -13), LARANJA)
				continue
		var dir := Vector2(loc.x, -loc.y)
		if loc.z > 0.0:
			dir = Vector2(loc.x, maxf(-loc.y, 0.0))
		dir = dir.normalized() if dir.length() > 0.01 else Vector2.DOWN
		var p := c + dir * Vector2(size.x * 0.29, size.y * 0.3)
		var lado := dir.orthogonal() * 15.0
		_triangulo(p + dir * 22.0, p - dir * 6.0 + lado, p - dir * 6.0 - lado, LARANJA)
		txt(p - dir * 30.0 + Vector2(0, 7), "%d m" % roundi(j.global_position.distance_to(q.global_position)), 20, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER)

func _vida() -> void:
	var l := 360.0
	var x := size.x * 0.5 - l * 0.5
	var y := size.y - margem.w - 50.0
	var baixa := j.vida <= 35.0
	draw_rect(Rect2(x - 6, y - 18, l + 12, 48), FUNDO)
	draw_rect(Rect2(x, y - 12, l, 8), Color(0, 0, 0, 0.5))
	draw_rect(Rect2(x, y - 12, l * clampf(colete_atraso / 100.0, 0, 1), 8), Color(1, 1, 1, 0.55))
	draw_rect(Rect2(x, y - 12, l * clampf(j.colete / 100.0, 0, 1), 8), CIANO)
	draw_rect(Rect2(x, y, l, 24), Color(0, 0, 0, 0.5))
	draw_rect(Rect2(x, y, l * clampf(vida_atraso / 100.0, 0, 1), 24), Color(1.0, 0.45, 0.2, 0.85))
	draw_rect(Rect2(x, y, l * clampf(j.vida / 100.0, 0, 1), 24), VERMELHO if baixa else Color(0.93, 0.95, 0.93))
	for i in [1, 2, 3]:
		draw_rect(Rect2(x + l * i / 4.0 - 1, y, 2, 24), Color(0, 0, 0, 0.35))
	var s := str(ceili(j.vida))
	draw_string(FONTE, Vector2(x + 10, y + 20), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color.WHITE if baixa else Color(0.08, 0.1, 0.12))

func _silhueta(k: String, p: Vector2, s: float, cor: Color) -> void:
	for q: Array in SILHUETAS.get(k, []):
		draw_rect(Rect2(p.x + q[0] * s, p.y + q[1] * s, q[2] * s, q[3] * s), cor)

func _arma(_c: Vector2) -> void:
	var a: Dictionary = Dados.ARMAS[j.arma]
	var r := _area_troca()
	var p := r.position
	draw_rect(Rect2(p, Vector2(r.size.x, 62)), Color(FUNDO, 0.8) if toques.get("troca", 0.0) > 0.0 else FUNDO)
	draw_rect(Rect2(p.x, p.y + 60, r.size.x, 2), LARANJA)
	_silhueta(j.arma, p + Vector2(142, 12), 0.98, Color(1, 1, 1, 0.92))
	if j.recarga > 0:
		txt(p + Vector2(12, 40), "Recarregando", 20, LARANJA)
	else:
		var n: int = j.municao[j.arma]
		var s := str(n)
		txt(p + Vector2(12, 46), s, 44, LARANJA if n <= ceili(int(a.pente) * 0.25) else Color.WHITE)
		txt(p + Vector2(20 + FONTE.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 44).x, 45), "/" + str(j.reservas[j.arma]), 22, Color(1, 1, 1, 0.65))
	var principal: String = j.primaria if j.primaria != "" else String(Dados.d.primaria)
	var i := 0
	for k: String in [principal, "pistola"]:
		var q := Rect2(p.x + i * 137, p.y + 68, 133, 60)
		var usa: bool = j.arma == k
		draw_rect(q, Color(LARANJA, 0.28) if usa else FUNDO)
		if usa:
			draw_rect(q, LARANJA, false, 2.0)
		_silhueta(k, q.position + Vector2(26, 6), 0.68, Color(1, 1, 1, 0.95 if usa else 0.55))
		if i == 0 or k != principal:
			txt(q.position + Vector2(8, 54), str(int(j.municao.get(k, 0)) + int(j.reservas.get(k, 0))), 17, Color(1, 1, 1, 0.8))
		i += 1

func _topo(c: Vector2) -> void:
	if jogo == null or jogo.regra != null and "placar" in jogo.regra:
		return
	var t := margem.y
	var resta: int = inimigos_vivos.size() + jogo.a_nascer
	draw_rect(Rect2(c.x - 170, t + 14, 340, 54), FUNDO)
	draw_rect(Rect2(c.x - 170, t + 66, 340, 2), Color(LARANJA, 0.7))
	txt(Vector2(c.x - 156, t + 50), "Onda " + str(jogo.onda) + ("" if jogo.modo == "sobrevivencia" else " de " + str(jogo.TOTAL_ONDAS)), 24)
	txt(Vector2(c.x + 156, t + 50), str(resta) + (" robô" if resta == 1 else " robôs"), 24, LARANJA, HORIZONTAL_ALIGNMENT_RIGHT)
	if jogo.regra == null and resta == 0 and jogo.pausa_onda > 0.0 and jogo.pausa_onda <= 10.0:
		txt(Vector2(c.x, t + 100), "Próxima onda em %d" % ceili(jogo.pausa_onda), 26, CIANO, HORIZONTAL_ALIGNMENT_CENTER)
	var s := 1.0 + pulso * 0.25
	draw_set_transform(Vector2(_area_troca().position.x - 18, t + 56), 0.0, Vector2(s, s))
	txt(Vector2.ZERO, str(roundi(pontos_vis)), 28, Color.WHITE.lerp(LARANJA, pulso), HORIZONTAL_ALIGNMENT_RIGHT)
	draw_set_transform(Vector2.ZERO)

func _feed() -> void:
	var direita := size.x - margem.z - 18.0
	var y := margem.y + 158.0
	for i in range(feed.size() - 1, -1, -1):
		var f: Array = feed[i]
		var alfa := minf(f[2] * 2.0, 1.0)
		var entra := clampf((f[2] - 4.3) * 5.0, 0.0, 1.0) * 60.0
		var l: float = f[4] + 66.0
		var x := direita - l + entra
		var cor: Color = AMARELO if f[3] else LARANJA
		draw_rect(Rect2(x, y, l, 32), Color(FUNDO, 0.6 * alfa))
		draw_rect(Rect2(x + l - 4, y, 4, 32), Color(cor, alfa))
		# X de abate, com aro quando foi no ponto fraco
		var m := Vector2(x + 20, y + 16)
		for v in DIAGONAIS:
			draw_line(m + v * 3.0, m + v * 10.0, Color(cor, alfa), 3.0)
		if f[3]:
			draw_arc(m, 12.0, 0, TAU, 20, Color(cor, alfa), 2.0)
		_forma(Vector2(x + 42, y + 16), f[1], alfa)
		txt(Vector2(x + 56, y + 24), f[0], 22, Color(1, 1, 1, alfa))
		y += 36.0

func _sequencia(c: Vector2) -> void:
	if seq <= 0 or seq_t <= JANELA_SEQ - 1.8:
		return
	var alfa := clampf((seq_t - (JANELA_SEQ - 1.8)) * 3.0, 0.0, 1.0)
	var s := 1.0 + pulso * 0.3
	var nome: String = SEQUENCIAS[mini(seq - 1, SEQUENCIAS.size() - 1)]
	draw_set_transform(c + Vector2(0, 122), 0.0, Vector2(s, s))
	txt(Vector2.ZERO, nome.to_upper(), 30 if seq > 1 else 22, Color(LARANJA if seq > 1 else Color.WHITE, alfa), HORIZONTAL_ALIGNMENT_CENTER)
	txt(Vector2(0, 30), "+" + str(roundi(seq_vis)), 24, Color(1, 1, 1, alfa), HORIZONTAL_ALIGNMENT_CENTER)
	draw_set_transform(Vector2.ZERO)

func _forma(p: Vector2, tipo: String, alfa := 1.0) -> void:
	var f: Array = FORMAS.get(tipo, FORMAS.robo)
	var cor := Color(f[1], alfa)
	match int(f[0]):
		2: # losango
			_quad[0] = p + Vector2(0, -8)
			_quad[1] = p + Vector2(7, 0)
			_quad[2] = p + Vector2(0, 8)
			_quad[3] = p + Vector2(-7, 0)
			draw_colored_polygon(_quad, cor)
		3:
			_triangulo(p + Vector2(0, -7), p + Vector2(7, 6), p + Vector2(-7, 6), cor)
		4:
			draw_rect(Rect2(p - Vector2(6, 6), Vector2(12, 12)), cor)
		_:
			draw_circle(p, 6.0, cor)

# desenha uma vez os caminhos andáveis do mapa, vistos de cima (3 pixels por metro)
func _fazer_planta() -> void:
	planta = null
	var grafo: AStar3D = jogo.grafo
	var pts := grafo.get_point_ids()
	if pts.is_empty():
		return
	var cx := Rect2(Vector2(INF, INF), Vector2.ZERO)
	for i in pts:
		var v := grafo.get_point_position(i)
		cx = Rect2(Vector2(v.x, v.z), Vector2.ZERO) if cx.position.x == INF else cx.expand(Vector2(v.x, v.z))
	cx = cx.grow(MAPA_METROS)
	if maxf(cx.size.x, cx.size.y) > 600.0:
		return
	planta_ini = cx.position
	var img := Image.create_empty(ceili(cx.size.x * 3.0), ceili(cx.size.y * 3.0), false, Image.FORMAT_RGBA8)
	img.fill(Color(0.07, 0.11, 0.13, 0.72))
	for i in pts:
		var a := grafo.get_point_position(i)
		for k in grafo.get_point_connections(i):
			if k < i:
				continue
			var b := grafo.get_point_position(k)
			var n := maxi(ceili(a.distance_to(b)), 1)
			for m in n + 1:
				var v := (Vector2(a.x, a.z).lerp(Vector2(b.x, b.z), float(m) / n) - planta_ini) * 3.0
				img.fill_rect(Rect2i(Vector2i(v) - Vector2i(3, 3), Vector2i(7, 7)), Color(0.42, 0.52, 0.55, 0.85))
	planta = ImageTexture.create_from_image(img)

func area_mapa() -> Rect2:
	return Rect2(margem.x + 14.0, margem.y + 14.0, MAPA, MAPA)

# posição do mundo no minimapa (norte em cima), presa na borda
func no_mapa(p: Vector3) -> Vector2:
	var r := area_mapa()
	var v := Vector2(p.x - j.global_position.x, p.z - j.global_position.z) * MAPA / MAPA_METROS
	return r.get_center() + v.clamp(-r.size * 0.5 + Vector2(9, 9), r.size * 0.5 - Vector2(9, 9))

func _radar() -> void:
	var r := area_mapa()
	var c := r.get_center()
	draw_rect(r, FUNDO)
	if planta:
		var de := (Vector2(j.global_position.x, j.global_position.z) - planta_ini - Vector2.ONE * MAPA_METROS * 0.5) * 3.0
		draw_texture_rect_region(planta, r, Rect2(de, Vector2.ONE * MAPA_METROS * 3.0))
	draw_rect(r, Color(1, 1, 1, 0.4), false, 2.0)
	txt(Vector2(c.x, r.position.y + 18), "N", 16, Color(1, 1, 1, 0.8), HORIZONTAL_ALIGNMENT_CENTER)
	# para onde o jogador olha
	var f := Vector2(-sin(j.giro), -cos(j.giro))
	var lado := f.orthogonal()
	_triangulo(c, c + f * 46.0 + lado * 30.0, c + f * 46.0 - lado * 30.0, Color(1, 1, 1, 0.14))
	for q in inimigos_vivos:
		if not is_instance_valid(q):
			continue
		var p := no_mapa(q.global_position)
		_forma(p, String(q.get_meta("tipo", "robo")))
		# seta ao lado: inimigo acima ou abaixo
		var sobe := q.global_position.y - j.global_position.y
		if absf(sobe) > 2.5:
			var s := -signf(sobe)
			var b := p + Vector2(11, 0)
			_triangulo(b + Vector2(0, 6 * s), b + Vector2(-5, -2 * s), b + Vector2(5, -2 * s), Color.WHITE)
	_triangulo(c + f * 10.0, c - f * 7.0 + lado * 7.0, c - f * 7.0 - lado * 7.0, AMARELO)

# desenha o fundo do botão e deixa a transformação pronta para o ícone (centro na origem)
func _botao(k: String, cheio := false, cor := Color(0.02, 0.03, 0.04, 0.42)) -> void:
	var p: Vector2 = botoes[k][0]
	var esc: float = botoes[k][2]
	var r: float = botoes[k][1] / esc
	var seguro := _segurado(k)
	var t: float = toques.get(k, 0.0)
	var s := (0.92 if seguro else 1.0) * esc
	cor.a *= opaco
	if t > 0.0:
		draw_arc(p, r * esc + (0.22 - t) * 90.0, 0, TAU, 40, Color(1, 1, 1, t * 3.0), 3.0)
	draw_set_transform(p, 0.0, Vector2(s, s))
	draw_circle(Vector2.ZERO, r, Color(LARANJA, 0.8) if cheio or seguro else cor)
	if seguro:
		draw_circle(Vector2.ZERO, r, Color(1, 1, 1, 0.18))
	draw_arc(Vector2.ZERO, r, 0, TAU, 40, Color(1, 1, 1, 0.95 if seguro else 0.5 * opaco), 4.0 if seguro else 2.0)

func _toques() -> void:
	var b := Color(1, 1, 1, 0.92 * opaco)
	var p := base if manche >= 0 else Vector2(200 + margem.x, size.y - 230 - margem.w)
	var corre := j.correndo
	draw_circle(p, 85, Color(0.02, 0.03, 0.04, 0.28))
	draw_arc(p, 85, 0, TAU, 48, Color(CIANO, 0.9) if corre else Color(1, 1, 1, 0.3), 4.0 if corre else 2.0)
	draw_circle(p + pino, 36, Color(CIANO, 0.75) if corre else Color(1, 1, 1, 0.55 if manche >= 0 else 0.3))
	if corre:
		for i in 2:
			var q := p + Vector2(0, -102 - i * 12)
			draw_line(q + Vector2(-14, 8), q, CIANO, 4.0)
			draw_line(q, q + Vector2(14, 8), CIANO, 4.0)
	for k: String in ["tiro", "tiro2"]:
		_botao(k, false, Color(LARANJA, 0.4))
		var s: float = botoes[k][1] / botoes[k][2] / 72.0
		for v in EIXOS:
			draw_line(v * 14 * s, v * 34 * s, b, 5.0 * s)
		draw_arc(Vector2.ZERO, 24 * s, 0, TAU, 32, b, 4.0 * s)
	_botao("corre", corrida, Color(CIANO, 0.32))
	draw_circle(Vector2(8, -22), 6.5, b)
	draw_line(Vector2(5, -13), Vector2(-3, 4), b, 7.0)
	draw_line(Vector2(4, -12), Vector2(17, -4), b, 4.5)
	draw_line(Vector2(3, -11), Vector2(-12, -7), b, 4.5)
	draw_line(Vector2(-3, 4), Vector2(11, 10), b, 5.0)
	draw_line(Vector2(11, 10), Vector2(9, 24), b, 5.0)
	draw_line(Vector2(-3, 4), Vector2(-9, 15), b, 5.0)
	draw_line(Vector2(-9, 15), Vector2(-23, 15), b, 5.0)
	if corrida:
		draw_arc(Vector2.ZERO, botoes.corre[1] / botoes.corre[2] + 5.0, 0, TAU, 40, CIANO, 4.0)
	_botao("mira", j.mirando)
	draw_arc(Vector2.ZERO, 20, 0, TAU, 32, b, 3.0)
	draw_circle(Vector2.ZERO, 4, b)
	for v in EIXOS:
		draw_line(v * 20, v * 29, b, 3.0)
	_botao("pulo")
	draw_line(Vector2(-16, 4), Vector2(0, -14), b, 5.0)
	draw_line(Vector2(0, -14), Vector2(16, 4), b, 5.0)
	draw_line(Vector2(-14, 17), Vector2(14, 17), b, 4.0)
	_botao("agacha", j.agachado)
	draw_line(Vector2(-16, -10), Vector2(0, 8), b, 5.0)
	draw_line(Vector2(0, 8), Vector2(16, -10), b, 5.0)
	draw_line(Vector2(-14, 17), Vector2(14, 17), b, 4.0)
	var a: Dictionary = Dados.ARMAS[j.arma]
	_botao("recarga", j.recarga > 0)
	if j.recarga <= 0.0 and j.municao[j.arma] <= ceili(int(a.pente) * 0.25) and j.reservas[j.arma] > 0:
		draw_arc(Vector2.ZERO, botoes.recarga[1] / botoes.recarga[2], 0, TAU, 40, LARANJA, 5.0)
	draw_arc(Vector2.ZERO, 17, 0.3, TAU - 0.7, 28, b, 4.0)
	_triangulo(Vector2(8, -18), Vector2(24, -14), Vector2(14, -2), b)
	_botao("granada")
	draw_circle(Vector2(0, 4), 13, b)
	draw_rect(Rect2(Vector2(-5, -17), Vector2(10, 9)), b)
	draw_line(Vector2(5, -15), Vector2(15, -6), b, 3.0)
	_contador(Vector2(28, -26), j.granadas)
	_botao("kit", j.curando > 0)
	draw_rect(Rect2(Vector2(-5, -16), Vector2(10, 32)), b)
	draw_rect(Rect2(Vector2(-16, -5), Vector2(32, 10)), b)
	_contador(Vector2(26, -26), j.kits)
	_botao("pausa")
	draw_rect(Rect2(Vector2(-9, -11), Vector2(6, 22)), b)
	draw_rect(Rect2(Vector2(3, -11), Vector2(6, 22)), b)
	for k: String in extras:
		_botao(k)
		extras[k].desenha.call(self)
	draw_set_transform(Vector2.ZERO)

func _contador(p: Vector2, n: int) -> void:
	draw_circle(p, 14, LARANJA if n > 0 else Color(0.3, 0.3, 0.3))
	txt(p + Vector2(0, 7), str(n), 20, Color(0.08, 0.05, 0.02), HORIZONTAL_ALIGNMENT_CENTER)

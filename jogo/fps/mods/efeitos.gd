extends Node
# Efeitos de combate. Tudo nasce em partida_comecou e é reaproveitado.
const Receitas := preload("res://fps/mods/efeitos/receitas.gd")
const RAJADA := preload("res://fps/mods/efeitos/rajada.gdshader")
const FOGO := preload("res://fps/mods/efeitos/fogo.gdshader")
const BRILHO := preload("res://fps/mods/efeitos/brilho.gdshader")
const VINHETA := preload("res://fps/mods/efeitos/vinheta.gdshader")
const PASTA := "res://fps/recursos/efeitos/"
const EXPLOSAO_ANTIGA := "res://enemies/red_robot/laser/impact_effect/impact_effect.tscn"
const RAJADAS := 6
const DUR_LUZ := 0.15
const CORES_ITEM := {"vida": Color(0.2, 1.0, 0.45), "municao": Color(1.0, 0.55, 0.12)}

var g: Node
var raiz: Node3D
var j: Player
# usado pelos testes para congelar um instante nas fotos
var parado := false
var contagem := {}

var rajadas: Array[Dictionary] = []
var bolas: Array[Dictionary] = []
var marcas: Array[MeshInstance3D] = []
var marca_i := 0
var luz: OmniLight3D
var luz_t := 0.0
var luz_forca := 0.0
var capsulas: Array[Dictionary] = []
var capsula_i := 0
var pecas: Array[Dictionary] = []
var peca_i := 0
var halos: Array[Dictionary] = []
var vinheta: ColorRect
var vinheta_t := 0.0

var rajada_tiros := 0
var sem_tiro := 0.0
var fumaca_cano: Dictionary = {}
var vida_antes := 0.0
var colete_antes := 0.0
var no_chao := true
var queda := 0.0
var quadro_batida := -1
var batidas := 0

func _ready() -> void:
	g.partida_comecou.connect(_comecar)
	g.inimigo_morreu.connect(_destruir)

func _conta(k: String) -> void:
	contagem[k] = int(contagem.get(k, 0)) + 1

func _textura(nome: String) -> Texture2D:
	var arq := PASTA + nome
	return load(arq) if ResourceLoader.exists(arq) else null

func _malha(mesh: Mesh, mat: Material, pai: Node = null) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visible = false
	(pai if pai else raiz).add_child(m)
	return m

func _sombreador(s: Shader, valores := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = s
	for k: String in valores:
		m.set_shader_parameter(k, valores[k])
	return m

func _quad(lado: Vector2, deitado := false) -> QuadMesh:
	var q := QuadMesh.new()
	q.size = lado
	if deitado:
		q.orientation = PlaneMesh.FACE_Y
	return q

func _metal(cor: Color, emissao := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.metallic = 0.75
	m.roughness = 0.35
	if emissao > 0.0:
		m.emission_enabled = true
		m.emission = cor
		m.emission_energy_multiplier = emissao
	return m

func _comecar(jogador: Player) -> void:
	j = jogador
	raiz = Node3D.new()
	raiz.name = "Efeitos"
	raiz.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	g.partida.add_child(raiz)
	rajadas.clear()
	bolas.clear()
	marcas.clear()
	capsulas.clear()
	pecas.clear()
	halos.clear()
	fumaca_cano = {}
	rajada_tiros = 0
	vida_antes = j.vida
	colete_antes = j.colete
	no_chao = true
	queda = 0.0
	# as faíscas simples do jogador dão lugar às rajadas por superfície
	for f in j.faiscas:
		f.visible = false
	Receitas.malhas()
	var fumaca := _textura("fumaca.png")
	for i in RAJADAS:
		var mat := _sombreador(RAJADA, {fumaca = fumaca})
		rajadas.append({no = _malha(null, mat), mat = mat, idade = 0.0, dur = 0.0, prio = 0, nome = ""})
	var folha := _textura("fogo.png")
	for i in 2:
		var bola := {idade = 9.0, partes = [], flash = null, anel = null}
		for k in 3:
			var mf := _sombreador(FOGO, {folha = folha, forca = 3.0})
			mf.render_priority = 2
			bola.partes.append({no = _malha(_quad(Vector2.ONE), mf), mat = mf, atraso = [0.0, 0.03, 0.06][k]})
		for par: Array in [["flash", 3, Color(1.0, 0.8, 0.5), false], ["anel", 2, Color(1.0, 0.62, 0.28), true]]:
			var mb := _sombreador(BRILHO, {forma = par[1], cor = par[2]})
			bola[par[0]] = _malha(_quad(Vector2(2, 2), par[3]), mb)
		bolas.append(bola)
	var mq := StandardMaterial3D.new()
	mq.albedo_texture = _textura("queimado.png")
	mq.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mq.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for i in 6:
		marcas.append(_malha(_quad(Vector2(3.2, 3.2), true), mq))
	luz = OmniLight3D.new()
	luz.omni_range = 14.0
	luz.light_bake_mode = Light3D.BAKE_DISABLED
	luz.visible = false
	raiz.add_child(luz)
	_criar_destrocos()
	_criar_halos()
	vinheta = ColorRect.new()
	vinheta.material = _sombreador(VINHETA)
	vinheta.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vinheta.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vinheta.show_behind_parent = true
	vinheta.visible = false
	g.hud.add_child(vinheta)
	j.disparou.connect(_disparo)
	j.bateu.connect(_impacto)
	j.explodiu.connect(_explosao)

func _criar_destrocos() -> void:
	var latao := CylinderMesh.new()
	latao.top_radius = 0.0065
	latao.bottom_radius = 0.0065
	latao.height = 0.03
	latao.radial_segments = 6
	latao.rings = 0
	var cartucho := latao.duplicate()
	cartucho.top_radius = 0.011
	cartucho.bottom_radius = 0.011
	cartucho.height = 0.045
	var ml := _metal(Color(0.95, 0.68, 0.25), 0.25)
	var mv := _metal(Color(0.75, 0.1, 0.06), 0.2)
	for i in 24:
		capsulas.append({no = _malha(latao, ml), vel = Vector3.ZERO, giro = Vector3.ZERO, t = 0.0, piso = 0.0, latao = latao, cartucho = cartucho, ml = ml, mv = mv})
	var formas: Array[Mesh] = []
	for t: Vector3 in [Vector3(0.22, 0.05, 0.16), Vector3(0.08, 0.08, 0.2), Vector3(0.13, 0.03, 0.09), Vector3(0.05, 0.28, 0.05)]:
		var b := BoxMesh.new()
		b.size = t
		formas.append(b)
	var tintas := [_metal(Color(0.6, 0.07, 0.04)), _metal(Color(0.12, 0.12, 0.14)), _metal(Color(0.5, 0.52, 0.55))]
	for i in 24:
		pecas.append({no = _malha(formas[i % 4], tintas[i % 3]), vel = Vector3.ZERO, giro = Vector3.ZERO, t = 0.0, piso = 0.0})

func _criar_halos() -> void:
	for i in 10:
		var no := Node3D.new()
		no.visible = false
		raiz.add_child(no)
		var mf := _sombreador(BRILHO, {forma = 0})
		var md := _sombreador(BRILHO, {forma = 1})
		var feixe := _malha(_quad(Vector2(1, 1)), mf, no)
		var disco := _malha(_quad(Vector2(1, 1), true), md, no)
		var fantasma := _malha(null, null, no)
		feixe.visible = true
		disco.visible = true
		halos.append({no = no, feixe = feixe, disco = disco, mf = mf, md = md, fantasma = fantasma, item = null, tipo = "", coleta = -1.0, origem = Vector3.ZERO})

# no máximo RAJADAS juntas; sem vaga, cede a mais velha de prioridade igual ou menor
func rajada(nome: String, p: Vector3, normal := Vector3.UP, prio := 1, piso := -1000.0, escala := 1.0) -> Dictionary:
	var vaga := {}
	var pior := -1.0
	for r in rajadas:
		if r.idade >= r.dur:
			vaga = r
			break
		var nota: float = r.idade / r.dur - r.prio * 2.0
		if r.prio <= prio and (pior == -1.0 or nota > pior):
			pior = nota
			vaga = r
	if vaga.is_empty():
		return vaga
	var no: MeshInstance3D = vaga.no
	no.mesh = Receitas.malhas()[nome]
	var y := normal.normalized()
	var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
	var base := Basis(x, y, x.cross(y)).rotated(y, randf() * TAU)
	no.global_transform = Transform3D(base.scaled(Vector3.ONE * escala), p)
	no.visible = true
	vaga.idade = 0.0
	vaga.dur = Receitas.duracao(nome)
	vaga.prio = prio
	vaga.nome = nome
	vaga.mat.set_shader_parameter("idade", 0.0)
	vaga.mat.set_shader_parameter("piso", piso)
	_conta(nome)
	return vaga

func emitindo() -> int:
	var n := 0
	for r in rajadas:
		if r.idade < r.dur:
			n += 1
	return n

func _piso(p: Vector3, reserva: float) -> float:
	var c: Dictionary = g.chao(p, 0.3)
	return c.position.y if not c.is_empty() else reserva

func _luz(p: Vector3, cor: Color, forca: float) -> void:
	luz.global_position = p
	luz.light_color = cor
	luz_forca = forca
	luz_t = DUR_LUZ
	luz.light_energy = forca
	luz.visible = true

func _disparo(arma: String, _origem: Vector3, _fim: Vector3) -> void:
	sem_tiro = 0.0
	rajada_tiros += 4 if arma in ["escopeta", "precisao"] else 1
	var c := capsulas[capsula_i]
	capsula_i = (capsula_i + 1) % capsulas.size()
	var base := j.camera.global_basis
	var no: MeshInstance3D = c.no
	var grosso := arma == "escopeta"
	no.mesh = c.cartucho if grosso else c.latao
	no.material_override = c.mv if grosso else c.ml
	var mira := j.mira_t
	no.global_position = j.camera.global_position + base * Vector3(lerpf(0.17, 0.07, mira), lerpf(-0.11, -0.08, mira), -0.38)
	no.rotation = Vector3(randf(), randf(), randf()) * TAU
	no.visible = true
	c.vel = base * Vector3(randf_range(1.3, 2.1), randf_range(0.9, 1.7), randf_range(-0.1, 0.45)) + j.velocity
	c.giro = Vector3(randf_range(-18, 18), randf_range(-12, 12), randf_range(-18, 18))
	c.t = 2.2
	c.piso = _piso(j.global_position + Vector3.UP * 0.3, j.global_position.y) + 0.008
	_conta("capsula")

func _impacto(p: Vector3, n: Vector3, alvo: Object) -> void:
	var f := Engine.get_process_frames()
	if f != quadro_batida:
		quadro_batida = f
		batidas = 0
	batidas += 1
	# a escopeta acerta vários pontos no mesmo instante; três bastam
	if batidas > 3 or not alvo is Node:
		return
	var no := alvo as Node
	if no.is_in_group("robos"):
		rajada("robo", p + n * 0.05, n, 2, _piso(p, p.y - 2.0))
	elif no.get_parent() == g.partida or n.y < 0.7:
		rajada("metal", p + n * 0.03, n, 1, p.y - 1.6 if n.y < 0.7 else p.y)
	else:
		rajada("concreto", p + n * 0.05, n, 1, p.y)

func _explosao(p: Vector3) -> void:
	# troca o estouro antigo (cinco sistemas de partículas) pelas camadas daqui
	for c in g.partida.get_children():
		if c.scene_file_path == EXPLOSAO_ANTIGA and not c.is_queued_for_deletion():
			c.visible = false
			c.queue_free()
	var chao: Dictionary = g.chao(p, 0.3)
	# granada apoiada numa quina: o raio do centro passa direto
	for d: Vector3 in [Vector3(0.12, 0, 0), Vector3(-0.12, 0, 0), Vector3(0, 0, 0.12), Vector3(0, 0, -0.12)]:
		if not chao.is_empty():
			break
		chao = g.chao(p + d, 0.3)
	var piso: float = chao.position.y if not chao.is_empty() else p.y - 3.0
	rajada("explosao", p + Vector3.UP * 0.15, Vector3.UP, 4, piso + 0.03)
	var b := bolas[0] if bolas[0].idade >= bolas[1].idade else bolas[1]
	b.idade = 0.0
	for i in 3:
		var parte: Dictionary = b.partes[i]
		parte.no.global_position = p + [Vector3(0, 0.55, 0), Vector3(0.6, 1.0, 0.25), Vector3(-0.55, 0.8, -0.35)][i]
		parte.tam = [3.6, 2.5, 2.3][i] * randf_range(0.9, 1.1)
		parte.mat.set_shader_parameter("giro", randf() * TAU)
	b.flash.global_position = p + Vector3.UP * 0.6
	b.anel.global_position = Vector3(p.x, piso + 0.06, p.z)
	if not chao.is_empty() and p.y - piso < 1.8:
		var m := marcas[marca_i]
		marca_i = (marca_i + 1) % marcas.size()
		var nm: Vector3 = chao.normal
		var x := nm.cross(Vector3.FORWARD).normalized()
		m.global_transform = Transform3D(Basis(x, nm, x.cross(nm)).rotated(nm, randf() * TAU), chao.position + nm * 0.02)
		m.visible = true
		_conta("marca")
	_luz(p + Vector3.UP * 1.0, Color(1.0, 0.6, 0.25), 9.0)

func _destruir(r: Node3D) -> void:
	if not is_instance_valid(raiz) or not r.is_inside_tree():
		return
	var p := r.global_position + Vector3.UP * 1.1
	var piso := _piso(r.global_position, r.global_position.y)
	rajada("destruir", p, Vector3.UP, 3, piso + 0.02)
	for i in 10:
		var d := pecas[peca_i]
		peca_i = (peca_i + 1) % pecas.size()
		var no: MeshInstance3D = d.no
		no.global_position = p + Vector3(randf_range(-0.3, 0.3), randf_range(-0.4, 0.5), randf_range(-0.3, 0.3))
		no.rotation = Vector3(randf(), randf(), randf()) * TAU
		no.visible = true
		d.vel = Vector3(randf_range(-3.5, 3.5), randf_range(2.0, 6.0), randf_range(-3.5, 3.5))
		d.giro = Vector3(randf_range(-10, 10), randf_range(-10, 10), randf_range(-10, 10))
		d.t = randf_range(2.5, 3.5)
		d.piso = piso + 0.04
	if luz_t <= 0.0:
		_luz(p, Color(0.45, 0.75, 1.0), 4.0)

func _process(dt: float) -> void:
	if parado or not is_instance_valid(raiz) or not is_instance_valid(j):
		return
	_vigiar(dt)
	_avancar(dt)

# cura, colete quebrado, pouso e fumaça do cano
func _vigiar(dt: float) -> void:
	var cam := j.camera.global_transform
	var frente := cam.origin - cam.basis.z * 1.1
	if j.vida - vida_antes > 5.0:
		rajada("curar", frente - cam.basis.y * 0.7, Vector3.UP, 2)
		_vinhetar(Color(0.2, 1.0, 0.45))
		_conta("cura")
	if colete_antes > 0.0 and j.colete <= 0.0:
		rajada("colete", frente - cam.basis.y * 0.25, cam.basis.z, 3, -1000.0, 1.3)
		_vinhetar(Color(0.35, 0.8, 1.0))
		_conta("quebra")
	vida_antes = j.vida
	colete_antes = j.colete
	var chao := j.is_on_floor()
	if chao and not no_chao and queda < -4.0:
		rajada("pouso", j.global_position + Vector3.UP * 0.1, Vector3.UP, 1, j.global_position.y)
	no_chao = chao
	queda = j.velocity.y
	sem_tiro += dt
	if sem_tiro > 0.16:
		if rajada_tiros >= 4:
			fumaca_cano = rajada("cano", j.clarao.global_position, Vector3.UP, 1)
		rajada_tiros = 0

func _vinhetar(cor: Color) -> void:
	vinheta.material.set_shader_parameter("cor", cor)
	vinheta_t = 0.6
	vinheta.visible = true

func _avancar(dt: float) -> void:
	for r in rajadas:
		if r.idade < r.dur:
			r.idade += dt
			r.mat.set_shader_parameter("idade", r.idade)
			if r.idade >= r.dur:
				r.no.visible = false
	if not fumaca_cano.is_empty() and fumaca_cano.nome == "cano" and fumaca_cano.idade < 0.5:
		fumaca_cano.no.global_position = j.clarao.global_position
	for b in bolas:
		if b.idade < 2.0:
			_animar_bola(b, dt)
	if luz_t > 0.0:
		luz_t -= dt
		luz.light_energy = luz_forca * maxf(luz_t / DUR_LUZ, 0.0)
		luz.visible = luz_t > 0.0
	_cair(capsulas, dt)
	_cair(pecas, dt)
	_itens(dt)
	if vinheta_t > 0.0:
		vinheta_t -= dt
		vinheta.material.set_shader_parameter("forca", clampf(vinheta_t / 0.6, 0.0, 1.0) * 0.55)
		vinheta.visible = vinheta_t > 0.0

func _animar_bola(b: Dictionary, dt: float) -> void:
	b.idade += dt
	var t: float = b.idade
	for parte: Dictionary in b.partes:
		var k: float = (t - parte.atraso) / 0.55
		var no: MeshInstance3D = parte.no
		no.visible = k >= 0.0 and k < 1.0
		if no.visible:
			no.scale = Vector3.ONE * float(parte.tam) * (0.45 + 0.65 * sqrt(k))
			parte.mat.set_shader_parameter("quadro", k * 15.0)
	var flash: MeshInstance3D = b.flash
	flash.visible = t < 0.1
	flash.scale = Vector3.ONE * (1.4 + t * 18.0)
	flash.material_override.set_shader_parameter("forca", 2.5 * maxf(1.0 - t / 0.1, 0.0))
	var anel: MeshInstance3D = b.anel
	var a := t / 0.35
	anel.visible = a < 1.0
	anel.scale = Vector3.ONE * (0.5 + 6.0 * (1.0 - pow(1.0 - minf(a, 1.0), 2.0)))
	anel.material_override.set_shader_parameter("forca", 1.3 * maxf(1.0 - a, 0.0))

# física de mentira: gravidade, um piso fixo e quique amortecido
func _cair(lista: Array[Dictionary], dt: float) -> void:
	for c in lista:
		if c.t <= 0.0:
			continue
		c.t -= dt
		var no: MeshInstance3D = c.no
		if c.t <= 0.0:
			no.visible = false
			continue
		var v: Vector3 = c.vel
		if v == Vector3.ZERO:
			continue
		v.y -= 11.0 * dt
		var p := no.global_position + v * dt
		if p.y < c.piso and v.y < 0.0:
			p.y = c.piso
			v = Vector3(v.x * 0.55, -v.y * 0.38, v.z * 0.55)
			c.giro *= 0.6
			if v.y < 0.45:
				v = Vector3.ZERO
				no.rotation = Vector3(PI / 2, no.rotation.y, 0)
		no.global_position = p
		if v != Vector3.ZERO:
			no.rotation += c.giro * dt
		c.vel = v

func _itens(dt: float) -> void:
	for h in halos:
		if h.item != null and (not is_instance_valid(h.item) or not g.itens.has(h.item)):
			h.item = null
			h.coleta = 0.0
			rajada("coleta_" + String(h.tipo), h.origem, Vector3.UP, 2)
			_conta("coleta")
	for item: Node3D in g.itens:
		var dono := {}
		var vago := {}
		for h in halos:
			if h.item == item:
				dono = h
				break
			if h.item == null and h.coleta < 0.0:
				vago = h
		if not dono.is_empty() or vago.is_empty():
			continue
		var tipo: String = item.get_meta("tipo")
		var cor: Color = CORES_ITEM.get(tipo, Color.WHITE)
		vago.item = item
		vago.tipo = tipo
		vago.origem = item.global_position
		vago.mf.set_shader_parameter("cor", cor)
		vago.md.set_shader_parameter("cor", cor)
		vago.fantasma.mesh = (item as MeshInstance3D).mesh
		vago.fantasma.material_override = (item as MeshInstance3D).material_override
		vago.fantasma.visible = false
		vago.no.global_position = item.global_position
		vago.no.visible = true
		_conta("item")
	var pulso := 1.0 + sin(Time.get_ticks_msec() * 0.005) * 0.15
	for h in halos:
		if h.item != null:
			_forma_halo(h, 0.34, 1.7, 1.1 * pulso, 0.9 * pulso)
		elif h.coleta >= 0.0:
			h.coleta += dt
			var k: float = h.coleta / 0.35
			if k >= 1.0:
				h.coleta = -1.0
				h.no.visible = false
				continue
			_forma_halo(h, 0.34 * (1.0 - k), 1.7 + 2.0 * k, 1.0 + 2.0 * k, 1.5 * (1.0 - k))
			var f: MeshInstance3D = h.fantasma
			f.visible = true
			f.global_position = (h.origem as Vector3).lerp(j.global_position + Vector3.UP * 0.9, k * k)
			f.scale = Vector3.ONE * (1.0 - k * 0.85)
			f.rotate_y(dt * 14.0)

func _forma_halo(h: Dictionary, largura: float, alto: float, disco: float, forca: float) -> void:
	h.feixe.scale = Vector3(largura, alto, 1.0)
	h.feixe.position.y = alto * 0.5 - 0.25
	h.disco.scale = Vector3(disco, 1.0, disco)
	h.disco.position.y = -0.3
	h.mf.set_shader_parameter("forca", forca)
	h.md.set_shader_parameter("forca", forca * 0.7)

# ---------- testes ----------

func _nos(n: Node) -> int:
	var s := 1
	for c in n.get_children():
		s += _nos(c)
	return s

func _passo(q: int) -> void:
	for i in q:
		_avancar(1.0 / 60.0)

func testar(t) -> void:
	var p: Player = await t.partida()
	g.pausa_onda = 999.0
	p.vida = 100000.0
	p.colete = 0.0
	await t.seg(0.5)
	# aquece: um tiro e uma granada antes de contar
	p.inclina = 0.15
	p.atirar()
	p.jogar_granada()
	await t.seg(3.5)
	var antes := _nos(g.partida)
	var meus := _nos(raiz)
	contagem.clear()
	var teto := 0
	for i in 200:
		p.municao[p.arma] = 30
		p.atirar()
		teto = maxi(teto, emitindo())
		await t.quadros(2)
	for i in 10:
		p.granadas = 1
		p.vida = 100000.0
		p.jogar_granada()
		await t.quadros(12)
		teto = maxi(teto, emitindo())
	await t.seg(4.0)
	print("DIAG nos partida ", antes, " -> ", _nos(g.partida), " | meus ", meus, " -> ", _nos(raiz), " | teto ", teto, " | ", contagem)
	t.confere("sem vazamento na partida", _nos(g.partida) == antes)
	t.confere("pool de efeitos fixo", _nos(raiz) == meus)
	t.confere("no maximo 6 rajadas juntas", teto <= RAJADAS)
	t.confere("cartuchos ejetados", int(contagem.get("capsula", 0)) == 200)
	t.confere("dez explosoes em camadas", int(contagem.get("explosao", 0)) == 10)
	t.confere("impactos no cenario", int(contagem.get("metal", 0)) + int(contagem.get("concreto", 0)) > 0)
	t.confere("fumaca no cano apos rajada", int(contagem.get("cano", 0)) > 0)
	t.confere("luz apagada no fim", not luz.visible)
	t.confere("efeitos se recolhem", emitindo() == 0)

	p.vida = 40.0
	await t.quadros(2)
	p.vida = 95.0
	p.colete = 20.0
	await t.quadros(2)
	p.colete = 0.0
	await t.quadros(2)
	t.confere("efeito de cura", int(contagem.get("cura", 0)) == 1)
	t.confere("colete quebrado", int(contagem.get("quebra", 0)) == 1)
	p.velocity.y = 6.5
	await t.seg(1.5)
	t.confere("poeira ao pousar", int(contagem.get("pouso", 0)) >= 1)

	var r: Node3D = await t.arena("robo", 7.0)
	r.set_physics_process(false)
	p.vida = 100.0
	p.colete = 100.0
	p.municao[p.arma] = 30
	await t.seg(2.0)
	t.mirar(r)
	await t.quadros(2)
	for i in 5:
		p.atirar()
		await t.quadros(6)
	p.atirar()
	await t.quadros(2)
	parado = true
	await t.foto("tiro")
	t.confere("impacto no robo", int(contagem.get("robo", 0)) > 0)
	parado = false
	await t.seg(1.5)

	# impactos no robô e no piso, congelados
	t.mirar(r)
	await t.quadros(2)
	p.atirar()
	var frente := -p.camera.global_basis.z
	frente.y = 0.0
	var chao: Dictionary = g.chao(p.global_position + frente.normalized() * 3.5, 1.5)
	if not chao.is_empty():
		_impacto(chao.position, chao.normal, r.get_parent())
		rajada("concreto", chao.position + Vector3(0.6, 0.05, 0), chao.normal, 2, chao.position.y)
	parado = true
	_passo(5)
	await t.foto("impacto")
	parado = false

	await t.seg(1.5)
	var alvo := r.global_position + Vector3.UP * 0.2
	parado = true
	p.explodiu.emit(alvo)
	_passo(2)
	await t.foto("explosao_q2")
	_passo(6)
	await t.foto("explosao_q8")
	parado = false
	t.confere("marca de queimado", int(contagem.get("marca", 0)) > 0)

	await t.seg(2.5)
	r.set_physics_process(true)
	var onde := r.global_position
	r.ferir(99999.0)
	await t.seg(0.3)
	t.confere("destruicao do inimigo", int(contagem.get("destruir", 0)) == 1)
	t.confere("item com brilho", g.itens.size() > 0 and int(contagem.get("item", 0)) == g.itens.size())
	await t.seg(4.0)
	if g.itens.size() > 0:
		var item: Node3D = g.itens[0]
		var longe := onde - p.global_position
		longe.y = 0.0
		item.global_position = p.global_position + longe.normalized() * 3.2 + Vector3.UP * 0.35
		for h in halos:
			if h.item == item:
				h.origem = item.global_position
				h.no.global_position = item.global_position
		p.inclina = -0.3
		await t.quadros(3)
		await t.foto("item")
		p.global_position = item.global_position - Vector3.UP * 0.3
		await t.seg(0.15)
		t.confere("animacao de coleta", int(contagem.get("coleta", 0)) == 1)
		await t.seg(1.0)
		t.confere("brilho some depois da coleta", halos.all(func(h: Dictionary) -> bool: return not h.no.visible))
	g.ir_lobby()
	await t.quadros(5)
	await t.partida()
	t.confere("pool recriado na partida seguinte", is_instance_valid(raiz) and rajadas.size() == RAJADAS)

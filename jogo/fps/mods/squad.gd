extends Node
# Modo "Contra Squad": 4 contra 4 por rodadas, com compra, zona, queda e resgate.
const Membro := preload("res://fps/mods/squad/membro.gd")
const Bot := preload("res://fps/mods/squad/bot.gd")
const Malha := preload("res://fps/mods/squad/malha.gd")
const Parede := preload("res://fps/mods/squad/parede.gd")
const Tela := preload("res://fps/mods/squad/tela.gd")
const Teste := preload("res://fps/mods/squad/teste.gd")

const PARA_VENCER := 4
const TEMPO_COMPRA := 12.0
const TEMPO_COMBATE := 90.0
const TEMPO_ZONA := 40.0
const TEMPO_FIM := 4.5
const TROCA_LADO := 3
const RAIO_BASE := 7.5
const RAIO_FINAL := 5.0
const TEMPO_CAIDO := 12.0
const TEMPO_LEVANTAR := 3.0
const VIDA_CAIDO := 60.0
const DINHEIRO := {inicio = 800, vitoria = 2300, derrota = 1500, sequencia = 350, eliminacao = 250, teto = 9000}
const PRECOS := {"escopeta": 1300, "fuzil": 1900, "metralhadora": 2500, "precisao": 2900}
const ITENS := {
	"colete": {nome = "Colete", preco = 500, texto = "segura 60% do dano"},
	"capacete": {nome = "Capacete", preco = 300, texto = "aguenta um tiro na cabeça"},
	"kit": {nome = "Kit médico", preco = 200, texto = "+55 de vida, até 3"},
	"granada": {nome = "Granada", preco = 300, texto = "até 2"},
	"parede": {nome = "Parede", preco = 250, texto = "cobertura na hora, até 3"},
}
const ARMAS_3D := {
	"arma_curta": "res://fps/recursos/personagens/arma_curta.glb",
	"arma_fuzil": "res://fps/recursos/personagens/arma_fuzil.glb",
	"arma_pesada": "res://fps/recursos/personagens/arma_pesada.glb",
	"arma_longa": "res://fps/recursos/personagens/arma_longa.glb",
}
const NIVEL_ALIADO := [0.6, 1.0, 1.75]
const TIME := ["lince", "falcao", "marreta", "faisca"]
const AZUL := Color(0.3, 0.72, 1.0)
const RUBRO := Color(1.0, 0.27, 0.2)
const CONTORNO := [Color(0.08, 0.36, 0.8), Color(0.85, 0.08, 0.05)]
const BASES_REATOR := [Vector3(20, -12.4, -6), Vector3(-21, -12.4, 4)]

var g: Node
# --- partida ---
var fase := ""
var rodada := 0
var placar := [0, 0]
var derrotas := [0, 0]
var relogio := 0.0
var resta := 0.0
var membros: Array[RefCounted] = []
var eu: RefCounted
var bases := [Vector3.ZERO, Vector3.ZERO]
var lugares := [[], []]
var chao_minimo := -100.0
var malha: RefCounted
var feed: Array = []
var recado := ""
var ultimo_vencedor := -1
var historico: Array = []
var j: Player
var jogou := false
# memoria[time][membro] = {pos, t, parado}
var memoria := [{}, {}]
var faixa_da_rodada := {}
# zona
var zona_c := Vector3.ZERO
var zona_r := 0.0
var zona_r0 := 0.0
var zona_t := 0.0
var zona_no: MeshInstance3D
var barreiras: Array[MeshInstance3D] = []
# observador
var camera: Camera3D
var observado: RefCounted
var tela: Control
# pools
var paredes: Array[StaticBody3D] = []
var tracos: Array = []
var traco_i := 0
var clarao_mat: StandardMaterial3D
var malha_clarao: QuadMesh
var granadas: Array = []
var estouros: Array[AudioStreamPlayer3D] = []
var parede_espera := 0.0
# --- aparência ---
var pontas := {}
var _tintas := {}
var _contornos := {}
# --- testes ---
var so_bots := false
var sem_corpo := false
var niveis_iguais := false
var travadas := 0
var conta := {tiros = 0, acertos = 0, distancias = []}

func _ready() -> void:
	_registrar.call_deferred()
	g.partida_comecou.connect(_comecar)
	g.lobby_abriu.connect(_lobby)

func _registrar() -> void:
	var antes: Dictionary = Dados.modos.duplicate()
	Dados.modos.clear()
	Dados.modos["squad"] = {nome = "Contra Squad", texto = "4 contra 4. Compre na base, vença 4 rodadas e não deixe ninguém para trás.", inicio = BASES_REATOR[0], mira = BASES_REATOR[1], dono = "squad"}
	if g.mods.has("vale"):
		Dados.modos.squad["mapa"] = "vale"
	Dados.modos.merge(antes)

func _lobby(l: Control) -> void:
	_limpar()
	l.modo = g.modo if jogou else "squad"
	jogou = true
	l.abrir(l.aba)

func _limpar() -> void:
	if malha:
		malha.cancelada = true
	malha = null
	fase = ""
	eu = null
	j = null
	observado = null
	tela = null
	camera = null
	zona_no = null
	membros.clear()
	memoria = [{}, {}]
	feed.clear()
	paredes.clear()
	tracos.clear()
	granadas.clear()
	estouros.clear()
	barreiras.clear()
	faixa_da_rodada.clear()

func ativo() -> bool:
	return fase != "" and g.regra == self and g.partida != null

# ---------- montagem ----------
func _comecar(jogador: Player) -> void:
	_limpar()
	if g.regra != self:
		return
	j = jogador
	# quem decide o fim é a rodada, não a queda do jogador
	for c: Dictionary in j.morreu.get_connections():
		if (c.callable as Callable).get_object() == g:
			j.morreu.disconnect(c.callable)
	relogio = 0.0
	rodada = 0
	placar = [0, 0]
	derrotas = [0, 0]
	historico.clear()
	travadas = 0
	conta = {tiros = 0, acertos = 0, distancias = []}
	var b: Array = g.mapa.bases if g.mapa and "bases" in g.mapa else BASES_REATOR
	for i in 2:
		var c: Dictionary = g.chao(b[i], 2.0)
		bases[i] = c.position if not c.is_empty() else b[i]
		lugares[i] = _lugares(bases[i])
	chao_minimo = minf(bases[0].y, bases[1].y) - 18.0
	_pools()
	malha = Malha.new()
	malha.g = g
	malha.montar(bases[0], bases[1])
	var meu: String = Dados.extra("personagens", "operador", "lince")
	if not meu in TIME:
		meu = "lince"
	var ordem := [meu] + TIME.filter(func(k: String) -> bool: return k != meu)
	for t in 2:
		for i in 4:
			var m := Membro.new()
			m.chave = ordem[i]
			m.nome = g.mods.personagens.NOMES[ordem[i]].nome + (" Rubro" if t == 1 else "")
			m.time = t
			m.indice = t * 4 + i
			m.eu = t == 0 and i == 0
			membros.append(m)
			if m.eu:
				eu = m
			if m.eu and not so_bots:
				m.corpo = j
				j.set_meta("membro", m)
			else:
				_criar_bot(m)
	camera = Camera3D.new()
	camera.fov = 70
	camera.far = 260
	camera.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	g.partida.add_child(camera)
	j.morreu.connect(_jogador_caiu)
	j.disparou.connect(_jogador_atirou)
	j.bateu.connect(_jogador_bateu)
	j.explodiu.connect(_explodiu)
	j.acertou.connect(func(_c: bool, _m: bool, _v: float, _p: Vector3) -> void: eu.acertos += 1)
	tela = Tela.new()
	tela.sq = self
	g.hud.extras["parede"] = {lugar = func(h: Control) -> Array: return [Vector2(h.size.x - h.margem.z - 346, h.size.y - h.margem.w - 300), 44.0], acao = pedir_parede, desenha = tela.icone_parede}
	g.hud.add_child(tela)
	g.hud.montar_botoes()
	g.hud.camadas.append(tela.desenhar)
	_expor.call_deferred()
	_nova_rodada()

func _criar_bot(m: RefCounted) -> void:
	var b := Bot.new()
	m.corpo = b
	b.montar(m, self)
	b.calibrar(1.0 if niveis_iguais else (NIVEL_ALIADO[g.dificuldade] if m.time == 0 else float(g.dificuldade)))
	b.rota = g.proximo_passo
	b.add_to_group("robos" if m.time == 1 else "aliados")
	g.partida.add_child(b)
	b.perdido.connect(resgatar)
	if m.time == 0 and not so_bots:
		j.add_collision_exception_with(b)
	if m.time == 1:
		g.inimigo_nasceu.emit(b)

func _lugares(b: Vector3) -> Array:
	var r: Array = []
	for raio: float in [0.0, 1.8, 2.8, 3.8, 4.8, 5.8]:
		for k in 8:
			var p := b + Vector3(cos(k * TAU / 8.0), 0, sin(k * TAU / 8.0)) * raio
			var c: Dictionary = g.chao(p, 1.2)
			if c.is_empty() or c.normal.y < 0.85 or absf(c.position.y - b.y) > 0.8 or not g.livre(c.position, 0.5):
				continue
			if r.all(func(q: Vector3) -> bool: return q.distance_to(c.position) > 1.5):
				r.append(c.position)
			if r.size() >= 4:
				return r
	while r.size() < 4:
		r.append(b)
	return r

func _pools() -> void:
	clarao_mat = StandardMaterial3D.new()
	clarao_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	clarao_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	clarao_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	clarao_mat.albedo_texture = Player.CLARAO
	clarao_mat.albedo_color = Color(1.0, 0.75, 0.4) * 1.6
	clarao_mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	clarao_mat.billboard_keep_scale = true
	malha_clarao = QuadMesh.new()
	malha_clarao.size = Vector2(0.55, 0.55)
	malha_clarao.material = clarao_mat
	for i in 8:
		var p := Parede.new()
		g.partida.add_child(p)
		p.sumiu.connect(func(q: StaticBody3D) -> void:
			if malha:
				malha.abrir(q.nos)
			q.nos = PackedInt32Array())
		paredes.append(p)
	var caixa := BoxMesh.new()
	caixa.size = Vector3(0.014, 0.014, 1)
	for i in 14:
		var t := MeshInstance3D.new()
		t.mesh = caixa
		t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		t.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
		t.visible = false
		g.partida.add_child(t)
		tracos.append({no = t, de = Vector3.ZERO, ate = Vector3.ZERO, t = 1.0, dur = 1.0})
	for i in 3:
		var a := AudioStreamPlayer3D.new()
		a.stream = load("res://fps/recursos/audio/explosao.wav")
		a.unit_size = 14.0
		a.bus = &"Sons"
		g.partida.add_child(a)
		estouros.append(a)
	zona_no = _cilindro(preload("res://fps/mods/squad/zona.gdshader"), Color(1.0, 0.35, 0.12), 14.0)
	for i in 2:
		var b := _cilindro(preload("res://fps/mods/squad/zona.gdshader"), AZUL if i == 0 else RUBRO, 4.0)
		b.scale = Vector3(RAIO_BASE, 1, RAIO_BASE)
		barreiras.append(b)

func _cilindro(s: Shader, cor: Color, alto: float) -> MeshInstance3D:
	var c := CylinderMesh.new()
	c.top_radius = 1.0
	c.bottom_radius = 1.0
	c.height = alto
	c.radial_segments = 40
	c.rings = 1
	c.cap_top = false
	c.cap_bottom = false
	var mt := ShaderMaterial.new()
	mt.shader = s
	mt.set_shader_parameter("cor", cor)
	c.material = mt
	var n := MeshInstance3D.new()
	n.mesh = c
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	n.visible = false
	g.partida.add_child(n)
	return n

# ---------- aparência dos times ----------
func vestir(no: Node3D, time: int) -> void:
	for q: MeshInstance3D in no.find_children("*", "MeshInstance3D", true, false):
		if q.material_override is ShaderMaterial:
			_panos.append(q.material_override)
			continue
		for s in q.mesh.get_surface_count():
			var mt := q.get_active_material(s)
			if mt is ShaderMaterial:
				var chave := [mt, time]
				if not _tintas.has(chave):
					var n := ShaderMaterial.new()
					n.shader = preload("res://fps/mods/squad/rival.gdshader")
					n.set_shader_parameter("cor", mt.get_shader_parameter("cor"))
					if mt.get_shader_parameter("brilho"):
						n.set_shader_parameter("brilho", mt.get_shader_parameter("brilho"))
					n.set_shader_parameter("rival", float(time))
					n.set_shader_parameter("expo", _expo)
					if time == 0:
						n.set_shader_parameter("sombra", Color(0.62, 0.58, 0.78))
					_tintas[chave] = n
				q.set_surface_override_material(s, _tintas[chave])
			elif mt is StandardMaterial3D and mt.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED:
				if not _contornos.has(time):
					var n: StandardMaterial3D = mt.duplicate()
					n.albedo_texture = null
					n.vertex_color_use_as_albedo = false
					n.albedo_color = CONTORNO[time] * _expo
					n.grow = true
					# a casca já vem do avesso: crescer é andar contra a normal
					n.grow_amount = -0.01 if time == 1 else -0.006
					_contornos[time] = n
				q.set_surface_override_material(s, _contornos[time])

# os mapas usam exposições diferentes e nada disto recebe luz: compensa aqui
var _expo := 1.0
var _panos: Array[ShaderMaterial] = []
func _expor() -> void:
	if j == null:
		return
	var am := j.get_world_3d().environment
	var e: float = am.tonemap_exposure if am else 1.0
	_expo = clampf(2.3 / e, 0.2, 1.0)
	for mt: ShaderMaterial in _tintas.values():
		mt.set_shader_parameter("expo", _expo)
	for mt in _panos:
		mt.set_shader_parameter("expo", _expo)
	_panos.clear()
	for t: int in _contornos:
		_contornos[t].albedo_color = CONTORNO[t] * _expo
	var k := clampf(4.8 / e, 0.8, 2.8)
	for q in paredes:
		q.mat.set_shader_parameter("expo", k)
	for q: MeshInstance3D in barreiras + [zona_no]:
		(q.mesh as CylinderMesh).material.set_shader_parameter("expo", k)

func fazer_arma(qual: String, time: int) -> Node3D:
	var a: Node3D = load(ARMAS_3D[qual]).instantiate()
	g.mods.personagens._anime(a)
	vestir(a, time)
	if not pontas.has(qual):
		var ponta := 0.4
		for q: MeshInstance3D in a.find_children("*", "MeshInstance3D", true, false):
			ponta = maxf(ponta, (q.transform * q.get_aabb()).end.z)
		pontas[qual] = ponta
	return a

# ---------- consultas dos bots ----------
func membros_de(t: int) -> Array:
	return membros.slice(t * 4, t * 4 + 4)

func alguem_de_pe(t: int) -> bool:
	return de_pe(t) > 0

func de_pe(t: int) -> int:
	var n := 0
	for i in range(t * 4, t * 4 + 4):
		if membros[i].de_pe():
			n += 1
	return n

func base_de(t: int) -> Vector3:
	return bases[lado_de(t)]

func lado_de(t: int) -> int:
	return t if rodada <= TROCA_LADO else 1 - t

func peito(m: RefCounted) -> Vector3:
	var alto := 1.2
	if m.caido:
		return m.corpo.global_position + Vector3.UP * 0.35
	if m.corpo is Player and m.corpo.agachado:
		alto = 0.8
	return m.corpo.global_position + Vector3.UP * alto

func livre_entre(a: Vector3, b: Vector3) -> bool:
	return j.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, 1)).is_empty()

func lugares_do_time(m: RefCounted) -> Array:
	var r: Array = []
	for q: RefCounted in membros_de(m.time):
		if q != m and q.de_pe():
			r.append(q.corpo.destino if q.corpo is Bot and q.corpo.destino != Vector3.INF else q.corpo.global_position)
	return r

func _lembrar(t: int, m: RefCounted, p: Vector3) -> void:
	var e: Dictionary = memoria[t].get(m, {pos = p, t = relogio, parado = relogio})
	if e.pos.distance_to(p) > 1.6:
		e.parado = relogio
		e.pos = p
	e.t = relogio
	memoria[t][m] = e

func viu(t: int, m: RefCounted) -> void:
	_lembrar(t, m, m.corpo.global_position)
	if t == 0:
		m.corpo.set_meta("visto", relogio)

func lembrado(t: int, m: RefCounted) -> Vector3:
	return memoria[t][m].pos if memoria[t].has(m) else m.corpo.global_position

func esquecer(t: int, m: RefCounted) -> void:
	memoria[t].erase(m)

# lembrança mais útil do time: [posição, idade, há quanto tempo parado, membro]
func ameaca(t: int, de: Vector3) -> Array:
	var melhor: Array = []
	var nota := INF
	for m: RefCounted in memoria[t]:
		var e: Dictionary = memoria[t][m]
		var idade: float = relogio - e.t
		if idade > 9.0 or not m.vivo or m.caido and alguem_de_pe(m.time):
			continue
		var s := de.distance_to(e.pos) + idade * 3.0
		if s < nota:
			nota = s
			melhor = [e.pos, idade, relogio - e.parado, m]
	return melhor

# quem ouve guarda o lugar com um erro que cresce com a distância
func barulho(m: RefCounted, alcance: float) -> void:
	var t: int = 1 - m.time
	var p: Vector3 = m.corpo.global_position
	for q: RefCounted in membros_de(t):
		if q.de_pe():
			var d: float = q.corpo.global_position.distance_to(p)
			if d < alcance:
				if not memoria[t].has(m) or relogio - memoria[t][m].t > 1.0:
					_lembrar(t, m, p + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * d * 0.12)
				return

func faixa_de(m: RefCounted) -> Vector3:
	var f: PackedInt32Array = malha.faixas[int(faixa_da_rodada.get(m, 0)) % malha.faixas.size()]
	return malha.pos[f[randi() % f.size()]]

# sem pista nenhuma: base inimiga, ou qualquer ponto quando o tempo aperta
func busca(m: RefCounted) -> Vector3:
	if zona_t > 0.0:
		return dentro_da_zona()
	if randf() < 0.55:
		var l: Array = lugares[1 - lado_de(m.time)]
		return l[randi() % l.size()]
	return malha.pos[randi() % malha.pos.size()]

func quem_socorrer(m: RefCounted) -> RefCounted:
	for q: RefCounted in membros_de(m.time):
		if q.caido and q.vivo and m.corpo.global_position.distance_to(q.corpo.global_position) < 26.0:
			var perto := true
			for o: RefCounted in membros_de(m.time):
				if o != m and o.de_pe() and o.corpo is Bot and o.corpo.socorre == q:
					perto = false
			if perto:
				return q
	return null

func resgatar(b: Node3D) -> void:
	if malha and malha.pronta:
		b.global_position = malha.pos[malha.perto(b.global_position)] + Vector3.UP * 0.05
	else:
		b.global_position = lugares[lado_de(b.m.time)][0]
	b.velocity = Vector3.ZERO
	b.reset_physics_interpolation()

# ---------- tiros ----------
func disparo(m: RefCounted, de: Vector3, dir: Vector3, desvio: Vector2) -> void:
	var a: Dictionary = Dados.ARMAS[m.arma]
	var n := 5 if int(a.projeteis) > 1 else 1
	var v: float = float(a.dano) * int(a.projeteis) / n
	var x := dir.cross(Vector3.UP).normalized()
	var y := x.cross(dir)
	var fora: Array[RID] = []
	for q: RefCounted in membros_de(m.time):
		fora.append(q.corpo.get_rid())
	if so_bots:
		fora.append(j.get_rid())
	m.tiros += 1
	conta.tiros += 1
	barulho(m, 45.0)
	if m.time == 1:
		m.corpo.set_meta("visto", relogio)
	var esp := j.get_world_3d().direct_space_state
	var pegou := false
	for i in n:
		var d := desvio
		if n > 1:
			var ang := randf() * TAU
			d += Vector2(cos(ang), sin(ang)) * deg_to_rad(float(a.abre)) * sqrt(randf())
		var r := (dir + x * d.x + y * d.y).normalized()
		var c := esp.intersect_ray(PhysicsRayQueryParameters3D.create(de, de + r * 120.0, 3, fora))
		var fim: Vector3 = de + r * 80.0
		if not c.is_empty():
			fim = c.position
			var q: RefCounted = c.collider.get_meta("membro") if c.collider.has_meta("membro") else null
			if q:
				var cabeca: bool = q.corpo.critico(fim) if q.corpo is Bot else fim.y - j.global_position.y > (1.0 if j.agachado else 1.5)
				if q.corpo is Bot:
					q.corpo.critico_agora = false
				var dano := v * (2.0 if cabeca else 1.0) * clampf(1.15 - de.distance_to(fim) * 0.006, 0.6, 1.0)
				atingir(q, dano, m, cabeca, de)
				pegou = true
			elif c.collider is Parede:
				c.collider.ferir(v)
			if not sem_corpo and i == 0 and fim.distance_squared_to(j.global_position) < 500.0 and g.mods.has("efeitos"):
				g.mods.efeitos.rajada("robo" if q else "metal", fim + c.normal * 0.04, c.normal, 1, fim.y - 1.5)
		if i < 2 and not sem_corpo:
			_traco(m.corpo.cano.global_position, fim, m.time)
	if pegou:
		m.acertos += 1
		conta.acertos += 1

func _traco(a: Vector3, b: Vector3, time: int) -> void:
	var d := a.distance_to(b)
	if d < 2.0:
		return
	var t: Dictionary = tracos[traco_i]
	traco_i = (traco_i + 1) % tracos.size()
	var dir := (b - a) / d
	t.comp = minf(6.0, d * 0.5)
	t.de = a + dir * t.comp * 0.5
	t.ate = b - dir * t.comp * 0.5
	t.t = 0.0
	t.dur = maxf(d / 260.0, 0.03)
	var no: MeshInstance3D = t.no
	no.material_override = _mat_traco(time)
	no.look_at_from_position(t.de, b, Vector3.UP if absf(dir.y) < 0.95 else Vector3.RIGHT)
	no.scale = Vector3(1, 1, t.comp)
	no.visible = true

var _mt := {}
func _mat_traco(time: int) -> StandardMaterial3D:
	if not _mt.has(time):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.albedo_color = (Color(0.55, 0.85, 1.0) if time == 0 else Color(1.0, 0.5, 0.3)) * 1.4
		_mt[time] = m
	return _mt[time]

# porta única do dano; devolve true quando o golpe derruba ou elimina
func atingir(m: RefCounted, v: float, autor: RefCounted, cabeca: bool, de: Vector3) -> bool:
	if fase != "combate" or not m.vivo or autor and autor.time == m.time and autor != m:
		return false
	if m.caido:
		m.caido_vida -= v
		if m.caido_vida <= 0.0:
			_eliminar(m, autor)
		return false
	if cabeca and m.capacete:
		v *= 0.6
		m.capacete = false
	if autor and autor != m:
		var util := minf(v, m.vida())
		autor.dano += util
		autor.dano_rodada += util
	if m.corpo is Player:
		if autor and m.time != autor.time:
			v *= [0.55, 0.8, 1.0][g.dificuldade]
		_autor_no_jogador = autor
		j.ferir(v, de)
		return j.vida <= 0.0
	m.corpo.levou(v, de)
	if m.corpo.health <= 0.0:
		_derrubar(m, autor)
		return true
	return false

var _autor_no_jogador: RefCounted
func _jogador_caiu() -> void:
	if eu and eu.vivo and not eu.caido and eu.corpo is Player:
		_derrubar(eu, _autor_no_jogador)
		_autor_no_jogador = null

func _derrubar(m: RefCounted, autor: RefCounted) -> void:
	if fase != "combate":
		if m.corpo is Player:
			_repor_jogador(false)
		return
	m.quem_derrubou = autor
	var tem_ajuda := false
	for q: RefCounted in membros_de(m.time):
		if q != m and q.de_pe():
			tem_ajuda = true
	m.caido = true
	if not tem_ajuda:
		_eliminar(m, autor)
		return
	m.caido_t = TEMPO_CAIDO
	m.caido_vida = VIDA_CAIDO
	m.levanta_t = 0.0
	if m.corpo is Bot:
		m.corpo.cair()
	else:
		g.hud.soltar_tudo()
		j.agachado = false
	_noticia(autor, m, "derrubou")

func _eliminar(m: RefCounted, autor: RefCounted) -> void:
	if not m.vivo:
		return
	var estava: bool = m.caido
	m.vivo = false
	m.caido = false
	m.morreu_na_rodada = true
	m.mortes += 1
	var dono: RefCounted = m.quem_derrubou if m.quem_derrubou else autor
	if dono and dono.time != m.time:
		dono.abates += 1
		dono.dinheiro = mini(dono.dinheiro + DINHEIRO.eliminacao, DINHEIRO.teto)
	if m.corpo is Bot:
		m.corpo.morrer(estava and m.corpo.health <= 0.0 and m.corpo.anim.assigned_animation == "morrer")
	else:
		g.hud.soltar_tudo()
		observar.call_deferred(null)
	_noticia(dono, m, "eliminou")
	_conferir()

func _conferir() -> void:
	if fase != "combate":
		return
	var vivos := [de_pe(0), de_pe(1)]
	for t in 2:
		if vivos[t] == 0:
			# sem ninguém de pé, quem está caído não tem mais quem levante
			for m: RefCounted in membros_de(t):
				if m.vivo:
					m.vivo = false
					m.caido = false
					m.morreu_na_rodada = true
					m.mortes += 1
					var dono: RefCounted = m.quem_derrubou
					if dono and dono.time != t:
						dono.abates += 1
						dono.dinheiro = mini(dono.dinheiro + DINHEIRO.eliminacao, DINHEIRO.teto)
					if m.corpo is Bot:
						m.corpo.morrer(true)
	if vivos[0] == 0 or vivos[1] == 0:
		_fim_rodada(0 if vivos[0] > 0 else 1, "time eliminado")

func _noticia(autor: RefCounted, m: RefCounted, verbo: String) -> void:
	if feed.size() >= 4:
		feed.pop_front()
	feed.append({de = autor.nome if autor else "Zona", para = m.nome, cor_de = (AZUL if autor.time == 0 else RUBRO) if autor else Color(1, 0.6, 0.2), cor_para = AZUL if m.time == 0 else RUBRO, verbo = verbo, t = 5.0, meu = autor == eu or m == eu})

# ---------- jogador ----------
func _jogador_atirou(_arma: String, _de: Vector3, _fim: Vector3) -> void:
	eu.tiros += 1
	barulho(eu, 45.0)

func _jogador_bateu(_p: Vector3, _n: Vector3, alvo: Object) -> void:
	if alvo is Parede:
		alvo.ferir(Dados.dano(j.arma))

func _explodiu(p: Vector3) -> void:
	for q in paredes:
		if q.de_pe() and q.global_position.distance_to(p) < 5.0:
			q.ferir(170.0 * (1.0 - q.global_position.distance_to(p) / 7.0))

func _input(e: InputEvent) -> void:
	if not ativo() or g.estado != "partida":
		return
	if e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_F:
			pedir_parede()
		elif e.physical_keycode == KEY_B and fase == "compra":
			tela.abrir_loja(not tela.loja_aberta())

func pedir_parede() -> void:
	if fase != "combate" or not eu.de_pe() or parede_espera > 0.0 or eu.corpo is Bot:
		return
	if eu.paredes <= 0:
		g.hud.avisar("Sem parede de energia")
		return
	if erguer_parede(eu, Basis(Vector3.UP, j.giro) * Vector3.FORWARD):
		parede_espera = 0.6
	else:
		g.hud.avisar("Sem espaço para a parede")

func erguer_parede(m: RefCounted, dir: Vector3) -> bool:
	if m.paredes <= 0:
		return false
	dir.y = 0.0
	dir = dir.normalized()
	var x := dir.cross(Vector3.UP)
	var livre: StaticBody3D = null
	for q in paredes:
		if not q.de_pe() and not q.visible:
			livre = q
			break
	if livre == null:
		return false
	for dist: float in [1.9, 1.4]:
		var p: Vector3 = m.corpo.global_position + dir * dist
		var c: Dictionary = g.chao(p, 1.2)
		if c.is_empty() or c.normal.y < 0.7 or absf(c.position.y - m.corpo.global_position.y) > 1.0:
			continue
		# apoia no lado mais baixo para não deixar fresta
		var y: float = c.position.y
		for s: float in [-0.95, 0.95]:
			var k: Dictionary = g.chao(c.position + x * s, 0.8)
			if not k.is_empty() and k.position.y > y - 0.6:
				y = minf(y, k.position.y)
		var onde := Vector3(c.position.x, y - 0.02, c.position.z)
		var giro := atan2(dir.x, dir.z)
		var f := BoxShape3D.new()
		f.size = Vector3(Parede.LARGURA, 1.4, 0.3)
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = f
		q.transform = Transform3D(Basis(Vector3.UP, giro), onde + Vector3.UP * 1.1)
		q.collision_mask = 6
		if not j.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty():
			continue
		m.paredes -= 1
		livre.erguer(onde, giro, m.time)
		livre.nos = malha.fechar(onde, x, Parede.LARGURA * 0.5)
		return true
	return false

# ---------- granada dos bots ----------
func jogar_granada(m: RefCounted, alvo: Vector3) -> bool:
	var de: Vector3 = m.corpo.global_position + Vector3.UP * 1.7
	for q: RefCounted in membros_de(m.time):
		if q.vivo and q.corpo.global_position.distance_to(alvo) < 6.5:
			return false
	var grav := float(ProjectSettings.get_setting("physics/3d/default_gravity"))
	var v := alvo - de
	var tempo := clampf(v.length() / 11.0, 0.8, 1.5)
	var vel := v / tempo + Vector3.UP * grav * 0.5 * tempo
	# saída livre: se bate logo no começo, desiste
	if not livre_entre(de, de + vel * 0.25 + Vector3.DOWN * grav * 0.03):
		return false
	var b := RigidBody3D.new()
	b.collision_layer = 0
	b.collision_mask = 1
	b.mass = 0.4
	b.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	b.continuous_cd = true
	var c := CollisionShape3D.new()
	var e := SphereShape3D.new()
	e.radius = 0.07
	c.shape = e
	b.add_child(c)
	var n := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 0.08
	s.height = 0.18
	s.radial_segments = 10
	s.rings = 5
	s.material = _mat_traco(m.time)
	n.mesh = s
	b.add_child(n)
	g.partida.add_child(b)
	b.global_position = de + v.normalized() * 0.5
	b.reset_physics_interpolation()
	b.linear_velocity = vel
	granadas.append({no = b, dono = m, t = tempo + 0.7})
	return true

func _estourar(e: Dictionary) -> void:
	var p: Vector3 = e.no.global_position
	e.no.queue_free()
	if not sem_corpo and g.mods.has("efeitos"):
		g.mods.efeitos._explosao(p)
	var a := estouros[0]
	estouros.push_back(estouros.pop_front())
	a.global_position = p
	a.play()
	_explodiu(p)
	for m: RefCounted in membros_de(1 - e.dono.time):
		if not m.vivo:
			continue
		var d := p.distance_to(peito(m))
		if d < 6.0 and livre_entre(p + Vector3.UP * 0.3, peito(m)):
			atingir(m, 120.0 * (1.0 - d / 7.0), e.dono, false, p)

# ---------- rodadas ----------
func _nova_rodada() -> void:
	rodada += 1
	fase = "compra"
	resta = TEMPO_COMPRA
	zona_t = 0.0
	zona_no.visible = false
	memoria = [{}, {}]
	recado = ""
	for q in paredes:
		q.guardar()
	for e: Dictionary in granadas:
		if is_instance_valid(e.no):
			e.no.queue_free()
	granadas.clear()
	for t in 2:
		barreiras[t].visible = true
		barreiras[t].global_position = base_de(t) + Vector3.UP * 1.5
		var l: Array = lugares[lado_de(t)]
		for i in 4:
			var m := membros[t * 4 + i]
			if m.morreu_na_rodada or rodada == 1:
				m.arma = "pistola"
				m.capacete = false
				m.paredes = 0
			m.paredes = maxi(m.paredes, 1)
			m.dano_rodada = 0.0
			if rodada == 1:
				m.dinheiro = DINHEIRO.inicio
			var v: Vector3 = base_de(1 - t) - l[i]
			if m.corpo is Player:
				_por_jogador(l[i], v)
			else:
				if m.morreu_na_rodada or rodada == 1:
					m.corpo.colete = 0.0
					m.corpo.kits = 0
					m.corpo.granadas = 0
				m.corpo.parado = true
				m.corpo.renascer(l[i], atan2(v.x, v.z))
				_comprar_bot(m)
			m.vivo = true
			m.caido = false
			m.morreu_na_rodada = false
			m.quem_derrubou = null
	if so_bots:
		observar(eu)
	else:
		observado = null
		camera.current = false
		j.camera.current = true
		g.hud.so_camadas = false
	_sortear_faixas()
	tela.nova_fase()
	if rodada == TROCA_LADO + 1:
		recado = "Troca de lado"

# cada time reparte as faixas; ninguém repete sempre a mesma
func _sortear_faixas() -> void:
	for t in 2:
		var o := [0, 1, 2, randi() % 3]
		o.shuffle()
		# metade das vezes o time vai junto
		if randf() < 0.4:
			o = [o[0], o[0], o[1], o[0]]
		for i in 4:
			faixa_da_rodada[membros[t * 4 + i]] = o[i]

func _por_jogador(p: Vector3, v: Vector3) -> void:
	var nova: bool = eu.morreu_na_rodada or rodada == 1
	j.collision_layer = 6
	j.collision_mask = 7
	j.set_physics_process(true)
	j.set_process(true)
	j.global_position = p + Vector3.UP * 0.1
	j.velocity = Vector3.ZERO
	j.giro = atan2(-v.x, -v.z)
	j.inclina = 0.0
	j.reset_physics_interpolation()
	if nova:
		j.colete = 0.0
		j.kits = 0
		j.granadas = 0
	_repor_jogador(true)
	for k: String in Dados.ARMAS:
		j.municao[k] = Dados.ARMAS[k].pente
		j.reservas[k] = Dados.ARMAS[k].reserva
	j.primaria = eu.arma
	j.equipar(eu.arma, true)

func _repor_jogador(cheio: bool) -> void:
	j.vida = 100.0 if cheio else maxf(j.vida, 35.0)
	j.ativo = true
	j.curando = 0.0
	j.agachado = false
	j.recuo = Vector2.ZERO
	if cheio:
		j.altura = 1.65

func _comprar_bot(m: RefCounted) -> void:
	var b: CharacterBody3D = m.corpo
	var gasta := func(v: int) -> bool:
		if m.dinheiro < v:
			return false
		m.dinheiro -= v
		return true
	var quer: Array = Bot.ESTILOS[m.chave].armas
	if m.arma == "pistola":
		for k: String in quer:
			# guarda para o colete quando a arma boa deixaria sem nada
			if m.dinheiro >= PRECOS[k] + (200 if k == quer[0] else 0):
				gasta.call(PRECOS[k])
				b.empunhar(k)
				break
	if b.colete < 50.0 and gasta.call(ITENS.colete.preco):
		b.colete = 100.0
	if not m.capacete and m.dinheiro >= 700 and gasta.call(ITENS.capacete.preco):
		m.capacete = true
	if b.kits < 2 and gasta.call(ITENS.kit.preco):
		b.kits += 1
	if b.granadas < 1 and randf() < 0.6 and gasta.call(ITENS.granada.preco):
		b.granadas += 1
	if m.paredes < 2 and m.dinheiro > 600 and gasta.call(ITENS.parede.preco):
		m.paredes += 1

func preco(o: String) -> int:
	return PRECOS[o] if PRECOS.has(o) else int(ITENS[o].preco)

# "" se dá para comprar; senão o motivo
func impede(o: String) -> String:
	if fase != "compra":
		return "só na compra"
	var cheio: bool = {"colete": j.colete >= 100.0, "capacete": eu.capacete, "kit": j.kits >= 3, "granada": j.granadas >= 2, "parede": eu.paredes >= 3}.get(o, eu.arma == o)
	if cheio:
		return "já tem" if PRECOS.has(o) or o in ["colete", "capacete"] else "no máximo"
	return "" if eu.dinheiro >= preco(o) else "falta dinheiro"

func comprar(o: String) -> bool:
	if impede(o) != "":
		return false
	eu.dinheiro -= preco(o)
	match o:
		"colete": j.colete = 100.0
		"capacete": eu.capacete = true
		"kit": j.kits += 1
		"granada": j.granadas += 1
		"parede": eu.paredes += 1
		_:
			eu.arma = o
			j.primaria = o
			j.equipar(o)
	if g.mods.has("audio"):
		g.mods.audio.toca("compra")
	return true

func _lutar() -> void:
	fase = "combate"
	resta = TEMPO_COMBATE
	recado = ""
	for b in barreiras:
		b.visible = false
	for m in membros:
		if m.corpo is Bot:
			m.corpo.parado = false
	g.hud.anunciar("Rodada %d" % rodada)
	g.onda_comecou.emit(rodada)
	tela.nova_fase()

func _fim_rodada(venceu: int, motivo: String) -> void:
	if fase != "combate":
		return
	fase = "fim_rodada"
	resta = TEMPO_FIM
	placar[venceu] += 1
	ultimo_vencedor = venceu
	recado = motivo
	historico.append({venceu = venceu, lado = lado_de(venceu), motivo = motivo, tempo = TEMPO_COMBATE - _sobrou})
	for t in 2:
		var ganho: int = DINHEIRO.vitoria
		if t == venceu:
			derrotas[t] = 0
		else:
			ganho = DINHEIRO.derrota + DINHEIRO.sequencia * mini(derrotas[t], 3)
			derrotas[t] += 1
		for m: RefCounted in membros_de(t):
			m.dinheiro = mini(m.dinheiro + ganho, DINHEIRO.teto)
	for m in membros:
		if m.corpo is Bot:
			m.corpo.parado = true
			m.corpo.alvo = null
			m.corpo.alvo_visivel = false
			m.corpo.trilha.clear()
	if g.mods.has("audio"):
		g.mods.audio.toca("coleta" if venceu == 0 else "ferido")
	tela.nova_fase()

func _fim_partida() -> void:
	fase = "fim"
	var venceu: bool = placar[0] > placar[1]
	var mvp: RefCounted = membros[0 if venceu else 4]
	for m: RefCounted in membros_de(0 if venceu else 1):
		if m.nota() > mvp.nota():
			mvp = m
	g.estado = "fim"
	j.ativo = false
	g.hud.soltar_tudo()
	g.hud.visible = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var mult: float = [1.0, 1.5, 2.0][g.dificuldade]
	var pontos: int = eu.abates * 100 + int(eu.dano * 0.5) + eu.resgates * 80 + placar[0] * 120
	var cred := int((pontos * 0.22 + (320 if venceu else 80) + (100 if mvp == eu else 0)) * mult)
	var xp := int((pontos * 0.35 + (150 if venceu else 50)) * mult)
	g.pontos = pontos
	Dados.d.creditos = int(Dados.d.creditos) + cred
	Dados.d.xp = int(Dados.d.xp) + xp
	Dados.d.abates = int(Dados.d.abates) + eu.abates
	Dados.d.criticos = int(Dados.d.criticos) + g.criticos
	Dados.d.partidas = int(Dados.d.partidas) + 1
	if venceu:
		Dados.d.vitorias = int(Dados.d.vitorias) + 1
	Dados.salvar()
	g.partida_acabou.emit(venceu, {pontos = pontos, abates = eu.abates, criticos = g.criticos, ondas = rodada, tempo = g.tempo, modo = g.modo, dificuldade = g.dificuldade, creditos = cred, xp = xp, placar = placar.duplicate(), mvp = mvp.nome})
	g._janela("Vitória" if venceu else "Derrota", [], [["Jogar de novo", g._repetir], ["Voltar ao lobby", g.ir_lobby]])
	tela.resultado(g.janela, mvp, cred, xp)

func linhas_pausa() -> Array:
	return [["Rodada", rodada], ["Placar", "%d a %d" % placar], ["Seu dinheiro", eu.dinheiro if eu else 0]]

# ---------- zona ----------
func fora_da_zona(p: Vector3, folga := 0.0) -> bool:
	return zona_t > 0.0 and Vector2(p.x - zona_c.x, p.z - zona_c.z).length() > maxf(zona_r - folga, 1.0)

func dentro_da_zona() -> Vector3:
	for i in 6:
		var p := zona_c + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * maxf(zona_r * 0.5, 2.0)
		var q: Vector3 = malha.pos[malha.perto(p)]
		if not fora_da_zona(q, 2.0):
			return q
	return malha.pos[malha.perto(zona_c)]

func _abrir_zona() -> void:
	zona_t = 0.001
	zona_c = malha.pos[malha.centros[randi() % malha.centros.size()]] if malha.pronta else (bases[0] + bases[1]) * 0.5
	zona_r0 = maxf(zona_c.distance_to(bases[0]), zona_c.distance_to(bases[1])) + 4.0
	zona_r = zona_r0
	zona_no.global_position = zona_c + Vector3.UP * 4.0
	zona_no.visible = not sem_corpo
	g.hud.anunciar("A zona está fechando")

var _zona_dano_t := 0.0
func _zona(dt: float) -> void:
	zona_t += dt
	var k := clampf(zona_t / (TEMPO_ZONA - 8.0), 0.0, 1.0)
	zona_r = lerpf(zona_r0, RAIO_FINAL, k)
	zona_no.scale = Vector3(zona_r, 1, zona_r)
	_zona_dano_t -= dt
	if _zona_dano_t > 0.0:
		return
	_zona_dano_t = 0.5
	var v := lerpf(2.0, 6.0, k)
	for m in membros:
		if m.vivo and fase == "combate" and fora_da_zona(m.corpo.global_position):
			machucar(m, v)

# dano que não passa pelo colete (zona)
func machucar(m: RefCounted, v: float) -> void:
	if m.caido:
		m.caido_vida -= v
		if m.caido_vida <= 0.0:
			_eliminar(m, null)
	elif m.corpo is Player:
		j.vida -= v
		j.sem_dano = 0.0
		j.tremor = maxf(j.tremor, 0.25)
		if j.vida <= 0.0:
			_autor_no_jogador = null
			j._morrer(0.0)
	else:
		m.corpo.health -= v
		if m.corpo.health <= 0.0:
			_derrubar(m, null)

# ---------- caídos ----------
func _caidos(dt: float) -> void:
	for m in membros:
		if not m.caido or not m.vivo:
			continue
		var ajuda := false
		for q: RefCounted in membros_de(m.time):
			if q == m or not q.de_pe() or q.corpo.global_position.distance_to(m.corpo.global_position) > 1.9:
				continue
			if q.corpo is Player and not j.atirando or q.corpo is Bot and q.corpo.acao == "socorro":
				ajuda = true
				if m.levanta_t + dt >= TEMPO_LEVANTAR:
					q.resgates += 1
				break
		if ajuda:
			m.levanta_t += dt
			if m.levanta_t >= TEMPO_LEVANTAR:
				m.caido = false
				m.levanta_t = 0.0
				m.quem_derrubou = null
				if m.corpo is Player:
					j.vida = 0.0
					_repor_jogador(false)
				else:
					m.corpo.levantar(35.0)
				continue
		else:
			m.levanta_t = maxf(m.levanta_t - dt * 2.0, 0.0)
			m.caido_t -= dt
			if m.caido_t <= 0.0:
				_eliminar(m, m.quem_derrubou)

# ---------- observador ----------
func observar(m: RefCounted) -> void:
	if not ativo() or fase == "fim" or eu.vivo and not so_bots and m == null:
		return
	if m == null:
		var l := membros_de(0)
		var i := l.find(observado)
		for k in range(1, 9):
			var q: RefCounted = l[(i + k) % 4]
			if q.corpo is Bot and (q.de_pe() or k > 4 and q.vivo):
				m = q
				break
	if m == null:
		return
	var troca := observado == null
	observado = m
	j.collision_layer = 0
	j.collision_mask = 0
	j.ativo = false
	j.set_physics_process(false)
	j.set_process(false)
	j.suporte.visible = false
	g.hud.soltar_tudo()
	g.hud.so_camadas = true
	camera.current = true
	if troca:
		_cam_alvo()
		camera.global_position = _cam_p
	tela.nova_fase()

var _cam_p := Vector3.ZERO
var _cam_t := 0.0
func _cam_alvo() -> void:
	var b: CharacterBody3D = observado.corpo
	var frente := Vector3(sin(b.olha), 0, cos(b.olha))
	var olho := b.global_position + Vector3.UP * 1.75
	_cam_p = olho - frente * 3.0 + frente.cross(Vector3.UP) * 0.55 + Vector3.UP * 0.35
	var c := b.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(olho, _cam_p, 1))
	if not c.is_empty():
		_cam_p = c.position + (olho - _cam_p).normalized() * 0.2

func _observar(dt: float) -> void:
	if observado == null or not camera.current:
		return
	if not observado.de_pe() and alguem_de_pe(0) and fase == "combate":
		observar(null)
	_cam_alvo()
	var b: CharacterBody3D = observado.corpo
	camera.global_position = camera.global_position.lerp(_cam_p, 1.0 - exp(-dt * 9.0))
	camera.look_at(b.global_position + Vector3.UP * 1.5 + Vector3(sin(b.olha), 0, cos(b.olha)) * 5.0)
	# radar e luzes seguem quem está sendo visto
	j.global_position = b.global_position
	j.giro = b.olha + PI

# ---------- laço ----------
var _sobrou := 0.0
func _physics_process(dt: float) -> void:
	if not ativo() or g.estado != "partida":
		return
	relogio += dt
	resta -= dt
	parede_espera -= dt
	match fase:
		"compra":
			if eu.corpo is Player:
				# barreira da base: ninguém sai antes da hora
				var v: Vector3 = j.global_position - base_de(0)
				var h := Vector2(v.x, v.z)
				if h.length() > RAIO_BASE - 0.5:
					h = h.limit_length(RAIO_BASE - 0.5)
					j.global_position.x = base_de(0).x + h.x
					j.global_position.z = base_de(0).z + h.y
			if resta <= 0.0 and malha.pronta:
				_lutar()
		"combate":
			_sobrou = resta
			if resta <= TEMPO_ZONA:
				if zona_t <= 0.0:
					_abrir_zona()
				_zona(dt)
			_caidos(dt)
			for i in range(granadas.size() - 1, -1, -1):
				granadas[i].t -= dt
				if granadas[i].t <= 0.0:
					_estourar(granadas.pop_at(i))
			if resta <= 0.0 and fase == "combate":
				_tempo_esgotado()
		"fim_rodada":
			if resta <= 0.0:
				if placar.max() >= PARA_VENCER:
					_fim_partida()
				else:
					_nova_rodada()
	if fase != "fim" and camera and camera.current:
		_observar(dt)
	for m in membros:
		if m.time == 1:
			m.corpo.set_meta("oculto", relogio - float(m.corpo.get_meta("visto", -9.0)) > 1.6)

func _tempo_esgotado() -> void:
	var soma := [0.0, 0.0]
	var dano := [0.0, 0.0]
	for m in membros:
		soma[m.time] += m.vida()
		dano[m.time] += m.dano_rodada
	var venceu := 0 if soma[0] > soma[1] else 1
	if is_equal_approx(soma[0], soma[1]):
		venceu = 0 if dano[0] >= dano[1] else 1
	_fim_rodada(venceu, "mais vida no fim: %d a %d" % [roundi(soma[0]), roundi(soma[1])])

func _process(dt: float) -> void:
	if not ativo():
		return
	for t: Dictionary in tracos:
		if t.t < 1.0:
			t.t += dt / t.dur
			t.no.global_position = t.de.lerp(t.ate, minf(t.t, 1.0))
			if t.t >= 1.0:
				t.no.visible = false
	for i in range(feed.size() - 1, -1, -1):
		feed[i].t -= dt
		if feed[i].t <= 0.0:
			feed.remove_at(i)

func testar(t: Node) -> void:
	await Teste.new().rodar(t, self)

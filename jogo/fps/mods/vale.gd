extends Node
# Vale: mapa ao ar livre. O pesado (relevo, malhas, sombra assada, rotas) já vem pronto de ferramentas/vale;
# aqui só se monta a cena e se escolhe o nível de detalhe. Ver docs/DESEMPENHO.md.
const DADOS := "res://fps/recursos/vale/mapa_1.res"
const MASCARA := "res://fps/recursos/vale/mascara_1.png"
const LEVES := "res://fps/recursos/vale/leves.res"
const PLANTAS := "res://fps/recursos/vale/plantas.res"
const EXPO := 4.8
# por qualidade: Leve, Médio, Alto
const MATO_ATE := [8.0, 17.0, 30.0]
const MATO_PARTE := [0.5, 0.65, 0.9]
const ARVORE_0 := [0.0, 9.0, 16.0]
const JOVEM_0 := [0.0, 7.0, 12.0]
const ARVORE_1 := [16.0, 34.0, 56.0]
const JOVEM_1 := [13.0, 32.0, 60.0]
const ARBUSTO := [9.0, 28.0, 50.0]
const DETALHE := [0.05, 0.07, 0.38]
const DETALHE_OBRA := [0.05, 0.18, 0.45] # construção perde batente e janela antes do resto
const VERSAO := [1, 1, 0]
const SOMBRA := [0.0, 22.0, 40.0]
const CLIMAS := {
	"tarde": {ceu = "res://fps/recursos/vale/ceu_tarde.png", sol = Color(1.0, 0.70, 0.43), forca = 3.3, ceu_forca = 1.15, tinta = Vector3(1.12, 0.98, 0.90), beira = Vector3(1.0, 0.62, 0.36), ambiente = 1.7, nevoa = Color(0.72, 0.66, 0.66), densa = 0.0022, espalha = 0.2, cor = 1.08, azimute = 49.7, sombra = 1.0},
	"manha": {ceu = "res://fps/recursos/vale/ceu_manha.png", sol = Color(0.86, 0.92, 1.0), forca = 1.0, ceu_forca = 1.9, tinta = Vector3(0.98, 1.0, 1.03), beira = Vector3(0.18, 0.2, 0.22), ambiente = 1.5, nevoa = Color(0.66, 0.72, 0.77), densa = 0.0095, espalha = 0.05, cor = 0.94, azimute = 42.4, sombra = 0.35},
}
const SOL := Vector3(-0.455, 0.485, 0.747)

var g: Node
var rota: Array[Vector3] = []
var grafo := AStar3D.new()
var bases := [Vector3(-46.5, 1.2, -3), Vector3(46.5, 1.2, -3)]
var clima := ""
var raiz: Node3D
var ambiente: Environment
var sol: DirectionalLight3D
var sonda: ReflectionProbe
var poeira: CPUParticles3D
var mats := {}
var grupos := {}
var pecas: Array[GeometryInstance3D] = []
var fixas: Array[GeometryInstance3D] = []
var internos: Array[GeometryInstance3D] = []
var versoes := {} # peça -> [completa, metade, um quarto]
var projeta := {} # peça -> cópia leve que só faz sombra
var tempo_montar := 0
var vez := 0

func _ready() -> void:
	Dados.modos["vale"] = {nome = "Vale (ondas)", texto = "Posto de pesquisa entre a encosta e o rio, ao ar livre. Três caminhos, construções abertas e mata.", inicio = bases[0], mira = Vector3(-34, 1.5, -1), mapa = "vale"}
	g.ajustes_mudaram.connect(_qualidade)

func nivel() -> int:
	return clampi(int(Dados.d.qualidade), 0, 2)

func montar() -> Node3D:
	var t0 := Time.get_ticks_msec()
	var d: Resource = load(DADOS)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--clima="):
			vez = int(a.get_slice("=", 1))
	if clima == "" or not Dados.extra("vale", "clima", "alternar") in CLIMAS:
		clima = ["tarde", "manha"][vez % 2]
		vez += 1
	raiz = Node3D.new()
	raiz.name = "Vale"
	pecas.clear()
	internos.clear()
	fixas.clear()
	grupos.clear()
	versoes.clear()
	projeta.clear()
	_materiais()
	_ar()
	for m: ArrayMesh in d.get_meta("terra"):
		fixas.append(_malha(m, mats.terreno))
	_malha(d.get_meta("serra"), mats.terreno).ignore_occlusion_culling = true
	_malha(d.get_meta("agua"), mats.agua)
	var leves: Array = load(LEVES).get_meta("malhas")
	var malhas: Array = d.get_meta("malhas")
	for i in malhas.size():
		var q: Dictionary = malhas[i]
		var nome: String = q.tag.get_slice("@", 0).get_slice("#", 0)
		var o := _malha(q.malha, mats[nome])
		if not leves[i].is_empty():
			versoes[o] = [q.malha] + leves[i]
		if "#dentro" in q.tag:
			internos.append(o)
		elif nome in ["obra", "kit", "pedra", "rocha", "mid_cargo_box", "cofre"]:
			pecas.append(o)
			if versoes.has(o):
				projeta[o] = _malha(leves[i][1], mats[nome])
				projeta[o].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_plantas(d)
	_colisao(d)
	_rotas(d)
	_poeira()
	_qualidade()
	tempo_montar = Time.get_ticks_msec() - t0
	return raiz

func _malha(m: Mesh, mat: Material) -> MeshInstance3D:
	var o := MeshInstance3D.new()
	o.mesh = m
	o.material_override = mat
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	raiz.add_child(o)
	return o

func _sombreador(arq: String, q := -1) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	var s: Shader = load(arq)
	if q >= 0 and q != 2:
		var v := Shader.new()
		v.code = s.code.replace("#define NIVEL 2", "#define NIVEL %d" % q)
		s = v
	m.shader = s
	return m

func _folha(q: int) -> ShaderMaterial:
	var m := _sombreador("res://fps/mods/vale/folha.gdshader", q)
	m.set_shader_parameter("cor", load("res://fps/recursos/vale/folha_cor.png"))
	m.set_shader_parameter("nor", load("res://fps/recursos/vale/folha_nor.jpg"))
	return m

func _materiais() -> void:
	mats.clear()
	var q := nivel()
	mats.nivel = q
	var t := _sombreador("res://fps/mods/vale/terreno.gdshader", q)
	t.set_shader_parameter("cor", load("res://fps/recursos/vale/terreno_cor.jpg"))
	t.set_shader_parameter("nor", load("res://fps/recursos/vale/terreno_nor.jpg"))
	t.set_shader_parameter("mascara", load(MASCARA))
	mats.terreno = t
	mats.rocha = t
	var o := _sombreador("res://fps/mods/vale/obra.gdshader")
	o.set_shader_parameter("cor", load("res://fps/recursos/vale/obra_cor.jpg"))
	o.set_shader_parameter("nor", load("res://fps/recursos/vale/obra_nor.jpg"))
	o.set_shader_parameter("lampada", 3.2 / EXPO)
	mats.obra = o
	mats.kit = _peca(load("res://fps/recursos/vale/kit_cor.jpg"), load("res://fps/recursos/vale/kit_nor.jpg"), load("res://fps/recursos/vale/kit_orm.jpg"), 1.0)
	mats.pedra = _peca(load("res://fps/recursos/vale/pedra_cor.jpg"), load("res://fps/recursos/vale/pedra_nor.jpg"), load("res://fps/recursos/vale/pedra_orm.jpg"), 0.0)
	var sp := Shader.new()
	sp.code = mats.pedra.shader.code.replace("//PEDRA", "#define PEDRA")
	mats.pedra.shader = sp
	mats.pedra.set_shader_parameter("chao", load("res://fps/recursos/vale/terreno_cor.jpg"))
	mats.cofre = _peca(load("res://fps/recursos/vale/cofre_cor.jpg"), load("res://fps/recursos/vale/cofre_nor.jpg"), load("res://fps/recursos/vale/cofre_orm.jpg"), 0.25)
	for k: String in ["res://level/geometry/models/mid_cargo_box.tres"]:
		var b: BaseMaterial3D = load(k)
		mats[k.get_file().get_basename()] = _peca(b.albedo_texture, b.normal_texture, b.roughness_texture if b is StandardMaterial3D else b.orm_texture, 0.25)
	var a := _sombreador("res://fps/mods/vale/agua.gdshader")
	a.set_shader_parameter("onda", load("res://fps/recursos/vale/onda.png"))
	mats.agua = a
	mats.tela = _sombreador("res://fps/mods/vale/tela.gdshader")
	mats.luz = _sombreador("res://fps/mods/vale/luz.gdshader")
	mats.luz.set_shader_parameter("forca", 3.0 / EXPO)
	var v := StandardMaterial3D.new()
	v.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	v.albedo_color = Color(0.10, 0.14, 0.15, 0.42)
	v.roughness = 0.06
	v.metallic_specular = 0.8
	mats.vidro = v
	for k: String in ["mato", "arbusto", "arvore0", "arvore1", "jovem0", "jovem1"]:
		mats[k] = _folha(q)
	mats.sombra = _folha(0)
	mats.mato.set_shader_parameter("encolhe", 1.0)
	mats.arbusto.set_shader_parameter("encolhe", 1.0)
	var l := _sombreador("res://fps/mods/vale/longe.gdshader")
	l.set_shader_parameter("cor", load("res://fps/recursos/vale/longe_cor.png"))
	l.set_shader_parameter("nor", load("res://fps/recursos/vale/longe_nor.jpg"))
	mats.longe = l

func _peca(cor: Texture2D, nor: Texture2D, orm: Texture2D, metal: float) -> ShaderMaterial:
	var m := _sombreador("res://fps/mods/vale/peca.gdshader")
	m.set_shader_parameter("cor", cor)
	m.set_shader_parameter("nor", nor)
	m.set_shader_parameter("orm", orm)
	m.set_shader_parameter("metal", metal)
	return m

func _ar() -> void:
	var c: Dictionary = CLIMAS[clima]
	var s := _sombreador("res://fps/mods/vale/ceu.gdshader")
	s.set_shader_parameter("foto", load(c.ceu))
	s.set_shader_parameter("forca", c.ceu_forca / EXPO)
	s.set_shader_parameter("tinta", c.tinta)
	s.set_shader_parameter("beira", c.beira)
	s.set_shader_parameter("sol", SOL)
	# gira a foto para o sol dela cair onde está a luz
	var az := atan2(SOL.x, -SOL.z) / TAU + 0.5
	s.set_shader_parameter("giro", (c.azimute / 360.0 + 0.5) - az)
	var ceu := Sky.new()
	ceu.sky_material = s
	ceu.radiance_size = Sky.RADIANCE_SIZE_128
	ceu.process_mode = Sky.PROCESS_MODE_QUALITY
	var e := Environment.new()
	e.background_mode = Environment.BG_SKY
	e.sky = ceu
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = c.ambiente
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = EXPO
	e.tonemap_agx_contrast = 1.35
	e.fog_enabled = true
	e.fog_light_color = c.nevoa
	e.fog_light_energy = 0.62 / EXPO
	e.fog_density = c.densa
	e.fog_sun_scatter = c.espalha
	e.fog_aerial_perspective = 0.35
	e.fog_sky_affect = 0.12
	e.glow_intensity = 0.4
	e.glow_bloom = 0.02
	e.glow_hdr_threshold = 1.0
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.06
	e.adjustment_saturation = c.cor
	ambiente = e
	var w := WorldEnvironment.new()
	w.environment = e
	raiz.add_child(w)
	sol = DirectionalLight3D.new()
	sol.light_color = c.sol
	sol.light_energy = c.forca / EXPO
	sol.light_angular_distance = 0.5
	sol.shadow_blur = 1.2
	sol.shadow_bias = 0.05
	sol.shadow_normal_bias = 1.4
	sol.shadow_opacity = 0.95 if clima == "tarde" else 0.55
	sol.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	sol.basis = Basis.looking_at(-SOL)
	raiz.add_child(sol)
	sonda = ReflectionProbe.new()
	sonda.position = Vector3(0, 3.0, 33)
	sonda.size = Vector3(190, 40, 46)
	sonda.origin_offset = Vector3(0, -2.0, 0)
	sonda.box_projection = false
	sonda.interior = false
	sonda.enable_shadows = false
	sonda.max_distance = 190
	sonda.ambient_mode = ReflectionProbe.AMBIENT_DISABLED
	sonda.update_mode = ReflectionProbe.UPDATE_ONCE
	raiz.add_child(sonda)

func _plantas(d: Resource) -> void:
	var p: Resource = load(PLANTAS)
	var quadro := QuadMesh.new()
	quadro.size = Vector2(1, 1)
	for b: Dictionary in d.get_meta("mm"):
		var longe: bool = b.tipo == "longe"
		var m := MultiMesh.new()
		m.transform_format = MultiMesh.TRANSFORM_3D
		m.use_colors = true
		m.use_custom_data = longe
		m.mesh = quadro if longe else p.get_meta(b.malha)
		m.instance_count = b.dados.size() / (20 if longe else 16)
		m.buffer = b.dados
		var o := MultiMeshInstance3D.new()
		o.multimesh = m
		o.material_override = mats[b.tipo]
		o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if longe:
			o.custom_aabb = AABB(Vector3(-500, -10, -400), Vector3(1000, 160, 800))
		raiz.add_child(o)
		if not grupos.has(b.tipo):
			grupos[b.tipo] = []
		grupos[b.tipo].append(o)
		# a sombra de perto usa a árvore simples: mesma silhueta por um quarto do preço
		if b.tipo in ["arvore1", "jovem1"]:
			var s := MultiMeshInstance3D.new()
			s.multimesh = m
			s.material_override = mats.sombra
			s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			raiz.add_child(s)
			if not grupos.has("sombra"):
				grupos.sombra = []
			grupos.sombra.append(s)

func _forma(corpo: StaticBody3D, f: Shape3D, t: Transform3D) -> void:
	var dono := corpo.create_shape_owner(corpo)
	corpo.shape_owner_set_transform(dono, t)
	corpo.shape_owner_add_shape(dono, f)

func _colisao(d: Resource) -> void:
	var c := StaticBody3D.new()
	c.name = "Chao"
	raiz.add_child(c)
	var hm := HeightMapShape3D.new()
	hm.map_width = d.get_meta("nx")
	hm.map_depth = d.get_meta("nz")
	hm.map_data = d.get_meta("alturas")
	_forma(c, hm, Transform3D.IDENTITY)
	var obra := StaticBody3D.new()
	raiz.add_child(obra)
	var v: PackedFloat32Array = d.get_meta("caixas")
	for i in range(0, v.size(), 15):
		var s := BoxShape3D.new()
		s.size = Vector3(v[i + 3], v[i + 4], v[i + 5]) * 2.0
		_forma(obra, s, _pose(v, i))
	var p: PackedVector3Array = d.get_meta("cascos")
	var ini := 0
	for n: int in d.get_meta("cascos_n"):
		var s := ConvexPolygonShape3D.new()
		s.points = p.slice(ini, ini + n)
		ini += n
		_forma(obra, s, Transform3D.IDENTITY)
	var t: PackedFloat32Array = d.get_meta("troncos")
	for i in range(0, t.size(), 4):
		var s := CylinderShape3D.new()
		s.radius = t[i + 3]
		s.height = 6.0
		_forma(obra, s, Transform3D(Basis(), Vector3(t[i], t[i + 1] + 2.6, t[i + 2])))
	# cerca invisível: barra só o jogador (o tiro passa)
	var lim := StaticBody3D.new()
	lim.collision_layer = 4
	raiz.add_child(lim)
	for a: Array in [[Vector3(56.5, 10, 0), Vector3(1, 60, 90)], [Vector3(-56.5, 10, 0), Vector3(1, 60, 90)], [Vector3(0, 10, -40.5), Vector3(114, 60, 1)], [Vector3(0, 10, 38.5), Vector3(114, 60, 1)]]:
		var s := BoxShape3D.new()
		s.size = a[1]
		_forma(lim, s, Transform3D(Basis(), a[0]))
	# quem está atrás de construção, contêiner ou morro não é desenhado
	var oc: PackedFloat32Array = d.get_meta("oclusores")
	for i in range(0, oc.size(), 15):
		var b := BoxOccluder3D.new()
		b.size = Vector3(oc[i + 3], oc[i + 4], oc[i + 5]) * 2.0
		_oclusor(b, _pose(oc, i))
	var alt: PackedFloat32Array = d.get_meta("alturas")
	var nx: int = d.get_meta("nx")
	var nz: int = d.get_meta("nz")
	var pts := PackedVector3Array()
	var ind := PackedInt32Array()
	var lx := (nx - 1) / 8
	var lz := (nz - 1) / 8
	for z in lz + 1:
		for x in lx + 1:
			var m := 99.0
			for k in range(-6, 7, 3):
				for j in range(-6, 7, 3):
					m = minf(m, alt[clampi(z * 8 + k, 0, nz - 1) * nx + clampi(x * 8 + j, 0, nx - 1)])
			pts.append(Vector3(x * 8 - nx / 2, m - 0.4, z * 8 - nz / 2))
			if x < lx and z < lz:
				var q := z * (lx + 1) + x
				ind.append_array([q, q + 1, q + lx + 2, q, q + lx + 2, q + lx + 1])
	var morro := ArrayOccluder3D.new()
	morro.set_arrays(pts, ind)
	_oclusor(morro, Transform3D.IDENTITY)

func _pose(v: PackedFloat32Array, i: int) -> Transform3D:
	return Transform3D(Basis(Vector3(v[i + 6], v[i + 9], v[i + 12]), Vector3(v[i + 7], v[i + 10], v[i + 13]), Vector3(v[i + 8], v[i + 11], v[i + 14])), Vector3(v[i], v[i + 1], v[i + 2]))

func _oclusor(o: Occluder3D, t: Transform3D) -> void:
	var n := OccluderInstance3D.new()
	n.occluder = o
	n.transform = t
	raiz.add_child(n)

func _rotas(d: Resource) -> void:
	rota.clear()
	grafo = AStar3D.new()
	var p: PackedVector3Array = d.get_meta("pontos")
	for i in p.size():
		rota.append(p[i])
		grafo.add_point(i, p[i])
	var l: PackedInt32Array = d.get_meta("ligas")
	for i in range(0, l.size(), 2):
		grafo.connect_points(l[i], l[i + 1])
	var b: Array = d.get_meta("bases")
	bases = [Vector3(b[0][0], b[0][1], b[0][2]), Vector3(b[1][0], b[1][1], b[1][2])]

# pólen no ar em volta de quem joga
func _poeira() -> void:
	var gr := Gradient.new()
	gr.set_color(0, Color(1, 1, 1, 1))
	gr.set_color(1, Color(1, 1, 1, 0))
	var tx := GradientTexture2D.new()
	tx.gradient = gr
	tx.width = 16
	tx.height = 16
	tx.fill = GradientTexture2D.FILL_RADIAL
	tx.fill_from = Vector2(0.5, 0.5)
	tx.fill_to = Vector2(0.5, 0.0)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.albedo_texture = tx
	m.albedo_color = Color(0.36, 0.29, 0.2, 0.6)
	var q := QuadMesh.new()
	q.size = Vector2(0.03, 0.03)
	q.material = m
	poeira = CPUParticles3D.new()
	poeira.mesh = q
	poeira.amount = 28
	poeira.lifetime = 7.0
	poeira.preprocess = 7.0
	poeira.local_coords = false
	poeira.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	poeira.emission_box_extents = Vector3(6, 2, 6)
	poeira.gravity = Vector3(0.03, -0.01, 0.02)
	poeira.spread = 180.0
	poeira.initial_velocity_min = 0.05
	poeira.initial_velocity_max = 0.22
	raiz.add_child(poeira)

func _process(_dt: float) -> void:
	if is_instance_valid(poeira) and poeira.visible and g.jogador:
		poeira.position = g.jogador.global_position + Vector3.UP * 1.6 - g.jogador.camera.global_basis.z * 5.0

func _qualidade() -> void:
	if not is_instance_valid(raiz):
		return
	var q := nivel()
	if mats.nivel != q:
		_trocar_nivel(q)
	ambiente.glow_enabled = q > 0
	sol.shadow_enabled = q > 0
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if q == 2 else DirectionalLight3D.SHADOW_ORTHOGONAL
	sol.directional_shadow_split_1 = 0.28
	sol.directional_shadow_max_distance = maxf(SOMBRA[q], 10.0)
	sol.directional_shadow_fade_start = 0.85
	if q > 0:
		RenderingServer.directional_shadow_atlas_set_size(2048 if q == 1 else 3072, true)
	sonda.visible = q > 0
	poeira.visible = q > 0
	poeira.emitting = q > 0
	var som: float = CLIMAS[clima].sombra
	mats.terreno.set_shader_parameter("sombra", som)
	mats.terreno.set_shader_parameter("sombra_perto", 1.0 if q == 0 else 0.0)
	mats.terreno.set_shader_parameter("sombra_longe", SOMBRA[q])
	for o in pecas:
		var grande: bool = o.material_override in [mats.obra, mats.cofre, mats.pedra]
		if projeta.has(o):
			projeta[o].visible = q == 2 or (q == 1 and grande)
		elif o.material_override == mats.obra:
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if q > 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for o: MeshInstance3D in versoes:
		o.mesh = versoes[o][VERSAO[q]]
	for o: GeometryInstance3D in pecas + fixas + internos + projeta.values():
		o.lod_bias = DETALHE_OBRA[q] if o.material_override == mats.obra else DETALHE[q]
	for o in internos:
		o.visibility_range_end = [9.0, 22.0, 32.0][q]
	_faixa("mato", 0.0, MATO_ATE[q], 7.0, 21.0)
	for o: MultiMeshInstance3D in grupos.get("mato", []):
		o.multimesh.visible_instance_count = int(o.multimesh.instance_count * MATO_PARTE[q])
	_faixa("arbusto", 0.0, ARBUSTO[q], 6.0, 60.0)
	_faixa("arvore0", 0.0, ARVORE_0[q], 3.0, 24.0)
	_faixa("arvore1", ARVORE_0[q], ARVORE_1[q], 3.0, 33.0)
	_faixa("jovem0", 0.0, JOVEM_0[q], 3.0, 24.0)
	_faixa("jovem1", JOVEM_0[q], JOVEM_1[q], 3.0, 33.0)
	mats.longe.set_shader_parameter("de", ARVORE_1[q])
	mats.longe.set_shader_parameter("faixa", 3.0)
	for k: String in ["arvore0", "jovem0"]:
		for o: GeometryInstance3D in grupos.get(k, []):
			o.visible = q > 0
	_faixa("sombra", 0.0, SOMBRA[q] * 0.62, 2.0, 24.0)
	for o: GeometryInstance3D in grupos.get("sombra", []):
		o.visible = q > 0

func _faixa(tipo: String, de: float, ate: float, borda: float, raio: float) -> void:
	mats[tipo].set_shader_parameter("de", de)
	mats[tipo].set_shader_parameter("ate", ate)
	mats[tipo].set_shader_parameter("faixa", borda)
	for o: GeometryInstance3D in grupos.get(tipo, []):
		var r := minf(raio, o.get_aabb().size.length() * 0.5 + 0.5) # do centro do grupo à planta mais longe
		o.visibility_range_begin = maxf(de - borda - r, 0.0)
		o.visibility_range_end = ate + r

func _trocar_nivel(q: int) -> void:
	var antigos := mats.duplicate()
	_materiais()
	for o: GeometryInstance3D in raiz.find_children("*", "GeometryInstance3D", true, false):
		for k: String in antigos:
			if k != "nivel" and o.material_override == antigos[k]:
				o.material_override = mats[k]
				break

# --- teste ---
const VISTAS := [[-46.5, -3, -30, -1], [-30, -23, -8, -27], [0, -27, 12, -8], [-14, 3, 14, 5], [8.5, 13, -20, 26], [-20, 25.5, 40, 29], [24, 1, 0, -4], [40, 12, 10, 24], [-20, 1.5, -26.8, 5.6], [0, -4.4, 6, 1], [14.6, -8.4, 24, -8.4]]

func _por(j: Player, p: Vector3, alvo: Vector3) -> void:
	var c: Dictionary = g.chao(p, 3.0)
	j.global_position = (c.position if not c.is_empty() else p) + Vector3.UP * 0.05
	j.velocity = Vector3.ZERO
	j.reset_physics_interpolation()
	var v := alvo - j.global_position
	j.giro = atan2(-v.x, -v.z)
	j.inclina = 0.0

func _andar(t: Node, de: int, para: int) -> bool:
	var j: Player = g.jogador
	_por(j, rota[de], rota[para])
	await t.quadros(3)
	for i in 60 * 9:
		var v := rota[para] - j.global_position
		v.y = 0.0
		if v.length() < 1.0:
			j.mover = Vector2.ZERO
			return true
		j.giro = atan2(-v.x, -v.z)
		j.mover = Vector2(0, -1)
		await t.quadros(1)
	j.mover = Vector2.ZERO
	print("DIAG parou em ", j.global_position, " indo para ", rota[para])
	return false

func _desenho(t: Node) -> Vector2:
	RenderingServer.render_loop_enabled = true
	await t.quadros(3)
	await RenderingServer.frame_post_draw
	var r := Vector2(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	RenderingServer.render_loop_enabled = false
	return r

func testar(t) -> void:
	var antes := int(Dados.d.qualidade)
	Dados.d.qualidade = 2
	var j: Player = await t.partida("vale")
	g.pausa_onda = 9999.0
	if "--so-fotos" in OS.get_cmdline_user_args():
		await _orcamento(t, j)
		return
	print("DIAG montar ", tempo_montar, " ms, rota ", rota.size(), ", clima ", clima)
	t.confere("mapa em uso", g.mapa == self and is_instance_valid(raiz) and raiz.is_inside_tree())
	t.confere("jogador no chao", j.is_on_floor() and j.global_position.distance_to(bases[0]) < 4.0)
	t.confere("monta em ate 6 s", tempo_montar < 6000)
	# plantas e pontos assentados
	var d: Resource = load(DADOS)
	var voa := 0
	var tot := 0
	var trilha := 0
	for b: Dictionary in d.get_meta("mm"):
		if b.tipo in ["mato", "arbusto", "arvore0", "jovem0"]:
			for i in range(0, b.dados.size(), 16 * (23 if b.tipo == "mato" else 1)):
				var p := Vector3(b.dados[i + 3], b.dados[i + 7], b.dados[i + 11])
				if absf(p.x) > 55.0 or absf(p.z) > 39.0:
					continue
				var c: Dictionary = g.chao(p, 0.6)
				tot += 1
				if c.is_empty() or c.position.y < p.y - 0.3:
					voa += 1
	t.confere("nada flutua (%d de %d)" % [voa, tot], voa == 0)
	var ruins := 0
	for p in rota:
		var c: Dictionary = g.chao(p, 0.8)
		if c.is_empty() or absf(c.position.y - p.y) > 0.25 or not g.livre(p, 0.4):
			ruins += 1
	t.confere("pontos da rota no chao e livres (%d ruins de %d)" % [ruins, rota.size()], ruins <= rota.size() / 50)
	var a := grafo.get_closest_point(bases[0])
	var b1 := grafo.get_closest_point(bases[1])
	var ids := grafo.get_id_path(a, b1)
	t.confere("bases ligadas", ids.size() > 4)
	var vias := 0
	for via in 3:
		var c := grafo.get_id_path(a, b1)
		if c.size() == 0:
			break
		vias += 1
		for q in c:
			if rota[q].distance_to(bases[0]) > 12.0 and rota[q].distance_to(bases[1]) > 12.0:
				grafo.set_point_disabled(q, true)
	for q in grafo.get_point_ids():
		grafo.set_point_disabled(q, false)
	t.confere("caminhos separados entre as bases: %d" % vias, vias >= 2)
	var ok := 0
	for k in 8:
		var de := int(k * (rota.size() - 1) / 8.0)
		var viz := grafo.get_point_connections(de)
		if await _andar(t, de, viz[k % viz.size()]):
			ok += 1
	t.confere("andou em %d de 8 trechos" % ok, ok >= 8)
	var saiu := false
	for v: Array in [[-50.0, 4.0, -90.0, 4.0], [50, 4, 90, 4], [0, 30.5, 0, 90], [30, -30, 30, -90]]:
		_por(j, Vector3(v[0], 6, v[1]), Vector3(v[2], 6, v[3]))
		j.mover = Vector2(0, -1)
		for i in 5:
			if j.is_on_floor():
				j.velocity.y = 6.0
			await t.seg(1.0)
		j.mover = Vector2.ZERO
		if absf(j.global_position.x) > 57.0 or j.global_position.z > 39.0 or j.global_position.z < -41.0 or j.global_position.y < -8.0:
			saiu = true
			print("DIAG saiu ", j.global_position)
	t.confere("nao sai do mapa nem cai", not saiu)
	var r: Node3D = g.nascer(rota[grafo.get_closest_point(Vector3(-32, 1, -1))], "robo")
	_por(j, rota[grafo.get_closest_point(Vector3(-10, 1, 3))], Vector3(-32, 1, -1))
	j.vida = 100.0
	var p0 := r.global_position
	for i in 24:
		await t.seg(0.5)
		j.vida = 100.0
		if r.global_position.distance_to(p0) > 2.0:
			break
	print("DIAG robo de ", p0, " a ", r.global_position)
	t.confere("robo anda no vale", not r.dead and r.global_position.y > -6.0 and (r.global_position.distance_to(p0) > 2.0))
	r.ferir(99999.0)
	if t.fotos:
		await _orcamento(t, j)
	for k in 2:
		g.ir_lobby()
		await t.quadros(4)
		var nos := get_tree().get_node_count()
		var obj := Performance.get_monitor(Performance.OBJECT_COUNT)
		await t.partida("vale")
		g.pausa_onda = 9999.0
		g.ir_lobby()
		await t.quadros(4)
		if k == 1:
			t.confere("desmonta sem vazar (nos %d->%d, objetos %d->%d)" % [nos, get_tree().get_node_count(), obj, Performance.get_monitor(Performance.OBJECT_COUNT)], get_tree().get_node_count() <= nos + 3 and Performance.get_monitor(Performance.OBJECT_COUNT) <= obj + 200)
	Dados.d.qualidade = antes
	g.aplicar_ajustes()

func _orcamento(t: Node, j: Player) -> void:
	const TETO := [Vector2(120000, 90), Vector2(250000, 160), Vector2(500000, 260)]
	g.hud.visible = false
	var fotos := PackedFloat64Array()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--vistas="):
			fotos = a.get_slice("=", 1).split_floats(",")
	if "--tecnicas" in OS.get_cmdline_user_args():
		await _tecnicas(t, j)
		return
	if "--partes" in OS.get_cmdline_user_args():
		await _partes(t, j)
		return
	for q in 3:
		if "--sem-medir" in OS.get_cmdline_user_args():
			break
		Dados.d.qualidade = q
		g.aplicar_ajustes()
		var pior := Vector2.ZERO
		var linha := ""
		for v: Array in VISTAS.slice(0, 8):
			_por(j, rota[grafo.get_closest_point(Vector3(v[0], 0, v[1]))], Vector3(v[2], 1.5, v[3]))
			await t.quadros(4)
			var m := await _desenho(t)
			linha += " %dk/%d" % [m.x / 1000, m.y]
			pior = pior.max(m)
		print("DIAG qualidade ", q, linha)
		t.confere("orcamento %d: %d mil triangulos, %d desenhos" % [q, pior.x / 1000, pior.y], pior.x <= TETO[q].x and pior.y <= TETO[q].y)
	Dados.d.qualidade = 2
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--nivel="):
			Dados.d.qualidade = int(a.get_slice("=", 1))
	g.aplicar_ajustes()
	if fotos.is_empty():
		fotos = PackedFloat64Array([0, 2, 5, 3])
	for i in fotos:
		var v: Array = VISTAS[int(i)]
		_por(j, rota[grafo.get_closest_point(Vector3(v[0], 0, v[1]))], Vector3(v[2], 1.5, v[3]))
		await t.quadros(6)
		await t.foto("vista%d" % int(i))
	g.hud.visible = true

# quanto cada grupo custa na pior vista
func _partes(t: Node, j: Player) -> void:
	for q in 3:
		Dados.d.qualidade = q
		g.aplicar_ajustes()
		var v: Array = VISTAS[1]
		_por(j, rota[grafo.get_closest_point(Vector3(v[0], 0, v[1]))], Vector3(v[2], 1.5, v[3]))
		await t.quadros(4)
		var tudo := await _desenho(t)
		print("DIAG q%d total %dk/%d" % [q, tudo.x / 1000, tudo.y])
		var gr := {"arma": [j.camera]}
		for o: GeometryInstance3D in raiz.find_children("*", "GeometryInstance3D", true, false):
			for k: String in mats:
				if k != "nivel" and o.material_override == mats[k]:
					var n := k + ("#" if o in internos else "")
					if not gr.has(n):
						gr[n] = []
					gr[n].append(o)
		for k: String in gr:
			if k == "arma":
				j.camera.cull_mask = 1
			for o: Node3D in gr[k]:
				if k != "arma":
					o.visible = false
			var m := tudo - await _desenho(t)
			print("DIAG   %s %dk/%d (de %d)" % [k, m.x / 1000, m.y, gr[k].size()])
			for o: Node3D in gr[k]:
				o.visible = true
			j.camera.cull_mask = 0xFFFFF

# antes e depois de cada técnica, na mesma vista, no Alto
func _tecnicas(t: Node, j: Player) -> void:
	_por(j, rota[grafo.get_closest_point(Vector3(-30, 0, -23))], Vector3(-8, 1.5, -27))
	await t.quadros(4)
	var base := await _desenho(t)
	print("DIAG tudo ligado %dk/%d" % [base.x / 1000, base.y])
	var casos := {
		"sem oclusao": func() -> void: get_viewport().use_occlusion_culling = false,
		"sem LOD de malha": func() -> void:
			for o: GeometryInstance3D in pecas + fixas:
				o.lod_bias = 100.0,
		"arvores sempre completas": func() -> void:
			for k: String in ["arvore0", "jovem0"]:
				_faixa(k, 0.0, 400.0, 3.0, 24.0),
		"mato sem limite de distancia": func() -> void: _faixa("mato", 0.0, 200.0, 7.0, 21.0),
		"sombra com a arvore completa": func() -> void:
			for k: String in ["arvore0", "jovem0"]:
				for o: GeometryInstance3D in grupos[k]:
					o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON,
		"uma chamada por planta": func() -> void: pass,
	}
	for k: String in casos:
		casos[k].call()
		var m := await _desenho(t)
		if k == "uma chamada por planta":
			var n := 0
			for q: String in grupos:
				for o: MultiMeshInstance3D in grupos[q]:
					n += o.multimesh.instance_count
			print("DIAG plantas em MultiMesh: %d, em %d nos" % [n, grupos.values().map(func(x: Array) -> int: return x.size()).reduce(func(a: int, b: int) -> int: return a + b)])
		else:
			print("DIAG %s %dk/%d" % [k, m.x / 1000, m.y])
		get_viewport().use_occlusion_culling = true
		for o: GeometryInstance3D in grupos["arvore0"] + grupos["jovem0"]:
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_qualidade()

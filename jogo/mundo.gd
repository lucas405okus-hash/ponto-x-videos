class_name Mundo extends Node3D
# Monta pista e garagem com as peças do Blender, em lotes por trecho (MultiMesh)
const AMB := {
 "garagem":{"lampc":Vector3(.62,.67,.75),"topo":Color(.02,.02,.02),"horiz":Color(.03,.03,.03),"sol":Color(.9,.95,1),"solf":.5,"dir":Vector3(.3,1,-.25),"nev":Color(.01,.01,.012),"nevf":.0,"hdr":"oficina","amb":.75,"lx":1.7,"ls":10.0,"lh":3.62,"molhado":.5,"dia":0.0,"astro":Vector3(0,1,0),"exp":1.25},
 "canavial":{"nome":"Estrada do Canavial","lugar":"Km 42, depois da usina","lampc":Vector3(1.5,1.32,1.05),"topo":Color(.07,.10,.19),"horiz":Color(.17,.19,.27),"sol":Color(.58,.70,1),"solf":.62,"dir":Vector3(-.35,.8,.5),"nev":Color(.13,.15,.2),"nevf":.0048,"hdr":"campo","amb":.95,"lx":10.4,"ls":201.0,"lh":5.4,"molhado":.3,"dia":0.0,"astro":Vector3(-.35,.5,1),"exp":1.6,"rural":true,"tomt":Color(.80,.72,.64),"tomg":Color(.60,.62,.42)},
 "pedreira":{"nome":"Estrada da Pedreira","lugar":"Acesso velho da pedreira, chovendo","lampc":Vector3(1.15,1.4,1.55),"topo":Color(.07,.11,.135),"horiz":Color(.19,.235,.26),"sol":Color(.6,.78,1),"solf":.5,"dir":Vector3(.4,1,-.3),"nev":Color(.17,.21,.235),"nevf":.0085,"hdr":"porto","amb":.95,"lx":10.4,"ls":201.0,"lh":5.4,"molhado":1.0,"dia":0.0,"astro":Vector3(.4,.4,1),"exp":1.6,"chuva":true,"rural":true,"tomt":Color(.7,.62,.55),"tomg":Color(.5,.55,.45)},
 "cerrado":{"nome":"Retão do Cerrado","lugar":"Estrada sem saída, fim de tarde","lampc":Vector3(.9,.7,.45),"topo":Color(.30,.38,.58),"horiz":Color(.93,.58,.40),"sol":Color(1,.66,.38),"solf":1.7,"dir":Vector3(.42,.34,.8),"nev":Color(.82,.55,.43),"nevf":.0022,"hdr":"tarde","amb":.85,"lx":10.4,"ls":201.0,"lh":5.4,"molhado":.12,"dia":1.0,"astro":Vector3(.28,.10,1),"exp":1.0,"rural":true,"tomt":Color(.98,.86,.74),"tomg":Color(1,.86,.5)}}
const NEON := [["BORRACHARIA",Color(1,.25,.3)],["AUTO PEÇAS",Color(.3,.88,1)],["LANCHE 24H",Color(1,.83,.25)],["OFICINA DO TIÃO",Color(.5,1,.42)],["HOTEL",Color(1,.38,.83)],["RETÍFICA",Color(1,.55,.2)],["BAR DO LELÉ",Color(.38,.55,1)]]
var obst: Array = [] # [centro xz, raio] para o personagem não atravessar
var vagas: Array = []
var luzes: Array = []
var fogo := Vector3.ZERO
var vivos: Array = []
var tv := 0
var chave := ""
var dist := 0
var amb := {}
var lotes := {}
var piso: ShaderMaterial
var rnd := RandomNumberGenerator.new()
var ambiente := Environment.new()
var sol := DirectionalLight3D.new()
var fonte: Font
var parados: Array = []

func _init(fonte_: Font, piso_: ShaderMaterial) -> void:
	fonte = fonte_
	piso = piso_

func poe(n: String, p: Vector3, yaw := 0.0, cor := Color(0,0,0,0), esc := Vector3.ONE, trecho := 72.0) -> void:
	var c := [n, int(floor(p.z/trecho))]
	if not lotes.has(c):
		lotes[c] = []
	lotes[c].append([Transform3D(Basis(Vector3.UP, yaw).scaled_local(esc), p), cor])

func fecha() -> void:
	for c in lotes:
		var me: Mesh = Pessoa.estatua(c[0].get_slice("|",1), c[0].get_slice("|",2), float(c[0].get_slice("|",3))) if c[0].begins_with("gente|") else Pecas.peca(c[0])
		if not me:
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = me
		var l: Array = lotes[c]
		mm.instance_count = l.size()
		for i in l.size():
			mm.set_instance_transform(i, l[i][0])
			mm.set_instance_custom_data(i, l[i][1])
		var o := MultiMeshInstance3D.new()
		o.multimesh = mm
		add_child(o)
		var perto: bool = c[0] in ["mureta","cone","pneus","tambor","ferramentas","caixas"] or c[0].begins_with("gente|")
		o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if perto or c[0] in ["refletor","carreta","tenda","lanche","reboque","mesa","cadeira","arvore1","arvore2"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if c[0].begins_with("gente|"):
			o.layers = 2
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if c[0] in ["cana","capim","arvore1","arvore2","rocha1","rocha2","morro","cerca","fiacao"]:
			o.layers = 2 # fora do reflexo do asfalto
		if perto:
			o.visibility_range_end = 190
		if c[0] == "fiacao":
			o.visibility_range_end = 420
		if c[0] in ["cana","capim","cadeira","mesa","churras","gerador"]:
			o.visibility_range_end = {"cana":135,"capim":70}.get(c[0], 70)
	lotes.clear()

func neon(t: String, cor: Color, p: Vector3, yaw: float, alt := 1.0) -> void:
	for i in 2:
		var l := Label3D.new()
		l.text = t
		l.font = fonte
		l.font_size = 120
		l.outline_size = 16 if i == 0 else 0
		l.pixel_size = alt/120
		l.shaded = false
		l.double_sided = false
		l.modulate = Color(1,1,1) if i else Color(0,0,0,0)
		l.outline_modulate = Color(cor.r*.5, cor.g*.5, cor.b*.5)
		l.modulate = Color(cor.r*1.5+.12, cor.g*1.5+.12, cor.b*1.5+.12)
		l.render_priority = i
		l.position = p
		l.rotation.y = yaw
		l.visibility_range_end = 220
		l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		add_child(l)
		if i == 0:
			break

func plano(tam: Vector2, c: Vector3) -> void:
	var o := MeshInstance3D.new()
	var q := PlaneMesh.new()
	q.size = tam
	o.mesh = q
	o.material_override = piso
	o.position = c
	o.layers = 2
	add_child(o)

func caixa(c: Vector3, h: Vector3, m: Material) -> void:
	var o := MeshInstance3D.new()
	var q := BoxMesh.new()
	q.size = h*2
	o.mesh = q
	o.material_override = m
	o.position = c
	add_child(o)

func prepara_luz() -> void:
	var a := amb
	var s := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = load("res://sombra/ceu.gdshader")
	var hdr := Pecas.tex(a.hdr)
	if hdr:
		sm.set_shader_parameter("hdr", hdr)
	for p in ["topo","horiz","astro","dia"]:
		sm.set_shader_parameter(p, a[p])
	sm.set_shader_parameter("luz", Color(a.lampc.x, a.lampc.y, a.lampc.z))
	sm.set_shader_parameter("gar", 1.0 if chave == "garagem" else 0.0)
	sm.set_shader_parameter("forca", {"garagem":.8,"cerrado":.9,"canavial":1.5}.get(chave, .8))
	s.sky_material = sm
	s.radiance_size = Sky.RADIANCE_SIZE_128
	s.process_mode = Sky.PROCESS_MODE_QUALITY
	var e := ambiente
	e.background_mode = Environment.BG_SKY
	e.sky = s
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = a.amb
	e.ambient_light_sky_contribution = .75
	e.ambient_light_color = a.horiz
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_exposure = a.exp
	e.tonemap_white = 5.0
	e.glow_enabled = true
	e.glow_intensity = .55
	e.glow_strength = 1.0
	e.glow_bloom = .03
	e.glow_hdr_threshold = .95
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_ADDITIVE
	e.fog_enabled = a.nevf > 0
	e.fog_light_color = a.nev
	e.fog_density = a.nevf
	e.fog_sky_affect = .0
	e.fog_light_energy = 1.0
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.12
	e.adjustment_saturation = .9
	sol.light_color = a.sol
	sol.light_energy = a.solf
	sol.look_at_from_position(a.dir.normalized()*10, Vector3.ZERO)
	sol.shadow_enabled = true
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sol.directional_shadow_max_distance = 42
	sol.shadow_blur = 1.6
	sol.shadow_opacity = .9
	sol.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	add_child(sol)

func aplica() -> void:
	# valores globais dos sombreadores
	var R := RenderingServer
	R.global_shader_parameter_set("g_lampc", amb.lampc)
	R.global_shader_parameter_set("g_lamp", Vector3(amb.lx, amb.ls, amb.lh))
	R.global_shader_parameter_set("g_gar", 1.0 if chave == "garagem" else 0.0)
	R.global_shader_parameter_set("g_molhado", amb.molhado)
	R.global_shader_parameter_set("g_rural", 1.0 if amb.get("rural") else 0.0)
	piso.set_shader_parameter("tomt", amb.get("tomt", Color.WHITE))
	piso.set_shader_parameter("tomg", amb.get("tomg", Color.WHITE))
	piso.set_shader_parameter("chegada", float(dist))
	piso.set_shader_parameter("chuva", 1.0 if amb.get("chuva") else 0.0)
	Pecas.mat("lampada").set_shader_parameter("luz", Color(amb.lampc.x, amb.lampc.y, amb.lampc.z).lerp(Color.WHITE, .25))
	Pecas.mat("lampada").set_shader_parameter("forca", 1.2 if amb.dia else 3.2)

func verde(R: RandomNumberGenerator) -> Color:
	var k := R.randf_range(.7,1.25)
	match chave:
		"canavial": return Color(.16*k,.24*k,.07*k,1)
		"pedreira": return Color(.10*k,.15*k,.07*k,1)
	return Color(.30*k,.27*k,.10*k,1)

func povo(p: Vector3, yaw: float, vivo: bool, clipes: Array) -> void:
	var m := "g%d" % rnd.randi_range(1,8)
	var c: String = clipes[rnd.randi() % clipes.size()]
	if not vivo:
		poe("gente|%s|%s|%.1f" % [m, c, rnd.randi_range(0,2)*.9+.2], p, yaw, Color(0,0,0,0), Vector3.ONE*rnd.randf_range(.95,1.05))
		return
	var q := Pessoa.new()
	add_child(q)
	q.monta(m)
	q.position = p
	q.rotation.y = yaw
	q.scale = Vector3.ONE*rnd.randf_range(.95,1.05)
	q.toca(c, 0, rnd.randf_range(.85,1.1))
	q.tocador.seek(rnd.randf()*3)
	vivos.append(q)

func _process(_d: float) -> void: # só anima quem está perto da câmera
	tv += 1
	var c := get_viewport().get_camera_3d()
	if tv % 15 or not c:
		return
	for q in vivos:
		var d: float = q.global_position.distance_to(c.global_position)
		q.tocador.active = d < 48
		q.visible = d < 120

func barra(p: Vector2, r: float) -> void:
	obst.append([p, r])

func pista(ch: String, d: int) -> Mundo: # estrada rural: acampamento atrás da largada, racha para a frente
	chave = ch
	dist = d
	amb = AMB[ch]
	rnd.seed = hash(ch)+d
	prepara_luz()
	var R := rnd
	var fim := 900.0
	plano(Vector2(260, 320), Vector3(0,0,-176))
	plano(Vector2(260, 1100), Vector3(0,0,534))
	var z := -12.0
	while z < fim:
		for s in [-1,1]:
			poe("defensa", Vector3(s*6.25,0,z), 0.0 if s > 0 else PI)
		z += 4.0
	for q in 28:
		poe("fiacao", Vector3(25.5,0,-330+q*34))
	poe("placa_r", Vector3(7.6,0,-13), PI)
	neon(amb.nome.to_upper(), Color(.9,.95,.9), Vector3(7.6,2.5,-13.09), PI, .21)
	z = -330.0
	while z < fim-60: # mato, cerca e paisagem dos dois lados
		var perto: bool = z < -14 and z > -118
		for s in [-1.0,1.0]:
			var b: float = 24.0 if perto else 9.5
			if R.randf() < (.9 if z < 260 else .5):
				for q in 3:
					var e := R.randf_range(.8,1.7)
					poe("capim", Vector3(s*(b+R.randf()*6-1.5),0,z+R.randf()*5), R.randf()*6, verde(R), Vector3(e,e,e))
			match ch:
				"canavial":
					if z < 330:
						for l in 2:
							for q in 3:
								poe("cana", Vector3(s*(b+1.6+l*1.5+R.randf()*.4),0,z+q*1.55+R.randf()*.5), R.randf()*6, verde(R), Vector3.ONE*R.randf_range(.95,1.3))
				"pedreira":
					if R.randf() < .42:
						var e := R.randf_range(3.5,10.0)
						poe("rocha%d" % R.randi_range(1,2), Vector3(s*(b+e*1.1+3+R.randf()*9),-e*.15,z), R.randf()*6, Color(.44,.40,.36,1).darkened(R.randf()*.3), Vector3(e,e*R.randf_range(.8,1.7),e))
					if R.randf() < .3:
						var e := R.randf_range(.4,1.1)
						poe("rocha2", Vector3(s*(b+R.randf()*3),0,z), R.randf()*6, Color(.42,.38,.35,1), Vector3(e,e,e))
				"cerrado":
					if R.randf() < .26:
						var e := R.randf_range(.75,1.35)
						poe("arvore%d" % R.randi_range(1,2), Vector3(s*(b+3+R.randf()*32),0,z+R.randf()*4), R.randf()*6, verde(R).lightened(.03), Vector3(e,e,e))
					if R.randf() < .22:
						var e := R.randf_range(.35,.8)
						poe("rocha1", Vector3(s*(b+1+R.randf()*22),0,z), R.randf()*6, Color(.62,.33,.2,1), Vector3(e*.7,e*1.5,e*.7))
		z += 4.8
	if ch == "canavial": # fundo fechado do canavial
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(.05,.075,.03)
		m.roughness = 1
		for s in [-1,1]:
			caixa(Vector3(s*59,1.35,-77), Vector3(30,1.35,64), m)
			caixa(Vector3(s*59,1.35,-236), Vector3(45,1.35,95), m)
			caixa(Vector3(s*59,1.35,440), Vector3(45,1.35,453), m)
	if ch == "cerrado":
		z = -330.0
		while z < 500:
			for s in [-1,1]:
				poe("cerca", Vector3(s*(25.5 if z < -16 and z > -120 else 12.5),0,z+5))
			z += 10.0
	for q in 46: # morros em volta
		var a := q/46.0*TAU
		var r := R.randf_range(480,820)
		var c: Color = {"canavial":Color(.10,.13,.07,1),"pedreira":Color(.2,.22,.18,1),"cerrado":Color(.5,.42,.2,1)}[ch]
		poe("morro", Vector3(sin(a)*(r*.7+40),-3,cos(a)*(r*.25+800)+390), R.randf()*6, c, Vector3(1.5,R.randf_range(.9,2.4),1.5), 4000.0)
	if ch == "pedreira":
		for q in [150.0, 420.0]:
			poe("guindaste", Vector3(34,0,q), PI/2)
	acampa(R)
	for q in 84: # plateia da largada e da chegada
		var s := 1 if q % 2 else -1
		var larg := q < 62
		var p := Vector3(s*(7.3+R.randf()*R.randf()*2.6), 0, R.randf_range(-9,26) if larg else d+R.randf_range(-8,14))
		povo(p, -s*PI/2+R.randf_range(-.5,.5), larg and q % 4 == 0, ["torce","ri","espera","torce"])
	for s in [-1,1]:
		for q in [0.0, float(d)]:
			poe("refletor", Vector3(s*9.4,0,q+1), -s*PI/2)
			poe("gerador", Vector3(s*11,0,q+2.2), R.randf()*6)
		poe("pneus", Vector3(s*5.75,0,d+2))
		for q in 5:
			poe("cone", Vector3(s*5.5,0,d+4+q*2.4))
	fecha()
	return self

func acampa(R: RandomNumberGenerator) -> void: # carretas e tendas dos dois lados, atrás da largada
	var cores := [Color(.82,.82,.8),Color(.12,.12,.13),Color(.55,.07,.06),Color(.10,.2,.42),Color(.78,.78,.76),Color(.72,.42,.05)]
	var lonas := [Color(.55,.08,.07),Color(.08,.2,.5),Color(.08,.08,.09),Color(.75,.5,.06),Color(.1,.35,.2),Color(.7,.7,.68)]
	var ks := ["trovao","bravo","carcara","ronin","caixote"]
	for i in 8:
		var s := 1.0 if i % 2 == 0 else -1.0
		var z := -27.0-(i>>1)*15.5
		if i == 5:
			lanchonete(s, z)
			continue
		var fundo := Vector3(s*17.5,0,z-2.5)
		var aberta := i in [3,6]
		poe("reboque" if aberta else "carreta", fundo, s*(PI/2+.14), cores[R.randi()%6]) # traseira virada para a estrada
		for k in [-2.6,0.0,2.6]:
			barra(Vector2(fundo.x+k,fundo.z+k*.14), 1.75)
		var tt := Vector3(s*12.5,0,z+4.8)
		if not aberta: # nome da equipe na lateral da carreta
			for ld in [-1,1]:
				var e := Label3D.new()
				e.text = ["RETÍFICA MORAES","EQUIPE V8","TRANSPORTE SERRA","OFICINA DO TIÃO","TURBO & CIA","DIESEL POWER"][(i*3+R.randi()) % 6]
				e.font = fonte
				e.font_size = 110
				e.pixel_size = .0052
				e.outline_size = 0
				e.shaded = true
				e.double_sided = false
				e.modulate = Color(.75,.72,.66) if i % 2 else Color(.62,.12,.09)
				var yw := s*(PI/2+.14)
				e.position = fundo+Basis(Vector3.UP,yw)*Vector3(ld*1.245,1.95,-.4)
				e.rotation.y = yw+ld*PI/2
				e.visibility_range_end = 60
				add_child(e)
		poe("tenda", tt, R.randf_range(-.15,.15), lonas[R.randi()%6])
		poe("mesa", tt+Vector3(s*.7,0,.5), PI/2+R.randf_range(-.3,.3))
		barra(Vector2(tt.x+s*.7,tt.z+.5), .85)
		for q in 3:
			poe("cadeira", tt+Vector3(R.randf_range(-1.3,.2)*s,0,R.randf_range(-1.2,1.4)), R.randf()*6, lonas[R.randi()%6])
		poe("gerador", fundo+Vector3(-s*1.5,0,3.2), R.randf()*6)
		poe("pneus", fundo+Vector3(-s*4.8,0,2.2), 0)
		barra(Vector2(fundo.x-s*4.8,fundo.z+2.2), .5)
		poe("ferramentas", fundo+Vector3(-s*5.4,0,1.4), -s*PI/2)
		if R.randf() < .5:
			poe("churras", tt+Vector3(-s*2.3,0,-.6), R.randf()*6)
			barra(Vector2(tt.x-s*2.3,tt.z-.6), .5)
		var l := OmniLight3D.new()
		l.position = tt+Vector3(-s*.3,2.05,-1.2)
		l.light_color = Color(1,.86,.66) if i % 3 else Color(.8,.92,1)
		l.light_energy = 3.4 if amb.dia < .5 else .8
		l.omni_range = 13
		l.omni_attenuation = 1.1
		l.distance_fade_enabled = true
		l.distance_fade_begin = 55
		add_child(l)
		luzes.append(l.position)
		var carro := Vector3(s*10.0,0,z-2.4)
		vagas.append({"p":carro,"s":s,"yaw":-s*(PI/2+.14),"tenda":tt,"i":i})
		if i > 0: # a sua vaga fica livre
			for k in [-1.5,0.0,1.5]:
				barra(Vector2(carro.x+k,carro.z), 1.2)
		if i > 1: # vagas 0 e 1 ficam para você e o rival
			var c := Carro.new().monta(ks[i % 5], Dados.CORES[R.randi()%11])
			add_child(c)
			c.position = carro
			c.rotation.y = vagas[-1].yaw
			parados.append([c, i == 4])
		for q in R.randi_range(3,5): # rodinha de gente
			var a := R.randf()*TAU
			var p := tt+Vector3(-s*3.4+cos(a)*1.0,0,2.9+sin(a)*1.0)
			povo(p, atan2(-cos(a),-sin(a)), true, ["fala","parado","ri","espera"])
			barra(Vector2(p.x,p.z), .32)
	fogo = Vector3(-10.5,0,-81)
	poe("latao", fogo)
	barra(Vector2(fogo.x,fogo.z), .45)
	for q in 6:
		var a := q/6.0*TAU+.3
		var p := fogo+Vector3(cos(a)*1.9,0,sin(a)*1.9)
		if q % 2:
			poe("cadeira", p, atan2(-cos(a),-sin(a)), lonas[q])
		else:
			povo(p, atan2(-cos(a),-sin(a)), true, ["fala","espera","parado"])
		barra(Vector2(p.x,p.z), .35)
	var l := OmniLight3D.new()
	l.position = fogo+Vector3(0,1.3,0)
	l.light_color = Color(1,.5,.18)
	l.light_energy = 3.0
	l.omni_range = 9
	add_child(l)

func lanchonete(s: float, z: float) -> void:
	var p := Vector3(s*13.5,0,z)
	poe("lanche", p, PI if s > 0 else 0.0, Color(.82,.2,.12))
	for k in [-1.6,0.0,1.6]:
		barra(Vector2(p.x,p.z+k), 1.3)
	neon("LANCHE DA NEIDE", Color(1,.83,.25), p+Vector3(-s*1.12,3.05,0), -s*PI/2, .42)
	vagas.append({"p":p,"s":s,"yaw":0.0,"tenda":p,"i":5,"lanche":true})
	var l := OmniLight3D.new()
	l.position = p+Vector3(-s*1.6,2.3,0)
	l.light_color = Color(1,.8,.5)
	l.light_energy = 3.2
	l.omni_range = 10
	add_child(l)
	luzes.append(l.position)

func garagem() -> Mundo:
	chave = "garagem"
	amb = AMB.garagem
	prepara_luz()
	rnd.seed = 5
	plano(Vector2(30,30), Vector3.ZERO)
	var w := ShaderMaterial.new()
	w.shader = load("res://sombra/comum.gdshader")
	w.set_shader_parameter("cor", Color(.55,.56,.58))
	w.set_shader_parameter("aspero", .9)
	if Pecas.tex("tijolo_cor"):
		w.set_shader_parameter("tex", Pecas.tex("tijolo_cor"))
		w.set_shader_parameter("nor", Pecas.tex("tijolo_nor"))
		w.set_shader_parameter("escala", .32)
	for s in [-1,1]:
		caixa(Vector3(0,2.5,s*9.6), Vector3(9,2.5,.15), w)
		caixa(Vector3(s*8.1,2.5,0), Vector3(.15,2.5,9.6), w)
	caixa(Vector3(0,5.05,0), Vector3(9,.1,10), Pecas.mat("preto"))
	for z in range(-9,10,3):
		caixa(Vector3(0,4.75,z), Vector3(8.2,.16,.07), Pecas.mat("poste"))
	var t := ShaderMaterial.new()
	t.shader = w.shader
	t.set_shader_parameter("luz", Color(.88,.94,1))
	t.set_shader_parameter("forca", 2.4)
	for s in [-1,1]:
		caixa(Vector3(s*1.7,3.66,0), Vector3(.10,.025,3.1), t)
		caixa(Vector3(s*1.7,3.74,0), Vector3(.17,.05,3.2), Pecas.mat("poste"))
		neon("A LISTA", Color(1,.16,.16), Vector3(0,3.05,s*9.38), PI if s > 0 else 0.0, 1.35)
	for s in [-1,1]:
		for q in 3:
			var z := -5.2+q*4.6
			poe("pneus", Vector3(s*7.3,0,z))
			poe("ferramentas", Vector3(s*7.4,0,z+1.9), -s*PI/2)
			poe("tambor", Vector3(s*7.3,0,z+3.1))
			neon(NEON[q+(0 if s > 0 else 3)][0], NEON[q+(0 if s > 0 else 3)][1], Vector3(s*7.9,3.2,z+1.6), -s*PI/2, .55)
			poe("cone", Vector3(s*6.6,0,z+.5))
		for q in 3:
			caixa(Vector3(s*7.75,1.9,-3.4+q*4.6), Vector3(.25,.025,1.1), Pecas.mat("aluminio"))
			for u in 7:
				caixa(Vector3(s*7.75,2.03+rnd.randf()*.03,-4.3+q*4.6+u*.3), Vector3(.08,.11+rnd.randf()*.05,.09), [Pecas.mat("vermelho"),Pecas.mat("laranja"),Pecas.mat("branco"),Pecas.mat("caixadagua")][rnd.randi()%4])
		for q in 2:
			if s > 0:
				povo(Vector3(-5.6+q*11, 0, -6.9), .3-q*.6, true, ["parado","espera"])
	for z in [7.0,-7.0]:
		var l := OmniLight3D.new()
		l.position = Vector3(0,2.9,z)
		l.light_color = Color(1,.15,.12)
		l.light_energy = 1.3
		l.omni_range = 9
		add_child(l)
	fecha()
	return self

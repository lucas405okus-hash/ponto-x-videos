class_name Mundo extends Node3D
# Monta pista e garagem com as peças do Blender, em lotes por trecho (MultiMesh)
const AMB := {
 "garagem":{"lampc":Vector3(.62,.67,.75),"topo":Color(.02,.02,.02),"horiz":Color(.03,.03,.03),"sol":Color(.9,.95,1),"solf":.5,"dir":Vector3(.3,1,-.25),"nev":Color(.01,.01,.012),"nevf":.0,"hdr":"oficina","amb":.75,"lx":1.7,"ls":10.0,"lh":3.62,"molhado":.5,"dia":0.0,"astro":Vector3(0,1,0),"exp":1.25},
 "distrito":{"nome":"Distrito Industrial","lampc":Vector3(1,.50,.19),"topo":Color(.085,.13,.2),"horiz":Color(.25,.245,.28),"sol":Color(.55,.68,1),"solf":.22,"dir":Vector3(.35,1,-.3),"nev":Color(.25,.215,.205),"nevf":.0040,"hdr":"noite","amb":.75,"lx":7.6,"ls":26.0,"lh":8.78,"molhado":.62,"dia":0.0,"astro":Vector3(-.35,.5,1),"exp":1.45},
 "porto":{"nome":"Cais do Porto","lampc":Vector3(.55,.85,1),"topo":Color(.08,.14,.165),"horiz":Color(.22,.285,.305),"sol":Color(.6,.8,1),"solf":.2,"dir":Vector3(-.3,1,-.2),"nev":Color(.2,.265,.285),"nevf":.0085,"hdr":"porto","amb":.75,"lx":7.6,"ls":26.0,"lh":8.78,"molhado":1.0,"dia":0.0,"astro":Vector3(.4,.4,1),"exp":1.45,"chuva":true},
 "marginal":{"nome":"Marginal, fim de tarde","lampc":Vector3(1,.6,.28),"topo":Color(.30,.36,.55),"horiz":Color(.90,.56,.42),"sol":Color(1,.68,.42),"solf":1.5,"dir":Vector3(.42,.42,.8),"nev":Color(.78,.52,.44),"nevf":.0016,"hdr":"tarde","amb":.85,"lx":7.6,"ls":30.0,"lh":8.78,"molhado":.25,"dia":1.0,"astro":Vector3(.28,.10,1),"exp":1.0}}
const NEON := [["BORRACHARIA",Color(1,.25,.3)],["AUTO PEÇAS",Color(.3,.88,1)],["LANCHE 24H",Color(1,.83,.25)],["OFICINA DO TIÃO",Color(.5,1,.42)],["HOTEL",Color(1,.38,.83)],["RETÍFICA",Color(1,.55,.2)],["BAR DO LELÉ",Color(.38,.55,1)]]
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
		var me := Pecas.peca(c[0])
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
		var perto: bool = c[0] in ["mureta","cone","pneus","tambor","ferramentas","caixas"] or c[0].begins_with("gente")
		o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if perto or c[0] in ["poste","refletor"] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if c[0].begins_with("gente"):
			o.layers = 2
			o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if perto:
			o.visibility_range_end = 190
		if c[0].begins_with("predio") or c[0] in ["fiacao","container"]:
			o.visibility_range_end = 620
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
	sm.set_shader_parameter("forca", {"garagem":.8,"marginal":.9}.get(chave, .75))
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
	e.adjustment_contrast = 1.1
	e.adjustment_saturation = 1.08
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
	piso.set_shader_parameter("chegada", float(dist))
	piso.set_shader_parameter("chuva", 1.0 if amb.get("chuva") else 0.0)
	Pecas.mat("lampada").set_shader_parameter("luz", Color(amb.lampc.x, amb.lampc.y, amb.lampc.z).lerp(Color.WHITE, .25))
	Pecas.mat("lampada").set_shader_parameter("forca", 1.2 if amb.dia else 3.2)

func pista(ch: String, d: int) -> Mundo:
	chave = ch
	dist = d
	amb = AMB[ch]
	rnd.seed = hash(ch)+d
	prepara_luz()
	var R := rnd
	var fim := 900.0
	plano(Vector2(190, 1200), Vector3(0,0,440))
	var z := -114.0
	var i := 0
	while z < fim:
		for s in [-1,1]:
			poe("mureta", Vector3(s*6.35,0,z))
		z += 3.06
		i += 1
	for q in range(-4, int(fim/amb.ls)):
		poe("poste", Vector3(amb.lx,0,q*amb.ls))
		poe("poste", Vector3(-amb.lx,0,q*amb.ls), PI)
	if ch != "porto":
		for q in 18:
			poe("fiacao", Vector3(11.4,0,-100+q*34))
	var cores := [Color(.62,.24,.18),Color(.16,.34,.56),Color(.2,.46,.4),Color(.72,.5,.16),Color(.55,.55,.53),Color(.42,.2,.3)]
	var tons := [Color(.42,.24,.17),Color(.34,.34,.34),Color(.46,.38,.25),Color(.2,.27,.31),Color(.48,.45,.4),Color(.32,.18,.15),Color(.2,.26,.21)]
	for s in [-1.0, 1.0]:
		z = -112.0
		while z < fim-70:
			var largada: bool = z > -48 and z < 28
			if ch == "porto":
				if largada:
					z += 12.6
					continue
				var n := R.randi_range(1,4)
				for r in 2:
					for h in n+r:
						poe("container", Vector3(s*(12.6+r*3.1),h*2.6,z+6.1+R.randf_range(-.15,.15)), 0.0 if R.randf() < .5 else PI, cores.pick_random() if false else cores[R.randi()%6])
				z += 12.3+(7.0 if R.randf() < .2 else .5)
			else:
				var k: int = [1,2,4,2,6,1,3][R.randi()%7] if ch == "distrito" else [3,5,2,6,3,5,1][R.randi()%7]
				var w: float = [14,18,12,20,16,15][k-1]
				var x: float = s*(13.6+R.randf()*1.6+(6.5 if largada else 0.0))
				var t: Color = tons[R.randi()%7]
				poe("predio%d" % k, Vector3(x,0,z+w/2), 0.0 if s > 0 else PI, Color(t.r,t.g,t.b,R.randf()))
				if R.randf() < .62:
					var q: Array = NEON[R.randi()%7]
					neon(q[0], q[1], Vector3(x-s*.5, 4.35+R.randf()*.8, z+w/2), -PI/2*s, R.randf_range(.9,1.35))
				z += w+(6.0 if R.randf() < .22 else .5)
	for q in 70:
		var a := (q/70.0-.5)*2.6
		var r := 560+R.randf()*260
		var t := tons[R.randi()%7] as Color
		poe("predio%d" % [3,5,5,6][R.randi()%4], Vector3(sin(a)*r,-4,cos(a)*r+80), a+PI/2, Color(t.r,t.g,t.b,R.randf()), Vector3(1.6,1.6+R.randf()*2.2,1.6), 2000.0)
	if ch == "porto":
		for q in [95.0,300.0,520.0]:
			for s in [-1,1]:
				poe("guindaste", Vector3(0,0,q+s*12), 0.0 if s > 0 else PI)
	else:
		var q := 260.0 if ch == "marginal" else 118.0
		poe("viaduto", Vector3(0,0,q))
		neon("A LISTA", Color(1,1,1), Vector3(0,10.05,q-6.86), PI, 1.5)
		neon("DIGA O SEU NOME", Color(.9,.9,.9), Vector3(0,8.95,q-6.86), PI, .55)
	for q in 130:
		# plateia
		var s := 1 if q % 2 else -1
		var p := Vector3(s*(7.2+R.randf()*R.randf()*3.8), 0, -26+R.randf()*56)
		poe("gente%d" % R.randi_range(1,8), p, -s*PI/2+R.randf_range(-.45,.45)+(atan2(0,1)), Color(R.randf(),R.randf(),R.randf(),1.0 if R.randf() < .5 else .0), Vector3.ONE*R.randf_range(.93,1.06))
	for q in 30:
		var s := 1 if q % 2 else -1
		poe("gente%d" % [3,2,5,3][R.randi()%4], Vector3(s*(7.1+R.randf()*2.2),0,d-8+R.randf()*20), -s*(PI/2+R.randf()*.7), Color(R.randf(),R.randf(),R.randf(),1))
	for s in [-1,1]:
		poe("refletor", Vector3(s*9.2,0,-3), -s*1.9)
		poe("refletor", Vector3(s*9.0,0,d+5), -s*2.4)
		poe("pneus", Vector3(s*5.9,0,d+1))
		poe("pneus", Vector3(s*7.3,0,-29))
		for q in 5:
			poe("cone", Vector3(s*5.65,0,d+3+q*2.2))
			poe("cone", Vector3(s*5.65,0,-16-q*2.2))
		for q in 3:
			poe("tambor", Vector3(s*(7.6+q*.7),0,31+q*.4), R.randf()*6)
	fecha()
	var ks := ["caixote","trovao","bravo","carcara","ronin"]
	for q in 10:
		var s := 1 if q % 2 else -1
		var c := Carro.new().monta(ks[R.randi()%5], Dados.CORES[R.randi()%11])
		add_child(c)
		c.position = Vector3(s*(12.4+R.randf()),0,-27+(q>>1)*9.2+R.randf()*2)
		c.rotation.y = -s*(PI/2+R.randf_range(-.3,.3))
		parados.append([c, R.randf() < .6])
	return self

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
			poe("gente%d" % (4+q*2), Vector3(-5.6+q*11, 0, s*6.9), 0.0 if s < 0 else PI, Color(rnd.randf(),rnd.randf(),rnd.randf(),0))
	for z in [7.0,-7.0]:
		var l := OmniLight3D.new()
		l.position = Vector3(0,2.9,z)
		l.light_color = Color(1,.15,.12)
		l.light_energy = 1.3
		l.omni_range = 9
		add_child(l)
	fecha()
	return self

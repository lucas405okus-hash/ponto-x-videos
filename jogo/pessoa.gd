class_name Pessoa extends Node3D
# Gente do MakeHuman com captura de movimento. anima() escolhe e mistura os movimentos
static var cenas := {}
static var mats := {}
static var info := {}
var esq: Skeleton3D
var malhas: Array = []
var tocador: AnimationPlayer
var modelo := ""
var fala := 0.0
var cruza := 0.0
var nome := ""
var pisou := false
var ocioso := "parado"
var gesto := "fala"
var atual := ""
var lado := 0
var raiz: Node3D
var pes: Array = []
const DESCE := {"anda":.067,"briga":.060,"corre":.028,"espera":.045,"fala":.092,"parado":.055,"ri":.075,"torce":.080} # a captura deixa o pé acima do chão

static func contato() -> Mesh:
	if not cenas.has("contato"):
		var g := Gradient.new()
		g.colors = PackedColorArray([Color(0,0,0,.82),Color(0,0,0,.5),Color(0,0,0,0)])
		g.offsets = PackedFloat32Array([0,.45,1])
		var t := GradientTexture2D.new()
		t.gradient = g
		t.fill = GradientTexture2D.FILL_RADIAL
		t.fill_from = Vector2(.5,.5)
		t.fill_to = Vector2(1,.5)
		var m := StandardMaterial3D.new()
		m.albedo_texture = t
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var q := PlaneMesh.new()
		q.size = Vector2(.78,.62)
		q.material = m
		cenas["contato"] = q
	return cenas["contato"]

static func material(o: Material) -> Material: # troca o material importado pelo sombreador do jogo, guardando as texturas
	var n := o.resource_name
	if not mats.has(n):
		var s := ShaderMaterial.new()
		s.resource_name = n
		s.shader = load("res://sombra/pessoa.gdshader")
		var b := o as BaseMaterial3D
		if b:
			s.set_shader_parameter("cor", b.albedo_texture)
			if b.normal_texture:
				s.set_shader_parameter("nor", b.normal_texture)
				s.set_shader_parameter("relevo", 1.0)
		s.set_shader_parameter("tipo", {"pele":1,"cabelo":2,"olho":3}.get(n.get_slice("_",0), 0))
		mats[n] = s
	return mats[n]

func monta(m: String) -> Pessoa:
	if m == modelo:
		return self
	modelo = m
	for c in get_children():
		if not c is Light3D:
			remove_child(c)
			c.queue_free()
	if not cenas.has(m):
		cenas[m] = load("res://gente/%s.glb" % m)
		info[m] = JSON.parse_string(FileAccess.get_file_as_string("res://gente/%s.json" % m))
	var r: Node = cenas[m].instantiate()
	add_child(r)
	raiz = r
	esq = r.find_children("*", "Skeleton3D", true, false)[0]
	tocador = r.find_children("*", "AnimationPlayer", true, false)[0]
	malhas = r.find_children("*", "MeshInstance3D", true, false)
	pes = [esq.find_bone("LeftToeBase"), esq.find_bone("RightToeBase")]
	var ch := MeshInstance3D.new() # sombra de contato
	ch.mesh = contato()
	ch.position.y = .014
	ch.layers = 2
	ch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ch)
	for o in malhas:
		for i in o.mesh.get_surface_count():
			o.set_surface_override_material(i, material(o.mesh.surface_get_material(i)))
		o.layers = 2
		o.extra_cull_margin = .6
	for a in tocador.get_animation_list():
		tocador.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	ocioso = ["parado","espera"][absi(hash(m+nome)) % 2]
	atual = ""
	toca(ocioso, 0)
	tocador.seek(randf()*3, true)
	return self

func toca(a: String, mistura := .3, v := 1.0) -> void:
	if not tocador.has_animation(a):
		a = tocador.get_animation_list()[0]
	tocador.speed_scale = v
	if a != atual:
		atual = a
		if mistura == 0:
			raiz.position.y = -DESCE.get(a, .06)
		tocador.play(a, mistura)

func anima(dt: float, vel: float) -> void:
	pisou = false
	var y: float = DESCE.get(atual, .06)
	if not atual in ["anda","corre"]:
		y = minf(esq.get_bone_global_pose(pes[0]).origin.y, esq.get_bone_global_pose(pes[1]).origin.y)-.027
	raiz.position.y = lerpf(raiz.position.y, -y, minf(1, dt*12))
	if vel > .15:
		var a := "corre" if vel > 2.3 else "anda"
		var i: Dictionary = info[modelo].get(a, {"vel":1.5})
		toca(a, .22, clampf(vel/maxf(i.vel,.5), .6, 1.7))
		var f := tocador.current_animation_position/maxf(tocador.current_animation_length,.01)
		var l := int(f*2+.2) % 2
		pisou = l != lado
		lado = l
	else:
		toca(gesto if fala > .5 else ocioso, .45)

func olha(p: Vector3, dt: float) -> void:
	var d := p-global_position
	rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), minf(1, dt*5))

static func estatua(m: String, clipe: String, t: float) -> Mesh: # congela uma pose para a plateia distante
	var k := "%s_%s_%.1f" % [m, clipe, t]
	if not cenas.has(k):
		var p := Pessoa.new()
		(Engine.get_main_loop() as SceneTree).root.get_child(-1).add_child(p)
		p.monta(m)
		p.toca(clipe, 0)
		p.tocador.seek(t, true)
		p.esq.force_update_all_bone_transforms()
		var me: Mesh = p.malhas[0].mesh.duplicate() if DisplayServer.get_name() == "headless" else p.malhas[0].bake_mesh_from_current_skeleton_pose()
		for i in me.get_surface_count():
			me.surface_set_material(i, p.malhas[0].get_surface_override_material(i))
		cenas[k] = me
		p.free()
	return cenas[k]

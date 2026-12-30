extends StaticBody3D
# Parede de energia: cobertura que sobe na hora, racha com os tiros e some.
signal sumiu(parede: StaticBody3D)
const LARGURA := 2.2
const ALTURA := 1.95
const GROSSURA := 0.22
const VIDA := 300.0
const DURA := 25.0
var vida := 0.0
var time := 0
var t := 0.0
var nos: PackedInt32Array = []
var malha := MeshInstance3D.new()
var forma := CollisionShape3D.new()
var mat := ShaderMaterial.new()
var cacos := CPUParticles3D.new()
var som := AudioStreamPlayer3D.new()

func _ready() -> void:
	collision_layer = 0
	collision_mask = 0
	var c := BoxMesh.new()
	c.size = Vector3(LARGURA, ALTURA, GROSSURA)
	mat.shader = preload("res://fps/mods/squad/parede.gdshader")
	malha.mesh = c
	malha.material_override = mat
	malha.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(malha)
	var b := BoxShape3D.new()
	b.size = c.size
	forma.shape = b
	forma.position.y = ALTURA * 0.5
	add_child(forma)
	var lasca := BoxMesh.new()
	lasca.size = Vector3(0.16, 0.12, 0.04)
	var ml := StandardMaterial3D.new()
	ml.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ml.albedo_color = Color(0.4, 0.8, 1.0)
	lasca.material = ml
	cacos.mesh = lasca
	cacos.amount = 16
	cacos.one_shot = true
	cacos.explosiveness = 1.0
	cacos.lifetime = 0.8
	cacos.emitting = false
	cacos.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	cacos.emission_box_extents = Vector3(LARGURA * 0.45, ALTURA * 0.45, 0.1)
	cacos.position.y = ALTURA * 0.5
	cacos.spread = 180.0
	cacos.initial_velocity_min = 1.0
	cacos.initial_velocity_max = 3.5
	add_child(cacos)
	som.unit_size = 7.0
	som.bus = &"Sons"
	add_child(som)
	visible = false
	set_physics_process(false)

func erguer(p: Vector3, giro: float, de_quem: int) -> void:
	time = de_quem
	vida = VIDA
	t = 0.0
	global_transform = Transform3D(Basis(Vector3.UP, giro), p)
	reset_physics_interpolation()
	mat.set_shader_parameter("cor", Color(0.18, 0.62, 1.0) if time == 0 else Color(1.0, 0.36, 0.2))
	mat.set_shader_parameter("dano", 0.0)
	malha.visible = true
	malha.scale.y = 0.05
	malha.position.y = 0.05
	visible = true
	collision_layer = 1
	som.stream = load("res://fps/recursos/squad/parede_sobe.wav")
	som.play()
	set_physics_process(true)

func de_pe() -> bool:
	return vida > 0.0

func ferir(v: float) -> bool:
	if vida <= 0.0:
		return false
	vida -= v
	mat.set_shader_parameter("dano", clampf(1.0 - vida / VIDA, 0.0, 1.0))
	if vida <= 0.0:
		cair()
		return true
	return false

func cair() -> void:
	vida = 0.0
	t = 0.0
	collision_layer = 0
	malha.visible = false
	cacos.restart()
	som.stream = load("res://fps/recursos/squad/parede_quebra.wav")
	som.play()
	sumiu.emit(self)

func guardar() -> void:
	if vida > 0.0:
		vida = 0.0
		collision_layer = 0
		sumiu.emit(self)
	visible = false
	set_physics_process(false)

func _physics_process(dt: float) -> void:
	t += dt
	if vida > 0.0:
		if t < 0.25:
			var k := clampf(t / 0.16, 0.05, 1.0)
			malha.scale.y = k
			malha.position.y = ALTURA * 0.5 * k
		elif t > DURA:
			cair()
	elif t > 1.0:
		visible = false
		set_physics_process(false)

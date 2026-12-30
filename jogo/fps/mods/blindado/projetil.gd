extends Node3D
# Bola de plasma lenta; explode no alvo, no cenário ou no jogador.
const EXPLOSAO := "res://enemies/red_robot/laser/impact_effect/impact_effect.tscn"
const VEL := 12.0
const RAIO := 3.2

var alvo_jogador: Node3D
var dano := 30.0
var dir := Vector3.FORWARD
var resta := 0.0
var voando := false

var bola := MeshInstance3D.new()
var luz := OmniLight3D.new()
var rastro := CPUParticles3D.new()
var som := AudioStreamPlayer3D.new()

func _ready() -> void:
	top_level = true
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(1.0, 0.62, 0.18) * 1.8
	var s := SphereMesh.new()
	s.radius = 0.19
	s.height = 0.38
	s.radial_segments = 10
	s.rings = 5
	s.material = m
	bola.mesh = s
	add_child(bola)
	luz.light_color = Color(1.0, 0.55, 0.15)
	luz.omni_range = 5.0
	luz.light_energy = 2.0
	luz.light_bake_mode = Light3D.BAKE_DISABLED
	add_child(luz)
	var c := BoxMesh.new()
	c.size = Vector3.ONE * 0.09
	c.material = m
	rastro.mesh = c
	rastro.amount = 14
	rastro.lifetime = 0.35
	rastro.local_coords = false
	rastro.gravity = Vector3.ZERO
	rastro.spread = 180.0
	rastro.initial_velocity_max = 0.6
	var curva := Curve.new()
	curva.add_point(Vector2(0, 1))
	curva.add_point(Vector2(1, 0))
	rastro.scale_amount_curve = curva
	add_child(rastro)
	som.stream = load("res://fps/recursos/blindado/bum.wav")
	som.unit_size = 14.0
	add_child(som)
	_mostrar(false)

func _mostrar(sim: bool) -> void:
	voando = sim
	bola.visible = sim
	luz.visible = sim
	rastro.emitting = sim
	set_physics_process(sim)

func lancar(de: Vector3, ate: Vector3) -> void:
	global_position = de
	dir = (ate - de).normalized()
	resta = minf(de.distance_to(ate), 45.0)
	_mostrar(true)

func _physics_process(dt: float) -> void:
	var passo := minf(VEL * dt, resta)
	var q := PhysicsRayQueryParameters3D.create(global_position, global_position + dir * (passo + 0.2), 5)
	var c := get_world_3d().direct_space_state.intersect_ray(q)
	if not c.is_empty():
		global_position = c.position - dir * 0.1
		explodir()
		return
	global_position += dir * passo
	resta -= passo
	bola.scale = Vector3.ONE * (1.0 + 0.18 * sin(resta * 9.0))
	if resta <= 0.001:
		explodir()

func explodir() -> void:
	_mostrar(false)
	var p := global_position
	som.play()
	var ex: Node3D = load(EXPLOSAO).instantiate()
	get_parent().get_parent().add_child(ex)
	ex.global_position = p
	ex.scale = Vector3.ONE * 1.8
	if not is_instance_valid(alvo_jogador):
		return
	var meio := alvo_jogador.global_position + Vector3.UP * 0.9
	var d := p.distance_to(meio)
	alvo_jogador.tremor = maxf(alvo_jogador.tremor, clampf(1.0 - d / 12.0, 0.0, 0.8))
	if d < RAIO and get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p, meio, 1)).is_empty():
		alvo_jogador.ferir(dano * (1.0 - 0.5 * d / RAIO), p)

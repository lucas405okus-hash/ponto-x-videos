extends Node3D
# Cenário: usa a luz pré-calculada (light baking) do projeto oficial do Godot.
@onready var world_environment: WorldEnvironment = $WorldEnvironment

func _ready() -> void:
	var gi := LightmapGI.new()
	gi.name = "LightmapGI"
	gi.light_data = load("res://level/level.lmbake")
	add_child(gi)
	$ReflectionProbes.show()
	var e: Environment = world_environment.environment
	e.sdfgi_enabled = false
	e.ssao_enabled = false
	e.ssil_enabled = false
	e.volumetric_fog_enabled = false
	e.glow_enabled = true

func pontos() -> Array[Vector3]:
	var p: Array[Vector3] = []
	for n in $LightmapProbes.get_children():
		p.append((n as Node3D).global_position)
	return p

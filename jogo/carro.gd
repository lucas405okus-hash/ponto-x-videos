class_name Carro extends Node3D
var k := ""
var m := {}
var tinta := ShaderMaterial.new()
var lant: ShaderMaterial
var corpo := MeshInstance3D.new()
var giro := Node3D.new()
var rodas: Array[MeshInstance3D] = []
var farol: SpotLight3D

func _init() -> void:
	tinta.shader = load("res://sombra/pintura.gdshader")
	lant = Pecas.mat("lanterna").duplicate()
	add_child(giro)
	giro.add_child(corpo)
	for i in 4:
		var r := MeshInstance3D.new()
		rodas.append(r)
		(self if i < 2 else giro).add_child(r)

func monta(k_: String, cor: Color, cor2 := Color.WHITE, faixa := 0) -> Carro:
	tinta.set_shader_parameter("cor", cor)
	tinta.set_shader_parameter("cor2", cor2)
	tinta.set_shader_parameter("faixa", float(faixa))
	if k == k_:
		return self
	k = k_
	m = Pecas.medidas(k)
	var d := Pecas.malhas(k)
	corpo.mesh = d.corpo
	for i in d.corpo.get_surface_count():
		var n: String = d.corpo.surface_get_material(i).resource_name if not d.corpo.surface_get_material(i) is ShaderMaterial else ""
		corpo.set_surface_override_material(i, tinta if d.corpo.surface_get_material(i) == Pecas.mat("pintura") or n.begins_with("pintura") else lant if d.corpo.surface_get_material(i) == Pecas.mat("lanterna") else null)
	tinta.set_shader_parameter("portas", Vector4(m.g0, m.g1, m.g2, m.g3))
	giro.position = Vector3(0, m.RR, m.zr)
	corpo.position = -giro.position
	for i in 4:
		rodas[i].mesh = d.roda_t if i < 2 else d.roda_d
	pose(0, 0, 0, 0, 0)
	return self

func luz(liga: bool) -> void:
	if liga and not farol:
		farol = SpotLight3D.new()
		add_child(farol)
		farol.rotation.y = PI
		farol.rotation.x = .07
		farol.spot_range = 48
		farol.spot_angle = 30
		farol.spot_angle_attenuation = .9
		farol.spot_attenuation = .9
		farol.light_energy = 14
		farol.light_color = Color(1, .93, .8)
		farol.shadow_enabled = false
	if farol:
		farol.visible = liga
		farol.position = Vector3(0, m.yFarol+.1, m.F+.15)

func pose(empina: float, inclina: float, gira_d: float, gira_t: float, volante: float) -> void:
	giro.rotation = Vector3(-empina, 0, inclina)
	for i in 4:
		var s := -1.0 if i % 2 else 1.0
		var t := i < 2
		var b := Basis(Vector3.UP, (PI if s < 0 else 0.0)+(0.0 if t else volante))*Basis(Vector3.RIGHT, s*(gira_t if t else gira_d))
		rodas[i].transform = Transform3D(b, Vector3(s*(m.xR if t else m.xF), m.RR if t else m.RF, m.zr if t else m.zf) - (Vector3.ZERO if t else giro.position))

func freio(e: float) -> void:
	lant.set_shader_parameter("forca", e)

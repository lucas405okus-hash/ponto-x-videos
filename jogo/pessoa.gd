class_name Pessoa extends Node3D
# Gente com esqueleto do Blender, animada por conta: andar, correr, parado, conversar, braços cruzados
var esq: Skeleton3D
var malha: MeshInstance3D
var base := {}
var passo := 0.0
var anda := 0.0
var fala := 0.0
var cruza := 0.0
var t := randf()*50
var nome := ""
var pisou := false
var bracos := [0.62, 0.62]
var dir := [Vector3.DOWN, Vector3.DOWN]

func monta(modelo: String, roupa: Vector4) -> Pessoa:
	for c in get_children():
		if c is Light3D:
			continue
		remove_child(c)
		c.queue_free()
	base.clear()
	var r: Node = load("res://modelos/%s.glb" % modelo).instantiate()
	add_child(r)
	esq = r.find_children("*", "Skeleton3D", true, false)[0]
	malha = r.find_children("*", "MeshInstance3D", true, false)[0]
	Pecas.veste(malha.mesh)
	malha.layers = 2
	malha.extra_cull_margin = 1.0
	malha.set_instance_shader_parameter("quem", roupa)
	for i in esq.get_bone_count():
		base[esq.get_bone_name(i)] = [i, esq.get_bone_rest(i).basis.get_rotation_quaternion(), esq.get_bone_global_rest(i).basis.get_rotation_quaternion()]
	for k in 2:
		var l: String = ["_l","_r"][k]
		var d: Vector3 = esq.get_bone_global_rest(base["lowerarm"+l][0]).origin-esq.get_bone_global_rest(base["upperarm"+l][0]).origin
		dir[k] = d.normalized()
		bracos[k] = atan2(absf(d.x), -d.y)-.13
	return self

func gira(osso: String, q: Quaternion) -> void: # rotação nos eixos do corpo, a partir do repouso
	if base.has(osso):
		var b: Array = base[osso]
		esq.set_bone_pose_rotation(b[0], b[1]*(b[2].inverse()*q*b[2]))

func anima(dt: float, vel: float) -> void:
	t += dt
	anda = lerpf(anda, clampf(vel/1.6, 0, 1), minf(1, dt*8))
	var corre := clampf((vel-2)/2.6, 0, 1)
	var antes := sin(passo)
	passo += dt*(vel*2.9 if vel < 2 else 5.8+(vel-2)*1.7)
	pisou = anda > .3 and signf(antes) != signf(sin(passo))
	var amp := anda*lerpf(.42, .78, corre)
	var X := Vector3.RIGHT
	for k in 2:
		var l: String = ["_l","_r"][k]
		var s := 1.0 if k == 0 else -1.0
		var p := passo+(0.0 if k == 0 else PI)
		var f := amp*sin(p)
		var joelho := anda*.12+1.15*amp*maxf(0, cos(p))
		gira("thigh"+l, Quaternion(X, -f-corre*.14*anda))
		gira("calf"+l, Quaternion(X, joelho+.03))
		gira("foot"+l, Quaternion(X, clampf(f-joelho*.45, -.5, .35)))
		var resp := sin(t*1.5)*.02
		var g := fala*(.5+.5*sin(t*(2.1+k*.7)+k*2.0))
		var ab: float = bracos[k]
		var cot := .22+.9*corre*anda+.25*anda+g*1.15+cruza*1.5
		gira("upperarm"+l, Quaternion(X, f*.75*(1-cruza)-g*.3-cruza*.38)*Quaternion(Vector3.BACK, -s*(ab+resp))*Quaternion(dir[k], s*(.3+g*.25+cruza*1.15)))
		gira("lowerarm"+l, Quaternion(dir[k].cross(Vector3.BACK).normalized(), cot))
	gira("spine_01", Quaternion(X, .05*anda+.16*corre))
	gira("spine_02", Quaternion(Vector3.UP, amp*.22*sin(passo))*Quaternion(X, sin(t*1.5)*.012))
	gira("neck_01", Quaternion(Vector3.UP, sin(t*.37)*.22*(1-anda)*(1-fala))*Quaternion(X, sin(t*2.3)*.05*fala-.1*corre))
	esq.position.y = -absf(sin(passo))*amp*.07

func olha(p: Vector3, dt: float) -> void:
	var d := p-global_position
	rotation.y = lerp_angle(rotation.y, atan2(d.x, d.z), minf(1, dt*5))

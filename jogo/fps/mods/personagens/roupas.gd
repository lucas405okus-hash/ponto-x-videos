extends RefCounted
# Roupas soltas (capa, sobretudo, saia, cachecol): malha feita na hora em volta do corpo, presa a correntes de ossos
# que o SpringBoneSimulator3D do Godot balança. Frente do modelo = +Z; ângulo 0 = frente, 180 = costas.
const PECAS := {
	"capa": [{osso = "spine_03", de = 108.0, ate = 252.0, cima = ["neck_01", -0.035], baixo = ["calf_l", -0.06], folga = 0.03, abre = 0.12, prega = 0.018, ondas = 7, col = 25, lin = 13, cor = 5, elos = 5}],
	"sobretudo": [{osso = "pelvis", de = 32.0, ate = 328.0, cima = ["pelvis", 0.10], baixo = ["calf_l", 0.05], folga = 0.022, abre = 0.10, prega = 0.010, ondas = 9, col = 37, lin = 10, cor = 9, elos = 4}],
	"saia": [{osso = "pelvis", de = 0.0, ate = 360.0, cima = ["pelvis", 0.09], baixo = ["thigh_l", -0.20], folga = 0.020, abre = 0.13, prega = 0.016, ondas = 20, col = 81, lin = 7, cor = 10, elos = 3}],
	"cachecol": [
		{osso = "neck_01", de = 0.0, ate = 360.0, cima = ["neck_01", 0.050], baixo = ["neck_01", -0.030], folga = 0.030, abre = 0.018, prega = 0.006, ondas = 5, col = 33, lin = 5, cor = 0, elos = 0},
		{osso = "spine_03", de = 150.0, ate = 186.0, cima = ["neck_01", -0.005], baixo = ["pelvis", -0.10], folga = 0.045, abre = 0.05, prega = 0.006, ondas = 2, col = 7, lin = 13, cor = 1, elos = 6, reta = 0.055},
		{osso = "spine_03", de = 190.0, ate = 222.0, cima = ["neck_01", -0.005], baixo = ["pelvis", 0.06], folga = 0.050, abre = 0.05, prega = 0.006, ondas = 2, col = 7, lin = 11, cor = 1, elos = 5, reta = 0.05},
	],
}
const CORPO := [["thigh_l", "calf_l", 0.088], ["thigh_r", "calf_r", 0.088], ["calf_l", "foot_l", 0.066], ["calf_r", "foot_r", 0.066], ["spine_01", "neck_01", 0.115]]
var medidas := {}
var malhas := {}

# distância do eixo do corpo até a pele/roupa, por altura (4 cm) e ângulo (15 graus), sem os braços
func _medir(nome: String, esq: Skeleton3D, o: MeshInstance3D) -> Dictionary:
	if medidas.has(nome):
		return medidas[nome]
	var a := o.mesh.surface_get_arrays(0)
	var pos: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var ossos: PackedInt32Array = a[Mesh.ARRAY_BONES]
	var pesos: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
	var braco := {}
	for i in o.skin.get_bind_count():
		var n := String(o.skin.get_bind_name(i))
		if n == "":
			n = esq.get_bone_name(o.skin.get_bind_bone(i))
		for p: String in ["upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb", "clavicle", "arma"]:
			if n.begins_with(p):
				braco[i] = true
	var eixo := esq.get_bone_global_rest(esq.find_bone("spine_02")).origin.z
	var passo := ossos.size() / pos.size()
	var m := {eixo = eixo}
	for i in pos.size():
		var fora := 0.0
		for k in passo:
			if braco.has(ossos[i * passo + k]):
				fora += pesos[i * passo + k]
		if fora > 0.35:
			continue
		var v := pos[i]
		var c := Vector2i(roundi(v.y / 0.04), posmod(roundi(rad_to_deg(atan2(v.x, v.z - eixo)) / 15.0), 24))
		m[c] = maxf(m.get(c, 0.0), Vector2(v.x, v.z - eixo).length())
	medidas[nome] = m
	return m

func _raio(m: Dictionary, y: float, ang: float) -> float:
	var r := 0.05
	var a := roundi(ang / 15.0)
	for dy in [-1, 0, 1]:
		for da in [-1, 0, 1]:
			r = maxf(r, m.get(Vector2i(roundi(y / 0.04) + dy, posmod(a + da, 24)), 0.0))
	return r

func vestir(c: Node3D, nome: String, peca: String, cor: Color, forro: Color, borda: Color, mat: ShaderMaterial) -> void:
	var esq: Skeleton3D = c.find_children("*", "Skeleton3D", true, false)[0]
	var corpo: MeshInstance3D
	for o: MeshInstance3D in esq.find_children("*", "MeshInstance3D", true, false):
		if o.skin and o.mesh.surface_get_material(0).resource_name == "anime":
			corpo = o
	var med := _medir(nome, esq, corpo)
	var mola := SpringBoneSimulator3D.new()
	mola.name = "molas"
	var correntes := []
	var n := 0
	for p: Dictionary in PECAS[peca]:
		_peca(esq, med, p, "pano%d" % n, [nome, peca, n, cor, forro, borda], correntes, mat)
		n += 1
	esq.add_child(mola)
	mola.setting_count = correntes.size()
	for i in correntes.size():
		var k: Array = correntes[i]
		mola.set_root_bone_name(i, k[0])
		mola.set_end_bone_name(i, k[1])
		mola.set_extend_end_bone(i, true)
		mola.set_end_bone_length(i, k[2])
		mola.set_radius(i, 0.018)
		mola.set_stiffness(i, 0.55)
		mola.set_drag(i, 0.28)
		mola.set_gravity(i, 0.55)
		mola.set_enable_all_child_collisions(i, true)
	for q: Array in CORPO:
		var a := esq.find_bone(q[0])
		var b := esq.find_bone(q[1])
		var d := esq.get_bone_global_rest(b).origin - esq.get_bone_global_rest(a).origin
		var f := SpringBoneCollisionCapsule3D.new()
		f.radius = q[2]
		f.height = d.length() + float(q[2])
		mola.add_child(f)
		f.bone_name = q[0]
		var local := esq.get_bone_global_rest(a).basis.inverse() * d
		f.position_offset = local * 0.5
		f.rotation_offset = Quaternion(Vector3.UP, local.normalized())

func _peca(esq: Skeleton3D, med: Dictionary, p: Dictionary, id: String, chave: Array, correntes: Array, mat: ShaderMaterial) -> void:
	var alto := func(q: Array) -> float: return esq.get_bone_global_rest(esq.find_bone(q[0])).origin.y + float(q[1])
	var y0: float = alto.call(p.cima)
	var y1: float = alto.call(p.baixo)
	var eixo: float = med.eixo
	var base := esq.find_bone(p.osso)
	# ponto do pano em (ângulo, descida 0 a 1): nunca volta para dentro ao descer
	var ponto := func(ang: float, t: float) -> Vector3:
		var r := 0.0
		for i in 9:
			var s := t * i / 8.0
			r = maxf(r, _raio(med, lerpf(y0, y1, s), ang) + float(p.folga))
		r += float(p.abre) * t * t + float(p.prega) * (0.25 + t) * sin(deg_to_rad(ang) * float(p.ondas))
		var g := deg_to_rad(ang)
		if p.has("reta"):
			var meio := deg_to_rad((p.de + p.ate) * 0.5)
			var f: float = (ang - (p.de + p.ate) * 0.5) / ((p.ate - p.de) * 0.5)
			var d := Vector3(sin(meio), 0, cos(meio))
			return Vector3(0, lerpf(y0, y1, t), eixo) + d * r + Vector3(cos(meio), 0, -sin(meio)) * f * float(p.reta) * (0.7 + 0.5 * t)
		return Vector3(sin(g) * r, lerpf(y0, y1, t), eixo + cos(g) * r)
	var volta: bool = p.ate - p.de >= 359.0
	var nomes := []
	for k in int(p.cor):
		var ang: float = lerpf(p.de, p.ate, (k + (0.0 if volta else 0.5)) / float(p.cor)) if p.cor > 1 or not volta else 180.0
		var pai := base
		var linha := []
		for e in int(p.elos):
			var nb := "%s_%d_%d" % [id, k, e]
			var i := esq.add_bone(nb)
			esq.set_bone_parent(i, pai)
			var g := Transform3D(Basis(), ponto.call(ang, float(e) / p.elos))
			var loc: Transform3D = esq.get_bone_global_rest(pai).affine_inverse() * g
			esq.set_bone_rest(i, loc)
			esq.set_bone_pose(i, loc)
			linha.append(nb)
			pai = i
		nomes.append(linha)
		if linha.size() > 0:
			correntes.append([linha[0], linha[-1], ponto.call(ang, 1.0).distance_to(ponto.call(ang, float(p.elos - 1) / p.elos))])
	var pele := Skin.new()
	pele.add_named_bind(p.osso, esq.get_bone_global_rest(base).affine_inverse())
	var bind := {}
	for l: Array in nomes:
		for nb: String in l:
			bind[nb] = pele.get_bind_count()
			pele.add_named_bind(nb, esq.get_bone_global_rest(esq.find_bone(nb)).affine_inverse())
	if not malhas.has(chave):
		malhas[chave] = _malha(p, ponto, nomes, bind, chave[3], chave[4], chave[5], volta, eixo)
	var o := MeshInstance3D.new()
	o.name = id
	o.mesh = malhas[chave]
	o.skin = pele
	o.material_override = mat
	esq.add_child(o)
	o.skeleton = NodePath("..")

func _malha(p: Dictionary, ponto: Callable, nomes: Array, bind: Dictionary, cor: Color, forro: Color, borda: Color, volta: bool, eixo: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var cols := int(p.col)
	var lins := int(p.lin)
	for lado in 2:
		st.set_smooth_group(lado)
		for l in lins:
			var t := float(l) / (lins - 1)
			for c in cols:
				var u := float(c) / (cols - 1)
				var v: Vector3 = ponto.call(lerpf(p.de, p.ate, u), t)
				if lado == 1:
					v -= Vector3(v.x, 0, v.z - eixo).normalized() * 0.006
				var na_borda := l >= lins - 2 or (not volta and (c == 0 or c == cols - 1))
				st.set_color((borda if na_borda else cor) if lado == 0 else forro)
				var os := PackedInt32Array([0, 0, 0, 0])
				var ps := PackedFloat32Array([1, 0, 0, 0])
				if not nomes.is_empty():
					var fk := u * nomes.size() - (0.0 if volta else 0.5)
					var k0 := posmod(floori(fk), nomes.size()) if volta else clampi(floori(fk), 0, nomes.size() - 1)
					var k1 := posmod(k0 + 1, nomes.size()) if volta else mini(k0 + 1, nomes.size() - 1)
					var f := clampf(fk - floorf(fk), 0.0, 1.0) if fk >= 0.0 else 0.0
					var fe := t * int(p.elos) - 0.5
					var e0 := floori(fe)
					var g := fe - e0
					ps = PackedFloat32Array([(1 - f) * (1 - g), (1 - f) * g, f * (1 - g), f * g])
					for q in 4:
						var e := mini(e0 + q % 2, int(p.elos) - 1)
						os[q] = 0 if e < 0 else int(bind[nomes[k0 if q < 2 else k1][e]])
				st.set_bones(os)
				st.set_weights(ps)
				st.add_vertex(v)
	var n := cols * lins
	for l in lins - 1:
		for c in cols - 1:
			var i := l * cols + c
			for q: int in [i, i + 1, i + cols, i + 1, i + cols + 1, i + cols]:
				st.add_index(q)
			for q: int in [i, i + cols, i + 1, i + 1, i + cols, i + cols + 1]:
				st.add_index(q + n)
	# fecha a barra e as beiradas
	var fechar := func(a: int, b: int) -> void:
		for q: int in [a, b, a + n, b, b + n, a + n]:
			st.add_index(q)
	for c in cols - 1:
		fechar.call((lins - 1) * cols + c, (lins - 1) * cols + c + 1)
	if not volta:
		for l in lins - 1:
			fechar.call((l + 1) * cols, l * cols)
			fechar.call(l * cols + cols - 1, (l + 1) * cols + cols - 1)
	st.generate_normals()
	return st.commit()

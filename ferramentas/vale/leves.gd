extends SceneTree
# leves.gd: tira do mapa e das armas as versões leves (metade e um quarto) usadas nos níveis baixos e na sombra.
# Rodar no projeto, sem imagem: godot --headless --path . --script <este arquivo>
# construção e paredão ficam completos: já são leves e perder um batente ou uma cobertura aparece
const TIPOS := ["kit", "pedra", "mid_cargo_box", "cofre"]

func _enxuta(m: Mesh, ind: PackedInt32Array) -> ArrayMesh:
	var a := m.surface_get_arrays(0)
	var n: int = a[Mesh.ARRAY_VERTEX].size()
	var novo := PackedInt32Array()
	novo.resize(n)
	novo.fill(-1)
	var usa := PackedInt32Array()
	var ii := PackedInt32Array()
	for i in ind:
		if novo[i] < 0:
			novo[i] = usa.size()
			usa.append(i)
		ii.append(novo[i])
	for k in Mesh.ARRAY_MAX:
		if k == Mesh.ARRAY_INDEX or a[k] == null or a[k].is_empty():
			continue
		var passo: int = a[k].size() / n
		var s: Variant = a[k].duplicate()
		s.resize(usa.size() * passo)
		for j in usa.size():
			for p in passo:
				s[j * passo + p] = a[k][usa[j] * passo + p]
		a[k] = s
	a[Mesh.ARRAY_INDEX] = ii
	var im := ImporterMesh.new()
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, "", m.surface_get_format(0))
	im.generate_lods(60.0, 0.0, [])
	return im.get_mesh()

# separa os objetos juntados na malha (vértices na mesma posição são o mesmo objeto)
func _ilhas(pos: PackedVector3Array, ind: PackedInt32Array) -> Array:
	var pai := PackedInt32Array()
	pai.resize(pos.size())
	var visto := {}
	for i in pos.size():
		var c := Vector3i((pos[i] * 1000.0).round())
		pai[i] = visto.get_or_add(c, i)
	var raiz := func(i: int) -> int:
		while pai[i] != i:
			pai[i] = pai[pai[i]]
			i = pai[i]
		return i
	for k in range(0, ind.size(), 3):
		var a: int = raiz.call(ind[k])
		pai[raiz.call(ind[k + 1])] = a
		pai[raiz.call(ind[k + 2])] = a
	var grupos := {}
	for k in range(0, ind.size(), 3):
		var a: int = raiz.call(ind[k])
		if not grupos.has(a):
			grupos[a] = []
		grupos[a].append_array([ind[k], ind[k + 1], ind[k + 2]])
	return grupos.values()

# pedra: junta os vértices vizinhos de cada pedra numa grade proporcional ao tamanho dela. Nenhuma some e a forma fica.
func _pedra(m: Mesh, grade: float) -> ArrayMesh:
	var a := m.surface_get_arrays(0)
	var pos: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var nor: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var ind := PackedInt32Array()
	for g: Array in _ilhas(pos, a[Mesh.ARRAY_INDEX]):
		var cx := AABB(pos[g[0]], Vector3.ZERO)
		for i: int in g:
			cx = cx.expand(pos[i])
		var passo := cx.size.length() * grade
		# recortes da textura: vértices ligados pelo mesmo índice
		var pai := {}
		var raiz := func(i: int) -> int:
			while pai.get_or_add(i, i) != i:
				i = pai[i]
			return i
		for k in range(0, g.size(), 3):
			var r: int = raiz.call(g[k])
			pai[raiz.call(g[k + 1])] = r
			pai[raiz.call(g[k + 2])] = r
		var soma := {}
		var chave := {}
		var visto := {}
		for i: int in g:
			if visto.has(i):
				continue
			visto[i] = true
			var c := Vector3i(((pos[i] - cx.position) / passo).round())
			var s: Array = soma.get_or_add(c, [Vector3.ZERO, Vector3.ZERO, 0])
			s[0] += pos[i]
			s[1] += nor[i]
			s[2] += 1
			chave[i] = [c, raiz.call(i)]
		var rep := {}
		for i: int in chave:
			var k := "%s|%s" % chave[i]
			var meio: Vector3 = soma[chave[i][0]][0] / soma[chave[i][0]][2]
			if not rep.has(k) or pos[i].distance_to(meio) < pos[rep[k]].distance_to(meio):
				rep[k] = i
		for k in range(0, g.size(), 3):
			var c := [chave[g[k]], chave[g[k + 1]], chave[g[k + 2]]]
			if c[0][0] == c[1][0] or c[1][0] == c[2][0] or c[0][0] == c[2][0]:
				continue
			for x: Array in c:
				ind.append(rep["%s|%s" % x])
		for k: String in rep:
			var i: int = rep[k]
			var s: Array = soma[chave[i][0]]
			pos[i] = s[0] / s[2]
			nor[i] = s[1].normalized()
	a[Mesh.ARRAY_VERTEX] = pos
	a[Mesh.ARRAY_NORMAL] = nor
	var im := ImporterMesh.new()
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, "", m.surface_get_format(0))
	return _enxuta(im.get_mesh(), ind)

func _niveis(m: Mesh) -> Array:
	var a := m.surface_get_arrays(0)
	var im := ImporterMesh.new()
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, "", m.surface_get_format(0))
	im.generate_lods(60.0, 0.0, [])
	var tudo: int = a[Mesh.ARRAY_INDEX].size()
	var saida := []
	for alvo: float in [0.5, 0.25]:
		var melhor: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		for i in im.get_surface_lod_count(0):
			var q := im.get_surface_lod_indices(0, i)
			if absf(q.size() - tudo * alvo) < absf(melhor.size() - tudo * alvo):
				melhor = q
		saida.append(_enxuta(m, melhor))
	return saida

func _init() -> void:
	var r := Resource.new()
	var lista := []
	for q: Dictionary in load("res://fps/recursos/vale/mapa_1.res").get_meta("malhas"):
		var nome: String = q.tag.get_slice("@", 0).get_slice("#", 0)
		var v := []
		if nome == "pedra":
			v = [_pedra(q.malha, 0.075), _pedra(q.malha, 0.12)]
		elif nome in TIPOS:
			v = _niveis(q.malha)
		lista.append(v)
		if not v.is_empty():
			print(q.tag, " ", q.malha.surface_get_array_index_len(0) / 3, " -> ", v[0].surface_get_array_index_len(0) / 3, " / ", v[1].surface_get_array_index_len(0) / 3)
	r.set_meta("malhas", lista)
	ResourceSaver.save(r, "res://fps/recursos/vale/leves.res", ResourceSaver.FLAG_COMPRESS)
	var w := Resource.new()
	var mapa := {}
	for o: MeshInstance3D in load("res://fps/recursos/armas/armas.glb").instantiate().find_children("*", "MeshInstance3D", true, false):
		if o.mesh.surface_get_array_index_len(0) > 6000:
			mapa[String(o.name)] = _niveis(o.mesh)
			print(o.name, " ", o.mesh.get_surface_count(), " ", o.mesh.surface_get_array_index_len(0) / 3, " -> ", mapa[String(o.name)][0].surface_get_array_index_len(0) / 3, " / ", mapa[String(o.name)][1].surface_get_array_index_len(0) / 3)
	w.set_meta("malhas", mapa)
	ResourceSaver.save(w, "res://fps/recursos/armas/leves.res", ResourceSaver.FLAG_COMPRESS)
	quit()

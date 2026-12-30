extends SceneTree
# simplifica.gd <entrada> <saida.json>: escolhe, para cada malha, o nível do meshoptimizer mais perto do alvo
func _init() -> void:
	var arg := OS.get_cmdline_user_args()
	var L: GDScript = load(arg[2])
	var d: Dictionary = L.le(arg[0])
	var s := {}
	for k: String in d:
		if not k.ends_with("|alvo"):
			continue
		var n := k.trim_suffix("|alvo")
		var im := ImporterMesh.new()
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, L.malha(d, n))
		im.generate_lods(60.0, 0.0, [])
		var melhor: PackedInt32Array = d[n + "|i"]
		for i in im.get_surface_lod_count(0):
			var q := im.get_surface_lod_indices(0, i)
			if q.size() / 3 >= int(d[k]) * 0.8:
				melhor = q
		s[n] = Array(melhor)
	var f := FileAccess.open(arg[1], FileAccess.WRITE)
	f.store_string(JSON.stringify(s))
	f.close()
	quit()

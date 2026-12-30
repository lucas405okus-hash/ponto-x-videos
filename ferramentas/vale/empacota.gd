extends SceneTree
# empacota.gd <trabalho> <semente> <leitor>: malhas com LOD e atributos comprimidos, colisão e dados num .res só
const DESTINO := "res://fps/recursos/vale/"
func malha(L: GDScript, d: Dictionary, n: String, tangente: bool, lod := true) -> ArrayMesh:
	var a: Array = L.malha(d, n)
	if tangente:
		var st := SurfaceTool.new()
		st.create_from_arrays(a)
		st.generate_tangents()
		a = st.commit_to_arrays()
	var im := ImporterMesh.new()
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, null, "", Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	if lod:
		im.generate_lods(25.0, 60.0, [])
	return im.get_mesh()
func _init() -> void:
	var arg := OS.get_cmdline_user_args()
	var L: GDScript = load(arg[2])
	var d: Dictionary = L.le(arg[0] + "/mapa_" + arg[1])
	var r := Resource.new()
	var terra: Array[ArrayMesh] = []
	for i in int(d.blocos):
		terra.append(malha(L, d, "terra%d" % i, false))
	r.set_meta("terra", terra)
	r.set_meta("serra", malha(L, d, "serra", false, false))
	r.set_meta("agua", malha(L, d, "agua", false, false))
	var ms := []
	for m: Array in d.malhas:
		ms.append({tag = m[1], malha = malha(L, d, m[0], true)})
	r.set_meta("malhas", ms)
	for k: String in ["alturas", "pontos", "ligas", "caixas", "oclusores", "cascos", "cascos_n", "troncos"]:
		r.set_meta(k, d[k])
	r.set_meta("nx", int(d.nx))
	r.set_meta("nz", int(d.nz))
	r.set_meta("agua_y", float(d.agua))
	r.set_meta("luzes", d.luzes)
	r.set_meta("bases", d.bases)
	var mm := []
	for m: Array in d.mm:
		mm.append({malha = m[0], tipo = m[1], dados = d[m[2]]})
	r.set_meta("mm", mm)
	print("MAPA ", ResourceSaver.save(r, DESTINO + "mapa_%s.res" % arg[1], ResourceSaver.FLAG_COMPRESS))
	d = L.le(arg[0] + "/plantas")
	var p := Resource.new()
	for k: String in d:
		if k.ends_with("|p"):
			p.set_meta(k.trim_suffix("|p"), malha(L, d, k.trim_suffix("|p"), true, false))
	print("PLANTAS ", ResourceSaver.save(p, DESTINO + "plantas.res", ResourceSaver.FLAG_COMPRESS))
	quit()

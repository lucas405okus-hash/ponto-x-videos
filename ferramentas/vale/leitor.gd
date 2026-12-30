extends RefCounted
# lê o par .json/.bin feito por pacote.py
static func le(arq: String) -> Dictionary:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(arq + ".json"))
	var b := FileAccess.get_file_as_bytes(arq + ".bin")
	var r := {}
	for k: String in j:
		var v: Dictionary = j[k]
		if not v.has("t"):
			r[k] = v.v
			continue
		var p := b.slice(int(v.o), int(v.o) + int(v.n))
		match v.t:
			"f4":
				var c := int(v.f[-1]) if v.f.size() > 1 else 1
				var f := p.to_float32_array()
				r[k] = p.to_vector3_array() if c == 3 and v.f.size() == 2 else (p.to_vector2_array() if c == 2 and v.f.size() == 2 else f)
			"i4": r[k] = p.to_int32_array()
			_: r[k] = p
	return r

static func malha(d: Dictionary, nome: String) -> Array:
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = d[nome + "|p"]
	a[Mesh.ARRAY_NORMAL] = d[nome + "|n"]
	if d.has(nome + "|uv"):
		a[Mesh.ARRAY_TEX_UV] = d[nome + "|uv"]
	if d.has(nome + "|u2"):
		a[Mesh.ARRAY_TEX_UV2] = d[nome + "|u2"]
	if d.has(nome + "|c"):
		var f: PackedFloat32Array = d[nome + "|c"]
		var c := PackedColorArray()
		c.resize(f.size() / 4)
		for i in c.size():
			c[i] = Color(f[i * 4], f[i * 4 + 1], f[i * 4 + 2], f[i * 4 + 3])
		a[Mesh.ARRAY_COLOR] = c
	a[Mesh.ARRAY_INDEX] = d[nome + "|i"]
	return a

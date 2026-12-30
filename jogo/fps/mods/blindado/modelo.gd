extends RefCounted
# Malhas do blindado: placas chanfradas combinadas por SurfaceTool, geradas uma vez só.
const VERDE := Color(0.26, 0.35, 0.2, 0.55)
const VERDE_ESC := Color(0.16, 0.22, 0.14, 0.55)
const LARANJA := Color(0.93, 0.45, 0.08, 0.35)
const METAL := Color(0.36, 0.37, 0.38, 0.9)
const PRETO := Color(0.09, 0.09, 0.1, 0.7)

const ARMADURA := """
shader_type spatial;
uniform sampler2D desgaste : filter_linear_mipmap, repeat_enable;
varying vec3 p;
varying vec3 n;
void vertex() {
	p = VERTEX;
	n = NORMAL;
}
void fragment() {
	vec3 w = abs(n);
	vec2 uv = w.x > w.y && w.x > w.z ? p.zy : (w.y > w.z ? p.xz : p.xy);
	vec3 d = texture(desgaste, uv * 1.3).rgb;
	vec3 c = pow(COLOR.rgb, vec3(1.7)) * (0.7 + 0.8 * d.r);
	ALBEDO = mix(c, vec3(0.22, 0.2, 0.17), d.g * 0.85);
	METALLIC = mix(COLOR.a * 0.45, 0.8, d.g);
	ROUGHNESS = 0.32 + 0.4 * d.b;
	// contorno fraco para o vulto não sumir no escuro
	EMISSION = ALBEDO * (0.14 + 0.8 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0));
}
"""

static var _cache := {}

static func material() -> ShaderMaterial:
	if not _cache.has("mat"):
		var s := Shader.new()
		s.code = ARMADURA
		var m := ShaderMaterial.new()
		m.shader = s
		m.set_shader_parameter("desgaste", load("res://fps/recursos/blindado/desgaste.png"))
		_cache.mat = m
	return _cache.mat

static func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, centro: Vector3, cor: Color) -> void:
	var n := (b - a).cross(c - a)
	if n.dot((a + b + c) / 3.0 - centro) > 0.0:
		var x := b
		b = c
		c = x
	else:
		n = -n
	n = n.normalized()
	for v: Vector3 in [a, b, c]:
		st.set_color(cor)
		st.set_normal(n)
		st.add_vertex(v)

static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, centro: Vector3, cor: Color) -> void:
	_tri(st, a, b, c, centro, cor)
	_tri(st, a, c, d, centro, cor)

# caixa com as arestas chanfradas (44 triângulos)
static func placa(st: SurfaceTool, pos: Vector3, tam: Vector3, cor: Color, rot := Vector3.ZERO, chanfro := 0.03) -> void:
	var x := Transform3D(Basis.from_euler(rot), pos)
	var h := tam * 0.5
	var b := minf(chanfro, minf(h.x, minf(h.y, h.z)) * 0.8)
	var v := func(s: Vector3, eixo: int) -> Vector3:
		var p := (h - Vector3.ONE * b) * s
		p[eixo] = h[eixo] * s[eixo]
		return x * p
	for e in 3:
		var u := (e + 1) % 3
		var w := (e + 2) % 3
		for s: float in [-1.0, 1.0]:
			var q: Array[Vector3] = []
			for par: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				var k := Vector3.ZERO
				k[e] = s
				k[u] = par.x
				k[w] = par.y
				q.append(v.call(k, e))
			_quad(st, q[0], q[1], q[2], q[3], pos, cor)
		for su: float in [-1.0, 1.0]:
			for sw: float in [-1.0, 1.0]:
				var k0 := Vector3.ZERO
				k0[u] = su
				k0[w] = sw
				k0[e] = -1.0
				var k1 := k0
				k1[e] = 1.0
				_quad(st, v.call(k0, u), v.call(k1, u), v.call(k1, w), v.call(k0, w), pos, cor)
	for i in 8:
		var k := Vector3(1 if i & 1 else -1, 1 if i & 2 else -1, 1 if i & 4 else -1)
		_tri(st, v.call(k, 0), v.call(k, 1), v.call(k, 2), pos, cor)

# cilindro de eixo Y com bordas chanfradas
static func tubo(st: SurfaceTool, pos: Vector3, raio: float, alt: float, cor: Color, rot := Vector3.ZERO, lados := 10, chanfro := 0.02) -> void:
	var x := Transform3D(Basis.from_euler(rot), pos)
	var aneis := [Vector2(raio - chanfro, -alt * 0.5), Vector2(raio, -alt * 0.5 + chanfro), Vector2(raio, alt * 0.5 - chanfro), Vector2(raio - chanfro, alt * 0.5)]
	var p := func(i: int, a: Vector2) -> Vector3:
		var g := TAU * i / lados
		return x * Vector3(cos(g) * a.x, a.y, sin(g) * a.x)
	for i in lados:
		for k in 3:
			_quad(st, p.call(i, aneis[k]), p.call(i + 1, aneis[k]), p.call(i + 1, aneis[k + 1]), p.call(i, aneis[k + 1]), pos, cor)
	for i in range(1, lados - 1):
		for k: int in [0, 3]:
			_tri(st, p.call(0, aneis[k]), p.call(i, aneis[k]), p.call(i + 1, aneis[k]), pos, cor)

static func malha(nome: String) -> ArrayMesh:
	if _cache.has(nome):
		return _cache[nome]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	match nome:
		"tronco": _tronco(st)
		"quadril": _quadril(st)
		"coxa": _coxa(st)
		"canela": _canela(st)
		"canhao": _canhao(st)
		"braco": _braco(st)
	st.set_material(material())
	_cache[nome] = st.commit()
	return _cache[nome]

# origem no quadril; frente em +Z
static func _tronco(st: SurfaceTool) -> void:
	tubo(st, Vector3(0, 0.12, 0), 0.22, 0.22, PRETO)
	placa(st, Vector3(0, 0.34, 0.02), Vector3(0.62, 0.3, 0.46), VERDE_ESC, Vector3.ZERO, 0.06)
	placa(st, Vector3(0, 0.66, 0), Vector3(0.9, 0.46, 0.56), VERDE, Vector3.ZERO, 0.09)
	# peitoral em duas placas inclinadas
	for s: float in [-1.0, 1.0]:
		placa(st, Vector3(0.21 * s, 0.68, 0.3), Vector3(0.4, 0.38, 0.09), VERDE, Vector3(-0.12, 0.22 * s, 0), 0.035)
		placa(st, Vector3(0.25 * s, 0.82, 0.355), Vector3(0.22, 0.045, 0.03), LARANJA, Vector3(-0.12, 0.22 * s, -0.2 * s), 0.012)
		# ombreiras
		placa(st, Vector3(0.58 * s, 0.86, 0), Vector3(0.36, 0.24, 0.52), VERDE, Vector3(0, 0, -0.22 * s), 0.08)
		placa(st, Vector3(0.6 * s, 1.0, 0), Vector3(0.28, 0.06, 0.44), LARANJA, Vector3(0, 0, -0.22 * s), 0.025)
		placa(st, Vector3(0.5 * s, 0.66, 0), Vector3(0.18, 0.2, 0.22), PRETO)
		for i in 3:
			tubo(st, Vector3(0.7 * s, 0.8, -0.17 + 0.17 * i), 0.028, 0.08, METAL, Vector3(0, 0, PI * 0.5), 6, 0.008)
		# escapamentos
		tubo(st, Vector3(0.34 * s, 1.02, -0.27), 0.065, 0.3, METAL, Vector3(-0.25, 0, 0), 8)
		tubo(st, Vector3(0.34 * s, 1.17, -0.31), 0.045, 0.04, PRETO, Vector3(-0.25, 0, 0), 8, 0.008)
	for i in 3:
		placa(st, Vector3(0, 0.3 + 0.075 * i, 0.265), Vector3(0.34, 0.04, 0.04), METAL, Vector3.ZERO, 0.012)
	# gola e cabeça baixa
	placa(st, Vector3(0, 0.93, 0.02), Vector3(0.48, 0.1, 0.44), VERDE_ESC, Vector3.ZERO, 0.04)
	placa(st, Vector3(0, 1.08, 0.08), Vector3(0.3, 0.2, 0.3), VERDE, Vector3.ZERO, 0.07)
	placa(st, Vector3(0, 1.185, 0.09), Vector3(0.34, 0.07, 0.34), VERDE_ESC, Vector3(0.1, 0, 0), 0.03)
	placa(st, Vector3(0, 1.085, 0.23), Vector3(0.22, 0.075, 0.03), PRETO, Vector3.ZERO, 0.01)
	tubo(st, Vector3(0.13, 1.24, 0.0), 0.012, 0.14, METAL, Vector3.ZERO, 5, 0.004)
	# suporte do tanque
	placa(st, Vector3(0, 0.56, -0.31), Vector3(0.6, 0.6, 0.08), PRETO)
	for y: float in [0.3, 0.82]:
		placa(st, Vector3(0, y, -0.44), Vector3(0.58, 0.07, 0.3), METAL, Vector3.ZERO, 0.02)
	for s: float in [-1.0, 1.0]:
		placa(st, Vector3(0.3 * s, 0.56, -0.42), Vector3(0.07, 0.56, 0.22), VERDE_ESC)
		tubo(st, Vector3(0.14 * s, 0.56, -0.48), 0.115, 0.5, LARANJA, Vector3.ZERO, 12, 0.04)
		tubo(st, Vector3(0.14 * s, 0.84, -0.48), 0.04, 0.08, METAL, Vector3.ZERO, 8, 0.01)

static func _quadril(st: SurfaceTool) -> void:
	placa(st, Vector3(0, 0.0, 0), Vector3(0.54, 0.2, 0.36), VERDE_ESC, Vector3.ZERO, 0.05)
	placa(st, Vector3(0, -0.07, 0.2), Vector3(0.24, 0.24, 0.06), VERDE, Vector3(-0.2, 0, 0))
	placa(st, Vector3(0, -0.03, 0.235), Vector3(0.14, 0.035, 0.03), LARANJA, Vector3(-0.2, 0, 0), 0.01)
	for s: float in [-1.0, 1.0]:
		tubo(st, Vector3(0.3 * s, -0.02, 0), 0.11, 0.14, METAL, Vector3(0, 0, PI * 0.5))

# origem na junta do quadril, desce 0,48
static func _coxa(st: SurfaceTool) -> void:
	placa(st, Vector3(0, -0.22, 0), Vector3(0.2, 0.46, 0.22), PRETO)
	placa(st, Vector3(0, -0.2, 0.11), Vector3(0.3, 0.38, 0.12), VERDE, Vector3(-0.06, 0, 0), 0.045)
	placa(st, Vector3(0, -0.2, -0.11), Vector3(0.24, 0.3, 0.07), VERDE_ESC)
	placa(st, Vector3(0, -0.11, 0.18), Vector3(0.2, 0.04, 0.02), LARANJA, Vector3(-0.06, 0, 0), 0.008)
	tubo(st, Vector3(0, -0.48, 0), 0.1, 0.3, METAL, Vector3(0, 0, PI * 0.5))

# origem no joelho; o pé termina em -0,57
static func _canela(st: SurfaceTool) -> void:
	placa(st, Vector3(0, -0.02, 0.15), Vector3(0.24, 0.2, 0.1), LARANJA, Vector3(-0.15, 0, 0), 0.04)
	placa(st, Vector3(0, -0.24, 0), Vector3(0.18, 0.4, 0.2), PRETO)
	placa(st, Vector3(0, -0.27, 0.08), Vector3(0.3, 0.36, 0.18), VERDE, Vector3(0.05, 0, 0), 0.06)
	tubo(st, Vector3(0, -0.24, -0.14), 0.035, 0.38, METAL, Vector3(0.1, 0, 0), 8, 0.008)
	tubo(st, Vector3(0, -0.45, 0), 0.085, 0.24, METAL, Vector3(0, 0, PI * 0.5))
	placa(st, Vector3(0, -0.52, 0.06), Vector3(0.34, 0.1, 0.48), VERDE_ESC, Vector3.ZERO, 0.04)
	placa(st, Vector3(0, -0.54, 0.31), Vector3(0.3, 0.06, 0.1), METAL, Vector3.ZERO, 0.02)

# origem no ombro; a boca fica em (0, -0.12, 0.82)
static func _canhao(st: SurfaceTool) -> void:
	var deitado := Vector3(PI * 0.5, 0, 0)
	placa(st, Vector3(0, -0.12, 0.02), Vector3(0.24, 0.3, 0.3), PRETO)
	placa(st, Vector3(0, -0.12, 0.2), Vector3(0.34, 0.34, 0.44), VERDE, Vector3.ZERO, 0.08)
	placa(st, Vector3(0, 0.07, 0.2), Vector3(0.2, 0.06, 0.34), LARANJA, Vector3.ZERO, 0.025)
	tubo(st, Vector3(0, -0.12, 0.56), 0.115, 0.34, METAL, deitado, 12)
	for z: float in [0.5, 0.64, 0.79]:
		tubo(st, Vector3(0, -0.12, z), 0.15, 0.065, VERDE_ESC, deitado, 12, 0.018)
	tubo(st, Vector3(-0.2, -0.14, 0.2), 0.08, 0.26, LARANJA, deitado, 8)

# braço do emissor do escudo
static func _braco(st: SurfaceTool) -> void:
	var deitado := Vector3(PI * 0.5, 0, 0)
	placa(st, Vector3(0, -0.14, 0.04), Vector3(0.2, 0.34, 0.22), PRETO)
	placa(st, Vector3(0, -0.3, 0.22), Vector3(0.24, 0.24, 0.4), VERDE, Vector3.ZERO, 0.06)
	placa(st, Vector3(0, -0.3, 0.45), Vector3(0.3, 0.42, 0.08), VERDE_ESC, Vector3.ZERO, 0.03)
	tubo(st, Vector3(0, -0.3, 0.51), 0.1, 0.06, LARANJA, deitado, 10)
	tubo(st, Vector3(0, -0.3, 0.55), 0.05, 0.05, METAL, deitado, 8, 0.01)

extends RefCounted
# Malhas prontas das rajadas. Eixo Y local = para fora da superfície.
const FAGULHA := 0.0
const FUMACA := 1.0
const PONTO := 2.0
const LASCA := 3.0

static var _malhas := {}
static var _duracoes := {}

static func malhas() -> Dictionary:
	if not _malhas.is_empty():
		return _malhas
	var laranja := Color(1.0, 0.5, 0.12)
	var ouro := Color(1.0, 0.72, 0.3)
	var azul := Color(0.2, 0.62, 1.0)
	var po := Color(0.62, 0.55, 0.47, 0.6)
	var cinza := Color(0.42, 0.43, 0.46, 0.35)
	var fuligem := Color(0.16, 0.14, 0.13, 0.75)
	_nova("metal", [
		{n = 16, cor = ouro, forca = 4.0, vel = [2.0, 7.0], abre = 75.0, raio = [0.009, 0.004], vida = [0.15, 0.45], g = 12.0, estica = 0.022},
		{n = 1, tipo = PONTO, cor = laranja, forca = 3.0, raio = [0.2, 0.08], vida = [0.08, 0.08]},
		{n = 3, tipo = FUMACA, cor = cinza, vel = [0.3, 0.9], abre = 50.0, raio = [0.05, 0.22], vida = [0.4, 0.6], arrasto = 3.0, g = -0.3},
	])
	_nova("concreto", [
		{n = 8, tipo = FUMACA, cor = po, vel = [0.5, 2.4], abre = 55.0, raio = [0.07, 0.34], vida = [0.45, 0.85], arrasto = 4.0, g = 0.4},
		{n = 9, tipo = LASCA, cor = Color(0.3, 0.26, 0.22), vel = [1.5, 4.5], abre = 60.0, raio = [0.014, 0.01], vida = [0.35, 0.7], g = 11.0},
		{n = 3, cor = ouro, forca = 3.0, vel = [2.0, 5.0], abre = 70.0, raio = [0.007, 0.003], vida = [0.1, 0.2], g = 10.0, estica = 0.02},
	])
	_nova("robo", [
		{n = 14, cor = azul, forca = 5.0, vel = [2.0, 7.0], abre = 80.0, raio = [0.011, 0.004], vida = [0.15, 0.4], g = 9.0, estica = 0.025},
		{n = 12, tipo = LASCA, cor = Color(0.015, 0.01, 0.008), vel = [1.0, 3.8], abre = 65.0, raio = [0.022, 0.012], vida = [0.35, 0.7], g = 9.0, estica = 0.018},
		{n = 1, tipo = PONTO, cor = azul, forca = 3.5, raio = [0.3, 0.12], vida = [0.09, 0.09]},
		{n = 2, tipo = FUMACA, cor = fuligem, vel = [0.3, 0.8], abre = 40.0, raio = [0.05, 0.24], vida = [0.5, 0.7], arrasto = 3.0, g = -0.4},
	])
	_nova("cano", [
		{n = 7, tipo = FUMACA, cor = Color(0.72, 0.74, 0.78, 0.22), vel = [0.05, 0.22], abre = 35.0, raio = [0.018, 0.13], vida = [0.8, 1.3], espera = 0.35, arrasto = 1.0, g = -0.22},
	])
	_nova("explosao", [
		{n = 36, cor = ouro, forca = 4.5, vel = [6.0, 17.0], abre = 100.0, raio = [0.022, 0.008], vida = [0.25, 0.7], g = 14.0, estica = 0.028, arrasto = 1.6},
		{n = 24, tipo = PONTO, cor = laranja, forca = 4.0, vel = [2.0, 7.0], abre = 85.0, raio = [0.045, 0.015], vida = [0.8, 1.6], g = 3.5, arrasto = 1.8},
		{n = 16, tipo = LASCA, cor = Color(0.05, 0.045, 0.04), vel = [6.0, 13.0], abre = 80.0, raio = [0.045, 0.035], vida = [0.6, 1.1], g = 15.0, estica = 0.012},
		{n = 16, tipo = FUMACA, cor = fuligem, vel = [1.0, 5.0], abre = 90.0, raio = [0.35, 1.35], vida = [1.2, 2.0], espera = 0.18, arrasto = 2.6, g = -0.55, origem = 0.5},
		{n = 10, tipo = FUMACA, cor = po, vel = [6.0, 9.0], abre = 90.0, plano = true, raio = [0.2, 0.8], vida = [0.5, 0.9], arrasto = 4.0},
	])
	_nova("destruir", [
		{n = 22, cor = azul, forca = 5.0, vel = [3.0, 10.0], abre = 120.0, raio = [0.018, 0.006], vida = [0.25, 0.7], g = 12.0, estica = 0.028},
		{n = 18, cor = ouro, forca = 4.0, vel = [2.0, 8.0], abre = 120.0, raio = [0.015, 0.006], vida = [0.3, 0.9], g = 12.0, estica = 0.025},
		{n = 1, tipo = PONTO, cor = Color(0.6, 0.82, 1.0), forca = 2.5, raio = [1.1, 0.5], vida = [0.14, 0.14]},
		{n = 9, tipo = FUMACA, cor = fuligem, vel = [0.5, 2.0], abre = 100.0, raio = [0.2, 0.75], vida = [0.9, 1.5], arrasto = 2.5, g = -0.5, origem = 0.4},
	])
	_nova("curar", [
		{n = 18, tipo = PONTO, cor = Color(0.25, 1.0, 0.45), forca = 2.2, vel = [0.1, 0.4], abre = 30.0, raio = [0.022, 0.008], vida = [0.6, 1.0], espera = 0.3, g = -0.5, origem = 0.5},
	])
	_nova("colete", [
		{n = 18, tipo = LASCA, cor = Color(0.45, 0.85, 1.0, 0.85), vel = [0.8, 2.2], abre = 110.0, raio = [0.016, 0.008], vida = [0.3, 0.6], g = 5.0, estica = 0.03, origem = 0.25},
		{n = 10, cor = azul, forca = 3.0, vel = [1.0, 3.0], abre = 110.0, raio = [0.004, 0.002], vida = [0.2, 0.4], g = 4.0, estica = 0.03},
	])
	_nova("pouso", [
		{n = 16, tipo = FUMACA, cor = Color(0.6, 0.54, 0.47, 0.45), vel = [1.8, 3.4], abre = 90.0, plano = true, raio = [0.1, 0.45], vida = [0.45, 0.8], arrasto = 3.5, g = -0.15, origem = 0.3},
	])
	for c: Array in [["coleta_vida", Color(0.25, 1.0, 0.45)], ["coleta_municao", Color(1.0, 0.55, 0.12)]]:
		_nova(c[0], [
			{n = 20, tipo = PONTO, cor = c[1], forca = 3.0, vel = [0.8, 2.6], abre = 55.0, raio = [0.04, 0.01], vida = [0.35, 0.7], g = -0.6, arrasto = 2.0, origem = 0.2},
		])
	return _malhas

static func duracao(nome: String) -> float:
	return _duracoes[nome]

static func _nova(nome: String, grupos: Array) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(nome)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 3:
		st.set_custom_format(i, SurfaceTool.CUSTOM_RGBA_FLOAT)
	var fim := 0.0
	for d: Dictionary in grupos:
		fim = maxf(fim, float(d.vida[1]) + float(d.get("espera", 0.0)))
		for i in int(d.n):
			var vel: Array = d.get("vel", [0.0, 0.0])
			var vida: Array = d.vida
			var raio: Array = d.raio
			var ang := rng.randf() * TAU
			var incl := deg_to_rad(float(d.get("abre", 0.0))) * sqrt(rng.randf())
			var dir := Vector3(sin(incl) * cos(ang), cos(incl), sin(incl) * sin(ang))
			if d.get("plano", false):
				dir = Vector3(cos(ang), rng.randf() * 0.18, sin(ang))
			var v := dir * rng.randf_range(vel[0], vel[1])
			var o: float = d.get("origem", 0.0)
			var ini := Vector3(rng.randf_range(-o, o), rng.randf_range(0.0, o), rng.randf_range(-o, o))
			var c0 := Color(v.x, v.y, v.z, rng.randf() * float(d.get("espera", 0.0)))
			var tam := rng.randf_range(0.75, 1.25)
			var c1 := Color(float(raio[0]) * tam, float(raio[1]) * tam, rng.randf_range(vida[0], vida[1]), d.get("g", 0.0))
			var c2 := Color(d.get("arrasto", 0.5), d.get("estica", 0.0), d.get("tipo", FAGULHA), d.get("forca", 1.0))
			var var_giro := Vector2(rng.randi() % 4, rng.randf() * TAU)
			for k: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(-1, 1)]:
				st.set_color(d.cor)
				st.set_uv(k)
				st.set_uv2(var_giro)
				st.set_custom(0, c0)
				st.set_custom(1, c1)
				st.set_custom(2, c2)
				st.add_vertex(ini)
	var m := st.commit()
	m.custom_aabb = AABB(Vector3(-9, -9, -9), Vector3(18, 18, 18))
	_malhas[nome] = m
	_duracoes[nome] = fim

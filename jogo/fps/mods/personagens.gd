extends Node
# Personagens em anime (Blender, por Núcleo Zero): operadores do lobby e corpos dos androides.
var g: Node
const NOMES := {
	"lince": {nome = "Lince", papel = "Atirador", arma = "arma_longa", inimigo = false, texto = "Paciência de gelo e mira que não treme."},
	"falcao": {nome = "Falcão", papel = "Assalto", arma = "arma_fuzil", inimigo = false, texto = "O primeiro a entrar, o último a sair."},
	"marreta": {nome = "Marreta", papel = "Pesado", arma = "arma_pesada", inimigo = false, texto = "Armadura pesada, coração leve."},
	"faisca": {nome = "Faísca", papel = "Engenheiro", arma = "arma_curta", inimigo = false, texto = "Se tem fio, conserta. Se não tem, inventa."},
	"sentinela": {nome = "Sentinela", papel = "Androide inimigo", arma = "arma_fuzil", inimigo = true, texto = ""},
	"colosso": {nome = "Colosso", papel = "Chefe", arma = "", inimigo = true, texto = ""},
}
const PASTA := "res://fps/recursos/personagens/"
var feitos := {}

func criar(nome: String) -> Node3D:
	var c: Node3D = load(PASTA + nome + ".glb").instantiate()
	_anime(c)
	if NOMES[nome].arma != "":
		var a: Node3D = load(PASTA + NOMES[nome].arma + ".glb").instantiate()
		_anime(a)
		var pai := c.find_child("arma", true, false)
		if pai == null:
			var esq: Skeleton3D = c.find_children("*", "Skeleton3D", true, false)[0]
			pai = BoneAttachment3D.new()
			esq.add_child(pai)
			pai.bone_name = "arma"
		pai.add_child(a)
	var an: AnimationPlayer = c.find_child("AnimationPlayer", true, false)
	for a in an.get_animation_list():
		if String(a) in ["parado", "andar", "correr", "atirar", "exibir", "mirar", "andar_mira"]:
			an.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	return c

func tocar(c: Node3D, anima: String, mistura := 0.2) -> void:
	(c.find_child("AnimationPlayer", true, false) as AnimationPlayer).play(anima, mistura)

# sombreado em dois tons
func _anime(c: Node3D) -> void:
	for m: MeshInstance3D in c.find_children("*", "MeshInstance3D", true, false):
		for s in m.mesh.get_surface_count():
			var mt := m.mesh.surface_get_material(s) as StandardMaterial3D
			if mt == null or mt.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED:
				continue
			if not feitos.has(mt):
				var n := ShaderMaterial.new()
				n.shader = preload("res://fps/mods/anime.gdshader")
				n.set_shader_parameter("cor", mt.albedo_texture)
				if mt.emission_texture:
					n.set_shader_parameter("brilho", mt.emission_texture)
				feitos[mt] = n
			m.set_surface_override_material(s, feitos[mt])

func testar(t: Node) -> void:
	for k: String in NOMES:
		if NOMES[k].inimigo:
			continue
		Dados.guardar("personagens", "operador", k)
		g.lobby.abrir("operador")
		await t.seg(0.5)
		t.confere(k + " no lobby", g.qual_operador == k and g.operador.visible)
		await t.foto(k)
	for k: String in ["sentinela", "colosso"]:
		var c := criar(k)
		t.confere(k + " tem animações", (c.find_child("AnimationPlayer", true, false) as AnimationPlayer).has_animation("correr"))
		c.free()

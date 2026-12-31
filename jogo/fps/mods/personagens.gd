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
# skins: cores (textura <nome>_<skin>.png) e a roupa solta que balança
const SKINS := {
	"padrao": {nome = "Padrão", preco = 0, roupa = ""},
	"deserto": {nome = "Deserto", preco = 0, roupa = "cachecol", cor = Color("1f9c93"), forro = Color("17736d"), borda = Color("efe2c4")},
	"sakura": {nome = "Sakura", preco = 600, roupa = "saia", cor = Color("ff8fb8"), forro = Color("fff6fa"), borda = Color("fff6fa")},
	"noite": {nome = "Noite", preco = 1200, roupa = "sobretudo", cor = Color("2a2440"), forro = Color("7d4fe0"), borda = Color("a45cff")},
	"imperial": {nome = "Imperial", preco = 2000, roupa = "capa", cor = Color("1f2f5c"), forro = Color("9c1f2e"), borda = Color("d9a93a")},
}
const Roupas := preload("res://fps/mods/personagens/roupas.gd")
const PASTA := "res://fps/recursos/personagens/"
var feitos := {}
var roupas := Roupas.new()

func skin_de(nome: String) -> String:
	var s: String = Dados.extra("personagens", "skin_" + nome, "padrao")
	return s if s in SKINS else "padrao"

func tem_skin(nome: String, skin: String) -> bool:
	return int(SKINS[skin].preco) == 0 or (nome + ":" + skin) in Dados.extra("personagens", "compradas", [])

func comprar_skin(nome: String, skin: String) -> bool:
	if tem_skin(nome, skin) or not Dados.gastar(int(SKINS[skin].preco)):
		return false
	var l: Array = Dados.extra("personagens", "compradas", []).duplicate()
	l.append(nome + ":" + skin)
	Dados.guardar("personagens", "compradas", l)
	Dados.salvar()
	return true

func criar(nome: String, skin := "padrao") -> Node3D:
	var c: Node3D = load(PASTA + nome + ".glb").instantiate()
	_anime(c, "" if skin == "padrao" else PASTA + nome + "_" + skin + ".png")
	if SKINS[skin].roupa != "":
		var s: Dictionary = SKINS[skin]
		var mt := ShaderMaterial.new()
		mt.shader = preload("res://fps/mods/personagens/pano.gdshader")
		var li := ShaderMaterial.new()
		li.shader = preload("res://fps/mods/personagens/linha.gdshader")
		mt.next_pass = li
		roupas.vestir(c, nome, s.roupa, s.cor, s.forro, s.borda, mt)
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

# vento em metros por segundo ao quadrado (usado no vestiário, onde o personagem corre parado)
func vento(c: Node3D, v: Vector3) -> void:
	for m: SpringBoneSimulator3D in c.find_children("*", "SpringBoneSimulator3D", true, false):
		m.external_force = v

# exposição: o mapa clareia tudo na hora de mostrar; aqui se desconta para a cor sair como foi pintada
func expor(c: Node3D, forca: float) -> void:
	for m: MeshInstance3D in c.find_children("*", "MeshInstance3D", true, false):
		if m.material_override is ShaderMaterial:
			m.material_override.set_shader_parameter("expo", forca)
		for s in m.mesh.get_surface_count():
			var mt := m.get_surface_override_material(s) as ShaderMaterial
			if mt:
				mt = mt.duplicate()
				mt.set_shader_parameter("expo", forca)
				m.set_surface_override_material(s, mt)

# sombreado em dois tons
func _anime(c: Node3D, troca := "") -> void:
	for m: MeshInstance3D in c.find_children("*", "MeshInstance3D", true, false):
		for s in m.mesh.get_surface_count():
			var mt := m.mesh.surface_get_material(s) as StandardMaterial3D
			if mt == null or mt.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED:
				continue
			var chave := [mt, troca]
			if not feitos.has(chave):
				var n := ShaderMaterial.new()
				n.shader = preload("res://fps/mods/anime.gdshader")
				n.set_shader_parameter("cor", load(troca) if troca != "" else mt.albedo_texture)
				if mt.emission_texture:
					n.set_shader_parameter("brilho", mt.emission_texture)
				feitos[chave] = n
			m.set_surface_override_material(s, feitos[chave])

func testar(t: Node) -> void:
	for k: String in NOMES:
		if NOMES[k].inimigo:
			continue
		Dados.guardar("personagens", "operador", k)
		g.mods.vestiario.nome = k
		g.mods.vestiario.skin = skin_de(k)
		g.lobby.abrir("operador")
		await t.seg(0.5)
		t.confere(k + " no lobby", g.qual_operador.begins_with(k + ":") and g.operador.visible)
		await t.foto(k)
	for k: String in ["sentinela", "colosso"]:
		var c := criar(k)
		t.confere(k + " tem animações", (c.find_child("AnimationPlayer", true, false) as AnimationPlayer).has_animation("correr"))
		c.free()

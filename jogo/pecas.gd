class_name Pecas
# Carrega os modelos do Blender e troca os materiais (pelo nome) pelos sombreadores do jogo
static var mats := {}
static var kit := {}
static var med := {}
static var cenas := {}
static func tex(n: String) -> Texture2D:
	for e in [".jpg", ".png", ".hdr"]:
		if ResourceLoader.exists("res://texturas/"+n+e):
			return load("res://texturas/"+n+e)
	return null
static func mat(n: String) -> Material:
	n = n.get_slice(".", 0)
	if mats.has(n):
		return mats[n]
	var s := ShaderMaterial.new()
	match n:
		"vidro":
			s.shader = load("res://sombra/vidro.gdshader")
		"janela":
			s.shader = load("res://sombra/janela.gdshader")
		"folha":
			s.shader = load("res://sombra/folha.gdshader")
		"gente":
			s.shader = load("res://sombra/gente.gdshader")
		_:
			s.shader = load("res://sombra/comum.gdshader")
			var d: Array = {"cromo":[Color(.82,.83,.86),1.0,.10],"aluminio":[Color(.55,.56,.58),.9,.34],"preto":[Color(.10,.10,.105),0.0,.6],"borracha":[Color(.14,.14,.145),0.0,.82],"farol":[Color(.9,.9,.9),0.0,.1,Color(1,.93,.82),2.6],"lanterna":[Color(.5,.04,.03),0.0,.15,Color(1,.10,.05),.7],"placa":[Color(.8,.8,.77),0.0,.5],"vermelho":[Color(.68,.12,.1),0.0,.45],"freio":[Color(.5,.5,.52),.9,.4],"banco":[Color(.15,.15,.17),0.0,.85],"capacete":[Color(.85,.84,.8),0.0,.2],"macacao":[Color(.2,.24,.42),0.0,.9],
				"concreto":[Color(.62,.61,.59),0.0,.88],"poste":[Color(.32,.34,.35),.5,.5],"madeira":[Color(.33,.26,.2),0.0,.9],"lampada":[Color(.9,.9,.9),0.0,.4,Color(1,.75,.45),3.0],"laranja":[Color(.86,.32,.08),0.0,.6],"branco":[Color(.75,.75,.74),0.0,.6],"portao":[Color(.44,.46,.48),.4,.5],"moldura":[Color(.55,.53,.5),0.0,.85],"caixadagua":[Color(.14,.38,.66),0.0,.45],"toldo":[Color(.5,.16,.13),0.0,.85],"guindaste":[Color(.66,.3,.1),.1,.55],"placaverde":[Color(.05,.34,.2),0.0,.5,Color(.05,.34,.2),.15],"vitrine":[Color(.3,.3,.3),0.0,.2,Color(1,.78,.48),.9],"tela":[Color(.2,.2,.2),0.0,.2,Color(.65,.82,1),1.8],
				"tronco":[Color(.36,.27,.2),0.0,.95],"lona":[Color(1,1,1),0.0,.85],"rocha":[Color(1,1,1),0.0,.95],"mato":[Color(1,1,1),0.0,1.0],"brasa":[Color(.2,.05,.02),0.0,.9,Color(1,.34,.08),3.0],"olho":[Color(.85,.84,.8),0.0,.25],"parede":[Color(1,1,1),0.0,.9],"container":[Color(1,1,1),.1,.5]}.get(n, [Color(.5,.5,.5),0.0,.6])
			s.set_shader_parameter("cor", d[0])
			s.set_shader_parameter("metal", d[1])
			s.set_shader_parameter("aspero", d[2])
			if d.size() > 3:
				s.set_shader_parameter("luz", d[3])
				s.set_shader_parameter("forca", d[4])
			if n in ["parede","container","lona","rocha","mato"]:
				s.set_shader_parameter("tinge", 1.0)
			var t: Array = {"parede":["reboco",.28],"concreto":["concreto",.35],"container":["chapa",.3],"rocha":["concreto",.16],"mato":["grama",.03]}.get(n, [])
			if t and tex(t[0]+"_cor"):
				s.set_shader_parameter("tex", tex(t[0]+"_cor"))
				s.set_shader_parameter("nor", tex(t[0]+"_nor"))
				s.set_shader_parameter("escala", t[1])
	mats[n] = s
	return s
static func mat_carro(n: String) -> Material: # igual ao comum, mas amassa na batida
	var k := "carro_"+n
	if not mats.has(k):
		var s: ShaderMaterial = mat(n).duplicate()
		if s.shader.resource_path.ends_with("comum.gdshader"):
			s.shader = load("res://sombra/comum_carro.gdshader")
		mats[k] = s
	return mats[k]
static func nome(m: Material) -> String:
	for n in CONHECIDOS:
		if mats.get(n) == m:
			return n
	return ""
static func veste(m: Mesh, troca := {}) -> void:
	for i in m.get_surface_count():
		var o := m.surface_get_material(i)
		if o is ShaderMaterial:
			continue
		var n := (o.resource_name if o else "gente").get_slice(".", 0)
		if not (n in CONHECIDOS):
			continue
		m.surface_set_material(i, troca.get(n, mat(n)))
const CONHECIDOS := ["pintura","vidro","cromo","aluminio","preto","borracha","farol","lanterna","placa","vermelho","freio","banco","capacete","macacao","concreto","poste","madeira","lampada","container","laranja","branco","parede","janela","portao","moldura","caixadagua","toldo","gente","guindaste","placaverde","vitrine","tela","folha","rocha","tronco","lona","mato","brasa","olho"]
static func peca(n: String) -> Mesh:
	if kit.is_empty():
		var r: Node = load("res://modelos/cenario.glb").instantiate()
		for c in r.find_children("*", "MeshInstance3D", true, false):
			veste(c.mesh)
			kit[String(c.name)] = c.mesh
		r.free()
	return kit.get(n)
static func medidas(k: String) -> Dictionary:
	if not med.has(k):
		med[k] = JSON.parse_string(FileAccess.get_file_as_string("res://modelos/"+k+".json"))
	return med[k]
static func malhas(k: String) -> Dictionary:
	if not cenas.has(k):
		var r: Node = load("res://modelos/"+k+".glb").instantiate()
		var d := {}
		for c in r.find_children("*", "MeshInstance3D", true, false):
			d[String(c.name)] = c.mesh
		r.free()
		for m in d.values():
			veste(m)
		cenas[k] = d
	return cenas[k]

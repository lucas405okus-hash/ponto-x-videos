class_name RP extends Node3D
# Encontro na beira da estrada: andar, conversar, combinar o racha e fugir da polícia
var j
var eu := Pessoa.new()
var gente: Array = [] # {p: Pessoa, n: nome, papel, r: piloto, rot: rótulo}
var painel := Painel.new()
var giro := 0.0
var incl := .16
var joy := Vector2.ZERO
var perto = null
var conversa = null
var combinado := false
var pol := -1.0
var viatura: Carro
var aviso := ""
var aviso_t := 0.0
var provocou := false
var luz := OmniLight3D.new()
var dir = null # volante: {p, yaw, v, st, gd, modo}
var gas := 0.0
var freia := 0.0
var legenda: Control
const MODELO := {"O Coronel":"p_coronel","Irmãos Faísca":"p_faisca","Viúva":"p_viuva","Doutor Torque":"p_doutor","Pardal":"p_pardal","Baiana Veloz":"p_baiana","Caipira":"p_caipira","Magrão da Solda":"p_magrao","Dona Turbina":"p_turbina","Zé Fumaça":"p_fumaca","Tião":"p_tiao","Cida da Lanterna":"p_cida","Neide":"p_neide"}
const PAPOS := {
	"Zé Fumaça":"Se não levantar fumaça, nem conta como racha.","Dona Turbina":"Turbo grande demora, mas quando vem, vem com juros.","Magrão da Solda":"Aquele escapamento ali fui eu que soldei. E o dele. E o daquele também.",
	"Caipira":"Trouxe queijo da roça. Quem perde paga o café.","Baiana Veloz":"Rodei mil e duzentos quilômetros pra estar aqui. Não foi pra passear.","Pardal":"Ri do meu carro hoje que amanhã você pede carona.",
	"Doutor Torque":"Pneu frio é a primeira causa de vergonha na rua.","Viúva":"Meu marido dizia: quem fala muito na largada, chora na chegada.","Irmãos Faísca":"A gente só briga por uma coisa: quem dirige.","O Coronel":"Chega um novo toda semana. Poucos voltam na outra."}

func _init(j_) -> void:
	j = j_
	add_child(eu)
	painel.rp = self
	add_child(luz)
	luz.light_color = Color(1,.9,.78)
	luz.omni_range = 7.5

func veste_eu(p: Pessoa) -> void:
	p.monta(j.G.pers.m)
	for o in p.malhas:
		for i in o.get_surface_override_material_count():
			var m: Material = o.get_surface_override_material(i)
			if m and m.resource_name.begins_with("roupa"):
				m.set_shader_parameter("eu", 1.0)
				m.set_shader_parameter("camisa", j.CAMISAS[clampi(int(j.G.pers.c), 0, j.CAMISAS.size()-1)])

func chama(n: String, papel: String, pos: Vector3, yaw: float, r = null) -> void:
	var p := Pessoa.new()
	p.nome = n
	p.monta(MODELO.get(n, "p_eu_h"))
	add_child(p)
	p.position = pos
	p.rotation.y = yaw
	if papel == "rival":
		p.ocioso = "espera"
	var l := Label3D.new()
	l.text = n
	l.font = j.FC
	l.font_size = 48
	l.outline_size = 10
	l.pixel_size = .0026
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.position.y = 2.08
	l.modulate = Color(.93,.91,.86,.9)
	l.visibility_range_end = 9
	p.add_child(l)
	gente.append({"p":p,"n":n,"papel":papel,"r":r,"yaw":yaw,"rot":l})

func entra(policia := false, a_pe := false) -> void:
	for g in gente:
		g.p.queue_free()
	gente.clear()
	combinado = false
	provocou = false
	fecha()
	sai_volante()
	perto = null
	joy = Vector2.ZERO
	painel.dedos.clear()
	j.ui.visible = false
	j.alvo = j.proximo().duplicate()
	j.acordo = 0
	j.prepara_pista()
	j.troca_mundo(j.pista)
	veste_eu(eu)
	var v: Array = j.pista.vagas
	var a: Dictionary = v[0]
	var b: Dictionary = v[1]
	j.visual(j.meu, j.G.car)
	j.visual(j.rival, "", j.alvo)
	j.rival.visible = true
	for c in [[j.meu, a],[j.rival, b]]:
		c[0].position = c[1].p
		c[0].rotation = Vector3(0, c[1].yaw, 0)
		c[0].pose(0,0,0,0,.3)
		c[0].luz(false)
		c[0].freio(.5)
	eu.position = a.p+Vector3(-3.6,0,2.6)
	eu.rotation.y = PI
	giro = PI
	incl = .16
	chama(j.alvo.nome, "rival", b.p+Vector3(3.1,0,-1.6), PI/2, j.alvo)
	chama("Tião", "mecanico", a.p+Vector3(-1.2,0,2.5), -PI/2-.5)
	chama("Cida da Lanterna", "lanterna", Vector3(-3.2,0,-15.5), PI)
	var outros: Array = Dados.LISTA.filter(func(o): return o.nome != j.alvo.nome)
	outros.shuffle()
	for i in 3:
		var q: Dictionary = v[[2,3,4][i]]
		chama(outros[i].nome, "piloto", q.p+Vector3(-q.s*3.2,0,-1.2+i*.4), -q.s*PI/2, outros[i])
	for q in v:
		if q.get("lanche"):
			chama("Neide", "lanche", q.p+Vector3(-q.s*.15,.56,.1), -q.s*PI/2)
	pol = -1.0
	if viatura:
		viatura.visible = false
	if policia:
		alarme()
	elif not a_pe: # chega dirigindo pela estrada escura
		dir = {"p":Vector3(-2.4,0,-296),"yaw":0.0,"v":15.0,"st":0.0,"gd":0.0,"modo":"chega","cam":0.0}
		eu.visible = false
		j.meu.luz(true)
		avisa("Tião, no zap: segue reto que você vê a luz. %s, %s. Guardei uma vaga do lado da carreta." % [j.pista.amb.nome, j.pista.amb.lugar], 8)

func sai_volante() -> void:
	dir = null
	gas = 0
	freia = 0
	eu.visible = true
	painel.pedais.clear()
	for n in ["motor_lento","motor_meio","motor_alto","pneu","vento"]:
		j.som.vol(n, 0)

func estaciona() -> void:
	var a: Dictionary = j.pista.vagas[0]
	var y: float = a.yaw
	if dir and absf(angle_difference(dir.yaw, a.yaw)) > PI/2:
		y += PI # entrou de frente, fica de frente
	j.meu.position = a.p
	j.meu.rotation = Vector3(0, y, 0)
	j.meu.pose(0,0,0,0,0)
	j.meu.luz(false)
	sai_volante()
	eu.position = a.p+Vector3(-3.6,0,2.6)
	eu.rotation.y = PI
	giro = PI
	incl = .16
	avisa("Procure %s e marque o racha." % j.alvo.nome, 5)

func foge() -> void: # a fuga agora é no volante
	fecha()
	dir = {"p":j.meu.position,"yaw":j.meu.rotation.y,"v":0.0,"st":0.0,"gd":0.0,"modo":"foge","cam":0.0,"vp":18.0,"preso":0.0}
	eu.visible = false
	j.meu.luz(true)
	j.rival.luz(true)
	viatura.position = Vector3(-1.5,0,minf(viatura.position.z,-120))
	viatura.rotation.y = 0
	avisa("Sai da vaga e some pela estrada!", 4)

func dirige(dt: float) -> void:
	var c: Dictionary = dir
	var f: Dictionary = Dados.ficha(Dados.carro(j.G.car), j.G.cars[j.G.car].up, 201)
	var g := maxf(gas, float(Input.is_key_pressed(KEY_W)))
	var b := maxf(freia, float(Input.is_key_pressed(KEY_S)))
	var vira := clampf(-joy.x+float(Input.is_key_pressed(KEY_A))-float(Input.is_key_pressed(KEY_D)), -1, 1)
	c.st = lerpf(c.st, vira*lerpf(.62, .09, clampf(absf(c.v)/38,0,1)), minf(1, dt*6))
	var terra: bool = absf(c.p.x) > 6.0
	var ac: float = minf(7.0 if not terra else 4.2, float(f.hp)*745*.55/(float(f.kg)*maxf(absf(c.v),9)))*g
	if b > 0:
		ac -= 11.0*b if c.v > .3 else 3.5*b
	ac -= signf(c.v)*(.35+absf(c.v)*(.022 if not terra else .09))
	c.v = clampf(c.v+ac*dt, -5, 52)
	if g+b < .05 and absf(c.v) < .3:
		c.v = 0.0
	c.yaw += c.v/2.75*tan(c.st)*dt
	var frente := Vector3(sin(c.yaw),0,cos(c.yaw))
	var p: Vector3 = c.p+frente*c.v*dt
	var bateu := 0.0
	var bol: Array = j.pista.obst.duplicate()
	for q in gente:
		bol.append([Vector2(q.p.position.x,q.p.position.z), .35])
	if j.rival.visible and c.modo == "chega":
		bol.append([Vector2(j.rival.position.x,j.rival.position.z), 1.5])
	for k in [-1.25,1.25]:
		var q: Vector3 = p+frente*k
		for o in bol:
			var d: Vector2 = Vector2(q.x,q.z)-o[0]
			var m: float = o[1]+.9
			if d.length_squared() < m*m:
				d = d.normalized()*(m-d.length())
				p += Vector3(d.x,0,d.y)
				bateu = absf(c.v)
	var lim := 20.5 if p.z > -112 and p.z < -15 else 5.15
	if absf(p.x) > lim:
		if p.z > -15 or p.z < -112:
			bateu = maxf(bateu, absf(c.v)*absf(sin(c.yaw)))
			c.yaw = lerp_angle(c.yaw, 0.0 if cos(c.yaw) > 0 else PI, minf(1, dt*5))
		p.x = move_toward(p.x, signf(p.x)*lim, maxf(.1, dt*9))
	p.z = clampf(p.z, -312, 860)
	if bateu > 2:
		c.v *= exp(-dt*7) if lim < 6 else .25
		if c.get("tb",0.0) < j.T:
			c.tb = j.T+.5
			j.treme = minf(.5, bateu*.03)
			j.som.toca("batida", clampf(bateu*.04,.1,.8), 1.2)
			for q in 8:
				j.faisca(p+frente*1.6+Vector3(0,.4,0), 2)
	c.p = p
	c.gd += c.v*dt/.33
	var desl: float = absf(c.st)*absf(c.v)
	j.meu.position = p
	j.meu.rotation = Vector3(0, c.yaw, 0)
	j.meu.pose(clampf(ac*.004,-.03,.03), clampf(-c.st*c.v*.012,-.05,.05), c.gd, c.gd, c.st)
	j.meu.freio(1.0 if b > 0 and c.v > 0 else .25)
	var mar := 0
	for q in [9.0,17.0,27.0,39.0]:
		mar += int(c.v > q)
	c.rpm = 1000+absf(c.v)/[10.0,18.5,29.0,41.0,54.0][mar]*5600
	j.som.motor(c.rpm, .25+.75*g, .5)
	j.som.vol("vento", clampf(absf(c.v)/60,0,.35))
	j.som.vol("pneu", clampf((desl-3.2)*.12,0,.35) if not terra else 0.0)
	if terra and absf(c.v) > 3 and randf() < dt*26 and j.fum.size() < 150: # poeira da terra
		j.fum.append({"p":p-frente*1.9+Vector3(randf_range(-.8,.8),.25,0),"v":frente*c.v*.15+Vector3(0,.5,0),"r":.5,"g":1.5,"t":0.0,"d":1.9,"k":3,"s":randf()*6})
	perto = null
	if c.modo == "chega":
		var a: Dictionary = j.pista.vagas[0]
		if p.distance_to(a.p) < 7.5 and absf(c.v) < 7:
			perto = {"n":"vaga","papel":"vaga"}
		return
	# perseguição
	var z: float = j.rival.position.z
	if j.rival.visible: # o rival também foge
		var w: float = clampf((j.T-c.get("t0",j.T))*9, 0, 38)
		c.t0 = c.get("t0", j.T)
		var alvo_r := Vector3(2.6,0,z+12) if absf(j.rival.position.x) > 4 else Vector3(2.6,0,z+30)
		var d: Vector3 = (alvo_r-j.rival.position).normalized()
		j.rival.position += d*w*dt
		j.rival.rotation.y = lerp_angle(j.rival.rotation.y, atan2(d.x,d.z), minf(1,dt*4))
		j.rival.pose(0,0,j.T*60,j.T*60,0)
		if z > 840:
			j.rival.visible = false
	var d: Vector3 = p-viatura.position
	var dist := d.length()
	c.vp = move_toward(c.vp, clampf(24+dist*.07+(11-int(j.G.pos))*.5, 0, 37) if dist > 7 else maxf(absf(c.v), 3), dt*6)
	var vd := d.normalized()
	if absf(viatura.position.x) < 5 and p.z-viatura.position.z > 24: # vem pela pista
		vd = Vector3(clampf(p.x,-3,3)-viatura.position.x,0,22).normalized()
	viatura.rotation.y = lerp_angle(viatura.rotation.y, atan2(vd.x,vd.z), minf(1, dt*4))
	if dist > 4.9:
		viatura.position += vd*c.vp*dt
	viatura.pose(0,0,j.T*50,j.T*50,0)
	j.som.vol("sirene", clampf(1.1-dist/150,.08,.6))
	c.dist = dist
	c.preso = c.preso+dt if dist < 8 and absf(c.v) < 5 else maxf(0, c.preso-dt)
	if c.preso > 1.6:
		preso(false)
	elif p.z > 700 or (dist > 210 and p.z > 60):
		preso(true)

func avisa(t: String, s := 4.0) -> void:
	aviso = t
	aviso_t = s

func alarme() -> void: # batida policial: chegar ao carro a tempo
	pol = 24.0
	sai_volante()
	eu.position = Vector3(-4,0,-74)
	if not viatura:
		viatura = Carro.new().monta("trovao", Color(.93,.93,.94), Color(.05,.05,.06), 2)
		add_child(viatura)
		viatura.luz(true)
	viatura.visible = true
	viatura.position = Vector3(1.8,0,-170)
	avisa("Sujou! Polícia na estrada. Corre pro seu carro!", 6)

func objetivo() -> String:
	if dir:
		return "Estacione na vaga ao lado da carreta" if dir.modo == "chega" else "Despiste a viatura"
	if pol > 0:
		return "Corra até o seu carro. %d s" % ceili(pol)
	return "Entre no seu carro para alinhar" if combinado else "Fale com "+j.alvo.nome+" para marcar o racha"

func alvo_pos() -> Vector3:
	if dir:
		return j.pista.vagas[0].p if dir.modo == "chega" else Vector3(0,0,700)
	return j.meu.position if combinado or pol > 0 else gente[0].p.position

func tick(dt: float) -> void:
	aviso_t -= dt
	var noite: bool = j.pista.amb.dia < .5
	luz.position = j.olho+Vector3(0,.15,0)
	luz.light_energy = (.62 if conversa else .4) if noite else .35
	for g in gente:
		g.rot.visible = not conversa
	if dir and not conversa:
		luz.light_energy = 0.0
		for g in gente:
			g.p.anima(dt, 0)
		ambiente_som()
		dirige(dt)
		return
	var v := Vector3.ZERO
	if not conversa:
		var k: Vector2 = joy+Vector2(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)), float(Input.is_key_pressed(KEY_S))-float(Input.is_key_pressed(KEY_W)))
		if k.length() > .12:
			k = k.limit_length(1)
			var f := Vector3(sin(giro),0,cos(giro))
			var d := Vector3(-f.z,0,f.x)
			v = (d*k.x-f*k.y)*(1.7 if k.length() < .8 else 4.6)
	if v.length() > .05:
		eu.rotation.y = lerp_angle(eu.rotation.y, atan2(v.x, v.z), minf(1, dt*10))
		var p := eu.position+v*dt
		for o in j.pista.obst:
			var q: Vector2 = Vector2(p.x,p.z)-o[0]
			if q.length() < o[1]+.3:
				q = q.normalized()*(o[1]+.3)+o[0]
				p = Vector3(q.x,0,q.y)
		for g in gente:
			var q: Vector3 = p-g.p.position
			q.y = 0
			if q.length() < .62:
				p = g.p.position*Vector3(1,0,1)+q.normalized()*.62
		eu.position = Vector3(clampf(p.x,-21,21),0,clampf(p.z,-112,-9))
		if absf(joy.x) > .3 and painel.olhando < 0:
			giro -= joy.x*dt*.7
	eu.anima(dt, v.length())
	if eu.pisou:
		j.som.toca("passo", .22 if v.length() < 2 else .4, randf_range(.85,1.15))
	perto = null
	var m := 2.7
	for g in gente:
		var d: float = (g.p.position*Vector3(1,0,1)).distance_to(eu.position)
		var fala: bool = conversa == g
		g.p.fala = lerpf(g.p.fala, 1.0 if fala and fmod(j.T,7.0) < 4.5 else 0.0, minf(1, dt*4))
		if d < 30:
			if d < 4.5 or fala:
				g.p.olha(eu.position, dt)
			else:
				g.p.rotation.y = lerp_angle(g.p.rotation.y, g.yaw, minf(1, dt*2))
			g.p.anima(dt, 0)
		if d < m and pol < 0:
			m = d
			perto = g
	if (combinado or pol > 0) and eu.position.distance_to(j.meu.position) < 4.4:
		perto = {"n":"carro","papel":"carro"}
	ambiente_som()
	if pol > 0:
		pol -= dt
		viatura.position.z = lerpf(-170, -46, clampf(1-pol/24.0,0,1))
		viatura.pose(0,0,j.T*40,j.T*40,0)
		j.som.vol("sirene", .1+.5*clampf(1-pol/24.0,0,1))
		if pol <= 0:
			preso(false)

func ambiente_som() -> void:
	j.som.vol("grilo", .0 if j.pista.amb.get("chuva") else .22)
	j.som.vol("povo", .16)
	j.som.vol("chuva", .35 if j.pista.amb.get("chuva") else 0.0)

func preso(fugiu: bool) -> void:
	pol = -1.0
	j.som.vol("sirene", 0)
	viatura.visible = false
	var guiando: bool = dir != null
	sai_volante()
	eu.visible = not guiando
	if fugiu:
		j.G.rep = int(j.G.rep)+1
		fala(null, "Estrada de terra", "Farol apagado, pé embaixo pela estrada de terra. A viatura passou reto. A galera comentou: moral +1.", [["Voltar quando esfriar", func(): entra(false, true)],["Ir pra garagem", func(): j.ir("gar")]])
	else:
		var m: float = minf(j.G.din*.2, 4000)
		j.G.din -= m
		fala(null, "Blitz", ("Encostaram você no acostamento." if guiando else "Te pegaram a pé, do lado do carro.")+" Multa de %s e um sermão de meia hora." % j.dinheiro(m), [["Seguir a vida", func(): entra(false, true)],["Ir pra garagem", func(): j.ir("gar")]])
	j.salvar()

func age() -> void:
	if conversa or not perto:
		return
	j.som.toca("clique", .5)
	if perto.papel == "vaga":
		estaciona()
		return
	if perto.papel == "carro":
		if pol > 0:
			pol = -1.0
			foge()
		else:
			fecha()
			j.iniciar()
		return
	papo(perto)

func fecha() -> void:
	conversa = null
	if legenda:
		legenda.queue_free()
		legenda = null

func fala(g, nome: String, texto: String, ops: Array) -> void: # legenda de cinema com as respostas à direita
	fecha()
	conversa = g if g else {"n":nome,"papel":"narra"}
	painel.solta_tudo()
	legenda = Control.new()
	legenda.theme = j.ui.theme
	legenda.set_anchors_preset(Control.PRESET_FULL_RECT)
	painel.get_parent().add_child(legenda)
	var gr := Gradient.new()
	gr.colors = PackedColorArray([Color(0,0,0,0),Color(.01,.012,.016,.93)])
	var tx := GradientTexture2D.new()
	tx.gradient = gr
	tx.fill_to = Vector2(0,1)
	var som_ := TextureRect.new()
	som_.texture = tx
	som_.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	som_.set_anchors_preset(Control.PRESET_FULL_RECT)
	som_.anchor_top = .28
	som_.mouse_filter = Control.MOUSE_FILTER_IGNORE
	legenda.add_child(som_)
	var v := painel.vs()
	var a: Rect2 = j.area()
	var m := MarginContainer.new()
	m.set_anchors_preset(Control.PRESET_FULL_RECT)
	for q in [["left",a.position.x+56],["top",a.position.y+20],["right",v.x-a.end.x+40],["bottom",v.y-a.end.y+36]]:
		m.add_theme_constant_override("margin_"+q[0], int(q[1]))
	legenda.add_child(m)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 60)
	m.add_child(h)
	var e := VBoxContainer.new()
	e.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	e.size_flags_vertical = Control.SIZE_SHRINK_END
	e.size_flags_stretch_ratio = 1.15
	h.add_child(e)
	e.add_child(j.lab(nome, 27, j.FC, j.SINAL.lightened(.12)))
	e.add_child(j.lab(texto, 33, j.FC, j.CLARO))
	var d := VBoxContainer.new()
	d.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	d.size_flags_vertical = Control.SIZE_SHRINK_END
	d.add_theme_constant_override("separation", 8)
	h.add_child(d)
	for o in ops:
		var b: Button = j.bot(o[0], o[1], false, 66)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.add_theme_font_size_override("font_size", 28)
		d.add_child(b)

func papo(g: Dictionary) -> void:
	var a: Dictionary = j.alvo
	var sair := ["Até mais", fecha]
	match g.papel:
		"rival":
			g.p.gesto = "fala"
			if combinado:
				fala(g, g.n, "Já tá fechado. Para de conversa e alinha esse carro.", [["Tô indo", fecha]])
				return
			var ap: float = minf(a.aposta, j.G.din)
			var ops := [["Bora. %s na mão, largada igual" % j.dinheiro(ap), func(): fechou(g, 0, "Assim que eu gosto. Sem choro depois.")],
				["Me dá um carro de frente (prêmio ×0,6)", func(): pede(g)],
				["Te dou um carro de frente (prêmio ×1,6)", func(): j.G.rep = int(j.G.rep)+1; fechou(g, 2, "Tá se achando, hein? Aceito. Não vale chorar.")]]
			if not provocou:
				ops.append(["Provocar: \"esse carro aí anda?\"", func(): provoca(g)])
			ops.append(["Depois a gente conversa", fecha])
			fala(g, g.n, "“"+a.fala+"” São %d metros, %s." % [a.dist, j.pista.amb.nome], ops)
		"mecanico":
			var d := "Pneu quente, giro no verde e pé leve quando patinar. "
			d += "Com essa chuva, larga com menos força." if j.pista.amb.get("chuva") else "O asfalto tá seco, dá pra largar forte."
			fala(g, "Tião, seu mecânico", d+" Força na largada agora: %d%%." % j.G.corte, [["Mexer no carro", func(): j.ir("gar")],
				["Largar leve (70%)", func(): j.G.corte = 70.0; papo(g)],["Largar médio (85%)", func(): j.G.corte = 85.0; papo(g)],["Largar com tudo (100%)", func(): j.G.corte = 100.0; papo(g)],sair])
		"lanterna":
			fala(g, g.n, "Eu fico no meio da pista com a lanterna. Acendeu, valeu. Saiu antes, perdeu. Bateu na defensa, paga o guincho. Simples assim.", [["Entendi", fecha]])
		"lanche":
			if j.G.get("lanche"):
				fala(g, "Neide", "Já comeu, menino. Agora vai lá e ganha, que eu apostei em você.", [["Valeu, Neide", fecha]])
				return
			fala(g, "Neide", "Tem X-tudo e café passado na hora. Quem corre de barriga vazia treme no volante.", [["X-tudo e café, R$ 50 (mão mais firme)", func(): come(g)],["Hoje não", fecha]])
		"piloto":
			fala(g, g.n, PAPOS.get(g.n, "Noite boa pra correr.")+(" Tão falando que você tem moral." if int(j.G.rep) > 3 else ""), [["Racha de treino contra você, vale R$ 600", func(): treina(g)],["E o %s, corre bem?" % a.nome, func(): fofoca(g)],sair])

func fofoca(g: Dictionary) -> void:
	var a: Dictionary = j.alvo
	fala(g, g.n, "Com a aposta de %s, ele não brinca. Ouvi dizer que faz %s segundos nos 201 metros. %s" % [j.dinheiro(a.aposta), j.vg(a.et,1), "Carro leve, sai rápido." if Dados.carro(a.k).kg < 1300 else "Carro pesado, mas quando embala ninguém segura."], [["Valeu a dica", fecha]])

func come(g: Dictionary) -> void:
	if j.G.din < 50:
		fala(g, "Neide", "Sem dinheiro? Toma o café, o lanche fica pra próxima.", [["Obrigado", fecha]])
		return
	j.G.din -= 50
	j.G.lanche = true
	j.salvar()
	fala(g, "Neide", "Capricha no molho. Pronto: agora segura firme esse volante.", [["Boa", fecha]])

func provoca(g: Dictionary) -> void:
	provocou = true
	g.p.gesto = "briga"
	j.G.rep = int(j.G.rep)+1
	j.alvo.aposta = roundf(j.alvo.aposta*1.5/50)*50
	j.alvo.et *= .985
	fala(g, g.n, "Ah, é? Então a aposta subiu pra %s, e agora eu vou com tudo. Todo mundo ouviu." % j.dinheiro(j.alvo.aposta), [["Vamos ver então", func(): papo(g)],["Calma, já volto", fecha]])

func pede(g: Dictionary) -> void:
	if int(j.G.rep) > 4:
		fala(g, g.n, "Um carro pra você, com essa fama? Nem pensar. Largada igual ou nada.", [["Então largada igual", func(): fechou(g, 0, "Agora sim.")],["Vou pensar", fecha]])
	else:
		fechou(g, 1, "Tá bom, um carro de frente. Mas o prêmio cai, e eu conto pra todo mundo.")

func fechou(g: Dictionary, ac: int, t: String) -> void:
	j.acordo = ac
	combinado = true
	j.salvar()
	fala(g, g.n, t, [["Fechado. Vou pro carro", fecha]])

func treina(g: Dictionary) -> void:
	j.prepara_treino(g.r)
	combinado = true
	fala(g, g.n, "Treino, então. Ninguém perde posição, quem ganha leva um troco. Alinha lá.", [["Vou pro carro", fecha]])

func camera() -> Array: # [olho, mira, fov, rapidez, corte]
	if dir:
		var q: Vector3 = dir.p
		dir.cam = lerp_angle(dir.cam, dir.yaw+(PI if dir.v < -1 else 0.0), .09)
		var fr := Vector3(sin(dir.cam),0,cos(dir.cam))
		return [q-fr*(6.0-clampf(dir.v*.02,0,.8))+Vector3(0,1.95,0), q+fr*7+Vector3(0,.95,0), 50.0+clampf(dir.v*.45,0,18), 22.0, "dir"]
	if conversa and conversa.get("p"):
		var p: Vector3 = conversa.p.position
		var d := (eu.position-p)*Vector3(1,0,1)
		d = d.normalized()
		var l := Vector3(d.z,0,-d.x)
		var h: float = conversa.p.esq.get_bone_global_pose(conversa.p.esq.find_bone("Head")).origin.y+p.y
		return [p+d*1.75+l*.42+Vector3(0,h+.06,0), p+Vector3(0,h-.15,0)+l*.24, 38.0, 7.0, "papo"]
	var f := Vector3(sin(giro)*cos(incl),-sin(incl),cos(giro)*cos(incl))
	var c := eu.position+Vector3(0,1.5,0)
	var l := Vector3(-f.z,0,f.x)
	var corre := 1.0 if eu.atual == "corre" else 0.0
	var o := c-f*(3.1+.4*corre)+l*.45
	o.y = maxf(o.y,.3)
	return [o, c+f*4+l*.3, 52.0, 14.0, "rp"]

func brilhos() -> void:
	for l in j.pista.luzes:
		j.sp(l, 1.1, Color(1.0,.85,.6,0)*(.45 if j.pista.amb.dia < .5 else .15))
	var q: Vector3 = j.pista.fogo
	for i in 5:
		var s := sin(j.T*(9+i*2.3)+i*4)
		j.sp(q+Vector3(s*.1,.95+i*.16+s*.05,cos(j.T*7+i)*.08), .42-i*.05, Color(2.2,.85,.2,0)*(.8-i*.12))
	if randf() < .12:
		j.fum.append({"p":q+Vector3(0,1.5,0),"v":Vector3(randf_range(-.1,.1),.9,randf_range(-.1,.1)),"r":.25,"g":.5,"t":0.0,"d":3.0,"k":0,"s":randf()*6})
	if pol > 0 or (dir and dir.modo == "foge"):
		var p := viatura.position
		var a := fmod(j.T*3,1.0) < .5
		j.sp(p+Vector3(-.4,1.42,0), 2.2, Color(3,.1,.1,0) if a else Color(.2,0,0,0))
		j.sp(p+Vector3(.4,1.42,0), 2.2, Color(.1,.3,3.4,0) if not a else Color(0,0,.2,0))
	# seta do objetivo
	var o := alvo_pos()+Vector3(0,2.5+.12*sin(j.T*4),0)
	if not conversa and not (dir and dir.modo == "foge"):
		j.sp(o, .13, Color(1.4,1.25,1.0,0))

class Painel extends Control:
	var rp
	var dedos := {}
	var pedais := {}
	var centro := Vector2.ZERO
	var olhando := -1
	var mao := -1
	const CLARO := Color(.93,.91,.86)
	const SINAL := Color(.93,.30,.22)
	func _ready() -> void:
		set_anchors_preset(PRESET_FULL_RECT)
		mouse_filter = MOUSE_FILTER_IGNORE
	func solta_tudo() -> void:
		olhando = -1
		mao = -1
		pedais.clear()
		rp.joy = Vector2.ZERO
		rp.gas = 0
		rp.freia = 0
	func vs() -> Vector2:
		return get_viewport().get_visible_rect().size
	func acao() -> Rect2:
		var a: Rect2 = rp.j.area()
		return Rect2(vs().x/2-150, a.end.y-118, 300, 82) if rp.dir else Rect2(a.end.x-330, a.end.y-130, 300, 88)
	func pedal(n: String) -> Rect2:
		var a: Rect2 = rp.j.area()
		return Rect2(a.end.x-176, a.end.y-250, 146, 214) if n == "gas" else Rect2(a.end.x-340, a.end.y-180, 146, 144)
	func sai() -> Rect2:
		var a: Rect2 = rp.j.area()
		return Rect2(a.end.x-204, a.position.y+18, 180, 58)
	func _input(e: InputEvent) -> void:
		if not visible or rp.conversa:
			return
		if e is InputEventScreenTouch:
			if e.pressed:
				if rp.perto and acao().grow(10).has_point(e.position):
					rp.age()
				elif sai().grow(8).has_point(e.position) and rp.pol < 0 and not (rp.dir and rp.dir.modo == "foge"):
					if rp.dir:
						rp.estaciona()
					else:
						rp.j.ir("gar")
				elif e.position.x < vs().x*.45 and mao < 0:
					mao = e.index
					centro = e.position
				elif rp.dir:
					for n in ["gas","freio"]:
						if pedal(n).grow(14).has_point(e.position):
							pedais[e.index] = n
				elif olhando < 0:
					olhando = e.index
			else:
				pedais.erase(e.index)
				if e.index == mao:
					mao = -1
					rp.joy = Vector2.ZERO
				if e.index == olhando:
					olhando = -1
		elif e is InputEventScreenDrag:
			if e.index == mao:
				rp.joy = ((e.position-centro)/90).limit_length(1)
			elif e.index == olhando:
				rp.giro -= e.relative.x*.0045
				rp.incl = clampf(rp.incl+e.relative.y*.003, -.12, .7)
		elif e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_E:
			rp.age()
		rp.gas = 1.0 if "gas" in pedais.values() else 0.0
		rp.freia = 1.0 if "freio" in pedais.values() else 0.0
	func _process(_d: float) -> void:
		if visible:
			queue_redraw()
	func t(s: String, p: Vector2, tam: int, c := CLARO, f: Font = null, onde := 0) -> float:
		f = f if f else rp.j.FC
		var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
		p.y += tam*.34
		p.x -= w*onde*.5
		if c.v > .3:
			draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 8, Color(0,0,0,.62*c.a))
		draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, c)
		return w
	func bl(r: Rect2, c: Color) -> void:
		var s := StyleBoxFlat.new()
		s.bg_color = c
		s.set_corner_radius_all(3)
		draw_style_box(s, r)
	func _draw() -> void:
		if rp.conversa:
			return
		var a: Rect2 = rp.j.area()
		var o := a.position+Vector2(30,34)
		var foge: bool = rp.pol > 0 or (rp.dir and rp.dir.modo == "foge")
		draw_rect(Rect2(o.x-14, o.y-17, 4, 64 if not foge else 34), SINAL if foge else CLARO)
		t(rp.objetivo(), o, 31, SINAL if foge else CLARO)
		if not foge:
			t("%s     Moral %d     %dº da lista" % [rp.j.dinheiro(rp.j.G.din), rp.j.G.rep, rp.j.G.pos], o+Vector2(0,34), 23, Color(CLARO,.66))
		if rp.aviso_t > 0:
			t(rp.aviso, Vector2(vs().x/2, a.position.y+152), 26, Color(CLARO,minf(1,rp.aviso_t)), null, 1)
		if not foge:
			t("Pular viagem" if rp.dir else "Garagem", Vector2(a.end.x-36, sai().get_center().y), 26, Color(CLARO,.8), null, 2)
		var cj := centro if mao >= 0 else Vector2(a.position.x+150, a.end.y-150)
		if rp.dir:
			draw_line(cj-Vector2(96,0), cj+Vector2(96,0), Color(CLARO,.35), 3, true)
			draw_circle(cj+Vector2(rp.joy.x*80,0), 34, Color(CLARO,.6 if mao >= 0 else .3))
			for n in ["gas","freio"]:
				var r := pedal(n)
				bl(r, Color(CLARO,.34) if n in pedais.values() else Color(.02,.025,.03,.34))
				draw_rect(Rect2(r.position.x, r.end.y-3, r.size.x, 3), CLARO if n == "gas" else SINAL)
				t("Acelera" if n == "gas" else "Freio", r.get_center(), 29, CLARO, null, 1)
			var w := t(str(roundi(absf(rp.dir.v)*3.6)), Vector2(a.end.x-36, a.position.y+(122 if not foge else 62)), 78, CLARO, rp.j.F, 2)
			t("km/h", Vector2(a.end.x-46-w, a.position.y+(138 if not foge else 78)), 24, Color(CLARO,.6), null, 2)
			if foge and rp.dir.has("dist"):
				t("Viatura a %d m" % rp.dir.dist, o+Vector2(0,38), 25, Color(CLARO,.75))
		else:
			draw_arc(cj, 84, 0, TAU, 48, Color(CLARO,.3), 2, true)
			draw_circle(cj+rp.joy*66, 32, Color(CLARO,.6 if mao >= 0 else .28))
		if rp.perto:
			bl(acao(), CLARO)
			t({"carro":"Fugir" if rp.pol > 0 else "Entrar no carro","vaga":"Estacionar"}.get(rp.perto.papel, "Falar"), acao().get_center(), 36, Color(.06,.06,.065), rp.j.FC, 1)
		# direção do objetivo
		if rp.dir and rp.dir.modo == "foge":
			return
		var eu: Vector3 = rp.dir.p if rp.dir else rp.eu.position
		var d: Vector3 = rp.alvo_pos()-eu
		if d.length() > 6:
			var g := wrapf(atan2(d.x,d.z)-(rp.dir.cam if rp.dir else rp.giro), -PI, PI)
			var x := vs().x/2-clampf(g/1.2,-1,1)*vs().x*.3
			t("%d m" % d.length(), Vector2(x, a.position.y+96), 24, CLARO, null, 1)
			draw_colored_polygon(PackedVector2Array([Vector2(x-7,a.position.y+112),Vector2(x+7,a.position.y+112),Vector2(x,a.position.y+122)]), CLARO)

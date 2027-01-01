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
const MULHER := ["Viúva","Dona Turbina","Baiana Veloz"]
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

func cor_de(n: String) -> Vector4:
	var h := absi(hash(n))
	return Vector4((h%10)/10.0, (h%7)/7.5, (h%5)/5.0, 0)

func modelo_de(n: String) -> String:
	return "jogador_m" if n in MULHER else ["jogador_h","jogador_b"][absi(hash(n)) % 2]

func veste_eu(p: Pessoa) -> void:
	var c: Array = j.G.pers.c
	p.monta(j.G.pers.m, Vector4(c[0], c[1], c[2], 0))

func chama(n: String, papel: String, pos: Vector3, yaw: float, r = null, mod := "") -> void:
	var p := Pessoa.new().monta(mod if mod else modelo_de(n), cor_de(n))
	add_child(p)
	p.position = pos
	p.rotation.y = yaw
	p.nome = n
	p.cruza = 1.0 if papel == "rival" else 0.0
	var l := Label3D.new()
	l.text = n
	l.font = j.F
	l.font_size = 64
	l.outline_size = 18
	l.pixel_size = .0032
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.position.y = 2.08
	l.modulate = Color(.79,1,.24) if papel == "rival" else Color(1,1,1)
	l.visibility_range_end = 22
	p.add_child(l)
	gente.append({"p":p,"n":n,"papel":papel,"r":r,"yaw":yaw,"rot":l})

func entra(policia := false) -> void:
	for g in gente:
		g.p.queue_free()
	gente.clear()
	combinado = false
	provocou = false
	conversa = null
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
	chama("Tião", "mecanico", a.p+Vector3(-1.2,0,2.5), -PI/2-.5, null, "jogador_b")
	chama("Cida da Lanterna", "lanterna", Vector3(-3.2,0,-15.5), PI, null, "jogador_m")
	var outros: Array = Dados.LISTA.filter(func(o): return o.nome != j.alvo.nome)
	outros.shuffle()
	for i in 3:
		var q: Dictionary = v[[2,3,4][i]]
		chama(outros[i].nome, "piloto", q.p+Vector3(-q.s*3.2,0,-1.2+i*.4), -q.s*PI/2, outros[i])
	for q in v:
		if q.get("lanche"):
			chama("Neide", "lanche", q.p+Vector3(-q.s*.15,.56,.1), -q.s*PI/2, null, "jogador_m")
	pol = -1.0
	if viatura:
		viatura.visible = false
	avisa("Tião no zap: encontro hoje na beira da estrada. %s, %s." % [j.pista.amb.nome, j.pista.amb.lugar], 7)
	if policia:
		alarme()

func avisa(t: String, s := 4.0) -> void:
	aviso = t
	aviso_t = s

func alarme() -> void: # batida policial: chegar ao carro a tempo
	pol = 24.0
	eu.position = Vector3(-4,0,-74)
	if not viatura:
		viatura = Carro.new().monta("trovao", Color(.93,.93,.94), Color(.05,.05,.06), 2)
		add_child(viatura)
		viatura.luz(true)
	viatura.visible = true
	viatura.position = Vector3(1.8,0,-170)
	avisa("Sujou! Polícia na estrada. Corre pro seu carro!", 6)

func objetivo() -> String:
	if pol > 0:
		return "Fuja: chegue ao seu carro. %d s" % ceili(pol)
	return "Entre no seu carro para alinhar" if combinado else "Fale com "+j.alvo.nome+" para marcar o racha"

func alvo_pos() -> Vector3:
	return j.meu.position if combinado or pol > 0 else gente[0].p.position

func tick(dt: float) -> void:
	aviso_t -= dt
	var noite: bool = j.pista.amb.dia < .5
	luz.position = j.olho+Vector3(0,.7,0)
	luz.light_energy = (1.7 if conversa else .9) if noite else .35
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
	for g in gente:
		g.rot.visible = not conversa
	if eu.pisou:
		j.som.toca("passo", .22 if v.length() < 2 else .4, randf_range(.85,1.15))
	perto = null
	var m := 2.7
	for g in gente:
		var d: float = (g.p.position*Vector3(1,0,1)).distance_to(eu.position)
		var fala: bool = conversa == g
		g.p.fala = lerpf(g.p.fala, 1.0 if fala and fmod(j.T,7.0) < 4.5 else 0.0, minf(1, dt*4))
		g.p.cruza = lerpf(g.p.cruza, 1.0 if g.papel == "rival" and not fala and pol < 0 else 0.0, minf(1, dt*4))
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
	j.som.vol("grilo", .0 if j.pista.amb.get("chuva") else .22)
	j.som.vol("povo", .16)
	j.som.vol("chuva", .35 if j.pista.amb.get("chuva") else 0.0)
	if pol > 0:
		pol -= dt
		viatura.position.z = lerpf(-170, -46, clampf(1-pol/24.0,0,1))
		viatura.pose(0,0,j.T*40,j.T*40,0)
		j.som.vol("sirene", .1+.5*clampf(1-pol/24.0,0,1))
		if pol <= 0:
			preso(false)

func preso(fugiu: bool) -> void:
	pol = -1.0
	j.som.vol("sirene", 0)
	viatura.visible = false
	if fugiu:
		j.G.rep = int(j.G.rep)+1
		fala(null, "Estrada de terra", "Farol apagado, pé embaixo pela estrada de terra. A viatura passou reto. A galera comentou: moral +1.", [["Voltar quando esfriar", func(): entra()],["Ir pra garagem", func(): j.ir("gar")]])
	else:
		var m: float = minf(j.G.din*.2, 4000)
		j.G.din -= m
		fala(null, "Blitz", "Te pegaram a pé, do lado do carro. Multa de %s e um sermão de meia hora." % j.dinheiro(m), [["Seguir a vida", func(): entra()],["Ir pra garagem", func(): j.ir("gar")]])
	j.salvar()

func age() -> void:
	if conversa or not perto:
		return
	j.som.toca("clique", .5)
	if perto.papel == "carro":
		if pol > 0:
			preso(true)
		else:
			fecha()
			j.iniciar()
		return
	papo(perto)

func fecha() -> void:
	conversa = null
	j.ui.visible = false

func fala(g, nome: String, texto: String, ops: Array) -> void:
	conversa = g if g else {"n":nome,"papel":"narra"}
	painel.dedos.clear()
	joy = Vector2.ZERO
	var ns := [j.lab(nome, 46, j.F, Color(.79,1,.24)), j.lab(texto, 28)]
	for i in ops.size():
		ns.append(j.bot(ops[i][0], ops[i][1], i == 0, 66))
		ns[-1].add_theme_font_size_override("font_size", 31)
	j.ui.visible = true
	j.base([], ns)

func papo(g: Dictionary) -> void:
	var a: Dictionary = j.alvo
	var sair := ["Até mais", fecha]
	match g.papel:
		"rival":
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
	if conversa and conversa.get("p"):
		var p: Vector3 = conversa.p.position
		var d := (eu.position-p)*Vector3(1,0,1)
		d = d.normalized()
		var l := Vector3(d.z,0,-d.x)
		return [p+d*2.0+l*.55+Vector3(0,1.62,0), p+Vector3(0,1.42,0)+l*.62, 40.0, 7.0, "papo"]
	var f := Vector3(sin(giro)*cos(incl),-sin(incl),cos(giro)*cos(incl))
	var c := eu.position+Vector3(0,1.5,0)
	var l := Vector3(-f.z,0,f.x)
	var corre := clampf(eu.anda, 0, 1)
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
	if pol > 0:
		var p := viatura.position
		var a := fmod(j.T*3,1.0) < .5
		j.sp(p+Vector3(-.4,1.42,0), 2.2, Color(3,.1,.1,0) if a else Color(.2,0,0,0))
		j.sp(p+Vector3(.4,1.42,0), 2.2, Color(.1,.3,3.4,0) if not a else Color(0,0,.2,0))
	# seta do objetivo
	var o := alvo_pos()+Vector3(0,2.5+.12*sin(j.T*4),0)
	if not conversa:
		j.sp(o, .22, Color(.9,1.5,.2,0))

class Painel extends Control:
	var rp
	var dedos := {}
	var centro := Vector2.ZERO
	var olhando := -1
	var mao := -1
	var ver := Color(.79,1,.24)
	func _ready() -> void:
		set_anchors_preset(PRESET_FULL_RECT)
		mouse_filter = MOUSE_FILTER_IGNORE
	func vs() -> Vector2:
		return get_viewport().get_visible_rect().size
	func acao() -> Rect2:
		var a: Rect2 = rp.j.area()
		return Rect2(a.end.x-330, a.end.y-130, 306, 104)
	func sai() -> Rect2:
		var a: Rect2 = rp.j.area()
		return Rect2(a.end.x-204, a.position.y+18, 180, 62)
	func _input(e: InputEvent) -> void:
		if not visible or rp.conversa:
			olhando = -1
			mao = -1
			return
		if e is InputEventScreenTouch:
			if e.pressed:
				if rp.perto and acao().grow(10).has_point(e.position):
					rp.age()
				elif sai().grow(8).has_point(e.position) and rp.pol < 0:
					rp.j.ir("gar")
				elif e.position.x < vs().x*.42 and mao < 0:
					mao = e.index
					centro = e.position
				elif olhando < 0:
					olhando = e.index
			else:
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
	func _process(_d: float) -> void:
		if visible:
			queue_redraw()
	func t(s: String, p: Vector2, tam: int, c := Color.WHITE, f: Font = null, meio := false) -> float:
		f = f if f else rp.j.FB
		var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x
		p.y += tam*.34
		if meio:
			p.x -= w/2
		draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, 9, Color(0,0,0,.6))
		draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, c)
		return w
	func bl(r: Rect2, c: Color) -> void:
		var s := StyleBoxFlat.new()
		s.bg_color = c
		s.set_corner_radius_all(10)
		draw_style_box(s, r)
	func _draw() -> void:
		if rp.conversa:
			return
		var a: Rect2 = rp.j.area()
		var o := a.position+Vector2(26,34)
		t(rp.objetivo(), o, 32, Color(1,.4,.33) if rp.pol > 0 else Color(.95,.96,.94), rp.j.F)
		t("%s   Moral %d   Posição %d" % [rp.j.dinheiro(rp.j.G.din), rp.j.G.rep, rp.j.G.pos], o+Vector2(0,40), 25, ver)
		if rp.aviso_t > 0:
			var w: float = rp.j.FB.get_string_size(rp.aviso, HORIZONTAL_ALIGNMENT_LEFT, -1, 25).x
			var c := Color(.03,.045,.05,.82*minf(1,rp.aviso_t))
			bl(Rect2(vs().x/2-w/2-22, a.position.y+146, w+44, 52), c)
			t(rp.aviso, Vector2(vs().x/2, a.position.y+172), 25, Color(1,1,1,minf(1,rp.aviso_t)), null, true)
		if rp.pol < 0:
			bl(sai(), Color(.035,.05,.058,.74))
			t("Garagem", sai().get_center(), 29, Color(.95,.96,.94), rp.j.F, true)
		var cj := centro if mao >= 0 else Vector2(a.position.x+150, a.end.y-180)
		draw_circle(cj, 92, Color(.035,.05,.058,.38))
		draw_arc(cj, 92, 0, TAU, 48, Color(1,1,1,.35), 3, true)
		draw_circle(cj+rp.joy*72, 40, Color(1,1,1,.55 if mao >= 0 else .3))
		if rp.perto:
			bl(acao(), ver)
			t({"carro":"Fugir" if rp.pol > 0 else "Entrar no carro"}.get(rp.perto.papel, "Falar"), acao().get_center(), 44, Color(.05,.07,.02), rp.j.F, true)
		# direção do objetivo
		var d: Vector3 = rp.alvo_pos()-rp.eu.position
		if d.length() > 6:
			var g := wrapf(atan2(d.x,d.z)-rp.giro, -PI, PI)
			var x := vs().x/2-clampf(g/1.2,-1,1)*vs().x*.38
			t("%d m" % d.length(), Vector2(x, a.position.y+96), 27, ver, rp.j.F, true)
			draw_colored_polygon(PackedVector2Array([Vector2(x-11,a.position.y+116),Vector2(x+11,a.position.y+116),Vector2(x,a.position.y+132)]), ver)

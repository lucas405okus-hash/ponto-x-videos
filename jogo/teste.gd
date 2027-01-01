extends Node
# -- --teste (regras, sem imagem) | -- --fotos (capturas). Piloto automático joga corridas inteiras.
var j
var falhas := 0
var conta := -1
var ver_replay := false

func ok(b: bool, t: String) -> void:
	print("OK   " if b else "FALHA ", t)
	falhas += 0 if b else 1

func dedo(n: String, v: bool) -> void:
	if v:
		j.hud.dedos[n] = n
	else:
		j.hud.dedos.erase(n)

func dirige() -> void:
	var R = j.R
	var c: Dados.Motor = R.c
	match R.fase:
		"replay":
			if not ver_replay:
				j.botao()
		"intro":
			if R.t > 1.2:
				j.botao()
		"burn":
			dedo("gas", c.temp < .9)
			if c.temp >= .9:
				j.botao()
		"alinha":
			dedo("gas", c.rpm < 5000)
			if R.luz and conta < 0:
				conta = 12
			if conta > 0:
				conta -= 1
				if conta == 0:
					j.botao()
		"vai":
			conta = -1
			dedo("gas", c.slip < .8)
			dedo("nitro", R.tv > 1.2)
			dedo("esq", R.x > -2.1 and false)
			if c.rpm > 6750:
				j.botao()

func espera(f: Callable, lim := 3000) -> bool:
	j.tela_fx.visible = false
	for i in lim:
		if i % 300 == 299:
			print("  quadro %d, %.0f s reais, tela %s, fase %s" % [i+1, Time.get_ticks_msec()/1000.0, j.tela, j.R.fase if j.R else "-"])
		if f.call():
			j.tela_fx.visible = true
			return true
		await get_tree().process_frame
	return false

func prepara(car: String, n: int, i: int) -> void:
	j.G.car = car
	j.vit = car
	j.G.din = 999999.0
	var u := Dados.zerado()
	for k in u:
		u[k] = n
	j.G.cars[car] = {"cor":Dados.LOJA.find(Dados.carro(car))*2+1,"up":u}
	j.alvo = Dados.LISTA[i]
	j.prepara_pista()

func foto(n: String, q := 4) -> void:
	RenderingServer.render_loop_enabled = true
	for i in q:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://%s.png" % n)
	print("FOTO ", n, " ", Time.get_ticks_msec()/1000, " s, ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " primitivas, ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " desenhos ", Engine.get_frames_per_second())
	if not RenderingServer.get_rendering_device(): # só no OpenGL do teste local, com --fixed-fps
		RenderingServer.render_loop_enabled = false

func _ready() -> void:
	j.piloto = dirige
	await get_tree().process_frame
	var fotos := "--fotos" in OS.get_cmdline_user_args()
	for k in ["trovao","bravo","caixote","carcara","ronin"]:
		var m := Pecas.malhas(k)
		ok(m.has("corpo") and m.has("roda_d") and m.has("roda_t"), "modelo "+k)
	for n in ["mureta","poste","container","predio1","predio6","solta_capo","solta_caco","carreta","reboque","tenda","lanche","cana","capim","arvore1","cerca","defensa","rocha1","morro","guindaste","tambor"]:
		ok(Pecas.peca(n) != null, "peça "+n)
	if fotos:
		await cliques()
		return
	var v := [["caixote",0,9],["caixote",1,9],["caixote",2,8],["caixote",3,7],["trovao",3,6],["trovao",4,5],["bravo",3,4],["bravo",4,3],["carcara",3,2],["carcara",4,1],["ronin",4,0]]
	var ganhas := 0
	for c in v:
		j.G.pos = c[2]+2
		prepara(c[0], c[1], c[2])
		j.iniciar()
		var r = j.R
		await espera(func(): return j.tela == "res")
		print("CORRIDA %s nível %d x %s: %.2f s, %d km/h, venci=%s" % [c[0],c[1],j.alvo.nome,r.et,r.vf*3.6,r.venci])
		if c[1] > 0:
			ganhas += 1 if r.venci else 0
			ok(r.et > 4 and not r.bat, "corrida completa")
	ok(ganhas >= 8, "dá para vencer a lista (%d de 10)" % ganhas)
	j.prepara_treino()
	j.iniciar()
	j.fase("alinha")
	j.R.c.rpm = 4000.0
	j.largada()
	ok(j.R.queimou, "queima a largada antes da lanterna")
	await espera(func(): return j.tela == "res")
	ok(not j.R.venci, "quem queima não vence")
	prepara("bravo", 4, 4)
	j.iniciar()
	await espera(func(): return j.R.fase == "vai" and j.R.c.v > 45)
	j.R.x = -5.2
	await get_tree().process_frame
	ok(j.R.bat and j.soltas.size() >= 11, "batida solta peças (%d)" % j.soltas.size())
	ok(await espera(func(): return j.tela == "res"), "batida termina a corrida")
	ok(not j.R.venci and absf(j.meu.rotation.z) < 40, "quem bate não vence")
	await rp_regras()
	var d: float = j.G.din
	j.vit = "caixote"
	j.ir("gar")
	ok(j.ui.get_child_count() > 0 and d >= 0, "garagem abre")
	j.ir("lista")
	ok(j.ordem().size() == 11, "lista com 11")
	print("RESULTADO falhas=", falhas)
	get_tree().quit(1 if falhas else 0)

func rp_regras() -> void:
	j.G.pos = 11
	j.G.din = 3000.0
	j.pegos = false
	j.ir("gar")
	j.ir("rp")
	var rp: RP = j.rp
	ok(rp.gente.size() == 7, "acampamento com 7 personagens (%d)" % rp.gente.size())
	ok(rp.dir != null and rp.dir.modo == "chega", "chega dirigindo")
	rp.gas = 1
	await espera(func(): return rp.dir == null or rp.dir.p.z > -70, 2400)
	ok(rp.dir != null and rp.dir.p.z > -72, "estrada até o encontro (z %.0f)" % rp.dir.p.z)
	rp.gas = 0
	rp.freia = 1
	await espera(func(): return rp.dir.v < 4, 600)
	rp.freia = 0
	ok(rp.dir.v < 4.1, "freia")
	var preso_em := 0
	for q in 900: # dirige a esmo sem entrar em nada
		rp.joy = Vector2(randf_range(-1,1),0)
		rp.gas = 1.0 if randf() < .7 else 0.0
		rp.freia = 1.0 if randf() < .25 else 0.0
		rp.tick(.03)
		for o in j.pista.obst:
			if Vector2(rp.dir.p.x, rp.dir.p.z).distance_to(o[0]) < o[1]*.8:
				preso_em += 1
	ok(preso_em < 12, "carro não atravessa obstáculos (%d)" % preso_em)
	rp.joy = Vector2.ZERO
	rp.gas = 0
	rp.freia = 0
	rp.dir.v = 0.0
	rp.dir.p = j.pista.vagas[0].p+Vector3(-3,0,0)
	rp.tick(.016)
	ok(rp.perto != null and rp.perto.papel == "vaga", "vaga para estacionar")
	rp.age()
	ok(rp.dir == null and rp.eu.visible, "desce do carro")
	var z0: float = rp.eu.position.z
	rp.joy = Vector2(0, -1)
	await espera(func(): return false, 60)
	ok(rp.eu.position.z < z0-2, "anda para a frente (%.1f m)" % (z0-rp.eu.position.z))
	rp.joy = Vector2.ZERO
	for q in 400: # anda a esmo e nunca atravessa carro, carreta ou tenda
		rp.joy = Vector2.from_angle(randf()*TAU)
		rp.tick(.05)
	rp.joy = Vector2.ZERO
	rp.tick(.01)
	var dentro := 0
	for o in j.pista.obst:
		if Vector2(rp.eu.position.x, rp.eu.position.z).distance_to(o[0]) < o[1]-.1:
			dentro += 1
	ok(dentro == 0, "não atravessa obstáculos")
	for g in rp.gente:
		rp.eu.position = g.p.position*Vector3(1,0,1)+Vector3(sin(g.yaw),0,cos(g.yaw))*1.9
		rp.tick(.016)
		rp.age()
		ok(rp.conversa != null and rp.perto != null, "conversa com "+g.n)
		rp.fecha()
	rp.eu.position = rp.gente[0].p.position+Vector3(1.2,0,0)
	rp.tick(.016)
	rp.papo(rp.gente[0])
	rp.provoca(rp.gente[0])
	ok(j.alvo.aposta == 1800, "provocar aumenta a aposta (%d)" % j.alvo.aposta)
	rp.fechou(rp.gente[0], 0, "ok")
	rp.fecha()
	rp.eu.position = j.meu.position+Vector3(-3,0,2)
	rp.tick(.016)
	ok(rp.perto != null and rp.perto.papel == "carro", "combinado libera o carro")
	rp.age()
	ok(j.tela == "hud" and j.R != null, "entrar no carro começa o racha")
	j.ir("rp")
	rp.alarme()
	rp.eu.position = j.meu.position+Vector3(-3,0,2)
	rp.tick(.016)
	rp.age()
	ok(rp.dir != null and rp.dir.modo == "foge", "fuga no volante")
	var din: float = j.G.din
	await espera(func(): return rp.conversa != null, 3000)
	ok(rp.conversa != null and j.G.din < din, "parado, a viatura pega")
	rp.entra(true)
	rp.eu.position = j.meu.position+Vector3(-3,0,2)
	rp.tick(.016)
	rp.age()
	din = j.G.din
	rp.gas = 1
	var n := 0
	while rp.conversa == null and n < 6000:
		var q: Dictionary = rp.dir
		var mira := atan2(0.0-q.p.x, 14.0)
		rp.joy = Vector2(clampf(-angle_difference(q.yaw, mira)*2.5,-1,1), 0)
		await espera(func(): return false, 1)
		n += 1
	ok(j.G.din == din, "dirigindo bem escapa da viatura em %.0f s" % (n/60.0))
	rp.fecha()
	rp.alarme()
	din = j.G.din
	await espera(func(): return rp.pol < 0, 2000)
	ok(j.G.din < din, "ser pego custa multa")
	rp.fecha()

func cliques() -> void:
	var so := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("so="):
			so = a.substr(3)
	var quer := func(n: String) -> bool: return so == "" or n in so.split(",")
	if quer.call("rp"):
		for c in [["canavial",11],["pedreira",9],["cerrado",8]]:
			j.G.pos = c[1]
			j.pegos = false
			j.ir("rp")
			var rp: RP = j.rp
			rp.dir.p.z = -150.0
			rp.dir.v = 20.0
			for q in 12:
				rp.tick(.016)
			j.corte_cam = ""
			await foto("rp_"+c[0]+"_0dir", 3)
			rp.estaciona()
			for q in 30:
				rp.tick(.016)
			j.corte_cam = ""
			await foto("rp_"+c[0]+"_1", 3)
			rp.eu.position = Vector3(1,0,-56)
			rp.giro = PI+.5
			rp.incl = .1
			j.corte_cam = ""
			rp.joy = Vector2(.2,-1)
			for q in 20:
				rp.tick(.016)
			await foto("rp_"+c[0]+"_2", 2)
			rp.joy = Vector2.ZERO
			if c[0] == "canavial":
				rp.eu.position = Vector3(-7.4,0,-77)
				rp.giro = -2.2
				j.corte_cam = ""
				await foto("rp_fogueira", 2)
				rp.alarme()
				rp.pol = 5.0
				rp.giro = PI
				j.corte_cam = ""
				await foto("rp_policia", 2)
				rp.foge()
				rp.dir.p = Vector3(-1.5,0,40)
				rp.dir.yaw = 0.0
				rp.dir.cam = 0.0
				rp.dir.v = 28.0
				rp.viatura.position = Vector3(1.5,0,26)
				for q in 10:
					rp.tick(.016)
				j.corte_cam = ""
				await foto("rp_fuga", 3)
				rp.sai_volante()
				j.meu.position = j.pista.vagas[0].p
				j.rival.position = j.pista.vagas[1].p
				rp.pol = -1.0
				rp.viatura.visible = false
			rp.eu.position = rp.gente[0].p.position+Vector3(1.9,0,.3)
			rp.papo(rp.gente[0])
			for q in 40:
				rp.tick(.03)
			j.corte_cam = ""
			await foto("rp_"+c[0]+"_3papo", 3)
			rp.fecha()
		j.G.pos = 11
		j.ir("pers")
		await foto("00_piloto")
	if quer.call("menu"):
		j.T = 0.0
		j.ir("ini")
		await foto("01_inicio")
		j.ir("gar")
		await foto("02_garagem")
		j.ir("lista")
		await foto("03_lista")
		for k in [["trovao",4.5],["bravo",9.0],["carcara",25.0],["ronin",38.0]]:
			j.corte_cam = ""
			j.vit = k[0]
			j.T = k[1]
			j.ir("gar")
			await foto("04_"+k[0])
	for c in [["canavial","caixote",1,9],["pedreira","bravo",4,1],["cerrado","ronin",4,0]]:
		if not quer.call(c[0]):
			continue
		var r: Viewport = get_viewport()
		prepara(c[1],c[2],c[3])
		await foto(c[0]+"_1acordo")
		r.disable_3d = true
		j.espelho.render_target_update_mode = SubViewport.UPDATE_DISABLED
		j.iniciar()
		var liga := func(x: bool):
			r.disable_3d = not x
			j.espelho.render_target_update_mode = SubViewport.UPDATE_ALWAYS if x else SubViewport.UPDATE_DISABLED
		for e in [["2burnout",func(): return j.R.fase == "burn" and j.R.c.temp > .8],["3lanterna",func(): return j.R.luz],["4saida",func(): return j.R.fase == "vai" and j.R.tv > .9],["5corrida",func(): return j.R.fase == "vai" and j.R.tv > 2.6],["6chegada",func(): return j.R.fase == "fim" and j.R.t > .25]]:
			await espera(e[1])
			liga.call(true)
			await foto(c[0]+"_"+e[0],2)
			liga.call(false)
		await espera(func(): return j.tela == "res")
		liga.call(true)
		await foto(c[0]+"_7resultado")
	if quer.call("batida"):
		prepara("bravo", 4, 4)
		await foto("batida_0acordo")
		var v := get_viewport()
		v.disable_3d = true
		j.espelho.render_target_update_mode = SubViewport.UPDATE_DISABLED
		j.iniciar()
		for x in [["1",.35],["2",1.3],["3",9.0]]:
			if x[0] == "1":
				await espera(func(): return j.R.fase == "vai" and j.R.c.v > 48)
				j.R.x = -5.2
			var t0: float = j.T
			await espera(func(): return j.T-t0 > x[1] or j.R.c.v < .5)
			v.disable_3d = false
			j.espelho.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			await foto("batida_"+x[0], 2)
			v.disable_3d = true
			j.espelho.render_target_update_mode = SubViewport.UPDATE_DISABLED
	if quer.call("replay"):
		var v := get_viewport()
		ver_replay = true
		prepara("trovao", 4, 5)
		v.disable_3d = true
		j.espelho.render_target_update_mode = SubViewport.UPDATE_DISABLED
		j.iniciar()
		for x in [["1",.5],["2",1.35],["3",2.5]]:
			await espera(func(): return j.R and j.R.fase == "replay" and j.R.rt > x[1])
			v.disable_3d = false
			j.espelho.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			await foto("replay_"+x[0], 2)
			v.disable_3d = true
			j.espelho.render_target_update_mode = SubViewport.UPDATE_DISABLED
	print("RESULTADO falhas=", falhas)
	OS.kill(OS.get_process_id())

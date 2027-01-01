class_name Dados
# Números do jogo e física da arrancada (sem imagem; testado em teste.gd)
const PECAS := [["motor","Motor"],["turbo","Turbo"],["nitro","Nitro"],["pneu","Pneus"],["cambio","Câmbio"],["peso","Alívio de peso"]]
const LOJA := [{"k":"caixote","nome":"Caixote 88","preco":0,"hp":300.0,"kg":1060.0,"mu":1.0},{"k":"trovao","nome":"Trovão 71","preco":9000,"hp":400.0,"kg":1390.0,"mu":1.09},{"k":"bravo","nome":"Bravo 69","preco":22000,"hp":500.0,"kg":1360.0,"mu":1.16},{"k":"carcara","nome":"Carcará V8","preco":42000,"hp":640.0,"kg":1480.0,"mu":1.25},{"k":"ronin","nome":"Ronin R","preco":80000,"hp":740.0,"kg":1240.0,"mu":1.27}]
const LISTA := [
 {"nome":"O Coronel","k":"trovao","cor":Color(.11,.11,.12),"cor2":Color(.7,.1,.1),"faixa":1,"et":5.85,"aposta":60000,"pista":"cerrado","dist":402,"fala":"Essa rua é minha faz onze anos. Traz o guincho, que você vai precisar."},
 {"nome":"Irmãos Faísca","k":"ronin","cor":Color(.86,.33,.05),"faixa":0,"et":6.0,"aposta":38000,"pista":"pedreira","dist":201,"fala":"Um dirige, o outro reza. Hoje quem reza é você."},
 {"nome":"Viúva","k":"bravo","cor":Color(.24,.07,.28),"cor2":Color(.8,.8,.81),"faixa":1,"et":6.2,"aposta":26000,"pista":"cerrado","dist":201,"fala":"O carro era do meu marido. O pé sempre foi meu."},
 {"nome":"Doutor Torque","k":"carcara","cor":Color(.77,.77,.75),"cor2":Color(.15,.24,.48),"faixa":2,"et":6.35,"aposta":18000,"pista":"canavial","dist":402,"fala":"O diagnóstico é simples: falta motor aí."},
 {"nome":"Pardal","k":"caixote","cor":Color(.12,.42,.42),"faixa":0,"et":6.5,"aposta":12000,"pista":"pedreira","dist":201,"fala":"Todo mundo ri do meu carrinho até a lanterna acender."},
 {"nome":"Baiana Veloz","k":"trovao","cor":Color(.88,.61,.06),"cor2":Color(.1,.1,.1),"faixa":1,"et":6.7,"aposta":8000,"pista":"canavial","dist":201,"fala":"Vim de longe pra ganhar de perto."},
 {"nome":"Caipira","k":"carcara","cor":Color(.19,.38,.25),"cor2":Color(.8,.77,.68),"faixa":2,"et":6.95,"aposta":5500,"pista":"cerrado","dist":201,"fala":"Na roça isso aí a gente usa pra puxar arado."},
 {"nome":"Magrão da Solda","k":"bravo","cor":Color(.09,.20,.42),"cor2":Color(.85,.85,.85),"faixa":1,"et":7.2,"aposta":3500,"pista":"pedreira","dist":201,"fala":"Fiz esse carro inteiro na garagem de casa. E você?"},
 {"nome":"Dona Turbina","k":"ronin","cor":Color(.50,.05,.14),"faixa":0,"et":7.55,"aposta":2200,"pista":"canavial","dist":201,"fala":"Meu turbo enche antes de você soltar a embreagem."},
 {"nome":"Zé Fumaça","k":"trovao","cor":Color(.5,.52,.55),"cor2":Color(.1,.1,.1),"faixa":1,"et":7.95,"aposta":1200,"pista":"canavial","dist":201,"fala":"Gasto mais pneu no aquecimento que você na vida."}]
const CORES := [Color(.60,.06,.05),Color(.74,.33,.06),Color(.76,.62,.16),Color(.08,.27,.15),Color(.09,.34,.36),Color(.06,.14,.37),Color(.22,.08,.26),Color(.38,.06,.13),Color(.82,.81,.78),Color(.38,.40,.42),Color(.07,.07,.08)]
const ACORDOS := [["Largada igual",1.0,0.0],["Pedir 1 carro",.6,.16],["Dar 1 carro",1.6,-.16]]
const RED := 7200.0
const RAIO := .36
const MARCHAS := [2.75,1.82,1.35,1.06,.86]
const FAIXA := [4300.0,5700.0]
static func zerado() -> Dictionary:
	return {"motor":0,"turbo":0,"nitro":0,"pneu":0,"cambio":0,"peso":0}
static func carro(k: String) -> Dictionary:
	for c in LOJA:
		if c.k == k:
			return c
	return LOJA[0]
static func ficha(c: Dictionary, up: Dictionary, dist := 201) -> Dictionary:
	var hp: float = c.hp + (up.motor*55 + up.turbo*48)*sqrt(c.hp/300.0)
	var v := 46 + pow(hp, 1.0/3)*3.1 + (9 if dist > 300 else 0)
	return {"hp":hp,"kg":c.kg-up.peso*45,"mu":c.mu+up.pneu*.105,"turbo":up.turbo,"troca":.30-up.cambio*.045,"nhp":60.0+up.nitro*55 if up.nitro else 0.0,"nt":.9+up.nitro*.42 if up.nitro else 0.0,"fin":RED/60*TAU*RAIO/MARCHAS[4]/v}
static func et_de(r: Dictionary) -> float:
	return r.et*(1.46 if r.dist > 300 else 1.0)
static func curva_x(t: float, et: float, d: float) -> float:
	return 0.0 if t <= 0 else d*pow(t/et, 1.62)
static func curva_v(t: float, et: float, d: float) -> float:
	return 0.0 if t <= 0 else d*1.62/et*pow(t/et, .62)
class Motor:
	var f: Dictionary
	var corte := 1.0
	var x := 0.0
	var v := 0.0
	var w := 0.0
	var g := 0
	var rpm := 1100.0
	var gas := 0.0
	var turbo := 0.0
	var cut := 0.0
	var nos := 0.0
	var temp := .8
	var slip := 0.0
	var a := 0.0
	var solto := false
	var nit := false
	func _init(ficha_: Dictionary, corte_ := 1.0):
		f = ficha_
		corte = corte_
		nos = f.nt
	func passo(dt: float, acel: bool, nitro: bool) -> void:
		var n := maxi(1, ceili(dt*600))
		var h := dt/n
		var mt := .74+.26*sqrt(clampf(temp,0,1)) if temp < 1 else 1-minf(.16,(temp-1)*.8)
		nit = false
		for i in n:
			gas += clampf((1.0 if acel else 0.0)-gas, -h*11, h*9)
			var k: float = MARCHAS[g]*f.fin/RAIO
			var wr := w*k*9.549
			if not solto:
				var lim := RED-600
				rpm += ((9000.0 if acel else 900.0)-rpm)*h*(.95 if acel else 1.7)
				if rpm > lim:
					rpm = lim-250
				turbo += ((rpm/RED if acel else 0.0)-turbo)*h*1.5
				v = 0
				w = 0
				continue
			rpm = maxf(wr, 3000.0 if v < 14 and g == 0 else 1100.0)
			cut = maxf(0, cut-h)
			turbo += (gas*minf(1, rpm/4600)-turbo)*h*(3.4 if gas > .5 else 8.0)
			var r := rpm/RED
			var tq: float = f.hp*7022/5900*(.80+.32*sin(minf(1.08,r)*2.55)-.10*r)*(1-.035*f.turbo+.035*f.turbo*turbo*1.15)
			var F: float = gas*tq*MARCHAS[g]*f.fin/RAIO*.86
			if g == 0:
				F *= corte
			if nitro and nos > 0 and gas > .5:
				nos -= h
				nit = true
				F += f.nhp*745*.86/maxf(w, 9)
			if cut > 0:
				F *= .08
			if wr > RED:
				F = -500
			var sr := (w-v)/maxf(v*.55,3.2)
			var q := absf(sr)
			var cap: float = f.mu*mt*f.kg*9.81*(1+minf(.12,v*v*.00004))
			var tr := signf(sr)*cap*(q/.13 if q < .13 else maxf(.70,1-(q-.13)*.42))
			w = maxf(0, w+(F-tr)/(95+21*MARCHAS[g]*MARCHAS[g])*h)
			a = (tr-.42*v*v-190)/f.kg
			v = maxf(0, v+a*h)
			x += v*h
			slip += (sr-slip)*minf(1, h*30)
	func largar() -> void:
		solto = true
		w = maxf(0, (rpm-2300)/RED*6.2)
	func trocar() -> float:
		if g > 3 or cut > 0:
			return -1.0
		var r := rpm/RED
		var q := .45 if r > .995 else clampf(1-absf(r-.95)/.13,0,1)
		g += 1
		cut = f.troca*(1.45-.85*q)
		return q

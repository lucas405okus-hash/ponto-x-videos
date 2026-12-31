extends Node
# Armas, progresso e ajustes. Tudo fica salvo no aparelho.
signal mudou

const ARQUIVO := "user://nucleo_zero.json"

const ARMAS := {
	"pistola": {nome = "P-15 Vigia", tipo = "Pistola", no = "pistol", anim = "pistol", preco = 0, dano = 34.0, cad = 0.15, pente = 15, reserva = 90, troca = 1.5, abre = 0.9, abre_mira = 0.25, coice = 0.9, zoom = 58.0, auto = false, projeteis = 1, pos = Vector3(0.15, -0.02, -0.1), mira = Vector3(0, -0.0112, 0.0), som = "res://fps/recursos/audio/tiro_pistola.tres", tom = 1.0},
	"fuzil": {nome = "FA-7 Falcão", tipo = "Fuzil de assalto", no = "assualt", anim = "assualt", preco = 0, dano = 26.0, cad = 0.1, pente = 30, reserva = 150, troca = 1.8, abre = 1.3, abre_mira = 0.3, coice = 0.65, zoom = 50.0, auto = true, projeteis = 1, pos = Vector3(0.25, -0.05, 0.05), mira = Vector3(0, 0.0207, 0.05), som = "res://fps/recursos/audio/tiro_fuzil.tres", tom = 1.0},
	"metralhadora": {nome = "MG-90 Trovão", tipo = "Metralhadora", no = "lmg", anim = "lmg", preco = 3500, dano = 24.0, cad = 0.08, pente = 100, reserva = 300, troca = 3.6, abre = 2.2, abre_mira = 0.8, coice = 0.6, zoom = 55.0, auto = true, projeteis = 1, pos = Vector3(0.3, -0.05, 0.15), mira = Vector3(0, -0.0275, 0.05), som = "res://fps/recursos/audio/tiro_metralhadora.tres", tom = 1.0},
	"escopeta": {nome = "E-12 Marreta", tipo = "Escopeta", no = "shotgun", anim = "shotgun", preco = 2200, dano = 17.0, cad = 0.75, pente = 7, reserva = 42, troca = 1.6, abre = 4.0, abre_mira = 2.8, coice = 2.4, zoom = 60.0, auto = false, projeteis = 9, pos = Vector3(0.22, -0.05, 0.0), mira = Vector3(0, -0.0271, 0.0), som = "res://fps/recursos/audio/tiro_escopeta.tres", tom = 1.0},
	"precisao": {nome = "RP-3 Lince", tipo = "Rifle de precisão", no = "rifle", anim = "rifle", preco = 5200, dano = 95.0, cad = 0.6, pente = 8, reserva = 48, troca = 2.2, abre = 2.5, abre_mira = 0.02, coice = 2.0, zoom = 28.0, auto = false, projeteis = 1, pos = Vector3(0.25, -0.05, 0.05), mira = Vector3(0, -0.01, 0.05), som = "res://fps/recursos/audio/tiro_precisao.tres", tom = 1.0},
}
const MELHORIAS := {"dano": "Dano", "recarga": "Recarga", "controle": "Controle"}
const MISSOES := [
	{id = "abates", texto = "Destrua %d robôs", passo = 15, premio = 400},
	{id = "criticos", texto = "Acerte %d pontos fracos", passo = 20, premio = 350},
	{id = "ondas", texto = "Vença %d ondas", passo = 6, premio = 500},
]
const CORES := [
	{nome = "Padrão", cor = Color(1, 1, 1), preco = 0},
	{nome = "Areia", cor = Color(0.95, 0.74, 0.48), preco = 600},
	{nome = "Oliva", cor = Color(0.52, 0.62, 0.38), preco = 600},
	{nome = "Carvão", cor = Color(0.24, 0.26, 0.3), preco = 900},
	{nome = "Rubro", cor = Color(0.95, 0.25, 0.18), preco = 1200},
]

# modos de jogo; um módulo pode somar os seus ("dono" = nome do módulo que cuida das regras)
var modos := {
	"operacao": {nome = "Operação Reator", texto = "Avance da entrada até o reator e destrua 5 ondas de robôs.", inicio = Vector3(64.8, -1.0, 78.8), mira = Vector3.ZERO},
	"sobrevivencia": {nome = "Sobrevivência", texto = "Comece dentro do reator. As ondas não acabam. Até onde você vai?", inicio = Vector3(-2.96, -11.5, 20.2), mira = Vector3(-9, -11, -17)},
}

var d := {
	extras = {},
	creditos = 800, xp = 0, primaria = "fuzil", compradas = ["pistola", "fuzil"], melhorias = {},
	cor = 0, cores = [0], abates = 0, criticos = 0, ondas = 0, partidas = 0, vitorias = 0, recorde = 0,
	coletadas = {"abates": 0, "criticos": 0, "ondas": 0},
	sens = 1.0, volume = 0.8, musica = 0.5, qualidade = 1, ajuda = true, grude = 1, fps = false,
}

func _ready() -> void:
	if FileAccess.file_exists(ARQUIVO):
		var v: Variant = JSON.parse_string(FileAccess.get_file_as_string(ARQUIVO))
		if v is Dictionary:
			for k: String in v:
				if d.has(k):
					d[k] = v[k]
	if not ARMAS.has(d.primaria):
		d.primaria = "fuzil"

# espaço salvo de cada módulo
func extra(mod: String, chave: String, padrao: Variant) -> Variant:
	return d.extras.get(mod + "." + chave, padrao)

func guardar(mod: String, chave: String, valor: Variant) -> void:
	d.extras[mod + "." + chave] = valor

func salvar() -> void:
	var f := FileAccess.open(ARQUIVO, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(d))
	mudou.emit()

func nivel() -> int:
	return 1 + int(sqrt(float(d.xp) / 250.0))

func xp_do_nivel(n: int) -> int:
	return (n - 1) * (n - 1) * 250

func progresso() -> float:
	var a := xp_do_nivel(nivel())
	var b := xp_do_nivel(nivel() + 1)
	return float(int(d.xp) - a) / float(b - a)

func melhoria(arma: String, qual: String) -> int:
	return int(d.melhorias.get(arma + "_" + qual, 0))

func preco_melhoria(arma: String, qual: String) -> int:
	return 300 * (melhoria(arma, qual) + 1)

func melhorar(arma: String, qual: String) -> bool:
	var n := melhoria(arma, qual)
	if n >= 5 or not gastar(preco_melhoria(arma, qual)):
		return false
	d.melhorias[arma + "_" + qual] = n + 1
	salvar()
	return true

func gastar(v: int) -> bool:
	if int(d.creditos) < v:
		return false
	d.creditos = int(d.creditos) - v
	return true

func dano(arma: String) -> float:
	return float(ARMAS[arma].dano) * (1.0 + 0.08 * melhoria(arma, "dano"))

func tempo_troca(arma: String) -> float:
	return float(ARMAS[arma].troca) * (1.0 - 0.07 * melhoria(arma, "recarga"))

func coice(arma: String) -> float:
	return float(ARMAS[arma].coice) * (1.0 - 0.09 * melhoria(arma, "controle"))

func meta(m: Dictionary) -> int:
	return int(m.passo) * (int(d.coletadas[m.id]) + 1)

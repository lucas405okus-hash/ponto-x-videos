extends Node
# Clarão na boca de cada cano e fotos de conferência das armas.
const BOCAS := {
	"pistola": Vector3(0, -0.02, -0.46), "fuzil": Vector3(0, -0.116, -1.15), "metralhadora": Vector3(0, -0.076, -1.21),
	"escopeta": Vector3(0, -0.017, -1.18), "precisao": Vector3(0, -0.045, -1.15),
}
var g: Node

func _ready() -> void:
	g.partida_comecou.connect(func(j: Player) -> void:
		j.trocou.connect(_boca)
		_boca(j.arma))

func _boca(arma: String) -> void:
	g.jogador.clarao.position = BOCAS[arma]

func testar(t) -> void:
	if t.fotos:
		for k: String in ["fuzil", "precisao"]:
			g.lobby.abrir("arsenal")
			g.mostrar("arma", k)
			await t.seg(0.3)
			await t.foto("lobby_" + k)
	var j: Player = await t.partida("operacao")
	var so: String = ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--arma="):
			so = a.get_slice("=", 1)
	for k: String in Dados.ARMAS:
		if so != "" and k != so:
			continue
		j.equipar(k)
		await t.seg(0.8)
		var a: Dictionary = Dados.ARMAS[k]
		var malha: MeshInstance3D = j.bracos.find_child(a.no, true, false)
		t.confere(k + " tem malha e carregador", malha != null and j.bracos.find_child(a.no + "_ammo", true, false) is MeshInstance3D)
		t.confere(k + " aparece", malha.is_visible_in_tree() and malha.material_override is ShaderMaterial)
		var ponta := j.bracos.global_transform.affine_inverse() * malha.global_transform * malha.get_aabb()
		t.confere(k + " clarao na ponta", absf(j.clarao.position.z - ponta.position.z) < 0.09 and j.clarao.position.y < ponta.end.y)
		await t.foto(k)
		j.mirando = true
		await t.seg(0.8)
		if k != "precisao":
			var alca: Vector3 = malha.global_transform * MIRAS[k]
			var v := j.camera.global_transform.affine_inverse() * alca
			t.confere(k + " mira no centro (%.1f mm)" % (Vector2(v.x, v.y).length() * 1000.0), Vector2(v.x, v.y).length() < 0.006)
			await t.foto(k + "_mira")
		j.mirando = false
		await t.seg(0.5)
		j.municao[k] = 1
		j.recarregar()
		await t.seg(Dados.tempo_troca(k) * 0.4)
		t.confere(k + " recarregando", j.anim.current_animation == a.anim + "_reload")
		if k == "fuzil":
			await t.seg(Dados.tempo_troca(k) * 0.17)
			await t.foto(k + "_recarga")
		await t.seg(Dados.tempo_troca(k) * 0.8)
		for i in 60:
			if j.municao[k] >= int(a.pente):
				break
			await t.seg(0.25)
		t.confere(k + " cheia", j.municao[k] >= int(a.pente))

# topo da massa de mira de cada arma, no espaço da malha
const MIRAS := {
	"pistola": Vector3(0, 0.0968, -0.206), "fuzil": Vector3(0, 0.247, -0.545),
	"metralhadora": Vector3(0, 0.243, -0.625), "escopeta": Vector3(0, 0.0798, -0.87),
}

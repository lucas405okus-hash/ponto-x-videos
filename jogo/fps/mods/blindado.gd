extends Node
# Inimigo "blindado": bípede pesado com escudo frontal, canhão de área e investida.
const Inimigo := preload("res://fps/mods/blindado/inimigo.gd")
const Teste := preload("res://fps/mods/blindado/teste.gd")

var g: Node

func _ready() -> void:
	var n := CharacterBody3D.new()
	n.name = "Blindado"
	n.set_script(Inimigo)
	var cena := PackedScene.new()
	cena.pack(n)
	n.free()
	g.inimigos["blindado"] = {cena = cena, desde = 3, peso = 0.35, cobra = 2}

func testar(t: Node) -> void:
	await Teste.new().rodar(t)

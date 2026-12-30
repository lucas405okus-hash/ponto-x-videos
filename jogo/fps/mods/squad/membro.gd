extends RefCounted
# Um dos oito participantes (jogador ou bot): o que ele tem e o que fez na partida.
var chave := "lince"
var nome := ""
var time := 0
var indice := 0
var eu := false
var corpo: CharacterBody3D

var dinheiro := 0
var arma := "pistola"
var capacete := false
var paredes := 0

var vivo := true
var caido := false
var caido_t := 0.0
var caido_vida := 0.0
var levanta_t := 0.0
var quem_derrubou: RefCounted
var morreu_na_rodada := false

var abates := 0
var mortes := 0
var resgates := 0
var dano := 0.0
var dano_rodada := 0.0
var tiros := 0
var acertos := 0

func de_pe() -> bool:
	return vivo and not caido

func vida() -> float:
	if not de_pe():
		return 0.0
	return corpo.vida if eu and corpo is Player else corpo.health

func nota() -> float:
	return abates * 3.0 + resgates * 1.5 + dano / 100.0 - mortes * 0.5

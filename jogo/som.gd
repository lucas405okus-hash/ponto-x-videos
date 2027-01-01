class_name Som extends Node
var p := {}

func _ready() -> void:
	for n in ["motor_lento","motor_meio","motor_alto","o_lento","o_alto","pneu","nitro","povo","vento","turbo","trilha","grilo","chuva","sirene"]:
		var a := AudioStreamPlayer.new()
		var s: AudioStreamWAV = load("res://sons/%s.wav" % {"o_lento":"motor_meio","o_alto":"motor_alto"}.get(n, n)).duplicate()
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = int(s.get_length()*s.mix_rate)
		a.stream = s
		a.volume_db = -80
		add_child(a)
		p[n] = a
	for n in ["troca","alivio","batida","clique","peca","passo"]:
		var a := AudioStreamPlayer.new()
		a.stream = load("res://sons/%s.wav" % n)
		a.max_polyphony = 3
		add_child(a)
		p[n] = a

func vol(n: String, v: float, tom := 1.0) -> void:
	var a: AudioStreamPlayer = p[n]
	a.volume_db = linear_to_db(maxf(v, .0001))
	a.pitch_scale = maxf(.05, tom)
	if v > .002 and not a.playing:
		a.play()
	elif v <= .002 and a.playing:
		a.stop()

func toca(n: String, v := 1.0, tom := 1.0) -> void:
	p[n].volume_db = linear_to_db(v)
	p[n].pitch_scale = tom
	p[n].play()

func motor(rpm: float, carga: float, v: float) -> void:
	var a := smoothstep(3800, 1700, rpm)
	var c := smoothstep(3200, 5200, rpm)
	var g := v*(.35+.65*carga)
	vol("motor_lento", g*a, rpm/900)
	vol("motor_meio", g*(1-a)*(1-c*.8), rpm/3000)
	vol("motor_alto", g*c, rpm/6000)

func outro(rpm: float, v: float) -> void:
	var c := smoothstep(3200, 5200, rpm)
	vol("o_lento", v*(1-c), rpm/3000*.94)
	vol("o_alto", v*c, rpm/6000*.94)

func cala() -> void:
	for n in ["motor_lento","motor_meio","motor_alto","o_lento","o_alto","pneu","nitro","povo","vento","turbo","grilo","chuva","sirene"]:
		vol(n, 0)

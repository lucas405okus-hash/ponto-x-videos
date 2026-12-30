extends SkeletonModifier3D
# Gira o tronco para a arma acompanhar a mira enquanto as pernas seguem o passo.
var giro := 0.0
var inclina := 0.0
var _coluna: PackedInt32Array = []
var _arma := -1
var _solta := false

func preparar(esq: Skeleton3D) -> void:
	for o in ["spine_01", "spine_02", "spine_03"]:
		_coluna.append(esq.find_bone(o))
	_arma = esq.find_bone("arma")
	# a arma só precisa de ajuda quando não é filha do tronco
	var b := _arma
	_solta = true
	while b >= 0:
		if b == _coluna[2]:
			_solta = false
		b = esq.get_bone_parent(b)

func _process_modification_with_delta(_dt: float) -> void:
	if absf(giro) < 0.005 and absf(inclina) < 0.005:
		return
	var esq := get_skeleton()
	var passo := Basis(Vector3.UP, giro / 3.0) * Basis(Vector3.RIGHT, -inclina / 3.0)
	var arma := esq.get_bone_global_pose(_arma) if _solta else Transform3D()
	for o in _coluna:
		var t := esq.get_bone_global_pose(o)
		t.basis = passo * t.basis
		if _solta:
			arma = Transform3D(passo * arma.basis, t.origin + passo * (arma.origin - t.origin))
		esq.set_bone_global_pose(o, t)
	if _solta:
		esq.set_bone_global_pose(_arma, arma)

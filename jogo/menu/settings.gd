extends Node
# Versão enxuta das configurações do projeto original, só com o que as cenas dele consultam.
var config_file := ConfigFile.new()

func _ready() -> void:
	config_file.set_value("rendering", "shadow_mapping", false)

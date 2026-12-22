extends TileMapLayer
## Preenche o piso a partir de um JSON de layout (padrão: bancada de testes; a área de cadastro usa o dela).
## (gerado por tools/build_sandbox.py). Seu mapa real pode pintar tiles normalmente no editor.


@export_file("*.json") var layout_path: String = "res://data/sandbox_floor.json"
@export_file("*.json") var tiles_path: String = "res://assets/tilesets/campus_tiles.json"


func _ready() -> void:
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(layout_path))
	var tinfo: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(tiles_path))
	var names: Array = tinfo["names"]
	var cols: int = int(tinfo["columns"])
	var legend: Dictionary = info["legend"]
	var rows: Array = info["rows"]
	for y in rows.size():
		var row: String = rows[y]
		for x in row.length():
			var idx := names.find(legend[row[x]])
			if idx >= 0:
				set_cell(Vector2i(x, y), 0, Vector2i(idx % cols, idx / cols))

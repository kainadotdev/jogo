extends TileMapLayer
## Pinta a pista a partir de data/athletics_track.json (gerado por tools/build_athletics.py).

const LAYOUT := "res://data/athletics_track.json"
const TILES := "res://assets/athletics/athletics_tiles.json"


func _ready() -> void:
    var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT))
    var tinfo: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(TILES))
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

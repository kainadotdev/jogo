extends Node
## Barramento global de sinais. Sistemas se comunicam por aqui para ficarem desacoplados.

signal toast(text: String, kind: String)
signal mode_changed(mode: int)
signal focus_changed(target: Node)
signal tampinhas_changed(total: int)
signal inventory_changed
signal clue_added(id: String)
signal clues_changed
signal deduction_made(id: String)
signal quest_changed(id: String)
signal tracked_quest_changed
signal affinity_changed(id: String, value: int, delta: int)
signal reputation_changed
signal suspicion_changed(value: int)
signal time_changed
signal period_changed(period: String)
signal day_changed(day: int)
signal flag_changed(flag: String, value: Variant)
signal request_inspect(data: Dictionary)
signal request_shop(shop_id: String)
signal game_saved

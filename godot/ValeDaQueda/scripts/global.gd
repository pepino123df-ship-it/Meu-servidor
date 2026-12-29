extends Node

var symbols_collected: int = 0
var total_symbols: int = 3
var door_opened: bool = false

func collect_symbol():
	symbols_collected += 1
	if symbols_collected >= total_symbols:
		open_door()

func open_door():
	door_opened = true

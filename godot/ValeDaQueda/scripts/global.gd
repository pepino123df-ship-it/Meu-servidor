extends Node

var symbols_collected: int = 0
var total_symbols: int = 3
var door_opened: bool = false

func collect_symbol():
	symbols_collected += 1

func open_door():
	door_opened = true

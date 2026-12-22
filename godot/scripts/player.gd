class_name Player
extends RefCounted
## Hvor helten er, og hva hun holder på med. Mål i enheter, 1 enhet er 10 cm.

class Size:
	var h: float
	var half: float
	var speed: float
	var jump: float
	var g: float
	func _init(_h: float, _half: float, _speed: float, _jump: float, _g: float) -> void:
		h = _h; half = _half; speed = _speed; jump = _jump; g = _g

static var BIG := Size.new(13, 2.1, 15, 4.3, 62)
static var SMALL := Size.new(2.4, .42, 9.5, 3.7, 42)

var x := 0.0
var y := 0.0
var vx := 0.0
var vy := 0.0
var face := 1
var small := false
var ground := true
var coyote := 0.0
var buffer := 0.0
var drop := 0.0
var cut := false          # hoppet kan kuttes ved å slippe knappen
var climb := false
var gliding := false
var busy := 0.0
var goal := INF           # et lite steg hun tar så hånda treffer
var carry := false
var z := 0.0
var z_to := 0.0
var scale := 1.0
var lean := 0.0
var hop := 0.0

var body: Size:
	get: return SMALL if small else BIG

func leap(height: float) -> void:
	vy = sqrt(2 * body.g * height)
	ground = false

class_name Room
extends Node3D
## Grunnlaget for et rom. Hvert rom har en scene med det som synes, og et skript som arver dette med gåten.
##
## Flater hun kan stå på:  {x, w, y, z}, og small: bare som liten, wet: iskaldt vann
## Hindringer:             {x, y, w, h, z}, og from: høyden der de begynner å gjelde, bouncy: hvor høyt hun spretter

const WIDTH := 80.0

var game: Game
var id := ""
var goal := ""
var next := ""
var greeting := ""
var won_title := ""
var won_text := ""
var start := Vector2(20, 5.5)      # x og dybde
var start_small := false
var snow := Rect2()
var outdoors := false
var gust := 0.0
var party := false
var fade := 0.12                   # hvor synlig det forreste laget er når hun er liten
var loose: Array[Vector2] = []     # løse kaffebønner
var loose_z := 0.0
var perches: Array[Vector3] = []   # plassene til skjæra
var mood := Color(0.7, 0.66, 0.74) # grunnlyset i rommet
var pot_home := Vector3.INF

func bounds() -> Vector2: return Vector2(0, WIDTH - 1)
func solids() -> Array[Dictionary]: return []
func ledges() -> Array[Dictionary]: return []
func climbs() -> Array[Dictionary]: return []
## Tom tekst betyr at hun kan vokse her.
func no_grow(_p: Player) -> String: return ""
func dry(_p: Player) -> bool: return true
## Det hun kan gjøre her. Tom betyr ingenting.
func nearby(_p: Player) -> Dictionary: return {}
func pour(_p: Player) -> Dictionary: return {}
func use(_n: Dictionary) -> void: pass
func hint(_p: Player) -> String: return ""
func bounced() -> void: pass
func reset() -> void: pass
func step(_p: Player, _dt: float) -> void: pass
func build() -> void: pass
func draw(_dt: float) -> void: pass
func input(_action: String) -> bool: return false
func dance(_p: Player) -> bool: return false
## Eget kamerautsnitt: Vector2(midten, høyden).
func view(_p: Player) -> Vector2: return Vector2.ZERO
func state() -> Dictionary: return {}


func paint(n: String) -> Paint: return get_node(n)

static func ledge(x: float, w: float, y: float, z: float, more := {}) -> Dictionary:
	return {"x": x, "w": w, "y": y, "z": z}.merged(more)

static func ease_to(a: float, b: float, rate: float, dt: float) -> float: return lerpf(a, b, 1 - exp(-rate * dt))

extends Room
## Gangen: støvlene settes på rekke over smeltevannet, og hun kryper ut under døra.

const WATER := Vector2(33, 56)
const COLD := 57.5
const SLOTS := [35.4, 40.8, 46.2, 51.6]

# Den røde og den med pels er lave nok til at hun når opp fra gulvet som liten. De to andre er det ikke.
var boots: Array[Dictionary] = []
var beans := false
var _eyes: Eyes


func _init() -> void:
	goal = "Hent bønnene i støvelen og kom deg ut under døra."
	next = "veranda"
	won_title = "Ute i snøen!"
	won_text = "Hun har bønnene fra støvelen, men resten av posen har skjæra tatt med seg ut på verandaen."
	start = Vector2(14.5, 5.5)
	snow = Rect2(44, -4, 60, 40)
	loose = [Vector2(20, 7), Vector2(30, 5), Vector2(43.8, 6.4), Vector2(36, 23.4), Vector2(46, 23.4), Vector2(64, 2.6)]
	loose_z = 2.6
	perches = [Vector3(27.8, 8.6, -4.3), Vector3(40.6, 24.6, -4.8), Vector3(62.5, 7.3, -5.8), Vector3(12, 0, 3)]
	pot_home = Vector3(24, 8.6, -4.8)
	mood = Color(.67, .66, .78)
	for b: Array in [["felt", 3.9, 11.5], ["fur", 3.4, 16.2], ["beans", 3.9, 20.9], ["red", 3.0, 25.6]]:
		boots.append({"name": b[0], "top": b[1], "home": b[2], "x": b[2], "slot": -1})


func build() -> void:
	# Snø i trekken fra døra
	game.fx.stream(Vector3(75, 1.2, -1), {"amount": 26, "life": 2.4, "direction": Vector3(-1, .05, 0), "spread": 14.0, "speed": Vector2(2.5, 5), "size": Vector2(.1, .24), "color": Color(.95, .98, 1, .9), "box": Vector3(2, .9, 3), "order": 65})
	game.fx.motes(Vector3(20, 16, -1), Vector3(12, 8, 3))
	var spots: Array[Vector3] = []
	for i in 17:
		for side: float in [-.39, .39]: spots.append(Vector3(-7 + i * 5.9 + side, 25.6, .74))
	_eyes = Eyes.new()
	add_child(_eyes)
	_eyes.setup(spots, -6.97, -89)


func reset() -> void:
	beans = false
	for b in boots:
		b.x = b.home
		b.slot = -1


func state() -> Dictionary:
	var s := {}
	for b in boots: s[b.name] = b.slot
	return {"boots": s, "beans": beans}


## Støvelen på hver plass i vannet, eller en tom ordbok.
func _lined() -> Array:
	return range(4).map(func(i: int) -> Dictionary:
		for b in boots:
			if b.slot == i: return b
		return {})


func ledges() -> Array[Dictionary]:
	var l: Array[Dictionary] = [
		ledge(0, WATER.x, 0, 5.5), ledge(WATER.y, 80 - WATER.y, 0, 5.5), ledge(WATER.x, WATER.y - WATER.x, 0, 5.5, {"wet": true}),
		ledge(17.6, 11.6, 8.6, -4.2), ledge(31, 26, 21.75, -4.2),
	]
	for b in boots: l.append(ledge(b.x + .3, 2.4, b.top, 2.5, {"small": true}))
	return l


func climbs() -> Array[Dictionary]: return [{"x": 53.85, "w": 2.4, "y": 5.6, "top": 21.9, "z": -3.2}]
func dry(p: Player) -> bool: return p.y > .5 or p.x < WATER.x - (.8 if p.small else 2.6) or p.x > WATER.y + .8


func no_grow(p: Player) -> String:
	if p.x > COLD: return "Det trekker fra døra. Jebenaen damper ikke i kulda."
	return "Ikke voks her, du faller i vannet!" if p.x > WATER.x - 1 else ""


func nearby(p: Player) -> Dictionary:
	if not p.ground or p.y > .1 or p.x > WATER.x: return {}
	var best := {}
	var near := 2.6
	for b in boots:
		if b.slot < 0 and absf(p.x - b.x - 1.6) < near:
			near = absf(p.x - b.x - 1.6)
			best = b
	if not best.is_empty(): return {"boot": best, "x": best.x + 1.6, "at": Vector3(best.x + 1.6, best.top + 1, 2.4), "text": "Skyv støvelen ut i vannet"}
	if p.x > 27:
		for b: Dictionary in _lined():
			if not b.is_empty(): return {"back": b, "x": b.x + 1.6, "at": Vector3(b.x + 1.6, b.top + 1, 2.4), "text": "Dra støvelen tilbake"}
	return {}


func use(n: Dictionary) -> void:
	if n.has("back"):
		game.act("pull", func() -> void:
			n.back.slot = -1
			game.sound.pluck([262, 220, 196]))
		return
	game.act("heavy", func() -> void:
		# Støvelen glir til den ledige plassen som er lengst unna
		var line := _lined()
		var i := 3
		while not line[i].is_empty(): i -= 1
		n.boot.slot = i
		game.sound.pluck([196, 220, 262])
		if i == 0 and n.boot.top > 3.6: game.say("Den ytterste her er høy. Når hun opp på den som liten?", 4))


func hint(p: Player) -> String:
	var line := _lined()
	if beans: return "Kryp ut under døra helt til høyre." if p.x > WATER.y else "Du har bønnene. Hopp videre til døra."
	if p.small and p.y > .5: return "Hopp fra støvel til støvel. Skjerfet til høyre kan du klatre i."
	if line.any(func(b: Dictionary) -> bool: return b.is_empty()): return "Som stor kan du skyve støvlene ut i vannet. Den første glir lengst ut, den siste blir nærmest deg."
	if line[0].top > 3.6: return "Støvelen nærmest deg er for høy. Dra den tilbake, og la en lav støvel stå nærmest."
	return "Bli liten, og hopp opp på den nærmeste støvelen."


func step(p: Player, _dt: float) -> void:
	var b := boots[2]
	if not beans and p.small and p.ground and absf(p.y - b.top) < .1 and absf(p.x - b.x - 1.5) < 1.8:
		beans = true
		game.fx.sparkle(Vector3(p.x, p.y + 1, 3))
		game.sound.pluck([523, 659, 784])
		game.say("Du fant bønner i støvelen!", 3)
	if p.x > 74.5 and p.y < .3:
		if beans:
			p.z_to = -9
			game.win()
		elif p.vx > 0: game.say("Bønnene er igjen. Se etter dem i støvlene.")


func draw(dt: float) -> void:
	_eyes.watch(dt, game.p, game.girl.acting == "dance")
	for b in boots:
		var to: float = b.home if b.slot < 0 else SLOTS[b.slot]
		var was: float = b.x
		b.x = ease_to(b.x, to, 4, dt)
		if absf(b.x - to) < .02: b.x = to
		var n := paint("boot_" + b.name)
		n.position.x = b.x + n.size.x / 2
		if absf(b.x - was) > .08 and b.x > WATER.x and randf() < dt * 9:
			game.fx.splash(Vector3(b.x + 1.6, .1, 3), .4)

extends Room
## Kjøkkenet: skuffene er en trapp, og injeraen er en trampoline når hun er liten.

const COUNTER := 9.0
const BOUNCE := 9.6
const BEANS := Vector2(44.6, 24)
const INJERA := Rect2(66, 9, 5, 1.6)
const LID := Rect2(65.6, 9, 5.8, 5)

var drawers: Array[Dictionary] = [{"x": 28.0, "w": 5.4, "top": 3.0, "open": false, "out": 0.0}, {"x": 33.7, "w": 5.4, "top": 6.0, "open": false, "out": 0.0}]
var lid_open := false
var lid_moved := 0.0
var squash := 0.0


func _init() -> void:
	goal = "Finn posen med kaffebønner."
	next = "living_room"
	greeting = "Kra! Skjæra har tatt kaffebønnene!"
	won_title = "Du fant bønnene!"
	won_text = "Men posen er nesten tom. Resten må være et annet sted i huset."
	start = Vector2(22, 5.5)
	snow = Rect2(46, 8, 46, 36)
	loose = [Vector2(30.7, 5.2), Vector2(36.4, 8.2), Vector2(49.8, 11.8), Vector2(61, 11), Vector2(75, 19.6), Vector2(64, 22.6)]
	loose_z = -1
	perches = [Vector3(37.4, 13.9, -5), Vector3(53, 24, -1.8), Vector3(75.6, 18, -2.2), Vector3(31, 11.4, -5.2)]
	pot_home = Vector3(31.5, COUNTER, -5)
	mood = Color(.73, .69, .76)


func build() -> void:
	game.fx.steam(Vector3(37.6, 13.4, -5.1), 1.0, 1.0)
	game.fx.motes(Vector3(36, 20, -1), Vector3(14, 10, 3))


func reset() -> void:
	for d in drawers:
		d.open = false
		d.out = 0.0
	lid_open = false
	lid_moved = 0.0


func state() -> Dictionary: return {"lid": lid_open, "drawers": drawers.map(func(d: Dictionary) -> bool: return d.open)}


func solids() -> Array[Dictionary]:
	var s: Array[Dictionary] = [{"x": 42.0, "y": 14.0, "w": 15.0, "h": 10.0}, {"x": 46.4, "y": 9.0, "w": 1.7, "h": 1.8}, {"x": 51.2, "y": 9.0, "w": 1.7, "h": 1.3}]
	var r := INJERA if lid_open else LID
	s.append({"x": r.position.x, "y": r.position.y, "w": r.size.x, "h": r.size.y, "bouncy": BOUNCE if lid_open else 0.0})
	for q in s: q.merge({"from": COUNTER, "z": -2.0})
	return s


func ledges() -> Array[Dictionary]:
	var l: Array[Dictionary] = [ledge(0, 80, 0, 5.5), ledge(26, 52, COUNTER, -2), ledge(72, 7, 18, -2), ledge(61, 8, 21, -2)]
	for d in drawers:
		if d.open: l.append(ledge(d.x, d.w, d.top, 2.2))
	return l


func nearby(p: Player) -> Dictionary:
	if p.y < 1 and p.ground:
		var best := {}
		var near := 4.0
		for d in drawers:
			var off := absf(p.x - d.x - d.w / 2)
			if not d.open and off < near:
				near = off
				best = d
		if not best.is_empty():
			var x: float = best.x + best.w / 2
			return {"drawer": best, "x": x, "at": Vector3(x, best.top - 1, 1), "text": "Dra ut skuffen"}
	if not lid_open and absf(p.y - COUNTER) < .1 and p.x > 57.5:
		var x := LID.get_center().x
		return {"x": x, "at": Vector3(x, COUNTER + LID.size.y + .4, -2), "text": "Løft av lokket"}
	return {}


func use(n: Dictionary) -> void:
	if n.has("drawer"):
		game.act("pull", func() -> void:
			n.drawer.open = true
			game.fx.dust(Vector3(n.x, n.drawer.top - 2, 4), 9, .6)
			game.sound.pluck([196, 220, 262]))
	else:
		game.act("lift", func() -> void:
			lid_open = true
			game.fx.steam(Vector3(68.5, 11, -2), 1.6, 1.4, 10, 5)
			game.sound.pluck([262, 330, 392])
			game.say("Injera! Myk som en trampoline når du er liten.", 4))


func hint(p: Player) -> String:
	if p.y > 17: return "Hopp videre mot venstre. Posen ligger oppå det røde skapet."
	if lid_open: return "Bli liten, og hopp opp på injeraen. Hold mot høyre i lufta og land på hylla."
	if p.y >= COUNTER - .1: return "Her er det plass. Bli stor og løft av lokket ved siden av deg." if p.x > 57 else "Bli liten, og gå under det røde skapet."
	if drawers.all(func(d: Dictionary) -> bool: return d.open): return "Skuffene er en trapp. Hopp opp på benken."
	return "Som stor kan du dra ut de to treskuffene i benken."


func bounced() -> void: squash = 1.0


func step(p: Player, _dt: float) -> void:
	if absf(p.x - BEANS.x) < (1.4 if p.small else 3.1) and absf(p.y - BEANS.y) < 1: game.win()


func draw(dt: float) -> void:
	for i in 2:
		var d := drawers[i]
		d.out = ease_to(d.out, 1.0 if d.open else 0.0, 9, dt)
		var z: float = .1 + d.out * 4
		paint("drawer_%d" % (i + 1)).position.z = z
		var b: Block = get_node("drawer_box_%d" % (i + 1))
		b.scale.z = z - .02
		b.position.z = z / 2 - .01
	lid_moved = ease_to(lid_moved, 1.0 if lid_open else 0.0, 6, dt)
	squash = maxf(0, squash - dt * 4)
	var m := lid_moved
	paint("mesob_lid").position = Vector3(LID.get_center().x + m * 6.6, 9 + LID.size.y / 2 + sin(m * PI) * 4, -2.4 - m * 2.8)
	paint("mesob_lid").rotation.z = -sin(m * PI) * .3
	var press := squash * squash * cos(squash * 6)   # dirrer litt etter spranget
	paint("injera").scale = Vector3(1 + press * .1, 1 - press * .4, 1)
	paint("injera").position.y = 9 + INJERA.size.y * (1 - press * .4) / 2
	paint("beans").visible = not game.won

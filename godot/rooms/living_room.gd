extends Room
## Stua: røkelsesrøyken løfter henne inn i mesoben. Hun kan også helle kaffe i tre runder.

const TRAVEL := 11.2          # så langt røkelseskaret skyves
const SMOKE_X := 45.0
const HOLE_X := 59.15
const BEANS_X := 61.2
const TOP := 6.2
const CUPS := [23.6, 24.92, 26.24]
const ROUNDS := ["Abol, den første og sterkeste runden.", "Tona, den andre runden.", "Baraka, velsignelsen. Nå er kaffen klar til gjestene!"]
const POUR := ["Hell den første koppen", "Hell den andre koppen", "Hell den tredje koppen"]

var burner := 0.0
var pushed := false
var inside := false
var poured := 0
var _light := 0.0
var _told := false
var _sing := 0.0
var _plumes: Array[Paint] = []
var _coffee: Array[Paint] = []
var _embers: CPUParticles3D
var _cup_steam: Array[CPUParticles3D] = []
var _eyes: Eyes
var _outside: Array[Dictionary] = []
var _shelves: Array[Dictionary] = []


func _init() -> void:
	goal = "Finn bønnene i mesoben."
	next = "hallway"
	won_title = "Der lå de!"
	won_text = "Noen har gjemt bønner i foten av mesoben. Sporet går videre ut i gangen."
	start = Vector2(6, 1.6)
	snow = Rect2(18, 6, 60, 29)
	fade = .92
	loose = [Vector2(19, 9.4), Vector2(27.6, 6.4), Vector2(39.2, 5.4), Vector2(45, 5.4), Vector2(50.2, 4.4), Vector2(74, 4.5)]
	loose_z = 1.7
	perches = [Vector3(24, 10.1, -4.5), Vector3(60.5, 13.6, .1), Vector3(67, 18.4, -5.2), Vector3(11.2, 18.5, -5.2)]
	pot_home = Vector3(33, 3.4, -.3)
	mood = Color(.69, .65, .75)
	var little := {"small": true}
	_outside = [
		ledge(0, 80, 0, 1.6), ledge(15, 19, 4.7, -4.4), ledge(13, 2.7, 7, -4.4), ledge(33.4, 2.7, 7, -4.4), ledge(13.6, 3.9, 2.4, .3), ledge(66.9, 4.3, 2.65, .3),
		ledge(22, 13, 3.4, .3), ledge(37.2, 4.1, 2.95, .3, little), ledge(48.3, 3.8, 1.9, .3, little),
	]
	for i in 5: _outside.append(ledge(23.05 + i * 1.32, 1.1, 4.33, .3, little))
	_shelves = [ledge(50, 20, 0, .3), ledge(58.8, 1.4, 3.7, .3), ledge(61.2, 1.5, 2.7, .3), ledge(57.9, 1.7, 1.6, .3)]


func build() -> void:
	for i in 2:
		_plumes.append(Paint.make("livingroom_smoke", Vector2(2.28, 9.6), -4))
		add_child(_plumes[i])
	for x: float in CUPS:
		var c := Paint.make("coffee", Vector2(.8, .24), -1)
		c.position = Vector3(x, 4.2, .15)
		add_child(c)
		_coffee.append(c)
		var s := game.fx.steam(Vector3(x, 4.5, .4), .15, .4, 6, 3)
		_cup_steam.append(s)
	_embers = game.fx.stream(Vector3(SMOKE_X, 2.7, .5), {"amount": 9, "life": 2.0, "spread": 16.0, "speed": Vector2(1.2, 2.6), "size": Vector2(.07, .16), "color": Color(1, .55, .2), "add": true, "box": Vector3(.5, .1, .1), "order": 3})
	game.fx.stream(Vector3(39.2, 2.8, .4), {"amount": 7, "life": 1.6, "spread": 25.0, "speed": Vector2(.8, 2.2), "size": Vector2(.06, .14), "color": Color(1, .5, .16), "add": true, "box": Vector3(1.2, .1, .1), "order": 3})
	game.fx.motes(Vector3(26, 13, -1), Vector3(18, 8, 3))
	var spots: Array[Vector3] = []
	for j in 2:
		for i in 4 - j:
			for side: float in [-.29, .29]: spots.append(Vector3(18.47 + i * 3.22 + j * 1.61 + side, 19.4 - j * 2.75, .52))
	_eyes = Eyes.new()
	add_child(_eyes)
	_eyes.setup(spots, -6.66, paint("angel_painting").order + 1)


func reset() -> void:
	burner = 0.0
	pushed = false
	inside = false
	poured = 0
	_light = 0.0
	_told = false


func state() -> Dictionary: return {"pushed": pushed, "inside": inside, "poured": poured}
func smoke_x() -> float: return SMOKE_X + burner * TRAVEL
func bounds() -> Vector2: return Vector2(57.7, 63) if inside else Vector2(0, 79)
func no_grow(_p: Player) -> String: return "Her inne er det for trangt til å vokse." if inside else ""


func ledges() -> Array[Dictionary]:
	if inside: return _shelves
	return _outside + ([ledge(smoke_x() - .9, 1.8, 2.5, .5, {"small": true})] as Array[Dictionary])


func nearby(p: Player) -> Dictionary:
	if pushed or not p.ground or p.y > .1 or absf(p.x - SMOKE_X) > 4.5: return {}
	return {"x": SMOKE_X, "at": Vector3(SMOKE_X, 3.6, .3), "text": "Skyv røkelseskaret"}


## Tre kopper, en for hver runde i kaffeseremonien.
func pour(p: Player) -> Dictionary:
	if not p.ground or poured > 2 or absf(p.x - 25.5) >= 8.5: return {}
	return {"cup": poured, "reach": 3.6, "x": CUPS[poured], "at": Vector3(CUPS[poured] + 3, 1.6, .3), "text": POUR[poured]}


func use(n: Dictionary) -> void:
	if n.has("cup"):
		game.act("pour", func() -> void:
			poured += 1
			game.sound.pluck([392, 440, 523, 587], .1)
			game.say(ROUNDS[poured - 1], 4), 4.3)
	else:
		game.act("heavy", func() -> void:
			pushed = true
			game.sound.pluck([196, 247, 294])
			game.say("Røyken stiger rett opp ved mesoben nå.", 3.5))


func hint(_p: Player) -> String:
	if inside: return "Klatre ned hyllene. Bønnene ligger på bunnen."
	if pushed: return "Bli liten og hopp inn i røyken ved mesoben. Den løfter deg. Styr mot hullet."
	return "Røkelsesrøyken løfter det som er lett. Som stor kan du skyve karet bort til mesoben."


func step(p: Player, dt: float) -> void:
	_light -= dt
	if inside:
		if absf(p.x - BEANS_X) < 1.3 and p.y < .6: game.win()
		return
	# Netelaen fanger røyken når hun er liten og i lufta
	if p.small and not p.ground and absf(p.x - smoke_x()) < 1.7 and p.y > .8 and p.y < TOP + 1:
		_light = .8
		p.cut = false
		p.vy += (clampf((TOP - p.y) * 4, -3, 6) + 4.2 - p.vy) * minf(1, dt * 10)
	if p.small and absf(p.x - HOLE_X) < 1 and p.y > 3.2 and p.y < 6.4:
		if _light > 0:
			inside = true
			p.x = HOLE_X + .4; p.y = 3.75; p.vx = 0; p.vy = 0; p.z_to = .3; p.climb = false
			game.sound.pluck([392, 440, 523])
			game.say("Inne i mesoben! Klatre ned til bønnene.", 3.5)
		elif not _told:
			_told = true
			game.say("Hun får ikke tak i kanten. Noe må løfte henne.", 3.5)


func draw(dt: float) -> void:
	var glad := game.girl.acting == "dance"
	_eyes.watch(dt, game.p, glad)
	_sing -= dt
	if glad and _sing < 0:   # englene synger med
		_sing = .46
		game.fx.burst(Vector3(17.5 + randf() * 11, 19, -6), {"amount": 1, "life": 1.8, "spread": 25.0, "speed": Vector2(2.5, 3.5), "size": Vector2(1.2, 1.4), "picture": "note", "grow": [Vector2(0, .4), Vector2(.2, 1), Vector2(1, 1)]})
	burner = ease_to(burner, 1.0 if pushed else 0.0, 3.5, dt)
	var off := burner * TRAVEL
	paint("incense_burner").position.x = 44.995 + off
	(get_node("incense_light") as Halo).position.x = SMOKE_X + off
	_embers.position.x = smoke_x()
	for i in 3:
		_coffee[i].visible = i < poured
		_cup_steam[i].emitting = i < poured
		_cup_steam[i].visible = i < poured
	var t := Time.get_ticks_msec() / 1000.0
	for i in 2:
		var q := fmod(t * .16 + i * .5, 1)
		_plumes[i].position = Vector3(smoke_x() + .4 * sin(t * .7 + i * 3), 5.7 + q * 3.2, .6)
		_plumes[i].scale = Vector3((-1 if i else 1) * (.5 + q * .7), .7 + q * .5, 1)
		_plumes[i].alpha = sin(q * PI) * .9
	paint("mesob").visible = not inside
	paint("mesob_inside").visible = inside
	paint("beans").visible = inside

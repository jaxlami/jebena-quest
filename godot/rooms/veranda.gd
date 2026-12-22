extends Room
## Verandaen: gloa gjennom vinden, bålet og dansekampen mot skjæra.

const BOXES := [Rect2(35.5, 0, 5, 2.55), Rect2(45, 0, 5, 3.05), Rect2(54.4, 0, 5.4, 2.95)]
const LANTERN := 26.6
const PAN := 66.6
const PERIOD := 4.6
const GIRL_X := 62.0
const BIRD_X := 73.0
const ARROW := {"left": "←", "right": "→", "jump": "↑"}
const TONE := {"left": 392, "right": 523, "jump": 659}
const LENGTHS := [3, 4, 5]
const BEAT := .465
const GUESTS := [["mama", 41.5, 6.6, 14.0], ["emama", 48.0, 6.4, 12.4], ["papa", 34.6, 6.6, 14.6], ["neighbour", 77.5, 6.4, 15.4]]

var ember := false
var lit := false
var clock := 0.0
var party_t := 0.0
var duel := {}
var _caught := 0.0
var _heat := 0.0
var _fire: Array[Paint] = []
var _flame: Paint
var _flame_light: Halo
var _fire_light: Halo
var _sparks: CPUParticles3D
var _popcorn: CPUParticles3D
var _guests: Array[Paint] = []
var _table: Paint


func _init() -> void:
	goal = "Få varmen i bålpanna, og få bønnene tilbake."
	outdoors = true
	greeting = "Brr! Her ute er det for kaldt til å vokse."
	won_title = "Kaffen er servert!"
	start = Vector2(4, 5.5)
	start_small = true
	snow = Rect2(-14, -2, 122, 42)
	fade = .25
	loose = [Vector2(14, 4.4), Vector2(21.5, 7), Vector2(38, 5), Vector2(47.5, 5.6), Vector2(52.4, 5.2), Vector2(73, 15.5)]
	loose_z = 1.5
	perches = [Vector3(76.2, 21.4, -4.4)]
	pot_home = Vector3(57.6, 2.95, 3.9)
	mood = Color(.52, .58, .8)


func _halo(color: Color, energy: float, reach: float, disc: float) -> Halo:
	var h := Halo.new()
	h.light_color = color
	h.light_energy = energy
	h.omni_range = reach
	h.omni_attenuation = .8
	h.glow_size = disc
	h.glow = .55
	h.flicker = .25
	add_child(h)
	return h


func build() -> void:
	for i in 2:
		var f := Paint.make("fire", Vector2(5.4, 6.2), -7 + i)
		f.self_light = .9
		add_child(f)
		_fire.append(f)
	_flame = Paint.make("flame", Vector2(1.3, 1.3), 63)
	_flame.self_light = 1.0
	add_child(_flame)
	_flame_light = _halo(Color("ff9f45"), .6, 9, 5)
	_fire_light = _halo(Color("ff9a48"), .85, 32, 24)
	_sparks = game.fx.stream(Vector3(PAN, 5, 2.7), {"amount": 34, "life": 2.4, "spread": 24.0, "speed": Vector2(3, 7), "gravity": Vector3(0, 1, 0), "size": Vector2(.1, .3), "color": Color(1, .6, .22), "add": true, "box": Vector3(1.6, .5, .2)})
	_popcorn = game.fx.stream(Vector3(54, 32, 2), {"amount": 60, "life": 3.4, "direction": Vector3.DOWN, "spread": 20.0, "speed": Vector2(1, 4), "gravity": Vector3(0, -7, 0), "size": Vector2(.7, 1.0), "picture": "popcorn", "spin": 200.0, "box": Vector3(26, 1, 4), "grow": [Vector2(0, 1), Vector2(1, 1)]})
	for i in 4:
		var g := Paint.make("veranda_" + GUESTS[i][0], Vector2(GUESTS[i][2], GUESTS[i][3]), 2 + i)
		g.casts_shadow = true
		add_child(g)
		_guests.append(g)
	_table = Paint.make("veranda_table", Vector2(11.4, 6.2), 99)
	_table.position = Vector3(45, 3.1, 7.4)
	add_child(_table)


func reset() -> void:
	ember = false; lit = false; clock = 0.0; party_t = 0.0; duel = {}; gust = 0.0; _caught = 0.0; _heat = 0.0


func state() -> Dictionary: return {"ember": ember, "lit": lit, "windy": _blowing(), "phase": fmod(clock, PERIOD), "duel": duel, "party": party_t}
func _blowing() -> bool: return not lit and fmod(clock, PERIOD) > 3.2
func _warning() -> bool: return not lit and fmod(clock, PERIOD) > 2.5 and not _blowing()
func _sheltered(p: Player) -> bool: return p.x < 31.5 or BOXES.any(func(b: Rect2) -> bool: return p.x > b.position.x - 3.4 and p.x < b.position.x and p.y < b.size.y)
func no_grow(_p: Player) -> String: return "" if lit else "For kaldt! Jebenaen damper ikke før hun får varmen."
func dry(p: Player) -> bool: return lit or p.x < 31


func solids() -> Array[Dictionary]:
	var s: Array[Dictionary] = []
	for b: Rect2 in BOXES: s.append({"x": b.position.x, "y": 0.0, "w": b.size.x, "h": b.size.y, "z": 4.0})
	return s


func ledges() -> Array[Dictionary]: return [ledge(-10, 100, 0, 5.5), ledge(11.7, 4.4, 2.5, .1, {"small": true}), ledge(17.5, 11.8, 4.58, 0, {"small": true})]


func nearby(p: Player) -> Dictionary:
	if party or not duel.is_empty(): return {}
	if not lit and not ember and p.small and p.y > 4 and absf(p.x - LANTERN) < 2: return {"light": true, "ember": true, "x": LANTERN, "at": Vector3(LANTERN, 7.6, 0), "text": "Ta en glo fra lykta"}
	if not lit and p.small and p.ground and p.y < .1 and absf(p.x - PAN) < 4.6: return {"light": true, "pan": true, "x": PAN, "at": Vector3(PAN, 5, 2.6), "text": "Tenn bålet" if ember else "Bålpanna er kald"}
	if lit and p.ground and p.x > 56:
		if p.small: return {"light": true, "grow": true, "x": PAN, "at": Vector3(PAN, 7.5, 2.6), "text": "Bli stor i varmen (Q)"}
		return {"duel": true, "x": PAN + 3, "at": Vector3(PAN + 3, 10, 2.6), "text": "By skjæra opp til dans"}
	return {}


func use(n: Dictionary) -> void:
	if n.has("ember"):
		ember = true
		game.sound.pluck([392, 494, 587])
		game.say("Bær gloa til bålpanna. Søk ly når vinden kommer!", 4.5)
	elif n.has("pan") and not ember: game.no("Den trenger ild. Det brenner et lys i lykta på benken.")
	elif n.has("pan"):
		ember = false
		lit = true
		game.sound.play("whoosh")
		game.sound.wind(.06)
		game.shake = .2
		game.fx.magic(Vector3(PAN, 5, 3), 9)
		game.girl.act("cheer")
		game.sound.pluck([262, 330, 392, 523], .1)
		game.say("Så godt og varmt! Nå damper jebenaen igjen.", 4)
	elif n.has("grow"): game.change_size()
	elif n.has("duel"): _begin(game.p)


func dance(p: Player) -> bool:
	if lit and not p.small and duel.is_empty() and not party and p.x > 50:
		_begin(p)
		return true
	return party or not duel.is_empty()


func hint(p: Player) -> String:
	if not duel.is_empty(): return "Husk rekken med piler, og gjenta den i ditt eget tempo."
	if lit: return "Bli stor ved bålet." if p.small else "Skjæra elsker eskista. By henne opp til dans ved bålet."
	if ember: return "Når snøen fyker, må hun stå på venstre side av kassen, snølykta eller vedstabelen. Løp når vinden stilner."
	return "Klatre fra kassen opp på benken, og hent en glo fra lykta."


func view(_p: Player) -> Vector2: return Vector2(54, 33) if party else Vector2(67, 25) if not duel.is_empty() else Vector2.ZERO


# ---------- Dansekampen ----------

func _begin(p: Player) -> void:
	if p.carry: game.put_down()
	duel = {"phase": "meet", "t": 0.0, "seq": [], "round": 0, "i": 0, "help": false, "move": "", "m": 0.0}
	p.face = 1
	var b := game.bird
	b.wild = false
	b.sack.visible = true
	b.go(Vector3(BIRD_X, 0, 5.4))
	b.caw(false)
	game.sound.hush(true)


func _round(n: int) -> void:
	var seq := []
	while seq.size() < LENGTHS[n]:
		var d: String = ARROW.keys().pick_random()
		if seq.slice(-2).count(d) < 2: seq.append(d)
	duel.merge({"round": n, "seq": seq, "phase": "wait", "i": -1, "t": .9, "help": false}, true)
	game.say(["Se hva skjæra danser, og gjør det samme med piltastene.", "Hun kan flere trinn!", "Siste runde. Nå gir hun alt."][n], 3)


func _show() -> void:
	if duel.is_empty() or duel.phase == "meet": return game.hud.beats("", [])
	var showing: bool = duel.phase == "show"
	var marks := []
	for i in duel.seq.size():
		var seen: bool = i <= duel.i if showing else duel.help or i < duel.i
		marks.append([ARROW[duel.seq[i]] if seen else "·", "now" if i == duel.i else "ok" if i < duel.i and not showing else ""])
	game.hud.beats("Skjæra danser" if showing else "Din tur", marks)


func input(a: String) -> bool:
	if party: return a != "hint"
	if duel.is_empty(): return false
	if a == "hint": return false
	if duel.phase != "play" or not ARROW.has(a): return true
	game.sound.pluck([TONE[a]], .07, .16)
	duel.move = a
	duel.m = .38
	duel.t = 0.0
	if a == duel.seq[duel.i]:
		duel.i += 1
		game.fx.burst(Vector3(game.p.x, 14, 6), {"amount": 2, "life": 1.1, "spread": 40.0, "speed": Vector2(5, 8), "gravity": Vector3(0, -6, 0), "size": Vector2(1.3, 1.7), "picture": "note", "grow": [Vector2(0, .5), Vector2(.2, 1), Vector2(1, 1)]})
		if duel.i >= duel.seq.size():
			duel.phase = "good"
			duel.t = 1.2
			game.bird.caw(true)
			game.girl.act("cheer")
	else:
		duel.phase = "wrong"
		duel.t = 1.2
		game.bird.caw(false)
		game.say("Kra-kra! Ikke helt. Se en gang til.", 2)
	_show()
	return true


func _celebrate(p: Player) -> void:
	duel = {}
	_show()
	party = true
	party_t = .001
	p.lean = 0
	p.hop = 0
	game.sound.room("party")
	var b := game.bird
	b.sack.visible = false
	b.given = true
	b.caw(true)
	game.say("Skjæra bøyer nakken og gir fra seg posen. Hun ville bare bli bedt med på kaffen!", 5)
	game.sound.pluck([523, 659, 784, 1047], .1)
	if not Save.has_feather("veranda"): game.drop_feather(b.x, 4)


func _duel_step(p: Player, dt: float) -> void:
	p.busy = .1
	p.goal = GIRL_X
	p.face = 1
	duel.t += dt if duel.phase in ["meet", "play"] else -dt
	duel.m = maxf(0, duel.m - dt)
	var k := sin(duel.m / .38 * PI)
	p.lean = {"left": .22, "right": -.22}.get(duel.move, 0.0) * k
	p.hop = k * 3 if duel.move == "jump" else 0.0
	match duel.phase:
		"meet": if duel.t > 1.6 and not game.bird.flying: _round(0)
		"wait":
			if duel.t <= 0: duel.merge({"phase": "show", "i": -1, "t": 0.0}, true)
		"show":
			if duel.t > 0: return
			duel.i += 1
			duel.t = BEAT * 1.25
			if duel.i >= duel.seq.size(): duel.merge({"phase": "play", "i": 0, "t": 0.0}, true)
			else:
				var d: String = duel.seq[duel.i]
				game.bird.strike(d)
				game.sound.pluck([TONE[d] / 2.0, TONE[d]], .04, .14)
			_show()
		"play":
			if duel.t > 9: duel.merge({"phase": "wait", "t": .4, "help": true}, true)
		"wrong":
			if duel.t <= 0:
				duel.merge({"phase": "wait", "t": .3, "help": true}, true)
				_show()
		"good":
			if duel.t > 0: return
			if duel.round == 2: return _celebrate(p)
			_round(duel.round + 1)
			_show()


func step(p: Player, dt: float) -> void:
	clock += dt
	if party:
		p.busy = .1
		p.goal = 58
		party_t += dt
		if party_t > 10.5:
			won_text = "Alle bønnene er funnet, og alle er med rundt bålet. Så god har kaffen aldri smakt. Du har fått et sjal med gullstøv." if Save.all_beans() >= 24 \
				else "Bestemor, mamma, pappa, naboen og til og med skjæra får kaffe. Du har funnet %d av 24 løse bønner i huset." % Save.all_beans()
			game.win()
		return
	if not duel.is_empty(): return _duel_step(p, dt)
	if lit: return
	if _blowing() and p.small and not _sheltered(p):
		_caught += dt
		var x := p.x - 4.5 * dt
		if not game.blocked(x, p.y, p.body): p.x = x
		if ember and _caught > .22:
			ember = false
			game.fx.dust(Vector3(p.x, p.y + 1.5, p.z + .3), 4)
			game.sound.pluck([330, 262, 196])
			game.girl.act("surprise")
			game.say("Vinden slukket gloa! Hent en ny i lykta, og søk ly bak kassene.", 4)
	else: _caught = 0.0


func draw(dt: float) -> void:
	var p := game.p
	var t := Time.get_ticks_msec() / 1000.0
	gust = ease_to(gust, 0.0 if lit else 1.0 if _blowing() else .35 if _warning() else .06, 6, dt)
	if game.playing and not lit and not game.won: game.sound.wind(gust)
	if lit and randf() < dt * 7: game.sound.play("crackle", randf_range(.1, .35), randf_range(.6, 1.6))
	_heat = ease_to(_heat, 1.0 if lit else 0.0, 4, dt)
	for i in 2:
		var h := _heat * (1 + .12 * sin(t * (9 + i * 4) + i * 2))
		_fire[i].visible = _heat > .02
		_fire[i].scale = Vector3((-.78 if i else 1.0) * maxf(.01, _heat) * (1 + .06 * sin(t * 7 + i)), maxf(.01, h), 1)
		_fire[i].position = Vector3(PAN + (.5 if i else -.1), 2.5 + 3.1 * h, 2.5)
	_fire_light.visible = lit
	_fire_light.position = Vector3(PAN, 5.5, 4)
	_sparks.emitting = lit
	_sparks.visible = lit
	_flame.visible = ember
	_flame_light.visible = ember
	_flame.position = Vector3(p.x + p.face * .95, p.y + 1.9, p.z + .2)
	_flame.rotation.z = p.vx * .03 + gust * .5
	_flame.scale.y = 1 + .15 * sin(t * 13)
	_flame_light.position = _flame.position + Vector3(0, 0, .4)
	_popcorn.emitting = party
	_popcorn.visible = party
	_table.visible = party
	_table.alpha = minf(1, party_t / 1.6)
	var beat := t * 2.15 * PI
	for i in 4:
		var k := clampf(party_t / 1.5 - i * .25, 0, 1)
		_guests[i].visible = k > 0
		_guests[i].alpha = k
		_guests[i].position = Vector3(GUESTS[i][1] + (1 - k) * (8 if i == 3 else -8), GUESTS[i][3] / 2 + absf(sin(beat + i)) * .45, -.4)
		_guests[i].rotation.z = sin(beat + i * 1.3) * .035
	if party and game.girl.acting == "" and party_t < 9.5: game.girl.act("dance")

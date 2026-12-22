extends SceneTree
## Spiller gjennom rommene med de samme tastene som en spiller, og sjekker at gåtene kan løses.
##
##   godot --headless --path godot -s test/playthrough.gd -- kitchen
##
## Uten --headless og med en mappe til slutt lagres det bilder underveis:
##   godot --path godot -s test/playthrough.gd -- kitchen /tmp/bilder

var g: Game
var shots := ""
var room := ""
var failed := false


func _init() -> void: _run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	room = args[0] if args.size() else "kitchen"
	shots = args[1] if args.size() > 1 else ""
	seed(5)
	Save.keep = false
	g = load("res://main.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.set_process(false)
	if room == "kitchen": await snap("0-start")
	if room != "magpie":
		g.start(room)
		await snap("0-inn")
	await call(room)
	print("%s: %s" % [room, "FEIL" if failed else "alt i orden"])
	quit(1 if failed else 0)


func check(ok: bool, what: String) -> void:
	print("  ", "ok: " if ok else "FEIL: ", what)
	if not ok:
		failed = true
		print("     ", g.state())


func snap(n: String) -> void:
	if shots == "": return
	for i in 24: g.draw(.05)
	g.girl._blink = 2.0
	await process_frame
	g.draw(.016)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg("%s/%s-%s.jpg" % [shots, room, n], .9)


## Hold taster nede til en betingelse er oppfylt, i spillets egen tid. Gir falskt når tiden går ut.
func act(hold: Array, until: Callable, taps := [], most := 6.0) -> bool:
	g.keys.clear()
	for k: String in taps: g.press(k)
	for k: String in taps: g.keys.erase(k)
	for k: String in hold: g.keys[k] = true
	var n := 0
	while (n < 6 and taps.size()) or not until.call():
		n += 1
		if n > most * 120:
			g.keys.clear()
			return false
		g.step(Game.STEP)
		if n % 4 == 0: g.draw(Game.STEP * 4)
	g.keys.clear()
	return true


func wait(s: float) -> void: act([], func() -> bool: return false, [], s)
func still() -> void:
	wait(.05)
	act([], func() -> bool: return g.p.ground and absf(g.p.vx) < .01)
func tap(k: String) -> void: act([], func() -> bool: return true, [k])
func use() -> void: act([], func() -> bool: return g.p.busy <= 0, ["use"])
func right(x: float, most := 6.0) -> bool: return act(["right"], func() -> bool: return g.p.x > x, [], most)
func left(x: float, most := 6.0) -> bool: return act(["left"], func() -> bool: return g.p.x < x, [], most)
func to(x: float) -> void:
	if g.p.x > x: left(x)
	else: right(x)
	still()


func kitchen() -> void:
	var r: Room = g.room
	to(30.5)
	tap("size")
	use()
	check(not r.drawers[0].open, "liten kan ikke dra ut skuffen")
	tap("size")
	use()
	check(r.drawers[0].open, "stor kan dra ut den første skuffen")
	to(35.5)
	use()
	check(r.drawers[1].open, "og den andre")
	to(31)
	act(["jump"], func() -> bool: return g.p.ground and g.p.y > 0, ["jump"])
	check(g.p.y == 3, "hopper opp på første skuff")
	act(["jump", "right"], func() -> bool: return g.p.ground and g.p.y > 3, ["jump"])
	check(g.p.y == 6, "videre til andre skuff")
	still()
	await snap("1-trapp")
	act(["jump"], func() -> bool: return g.p.ground and g.p.y > 6, ["jump"])
	check(g.p.y == 9, "og opp på benken")
	check(not right(45, 2), "stor får ikke plass under skapet")
	tap("size")
	right(45, 3)
	still()
	tap("size")
	check(g.p.small, "kan ikke vokse under skapet")
	await snap("2-under-skapet")
	for i in 12:
		if g.p.x > 58.5: break
		var x := g.p.x
		right(58.5, .5)
		if g.p.x - x < .5: act(["right", "jump"], func() -> bool: return g.p.ground and g.p.vy == 0, ["jump"])
	check(g.p.x > 58.4, "kommer seg over glasset og koppen")
	still()
	tap("size")
	check(not g.p.small, "kan vokse ved vinduet")
	await snap("3-vinduet")
	use()
	check(r.lid_open, "løfter av lokket")
	tap("size")
	right(64, 2)
	still()
	act(["right", "jump"], func() -> bool: return g.p.x > 67.5, ["jump"])
	act([], func() -> bool: return g.p.y > 15)
	await snap("4-sprett")
	act(["right"], func() -> bool: return g.p.ground and g.p.y > 10, [], 4)
	check(g.p.y == 18, "spretter opp på hylla")
	left(73)
	act(["left", "jump"], func() -> bool: return g.p.ground and g.p.y != 18, ["jump"])
	check(g.p.y == 21, "hopper til krydderhylla")
	left(61.3)
	act(["left", "jump"], func() -> bool: return g.p.ground and g.p.y != 21, ["jump"])
	check(g.p.y == 24, "hopper til toppen av skapet")
	act(["left"], func() -> bool: return g.won)
	check(g.won, "finner kaffebønnene etter %d sekunder" % g.time)
	await create_timer(1.6 if shots else .1).timeout
	await snap("5-slutt")
	g.start("kitchen")
	check(not g.won and not r.lid_open and g.p.x == 22, "kan spille igjen")


func living_room() -> void:
	var r: Room = g.room
	to(31.5)
	use()
	check(g.p.carry, "tar med jebenaen")
	to(27)
	for i in 3:
		if i == 1:
			act([], func() -> bool: return g.p.busy < 1.2, ["use"])
			await snap("1-heller")
			act([], func() -> bool: return g.p.busy <= 0)
		else: use()
		check(r.poured == i + 1, "heller kopp %d" % (i + 1))
	to(36)
	use()
	check(not g.p.carry, "setter fra seg jebenaen")
	act([], func() -> bool: return false, ["dance"], 2)
	check(g.girl.acting == "dance", "danser eskista")
	await snap("2-dans")
	to(44)
	tap("size")
	use()
	check(not r.pushed, "liten kan ikke skyve karet")
	to(58.6)
	act(["jump"], func() -> bool: return r.inside, ["jump"], 1.2)
	check(not r.inside, "kommer ikke inn uten røyken")
	to(46)
	tap("size")
	use()
	check(r.pushed, "stor skyver karet")
	wait(2)
	tap("size")
	to(56.2)
	check(act(["jump"], func() -> bool: return g.p.y > 5, ["jump"], 3), "røyken løfter henne")
	await snap("3-royk")
	act(["right"], func() -> bool: return r.inside, [], 2)
	check(r.inside, "kommer inn i mesoben")
	await snap("4-inni")
	tap("size")
	check(g.p.small, "kan ikke vokse inni mesoben")
	right(62, 3)
	still()
	left(61, 3)
	act([], func() -> bool: return g.won, [], 3)
	check(g.won, "finner bønnene i mesoben")


func shove(x: float) -> void:
	to(x)
	use()
	wait(1)


func hallway() -> void:
	var r: Room = g.room
	check(not right(35, 3) and g.p.x < 35, "vannet stopper henne")
	await snap("1-vannet")
	for x: float in [27.2, 22.5, 17.8, 13.1]: shove(x)
	check(r.boots[0].slot == 0 and r.boots[3].slot == 3, "støvlene legger seg i rekke")
	to(29)
	tap("size")
	to(31.8)
	check(not act(["right", "jump"], func() -> bool: return g.p.ground and g.p.y > 1, ["jump"], 1), "den høye støvelen er for høy fra gulvet")
	left(29, 2)
	tap("size")
	use()
	wait(.5)
	use()
	check(r.boots[0].slot == -1 and r.boots[1].slot == -1, "hun kan dra støvler tilbake")
	wait(1)
	shove(13.1)
	shove(17.8)
	check(r.boots[1].slot == 0 and r.boots[0].slot == 1, "lav støvel står nærmest")
	await snap("2-rekka")
	to(29.5)
	tap("size")
	to(32)
	act(["right", "jump"], func() -> bool: return g.p.ground and g.p.y > 1, ["jump"], 1)
	check(g.p.y == 3.4, "hopper opp på støvelen med pels")
	for spot: Vector2 in [Vector2(41.1, 3.9), Vector2(46.5, 3.9), Vector2(51.9, 3)]:
		still()
		act(["right", "jump"], func() -> bool: return g.p.x > spot.x + .9, ["jump"], 2)
		still()
		check(absf(g.p.y - spot.y) < .01 and g.p.x > spot.x, "hopper til neste støvel (%.1f)" % g.p.x)
		if spot.x == 46.5:
			wait(.05)
			check(r.beans, "finner bønnene")
			await snap("3-bonner")
	tap("size")
	check(g.p.small, "kan ikke vokse over vannet")
	to(53.4)
	check(act(["jump"], func() -> bool: return g.p.y > 21.7, ["jump"], 5), "klatrer opp skjerfet")
	act(["jump"], func() -> bool: return g.p.ground, [], 2)
	check(g.p.y == 21.75, "står på hattehylla")
	act(["right", "jump"], func() -> bool: return g.p.x > 57.5 and g.p.y < 17, ["jump"], 4)
	await snap("4-svever")
	act(["right", "jump"], func() -> bool: return g.p.ground and g.p.y < 1, [], 5)
	check(g.p.x > 60, "svever ned på den andre siden")
	tap("size")
	check(g.p.small, "kan ikke vokse i trekken")
	act(["right"], func() -> bool: return g.won, [], 5)
	check(g.won, "kryper ut under døra")


func fetch_ember() -> void:
	left(10, 8)
	to(10.2)
	act(["right", "jump"], func() -> bool: return g.p.x > 12.4, ["jump"], 2)
	still()
	right(14.6, 1)
	still()
	act(["right", "jump"], func() -> bool: return g.p.x > 18.2, ["jump"], 2)
	act([], func() -> bool: return g.p.ground)
	right(26)
	still()
	use()


func veranda() -> void:
	var r: Room = g.room
	check(g.p.small, "hun starter som liten")
	tap("size")
	check(g.p.small, "kan ikke vokse i kulda")
	fetch_ember()
	check(r.ember, "henter en glo i lykta")
	await snap("1-glo")
	right(33.4)
	still()
	act([], func() -> bool: return r.state().phase > 4.4)
	act([], func() -> bool: return r.state().phase < .2, [], 2)
	check(r.ember, "kassen gir ly for vinden")
	act(["right", "jump"], func() -> bool: return g.p.x > 36, ["jump"], 2)
	still()
	act([], func() -> bool: return r._blowing())
	wait(.15)
	await snap("2-vind")
	act([], func() -> bool: return not r._blowing(), [], 3)
	check(not r.ember, "vinden slukker gloa oppå kassen")
	fetch_ember()
	right(33.4)
	still()
	for hop: Vector2 in [Vector2(41.2, 43.4), Vector2(50.7, 52.8), Vector2(60.4, 62.2)]:
		act([], func() -> bool: return r.state().phase < .15)
		act(["right", "jump"], func() -> bool: return g.p.x > hop.x - 5, ["jump"], 2)
		act(["right"], func() -> bool: return g.p.ground, [], 1)
		right(hop.y, 3)
		still()
		check(r.ember, "gloa er med til %.1f" % g.p.x)
	use()
	check(r.lit, "tenner bålet")
	wait(.5)
	tap("size")
	check(not g.p.small, "kan vokse i varmen")
	still()
	await snap("3-baal")
	act([], func() -> bool: return not r.duel.is_empty() and r.duel.phase != "meet", ["dance"])
	check(not r.duel.is_empty(), "byr skjæra opp til dans")
	act([], func() -> bool: return r.duel.phase == "play", [], 8)
	tap("right" if r.duel.seq[0] == "left" else "left")
	check(r.duel.phase == "wrong", "feil trinn gir et nytt forsøk")
	for i in 3:
		act([], func() -> bool: return r.duel.phase == "play", [], 14)
		var seq: Array = r.duel.seq.duplicate()
		for n in seq.size():
			tap(seq[n])
			if i == 1 and n == 2: await snap("4-dansekamp")
		act([], func() -> bool: return r.duel.is_empty() or r.duel.phase != "good", [], 3)
	check(r.party, "vinner dansekampen")
	act([], func() -> bool: return r.party_t > 4.5, [], 8)
	check(Save.has_feather("veranda"), "får den siste fjæra")
	await snap("5-fest")
	act([], func() -> bool: return g.won, [], 10)
	check(g.won, "kaffen er servert etter %d sekunder" % g.time)


func magpie() -> void:
	for id: String in ["kitchen", "living_room", "hallway"]:
		g.start(id)
		act([], func() -> bool: return Save.has_feather(id), ["dance"], 9)
		check(Save.has_feather(id), "skjæra danser med og gir en fjær i rommet " + id)
		if id == "kitchen": await snap("1-fjaer")
		check(Save.open_shawls().size() == Game.ROOMS.find(id) + 2, "nytt sjal kan velges")
	g.menu()
	g.hud.book()
	await snap("2-bok")

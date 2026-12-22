class_name Game
extends Node3D
## Motoren: bevegelsen, kameraet, styringen og det som er felles for rommene.
## Hvert rom ligger i rooms/. Helten tegnes av hero.gd. 1 enhet er 10 cm.

const ROOMS := ["kitchen", "living_room", "hallway", "veranda"]
const NAMES := {"kitchen": "kjøkkenet", "living_room": "stua", "hallway": "gangen", "veranda": "verandaen"}
const STEP := 1.0 / 120
const HAND := 4.6
const KEYS := {
	"left": [KEY_LEFT, KEY_A], "right": [KEY_RIGHT, KEY_D], "jump": [KEY_SPACE, KEY_UP, KEY_W], "down": [KEY_DOWN, KEY_S],
	"use": [KEY_E, KEY_ENTER], "size": [KEY_Q, KEY_SHIFT], "dance": [KEY_F], "shawl": [KEY_C], "hint": [KEY_H], "restart": [KEY_R], "mute": [KEY_M],
}
const PAD := {
	"left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "jump": JOY_BUTTON_A, "down": JOY_BUTTON_DPAD_DOWN, "use": JOY_BUTTON_X,
	"size": JOY_BUTTON_Y, "dance": JOY_BUTTON_B, "shawl": JOY_BUTTON_RIGHT_SHOULDER, "hint": JOY_BUTTON_BACK, "restart": JOY_BUTTON_START,
}

@onready var girl: Hero = $Hero
@onready var cam: Camera3D = $Camera
@onready var sound: Sound = $Sound
@onready var hud: Hud = $Hud
@onready var world: WorldEnvironment = $World
@onready var stage: Node3D = $Stage
@onready var stage_light: DirectionalLight3D = $StageLight

var room: Room
var p := Player.new()
var fx: Fx
var bird: Magpie
var time := 0.0
var found: Array[bool] = []
var won := false
var playing := false
var loading := false
var keys := {}
var pot := {}              # jebenaen når den står i rommet
var sway := 0.0
var magic := 0.0
var shake := 0.0

var _then: Callable        # det som skjer midt i en handling
var _then_at := 0.0
var _safe := Vector3.ZERO
var _rest := 0.0
var _before := Vector2.ZERO
var _view := Vector3.INF
var _sense := Hero.Sense.new()
var _beans: Array[Node3D] = []
var _feather: Paint
var _feather_t := 0.0
var _shadow: MeshInstance3D
var _glow_light := OmniLight3D.new()
var _snow: CPUParticles3D
var _dust_t := 0.0
var _t := 0.0


func _ready() -> void:
	for action: String in KEYS:
		if not InputMap.has_action(action): InputMap.add_action(action)
		for k: Key in KEYS[action]:
			var e := InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(action, e)
		if PAD.has(action):
			var b := InputEventJoypadButton.new()
			b.button_index = PAD[action]
			InputMap.action_add_event(action, b)
	for side: Array in [["left", -1.0], ["right", 1.0]]:
		var m := InputEventJoypadMotion.new()
		m.axis = JOY_AXIS_LEFT_X
		m.axis_value = side[1]
		InputMap.action_add_event(side[0], m)
	Save.load_all()
	girl.stepped.connect(_footstep)
	# Lyset fra jebenaens kraft når hun skifter størrelse
	_glow_light.light_color = Color(1, .78, .4)
	_glow_light.omni_range = 16
	_glow_light.light_energy = 0
	add_child(_glow_light)
	enter("kitchen")
	hud.menu()


# ---------- Rommene ----------

func enter(id: String) -> void:
	if room:
		stage.remove_child(room)
		room.queue_free()
	bird = null
	pot = {}
	room = (load("res://rooms/%s.tscn" % id) as PackedScene).instantiate()
	room.game = self
	room.id = id
	stage.add_child(room)
	fx = Fx.new()
	room.add_child(fx)
	_shadow = MeshInstance3D.new()
	_shadow.mesh = QuadMesh.new()
	_shadow.material_override = Halo.soft(Color(.12, .05, .03, .5), 1)
	_shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	room.add_child(_shadow)
	room.build()
	if room.pot_home != Vector3.INF: _place_pot()
	world.environment.ambient_light_color = room.mood
	_snow = fx.snow(room.snow, room.outdoors)
	_beans.clear()
	for spot in room.loose: _beans.append(_loose_bean(spot))
	reset()


func _loose_bean(at: Vector2) -> Node3D:
	var n := Node3D.new()
	n.position = Vector3(at.x, at.y, room.loose_z)
	var halo := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(2.4, 2.4)
	halo.mesh = q
	halo.material_override = Halo.soft(Color(1, .8, .4, .42), 0, true)
	halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(halo)
	var bean := Paint.make("livingroom_loose_bean", Vector2(.94, .8), 1)
	bean.self_light = .3
	n.add_child(bean)
	room.add_child(n)
	return n


func _place_pot() -> void:
	var j: Dictionary = girl.rig.jebena
	var px: float = j.height_units / j.size[1]
	var area := Vector2(j.size[0], j.size[1]) * px
	var body := Paint.make("jebena", area, -1)
	body.casts_shadow = true
	var glow := Paint.make("jebena_glow", area + Vector2.ONE * j.glow_padding * 2 * px, -2)
	room.add_child(body)
	room.add_child(glow)
	pot = {"at": room.pot_home, "body": body, "glow": glow, "h": area.y}


func reset() -> void:
	p = Player.new()
	p.small = room.start_small
	p.x = room.start.x
	p.z = room.start.y
	p.z_to = p.z
	p.scale = Player.SMALL.h / Player.BIG.h if p.small else 1.0
	_then = Callable()
	girl.carrying = false
	_safe = Vector3(p.x, 0, p.z)
	_before = Vector2(p.x, p.y)
	time = 0.0
	won = false
	found.assign(room.loose.map(func(_v: Vector2) -> bool: return false))
	if not pot.is_empty(): pot.at = room.pot_home
	if _feather: _feather.queue_free()
	_feather = null
	room.party = false
	room.reset()
	if bird: bird.queue_free()
	bird = null
	if not room.perches.is_empty():
		bird = Magpie.new()
		bird.perches = room.perches
		bird.sound = sound
		room.add_child(bird)
		bird.sack.visible = room.id == "kitchen"
	_view = Vector3.INF
	hud.clear()
	hud.goal(room.goal)
	sound.size(p.small)
	sound.wind(0)
	sound.room(room.id)


func start(id: String) -> void:
	if room.id != id: enter(id)
	else: reset()
	playing = true
	hud.play()
	sound.start()
	if room.greeting != "":
		say(room.greeting, 4.5)
		if bird: bird.caw(false)


func menu() -> void:
	playing = false
	reset()
	hud.menu()


func win() -> void:
	if won: return
	won = true
	p.gliding = false
	p.climb = false
	keys.clear()
	girl.act("cheer")
	sound.stop_dance()
	sound.wind(0)
	sound.pluck([262, 330, 392, 523, 659, 784], .12)
	fx.sparkle(Vector3(p.x, p.y + p.body.h, p.z + .5))
	hud.finish(room, time, found.count(true), Save.has_feather(room.id))


# ---------- Handlinger ----------

func say(text: String, seconds := 2.6) -> void: hud.say(text, seconds)

func no(text: String) -> void:
	say(text)
	sound.pluck([150, 140], .1)
	if p.ground: girl.act("no")


## Hun står stille mens hun gjør noe. Selve handlingen skjer midt i bevegelsen.
func act(n: String, then := Callable(), pour_y := INF) -> void:
	p.busy = girl.act(n, pour_y)
	p.vx = 0
	_then = then
	_then_at = p.busy / 2


func _puff() -> void:
	magic = 1.0
	shake = maxf(shake, .12)
	girl.squash(6.0 if p.small else -6.0)
	fx.magic(Vector3(p.x, p.y + p.body.h * .5, p.z + .4), p.body.h)


func change_size() -> void:
	if p.busy > 0: return
	if not p.small:
		if p.carry: put_down()
		p.small = true
		_puff()
		sound.size(true)
		sound.pluck([523, 440, 349, 262])
		return
	var why := room.no_grow(p)
	if why != "": return no(why)
	# Finn nærmeste sted der hun får plass, inntil tre enheter unna
	for i in 31:
		for side: float in [1.0, -1.0]:
			var x := p.x + i * .1 * side
			if not blocked(x, p.y, Player.BIG):
				p.x = x
				p.small = false
				p.climb = false
				p.vy = minf(p.vy, 0)
				_puff()
				sound.size(false)
				sound.pluck([262, 349, 440, 523])
				return
	no("Her er det for trangt til å vokse.")


func put_down() -> void:
	p.carry = false
	girl.carrying = false
	pot.at = Vector3(clampf(p.x + p.face * HAND, 2, Room.WIDTH - 3), p.y, p.z_to - .3)
	sound.pluck([262, 220])


## Det hun kan gjøre akkurat nå.
func choices() -> Dictionary:
	if p.busy > 0: return {}
	if p.carry:
		var cup := room.pour(p)
		if not cup.is_empty(): return cup
		if p.ground and room.dry(p):
			return {"put": true, "x": p.x + p.face * HAND, "at": Vector3(p.x + p.face * 10, 1.2, p.z), "text": "Sett fra deg jebenaen"}
		return {}
	var n := room.nearby(p)
	if not n.is_empty(): return n
	if not pot.is_empty() and not p.small and p.ground and absf(p.x - pot.at.x) < 6 and absf(p.y - pot.at.y) < 10:
		return {"take": true, "x": pot.at.x, "at": pot.at + Vector3(0, 3.6, 0), "text": "Ta med jebenaen"}
	return {}


func use() -> void:
	var n := choices()
	if n.is_empty(): return
	if p.small and not n.has("light"): return no("For tungt når du er liten. Voks først.")
	if absf(n.x - p.x) > .3: p.face = int(signf(n.x - p.x))
	var reach: float = HAND if n.has("take") else n.get("reach", 0.0)
	if reach > 0: p.goal = clampf(n.x - p.face * reach, 2, Room.WIDTH - 3)
	if n.has("take"):
		act("pickup", func() -> void:
			p.carry = true
			girl.carrying = true
			sound.pluck([330, 392]))
	elif n.has("put"): act("putdown", put_down)
	else: room.use(n)


## Eskista: skuldrene danser, og lamper, klær og strå svinger med.
func dance() -> void:
	if not p.ground or p.busy > 0 or girl.acting == "dance" or room.dance(p): return
	if p.carry: put_down()
	girl.act("dance")   # hun kan gå videre midt i dansen
	sound.dance()


func change_shawl() -> void:
	if Save.open_shawls().size() < 2: return say("Dans med skjæra, så får du kanskje en gave.")
	say(Save.next_shawl().name)
	sound.pluck([392, 494])
	_puff()


func press(a: String) -> void:
	if not playing or won or room.input(a): return
	match a:
		"shawl": return change_shawl()
		"hint": return say(room.hint(p), 6)
		"jump": p.buffer = .12
		"down": if p.ground and p.y > 0: p.drop = .2
		"size": change_size()
		"use": use()
		"dance": dance()
	keys[a] = true


func release(a: String) -> void: keys.erase(a)


func _unhandled_input(e: InputEvent) -> void:
	if e.is_echo(): return
	for a: String in KEYS:
		if e.is_action_pressed(a):
			if a == "mute": hud.toggle_mute()
			elif a == "restart":
				if playing: reset(); hud.play()
			else: press(a)
		elif e.is_action_released(a): release(a)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT: keys.clear()


# ---------- Fysikk ----------

func _solids_at(y: float) -> Array:
	# Ting på en benk stopper henne bare når hun er oppe på benken
	return room.solids().filter(func(s: Dictionary) -> bool: return y >= s.get("from", 0.0) - .01)

func _hits(x: float, y: float, b: Player.Size, s: Dictionary) -> bool:
	return x + b.half > s.x and x - b.half < s.x + s.w and y + b.h > s.y and y < s.y + s.h

func blocked(x: float, y: float, b: Player.Size) -> bool:
	var edge := room.bounds()
	if x - b.half < edge.x or x + b.half > edge.y: return true
	return _solids_at(y).any(func(s: Dictionary) -> bool: return _hits(x, y, b, s))

func _ledges() -> Array:
	return room.ledges().filter(func(l: Dictionary) -> bool: return p.small or not l.get("small", false))


func _splash() -> void:
	fx.splash(Vector3(p.x, .2, p.z + .3), p.body.h)
	sound.play("splash", .8)
	p.x = _safe.x; p.y = _safe.y; p.z = _safe.z; p.z_to = _safe.z
	p.vx = 0; p.vy = 0; p.ground = true
	_before = Vector2(p.x, p.y)
	say("Iskaldt vann! Ullsokkene må holde seg tørre.")
	girl.act("surprise")


func step(dt: float) -> void:
	_before = Vector2(p.x, p.y)
	_company(dt)
	if not playing or won: return
	time += dt
	if p.busy > 0:
		p.busy -= dt
		p.buffer = 0
		if p.goal != INF:
			var to := Room.ease_to(p.x, p.goal, 9, dt)
			if not blocked(to, p.y, p.body): p.x = to
		if _then.is_valid() and p.busy <= _then_at:
			var f := _then
			_then = Callable()
			f.call()
	else: p.goal = INF
	var b := p.body
	var dir := 0 if p.busy > 0 else int(keys.has("right")) - int(keys.has("left"))
	var acc := (9 if p.ground else 5) * b.speed * dt
	p.vx = move_toward(p.vx, dir * b.speed, acc)
	if dir: p.face = dir
	p.coyote = .1 if p.ground else p.coyote - dt
	p.buffer -= dt
	p.drop -= dt
	if p.buffer > 0 and p.coyote > 0:
		p.leap(b.jump)
		p.coyote = 0; p.buffer = 0; p.cut = true
		sound.pluck([587] if p.small else [294])
		fx.dust(Vector3(p.x, p.y + .05, p.z + .2), b.h, .35)
	if p.cut and not keys.has("jump") and p.vy > 0:
		p.vy *= .5
		p.cut = false

	# Klatring: hold hopp foran noe hun kan klatre i. Slipp for å henge, gå til siden for å slippe taket.
	var rope := {}
	if p.small:
		for c in room.climbs():
			if absf(p.x - c.x) < c.w / 2 and p.y > c.y - 1.5 and p.y < c.top + .3: rope = c
	if not rope.is_empty() and not p.climb and keys.has("jump") and p.vy < 8 and not p.ground and p.y < rope.top - 1:
		p.climb = true
		p.z_to = rope.z
	if p.climb and (rope.is_empty() or dir or p.ground): p.climb = false
	if p.climb:
		p.vx = 0
		p.cut = false
		p.vy = 7.5 if keys.has("jump") else -7.5 if keys.has("down") else 0.0
	else: p.vy = maxf(p.vy - b.g * dt, -45)
	# Som liten bruker hun netelaen som seil: hold hopp mens hun faller
	p.gliding = p.small and not p.ground and not p.climb and keys.has("jump") and p.vy < 0
	if p.gliding: p.vy = maxf(p.vy, -5)
	room.step(p, dt)
	if won: return

	var nx := p.x + p.vx * dt
	if blocked(nx, p.y, b): p.vx = 0
	else: p.x = nx

	var was := p.y
	var ny := p.y + p.vy * dt
	var fell := p.vy
	var flew := not p.ground
	p.ground = false
	if p.vy <= 0:
		var best := {}
		for l: Dictionary in _ledges():
			if was < l.y - .001 or ny > l.y or p.x + b.half * .6 <= l.x or p.x - b.half * .6 >= l.x + l.w: continue
			if p.drop > 0 and l.y > 0 and absf(was - l.y) < .3: continue
			if best.is_empty() or l.y > best.y or (l.y == best.y and best.get("wet", false)): best = l
		for s: Dictionary in _solids_at(was):
			var top: float = s.y + s.h
			if was >= top - .001 and ny <= top and p.x + b.half > s.x and p.x - b.half < s.x + s.w and (best.is_empty() or top > best.y):
				best = {"y": top, "z": s.z, "bouncy": s.get("bouncy", 0.0)}
		if best.get("wet", false): return _splash()
		if not best.is_empty():
			ny = best.y
			p.z_to = best.z
			if best.get("bouncy", 0.0) > 0 and p.small:
				p.leap(best.bouncy)
				p.cut = false
				room.bounced()
				girl.squash(8)
				fx.dust(Vector3(p.x, ny + .1, p.z + .2), 5, .8)
				sound.pluck([392, 523, 659], .05)
			else:
				p.vy = 0
				p.ground = true
				if flew and fell < -12: _land(ny, fell)
				if room.dry(p): _safe = Vector3(p.x, ny, best.z)
	else:
		for s: Dictionary in _solids_at(was):
			if _hits(p.x, ny, b, s) and was + b.h <= s.y + .001:
				ny = s.y - b.h
				p.vy = 0
	p.y = ny

	for i in room.loose.size():
		var at := room.loose[i]
		if not found[i] and absf(p.x - at.x) < b.half + .8 and at.y > p.y - .8 and at.y < p.y + b.h + .8:
			found[i] = true
			Save.bean(room.id, i)
			sound.pluck([784, 988], .06, .08)
			fx.sparkle(Vector3(at.x, at.y, p.z + .4))


func _land(y: float, fell: float) -> void:
	var hard := clampf(-fell / 40, .2, 1)
	fx.dust(Vector3(p.x, y + .05, p.z + .2), p.body.h, hard)
	sound.play("land", hard * (.18 if p.small else .7), 1.8 if p.small else 1.0)
	if not p.small: shake = maxf(shake, hard * .22)


func _footstep() -> void:
	if not playing or won: return
	sound.play("foot_small" if p.small else "foot_big", .5)
	if not p.small: fx.dust(Vector3(p.x - p.face * 1.2, p.y + .05, p.z + .1), 6, .3)


## Skjæra: danser jenta i nærheten, danser fuglen med og gir fra seg en fjær med et ordtak.
func _company(dt: float) -> void:
	if bird == null: return
	var together := girl.acting == "dance" and absf(bird.x - p.x) < (16 if p.small else 30)
	bird.step(dt, p, together or room.party)
	if together and not bird.given and bird.wild and bird.dance >= 1:
		bird.given = true
		bird.caw(true)
		if Save.has_feather(room.id): say("Skjæra danser med. Fjæra hennes har du allerede.", 3)
		else: drop_feather(bird.x, bird.y + 3)
	if _feather == null: return
	_feather_t += dt
	var to := Vector2(p.x, p.y + p.body.h * .6)
	var at := Vector2(_feather.position.x, _feather.position.y)
	at = at.lerp(to, minf(1, dt * (.5 + _feather_t * .8)))
	_feather.position = Vector3(at.x, at.y, p.z + .6)
	_feather.rotation.z = sin(_feather_t * 4) * .5
	if _feather_t > .8 and at.distance_to(to) < 1.6:
		_feather.queue_free()
		_feather = null
		hud.feather(room.id, Save.reward(room.id))
		fx.sparkle(Vector3(at.x, at.y, p.z + .6))
		sound.pluck([523, 659, 784, 1047], .09)


func drop_feather(x: float, y: float) -> void:
	_feather = Paint.make("feather", Vector2(3.2, 1.6), 102)
	_feather.self_light = .3
	_feather.position = Vector3(x, y, p.z + .6)
	_feather_t = 0.0
	room.add_child(_feather)


# ---------- Ett bilde ----------

func _process(dt: float) -> void:
	dt = minf(dt, .1)
	_rest += dt
	while _rest >= STEP:
		step(STEP)
		_rest -= STEP
	draw(dt)


## Det nærmeste hun kan være nysgjerrig på: noe hun kan bruke, eller en løs bønne.
func _curious() -> Variant:
	if won or not playing: return null
	var eye := Vector2(p.x, p.y + p.body.h * .8)
	var n := choices()
	if not n.is_empty() and not n.has("put"): return Vector2(n.at.x, n.at.y - 2) - eye
	var best: Variant = null
	var reach := 7.0 if p.small else 13.0
	for i in room.loose.size():
		var to := room.loose[i] - eye
		if not found[i] and to.length() < reach and to.x * p.face > -1:
			best = to
			reach = to.length()
	return best


func draw(dt: float) -> void:
	_t += dt
	p.scale = Room.ease_to(p.scale, Player.SMALL.h / Player.BIG.h if p.small else 1.0, 12, dt)
	p.z = Room.ease_to(p.z, p.z_to, 9, dt)
	# Bildet ligger mellom to steg i fysikken, så bevegelsen blir jevn på alle skjermer
	var at := _before.lerp(Vector2(p.x, p.y), _rest / STEP)
	girl.position = Vector3(at.x, at.y + p.hop, p.z)
	girl.rotation.z = p.lean
	girl.scale = Vector3.ONE * p.scale
	if girl.carrying != p.carry and not girl.busy: girl.carrying = p.carry
	_sense.vx = 0.0 if won else p.vx
	_sense.vy = 0.0 if won else p.vy
	_sense.face = p.face
	_sense.ground = won or p.ground
	_sense.small = p.small
	_sense.gliding = p.gliding
	_sense.climbing = p.climb
	_sense.look = _curious()
	girl.update(dt, _sense)
	_dress(dt, at)
	magic = maxf(0, magic - dt * .8)
	sway = 1.0 if girl.acting == "dance" else maxf(0, sway - dt)
	_glow_light.light_energy = magic * magic * 1.1
	_glow_light.position = Vector3(at.x, at.y + p.body.h * .5, p.z + 1)
	if not pot.is_empty():
		pot.body.visible = not girl.carrying
		pot.glow.visible = not girl.carrying
		pot.body.position = pot.at + Vector3(0, pot.h / 2, 0)
		pot.glow.position = pot.body.position - Vector3(0, 0, .1)
		pot.glow.alpha = minf(1, .3 + .06 * sin(_t * 2) + magic)
		pot.glow.scale = Vector3.ONE * (1 + magic * .35)
	_draw_shadow(at)
	room.draw(dt)
	if bird: bird.draw(dt, bird.z > p.z)
	for i in _beans.size():
		_beans[i].visible = not found[i]
		_beans[i].position.y = room.loose[i].y + sin(_t * 2.8 + i) * .15
		_beans[i].rotation.z = sin(_t * 1.6 + i * 2) * .2
	_liven(dt)
	_camera(dt, at)
	hud.draw(dt, self)


func _dress(dt: float, at: Vector2) -> void:
	var c := Save.shawl_color(_t)
	for n: String in ["netela", "netela_tail", "sail"]: girl.mat[n].set_shader_parameter("tint", c)
	_dust_t -= dt
	if Save.shawl().has("dust") and _dust_t < 0 and (absf(p.vx) > 2 or not p.ground):
		_dust_t = .12
		fx.burst(Vector3(at.x, at.y + p.body.h * .4, p.z - .2), {"amount": 4, "life": .8, "speed": Vector2(.2, 1), "size": Vector2(.03, .07) * p.body.h, "color": Color(1, .8, .4), "add": true, "box": Vector3(.1, .35, .05) * p.body.h, "gravity": Vector3(0, -2, 0)})


## Myk skygge på nærmeste flate under henne.
func _draw_shadow(at: Vector2) -> void:
	var under := 0.0
	for l: Dictionary in _ledges():
		if l.y <= at.y + .05 and at.x > l.x and at.x < l.x + l.w: under = maxf(under, l.y)
	for s: Dictionary in _solids_at(at.y):
		if s.y + s.h <= at.y + .05 and at.x > s.x and at.x < s.x + s.w: under = maxf(under, s.y + s.h)
	_shadow.position = Vector3(at.x, under + .06, p.z + .05)
	_shadow.scale = Vector3(6.4 * p.scale, 1.5 * p.scale, 1)
	(_shadow.material_override as StandardMaterial3D).albedo_color.a = .55 * maxf(.15, 1 - (at.y - under) / (p.body.h * 1.2))


## Lamper, klær og strå som svinger, og det forreste laget som tones ned.
func _liven(dt: float) -> void:
	for n in room.get_children():
		var d := n as Paint
		if d == null: continue
		var x := d.position.x
		if d.swing: d.rotation.z = sin(_t * .8 + x) * .012 + sin(_t * 13 + x) * .05 * minf(1, sway) + room.gust * .02 * sin(_t * 9 + x)
		elif d.sway: d.rotation.z = sin(_t * .9 + x) * .02 + sin(_t * 15 + x) * .07 * sway - clampf(p.vx * .006, -.12, .12) * exp(-absf(p.x - x) * .35)
		if d.foreground: d.alpha = Room.ease_to(d.alpha, room.fade if p.small else 1.0, 6, dt)
	_snow.gravity = Vector3(-room.gust * 34, 0, 0)


func _camera(dt: float, at: Vector2) -> void:
	var screen := get_viewport().get_visible_rect().size
	var aspect := screen.x / screen.y
	var wide := minf(1.5, 1.3 / aspect) if aspect < 1.3 else 1.0
	var own := room.view(p)
	var h := (own.y if own != Vector2.ZERO else 12.5 if p.small else 30.0) * wide
	var half := h * aspect / 2
	var ahead := p.face * (1.6 if p.small else 3.0) + p.vx * (.1 if p.small else .16)
	var x := Room.WIDTH / 2 if half * 2 > Room.WIDTH else clampf(own.x if own != Vector2.ZERO else at.x + ahead, half - 1, Room.WIDTH + 1 - half)
	var y := minf(29, maxf(h * .5 - (2.16 if p.small else 3.0), at.y + (2.6 if p.small else 8.0)))
	if aspect < 1: y -= h * .13   # stående mobil: løft scenen over knappene
	if _view == Vector3.INF: _view = Vector3(x, y, h)
	_view.x = Room.ease_to(_view.x, x, 4, dt)
	_view.y = Room.ease_to(_view.y, y, 5, dt)
	_view.z = Room.ease_to(_view.z, h, 4, dt)
	shake = maxf(0, shake - dt * .7)
	var jolt := Vector3(sin(_t * 61), cos(_t * 53), 0) * shake * _view.z * .02
	cam.position = Vector3(_view.x, _view.y + _view.z * .05, _view.z / 2 / tan(PI / 12)) + jolt
	# Skyggene blir skarpere når kameraet er tett på
	stage_light.directional_shadow_max_distance = cam.position.z + 22
	cam.look_at(Vector3(_view.x, _view.y, 0) + jolt)


func state() -> Dictionary:
	return {
		"x": p.x, "y": p.y, "vx": p.vx, "vy": p.vy, "small": p.small, "ground": p.ground, "busy": p.busy, "carry": p.carry, "won": won, "time": time,
		"room": room.id, "found": found, "feather": Save.has_feather(room.id),
	}.merged(room.state())

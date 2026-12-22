class_name Magpie
extends Node3D
## Skjæra. Hun flyr til neste plass når jenta kommer for nær, og danser med hvis jenta danser eskista.

const SIZE := .78
var perches: Array[Vector3]
var x := 0.0
var y := 0.0
var z := 0.0
var face := -1
var given := false
var dance := 0.0
var wild := true
var sack: Node3D
var sound: Sound
var flying: bool:
	get: return _to != Vector3.INF

var _from := Vector3.ZERO
var _to := Vector3.INF
var _k := 0.0
var _length := 1.0
var _i := 0
var _caw := 0.0
var _chat := 5.0
var _pose := ""
var _pose_t := 0.0
var _t := 0.0
var _turn := -1.0
var _inner := Node3D.new()
var _parts: Array[Paint] = []
var _tail: Node3D
var _legs: Array[Node3D] = []
var _jaw: Node3D
var _wing: Node3D


func _ready() -> void:
	add_child(_inner)
	_tail = _part("bird_tail", 5.2, 2.2, -4.05, 1.1, .95, 2.3)
	_legs = [_part("bird_leg", 1.1, 1.6, 2.2, 0, 2.7, 1.5), _part("bird_leg", 1.1, 1.6, 2.9, 0, 3.4, 1.5)]
	_jaw = _part("bird_jaw", 1.7, .7, 5.35, 3.62, 5.4, 3.95)
	_part("bird", 6.2, 5.8, 0, 0, 0, 0)
	_part("bird_beak", 4, 2.6, 3.55, 2.66, 3.55, 2.66)
	sack = _part("pouch", 2, 2.3, 6.9, 1.9, 7.9, 4)
	_wing = _part("bird_wing", 4.1, 2.9, .2, 1.05, 3.9, 3)
	x = perches[0].x; y = perches[0].y; z = perches[0].z


## px og py er hengslet, x og y nederste venstre hjørne på fuglen.
func _part(n: String, w: float, h: float, left: float, bottom: float, px: float, py: float) -> Node3D:
	var hinge := Node3D.new()
	hinge.position = Vector3(px - 2.6, py, 0)
	var p := Paint.make(n, Vector2(w, h))
	p.self_light = .15
	p.casts_shadow = true
	p.position = Vector3(left + w / 2 - px, bottom + h / 2 - py, 0)
	hinge.add_child(p)
	_inner.add_child(hinge)
	_parts.append(p)
	return hinge


func go(to: Vector3) -> void:
	_from = Vector3(x, y, z)
	_to = to
	_k = 0.0
	_length = maxf(.7, Vector2(to.x - x, to.y - y).length() / 24)
	if to.x != x: face = int(signf(to.x - x))


func caw(happy: bool) -> void:
	_caw = .35 if happy else .5
	sound.caw(happy)


func strike(pose: String) -> void:
	_pose = pose
	_pose_t = .42


func step(dt: float, p: Player, dancing: bool) -> void:
	var dx := p.x - x
	var near := absf(dx)
	_t += dt
	_caw = maxf(0, _caw - dt)
	_pose_t = maxf(0, _pose_t - dt)
	if flying:
		_k += dt / _length
		var q := smoothstep(0, 1, _k)
		x = lerpf(_from.x, _to.x, q)
		y = lerpf(_from.y, _to.y, q) + sin(minf(1, _k) * PI) * 4
		z = lerpf(_from.z, _to.z, q)
		if _k >= 1: _to = Vector3.INF
	else:
		if near > 1: face = int(signf(dx))
		if wild and not dancing and not given and near < 4.6 * (.8 if p.small else 1.3) and absf(p.y - y) < 9 and absf(p.vx) > .5:
			_i = (_i + 1) % perches.size()
			go(perches[_i])
			caw(false)
		_chat -= dt
		if wild and _chat < 0 and near < 22:
			_chat = 9 + randf() * 9
			caw(given)
	dance = clampf(dance + (3 if dancing and not flying else -3) * dt, 0, 1)


func draw(dt: float, front: bool) -> void:
	var beat := _t * 2.15 * TAU
	var lean: float = {"left": 1.0, "right": -1.0}.get(_pose, 0.0) if _pose_t > 0 else 0.0
	var hop := sin(_pose_t / .42 * PI) * 2.6 if _pose_t > 0 and _pose == "jump" else 0.0
	position = Vector3(x, y, z)
	_turn = move_toward(_turn, face, dt * 12)
	scale = Vector3(SIZE * (_turn if absf(_turn) > .1 else .1 * face), SIZE, 1)
	for i in _parts.size(): _parts[i].order = (75 if front else -12) + i
	_inner.rotation.z = (.22 if flying else 0.0) + dance * .16 * sin(beat / 2) + lean * .4 * face + .02 * sin(_t * 2)
	_inner.position.y = hop + dance * .5 * absf(sin(beat / 2))
	_wing.rotation.z = 0.0 if flying else (-.35 - .35 * sin(beat) if dance > 0 or _pose_t > 0 else 0.0) - (.12 if _caw > 0 else 0.0)
	_wing.scale.y = cos(_t * 26) * 1.25 if flying else 1.0
	if absf(_wing.scale.y) < .05: _wing.scale.y = .05
	_tail.rotation.z = (-.12 if flying else 0.0) + .05 * sin(_t * 1.7) + (.16 * sin(_t * 40) if _caw > 0 else 0.0) + dance * .25 * sin(beat)
	_jaw.rotation.z = -.35 * absf(sin(_t * 24)) if _caw > 0 else 0.0
	for leg in _legs: leg.visible = not flying

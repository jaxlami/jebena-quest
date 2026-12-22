class_name Hero
extends Node3D
## Helten: alt hun er og gjør med kroppen. Spillet bestemmer hvor hun er, denne filen hvordan hun ser ut der.
##
## Vinkler er i grader, og positivt er med klokka når hun ser mot høyre. Flytting er i piksler på tegningen.
## En positur er { del: Vector3(vinkel, x, y) }.

const HEIGHT := 13.0
const PX := HEIGHT / 1395.0
const FIRST := 10   # rekkefølgen den bakerste delen males i
const CLOTH := {"skirt": 10, "netela_tail": 10, "braid": 8, "sail": 10}
const FRONT_ARM := ["arm_front", "hand_front_relax", "hand_front_fist", "hand_front_open", "fore_front"]
const CASTERS := ["sail", "netela_tail", "arm_back", "fore_back", "leg_back", "foot_back", "leg_front", "foot_front", "torso", "skirt", "arm_front", "fore_front", "hair_puff", "head"]
const LENGTH := {"pull": .75, "lift": .85, "heavy": 1.1, "pickup": .8, "putdown": .7, "pour": 2.6, "dance": 5.6, "cheer": 1.9, "surprise": .9, "no": .9}
const LOCK := ["pull", "lift", "heavy", "pickup", "putdown", "pour"]
const HABIT_LENGTH := {"look": 2.6, "twirl": 2.9, "hum": 3.6, "netela": 1.9, "tap": 2.4, "wonder": 2.8, "wave": 1.9, "tiptoe": 1.9}
const HABITS := {true: ["wonder", "look", "tiptoe", "hum", "wave", "wonder", "tap"], false: ["look", "twirl", "hum", "netela", "tap", "wave"]}
const PAINT := preload("res://shaders/paint.gdshader")
const SHADOW := preload("res://shaders/shadow.gdshader")

## Det spillet forteller henne hvert bilde.
class Sense:
	var vx := 0.0
	var vy := 0.0
	var face := 1
	var ground := true
	var small := false
	var gliding := false
	var climbing := false
	var look: Variant = null   # Vector2 mot noe hun er nysgjerrig på

## Ansiktet i ett bilde.
class Face:
	var eyes := "open"
	var mouth := "smile"
	var brow := Vector2.ZERO
	var look := Vector2(3, 0)
	var turn := 0.0
	var hands := "relax"
	var hand_back := ""
	var tiny := false

class Spring:
	var k: float
	var c: float
	var kick: float
	var a := 0.0
	var v := 0.0
	func _init(_k: float, _c: float, _kick: float) -> void: k = _k; c = _c; kick = _kick

signal stepped   # en fot treffer gulvet

var carrying := false
var rig: Dictionary
var info := {}
var bone := {}
var part := {}
var mat := {}
var twins := {}
var home := {}
var now := {}
var springs := {
	"netela_tail": Spring.new(70, 6, 1.6), "braid": Spring.new(110, 7, 1.8), "hair_puff": Spring.new(240, 13, 1.2),
	"skirt": Spring.new(120, 9, .9), "pot": Spring.new(90, 7, 1.1),
}
var root := Node3D.new()
var pot := Node3D.new()
var spout := Node3D.new()
var stream := MeshInstance3D.new()
var marks: Array[Dictionary] = []

var _t := 0.0
var _phase := 0.0
var _idle := 0.0
var _habit := ""
var _habit_t := 0.0
var _habit_n := -1
var _next := 3.5
var _last := ""
var _was_small := false
var _was_ground := true
var _fall := 0.0
var _land := 0.0
var _skid := 0.0
var _run := 0.0
var _sail := 0.0
var _blink := 2.0
var _act := ""
var _act_t := 0.0
var _act_flag := {}
var _tip := 0.0
var _pouring := false
var _pour_y := INF
var _climb := 0.0
var _vx := 0.0
var _beat := -1
var _flash := 0.0
var _hop := 0.0
var _hop_now := 0.0
var _fit := INF
var _big := 1.0
var _wide := 0.0
var _above := false
var _eye := Vector2(3, 0)
var _turn := 0.0
var _brow := Vector2.ZERO
var _face := 1.0
var _squash := 0.0
var _squash_v := 0.0


static func soft(t: float) -> float: return smoothstep(0.0, 1.0, t)
## Opp fra a til b, ned fra c til d.
static func hump(t: float, a: float, b: float, c: float, d: float) -> float:
	return soft((t - a) / (b - a)) * (1.0 - soft((t - c) / (d - c)))
static func v(a := 0.0, x := 0.0, y := 0.0) -> Vector3: return Vector3(a, x, y)


# ---------- Delene ----------

func _ready() -> void:
	rig = (load("res://art/hero_rig.json") as JSON).data
	add_child(root)
	info["root"] = {"pivot": [rig.center_x, rig.ground_y], "z": 0.0}
	bone["root"] = root
	for q: Dictionary in rig.nodes + rig.parts:
		info[q.name] = q
		bone[q.name] = Node3D.new()
		bone[q.name].name = q.name
		now[q.name] = Vector3.ZERO
	for q: Dictionary in rig.nodes + rig.parts:
		var from: Array = info[q.parent].pivot
		home[q.name] = Vector2(q.pivot[0] - from[0], from[1] - q.pivot[1]) * PX
		bone[q.name].position = Vector3(home[q.name].x, home[q.name].y, _z(q.name) - _z(q.parent))
		bone[q.parent].add_child(bone[q.name])
	for i in rig.parts.size():
		_add_part(rig.parts[i], _slot(i))
	_add_pot()
	for q: Dictionary in rig.marks:
		for i in 3:
			var m := _quad(q.file, q.box, [(q.box[0] + q.box[2]) / 2.0, (q.box[1] + q.box[3]) / 2.0], 60, 1)
			m.visible = false
			add_child(m)
			marks.append({"kind": q.name.substr(5), "mesh": m, "life": 0.0})


# Plass nummer 24 er jebenaen, mellom ermet og fingrene.
func _slot(i: int) -> int: return FIRST + i + (1 if i >= 14 else 0)

func _z(n: String) -> float:
	while not info[n].has("z"): n = info[n].parent
	return info[n].z


func _quad(file: String, box: Array, pivot: Array, prio: int, cuts: int) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(box[2] - box[0], box[3] - box[1]) * PX
	q.center_offset = Vector3((box[0] + box[2]) / 2.0 - pivot[0], pivot[1] - (box[1] + box[3]) / 2.0, 0) * PX
	q.subdivide_width = cuts - 1
	q.subdivide_depth = cuts - 1
	m.mesh = q
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.extra_cull_margin = 4.0
	var s := ShaderMaterial.new()
	s.shader = PAINT
	s.render_priority = prio
	s.set_shader_parameter("tex", load("res://art/" + file))
	s.set_shader_parameter("self_light", 0.12)
	s.set_shader_parameter("relief", 0.7)
	m.material_override = s
	return m


func _add_part(q: Dictionary, prio: int) -> void:
	var cloth: int = CLOTH.get(q.name, 1)
	var m := _quad(q.file, q.box, q.pivot, prio, cloth)
	m.visible = not q.hidden
	bone[q.name].add_child(m)
	part[q.name] = m
	mat[q.name] = m.material_override
	if q.name in CASTERS:
		var t := MeshInstance3D.new()
		t.mesh = m.mesh
		t.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		t.position.z = -0.5
		t.extra_cull_margin = 4.0
		var s := ShaderMaterial.new()
		s.shader = SHADOW
		s.set_shader_parameter("tex", load("res://art/" + q.file))
		t.material_override = s
		m.add_child(t)
		twins[q.name] = s
	if cloth > 1:
		_cloth(q.name, "cloth_length", (q.box[3] - q.box[1]) * PX)
		_cloth(q.name, "cloth_up", 1.0 if q.name == "sail" else 0.0)


func _cloth(n: String, key: String, value: Variant) -> void:
	mat[n].set_shader_parameter(key, value)
	if twins.has(n): twins[n].set_shader_parameter(key, value)


## Jebenaen henger i hanken, bak fingrene og foran ermet.
func _add_pot() -> void:
	var j: Dictionary = rig.jebena
	var k: float = 343.0 / j.size[1]
	var m := _quad("jebena.webp", [0, 0, j.size[0] * k, 343], [j.handle[0] * k, j.handle[1] * k], _slot(14) - 1, 1)
	pot.add_child(m)
	pot.visible = false
	pot.position = Vector3(0, -64 * PX, .001)
	bone.hand_front_fist.add_child(pot)
	spout.position = Vector3(j.spout[0] - j.handle[0], j.handle[1] - j.spout[1], 0) * k * PX
	pot.add_child(spout)
	var q := QuadMesh.new()
	q.center_offset = Vector3(0, -.5, 0)
	q.subdivide_depth = 10
	stream.mesh = q
	stream.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	stream.extra_cull_margin = 4.0
	var s := ShaderMaterial.new()
	s.shader = preload("res://shaders/stream.gdshader")
	s.render_priority = 55
	stream.material_override = s
	stream.visible = false
	add_child(stream)


# ---------- Det spillet kan be om ----------

var busy: bool:
	get: return _act in LOCK
var acting: String:
	get: return _act

func act(n: String, pour_y := INF) -> float:
	_act = n
	_act_t = 0.0
	_act_flag = {}
	_pour_y = pour_y
	_idle = 0.0
	_habit = ""
	_beat = -1
	if n == "surprise": mark("bang", 170, 1340, 0, 60, .8, 1.15)
	if n == "heavy": mark("sweat", 190, 1300, 30, 70, 1.0)
	return LENGTH[n]


## Små tegn over hodet: bang, sweat, note og heart.
func mark(kind: String, x := 150.0, y := 1330.0, vx := 0.0, vy := 90.0, life := 1.1, size := 1.0) -> void:
	for m in marks:
		if m.kind == kind and m.life <= 0.0:
			m.merge({"life": life, "all": life, "x": x, "y": y, "vx": vx, "vy": vy, "size": size}, true)
			return


## Et lite dytt som får henne til å strekke eller klemme seg sammen.
func squash(amount: float) -> void: _squash_v += amount

func _once(key: String) -> bool:
	if _act_flag.has(key): return false
	_act_flag[key] = true
	return true


# ---------- Positurer ----------

func _crouch(c: float, p: Dictionary) -> void:
	for s: String in ["front", "back"]:
		p["hip_" + s] = v(-40 * c)
		p["leg_" + s] = v(80 * c)
		p["foot_" + s] = v(-40 * c)


func _idle_pose(p: Dictionary, f: Face, small: bool) -> void:
	var b := sin(_t * 2.1)
	_crouch(0, p)
	p.torso = v(0, 0, 2 + 2 * b)
	p.head = v(.8 * sin(_t * .9))
	p.arm_front = v(3 + 1.5 * b + (5 if small else 0))
	p.arm_back = v(-4 - 1.5 * b - (6 if small else 0))
	p.fore_front = v(-9 - 2 * b)
	p.fore_back = v(-9 - 2 * b)
	if _habit == "": return
	var h := _habit_t
	var on := hump(h / HABIT_LENGTH[_habit], 0, .16, .82, 1)
	match _habit:
		"look":
			var d := sin(h / HABIT_LENGTH.look * TAU)
			f.look = Vector2(-15 * d * on, 2); p.head = v(-3 * d * on); f.turn = -10 * d * on; f.brow = Vector2(2, 7 * on)
		"tap":
			p.foot_front = v(-20 * maxf(0, sin(h * 9)) * on); p.arm_front = v(lerpf(3, 34, on)); p.fore_front = v(lerpf(-9, -84, on)); p.torso = v(-2 * on)
			f.look = Vector2(6, 6 * on); f.mouth = "worry"; f.brow = Vector2(-3 * on, 2)
		"hum":
			var w := sin(h * 3.6)
			p.torso = v(3 * w * on, 7 * w * on); p.head = v(6 * w * on); p.arm_front = v(9 * w * on); p.arm_back = v(9 * w * on)
			if on > .5: f.eyes = "happy"
			var n := floori(h * 1.8)
			if n != _habit_n:
				_habit_n = n
				if on > .6: mark("note", 200 + 40 * w, 1290, 34, 110, 1.4, .75)
		"netela":
			var s := sin(h * 11) * on
			p.arm_front = v(lerpf(3, -34, on)); p.fore_front = v(lerpf(-9, -128, on) + 7 * s); p.head = v(7 * on); p.netela = v(2.5 * s, 0, 5 * on)
			f.look = Vector2(-5, -9) * on
		"twirl":
			var w := sin(h * 4.4)
			p.torso = v(2 * w * on, 10 * w * on); p.skirt = v(5 * w * on, 10 * w * on); springs.skirt.v += w * 9 * on; p.head = v(4 * on)
			p.arm_front = v(26 * on + 5 * w); p.arm_back = v(-24 * on + 5 * w)
			f.look = Vector2(0, -8 * on)
			if on > .4: f.mouth = "grin"
		"wonder":
			p.head = v(-13 * on); p.torso = v(-4 * on); p.arm_front = v(-10 * on); p.fore_front = v(-24 * on); p.arm_back = v(-18 * on); p.fore_back = v(-34 * on)
			f.look = Vector2(5, 11) * on; f.eyes = "wide"; f.brow = Vector2(9, 11) * on
			if on > .3: f.mouth = "oh"
			if on > .4: f.hands = "open"
		"wave":
			p.arm_back = v(lerpf(-4, -118, on)); p.fore_back = v(lerpf(-9, -46, on) + 20 * sin(h * 12) * on); p.head = v(4 * on)
			f.brow = Vector2(5, 7) * on
			if on > .3: f.hand_back = "open"; f.mouth = "grin"
		"tiptoe":
			p.foot_front = v(30 * on); p.foot_back = v(30 * on); p.leg_front = v(-3 * on); p.head = v(-8 * on); p.arm_front = v(14 * on); p.arm_back = v(-16 * on)
			f.look = Vector2(8, 9 * on); f.brow = Vector2(6, 8) * on


## Stor går rolig med lange, myke steg. Liten piler av gårde med korte, raske.
func _gait(p: Dictionary, f: Face, small: bool) -> void:
	var swing := 40.0 if small else 27.0
	for side: Array in [["front", _phase], ["back", _phase + PI]]:
		var s := sin(side[1])
		var up := maxf(0, cos(side[1]))
		var hip := -swing * s - (10 if small else 6) * up
		var knee := (10 if small else 5) + (74 if small else 46) * pow(up, 1.3)
		p["hip_" + side[0]] = v(hip)
		p["leg_" + side[0]] = v(knee)
		p["foot_" + side[0]] = v(-(hip + knee) * (1 - up * .75) + 10 * up - 14 * maxf(0, s) * (1 - up) if up > .05 else -(hip + knee) + ((-s - .5) * 38 if s < -.5 else 0.0))
	var s := sin(_phase)
	var c2 := cos(2 * _phase)
	if small:
		p.torso = v(9, 2 * s); p.head = v(-7 + 2 * c2); p.arm_front = v(44 * s + 4); p.arm_back = v(-44 * s + 4)
		p.fore_front = v(-74 - 14 * s); p.fore_back = v(-74 + 14 * s); p.skirt = v(4 * s)
		f.brow = Vector2(3, 4)
	else:
		p.torso = v(2.5 + 1.2 * c2); p.head = v(-1.5 + 1.4 * c2); p.arm_front = v(25 * s); p.arm_back = v(-25 * s)
		p.fore_front = v(-14 + 12 * minf(0, s)); p.fore_back = v(-14 - 12 * maxf(0, s)); p.skirt = v(2 * s)
	_hop = (16.0 if small else 5.0) * absf(cos(_phase))
	f.look = Vector2(6, 0)


func _air_pose(p: Dictionary, f: Face, q: Sense) -> void:
	var u := clampf(q.vy / 20, -1, 1)
	var rise := maxf(0, u)
	var drop := maxf(0, -u)
	p.torso = v(6 * rise - 3 * drop); p.head = v(-9 * rise + 7 * drop)
	p.arm_front = v(lerpf(-46, -112 * rise + 74 * drop, .7)); p.fore_front = v(-22 - 14 * drop)
	p.arm_back = v(lerpf(-60, -140 * rise - 86 * drop, .7)); p.fore_back = v(-16 - 14 * drop)
	p.hip_front = v(-52 + 34 * drop); p.leg_front = v(74 - 40 * drop); p.foot_front = v(14)
	p.hip_back = v(16 - 26 * drop); p.leg_back = v(34 - 8 * drop); p.foot_back = v(28 - 20 * drop); p.skirt = v(2 * u)
	f.look = Vector2(5, 9 * u); f.brow = Vector2(5, 6); f.hands = "open"
	var scared := drop > .75 and _fall > .45
	f.mouth = "oh" if scared else "grin" if rise > .2 else "smile"
	if scared: f.eyes = "wide"


func _glide_pose(p: Dictionary, f: Face) -> void:
	var w := sin(_t * 2.3)
	var w2 := sin(_t * 3.1 + 1)
	p.torso = v(5 * w); p.head = v(-5 - 4 * w); p.arm_front = v(150 - 5 * w); p.fore_front = v(6); p.arm_back = v(-150 - 5 * w); p.fore_back = v(-6)
	p.hip_front = v(-20 + 11 * w2); p.leg_front = v(32 - 9 * w); p.foot_front = v(22)
	p.hip_back = v(6 + 11 * w); p.leg_back = v(30 + 9 * w2); p.foot_back = v(24); p.skirt = v(-3 * w)
	f.hands = "fist"; f.mouth = "grin"; f.brow = Vector2(6, 7); f.look = Vector2(6, -5)


func _climb_pose(p: Dictionary, f: Face, q: Sense) -> void:
	var a := sin(_climb)
	var hang := absf(q.vy) < .3
	p.torso = v(3 * a - 2); p.head = v(-9 + 2 * a)
	p.arm_front = v(158 + 15 * a); p.fore_front = v(14 + 26 * maxf(0, -a)); p.arm_back = v(-156 + 15 * a); p.fore_back = v(-14 - 26 * maxf(0, a))
	p.hip_front = v(-16 + 20 * a); p.leg_front = v(48 - 24 * a); p.foot_front = v(6)
	p.hip_back = v(-16 - 20 * a); p.leg_back = v(48 + 24 * a); p.foot_back = v(6); p.skirt = v(2 * a)
	f.hands = "fist"; f.look = Vector2(5, -3 if hang else 10); f.mouth = "smile" if hang else "worry"; f.brow = Vector2(2, 3)


func _reach(p: Dictionary, f: Face, g: float) -> void:
	_crouch(.5 * g, p)
	p.torso = v(24 * g); p.head = v(2 * g); p.arm_front = v(lerpf(-24, -50, g)); p.fore_front = v(lerpf(-50, -8, g)); p.arm_back = v(lerpf(-4, -34, g)); p.fore_back = v(-20 * g)
	f.look = Vector2(9, -10 * g); f.mouth = "smile"; f.brow = Vector2(3, 4) * g; f.hands = "fist" if g > .5 else "relax"


func _act_pose(p: Dictionary, f: Face) -> void:
	var t: float = _act_t / LENGTH[_act]
	match _act:
		"pull":   # tar tak, lener seg bakover og drar
			var g := hump(t, 0, .22, .82, 1)
			var d := hump(t, .22, .55, .75, 1)
			_crouch(.42 * g, p)
			p.hip_back.x += 24 * d; p.foot_back.x -= 24 * d
			p.torso = v(lerpf(20, -17, d) * g, -26 * d); p.head = v(-8 * g + 14 * d)
			p.arm_front = v(lerpf(-78, -58, d) * g); p.fore_front = v(lerpf(-6, -34, d) * g); p.arm_back = v(lerpf(-84, -62, d) * g); p.fore_back = v(lerpf(-6, -34, d) * g)
			f.hands = "fist" if g > .3 else "relax"; f.mouth = "strain" if d > .2 else "smile"; f.brow = Vector2(-7, -5) * d; f.look = Vector2(9, -5)
		"lift":
			var g := hump(t, 0, .25, .85, 1)
			var u := soft((t - .25) / .4)
			_crouch(.5 * g * (1 - u), p)
			p.torso = v(lerpf(22, -7, u) * g); p.head = v(lerpf(6, -9, u) * g)
			p.arm_front = v(lerpf(-52, -128, u) * g); p.fore_front = v(-20 * g); p.arm_back = v(lerpf(-58, -134, u) * g); p.fore_back = v(-20 * g)
			f.hands = "fist" if g > .3 else "relax"; f.mouth = "strain" if u < .75 and g > .3 else "grin"
			f.brow = Vector2(lerpf(-6, 6, u), lerpf(-4, 8, u)); f.look = Vector2(8, lerpf(-8, 9, u))
		"heavy":   # tar i alt hun kan
			var g := hump(t, 0, .18, .8, 1)
			var shake := sin(_t * 48) * 2.2 * g
			_crouch(.55 * g, p)
			p.torso = v(-15 * g + shake * .4, shake); p.head = v(9 * g + shake)
			p.arm_front = v(-70 * g + shake); p.fore_front = v(-12 * g); p.arm_back = v(-76 * g + shake); p.fore_back = v(-12 * g)
			f.hands = "fist" if g > .3 else "relax"; f.mouth = "strain" if t < .8 else "worry"; f.brow = Vector2(-9, -7) * g; f.look = Vector2(8, -7)
			if t > .25 and t < .8: f.eyes = "closed"
		"pickup":
			_reach(p, f, hump(t, 0, .42, .55, 1))
			if t > .48 and _once("take"): carrying = true
			if t > .6: f.mouth = "grin"; f.eyes = "happy"
		"putdown":
			_reach(p, f, hump(t, 0, .45, .55, 1))
			if t > .5 and _once("put"): carrying = false
		"pour":   # løfter kanna høyt, slik det skal gjøres
			var u := hump(t, 0, .2, .84, 1)
			var high := hump(t, .34, .6, .66, .8)
			p.torso = v(lerpf(4, -4, high) * u); p.head = v(9 * u)
			p.arm_front = v(lerpf(-24, lerpf(-66, -92, high), u)); p.fore_front = v(lerpf(-58, -36, u)); p.arm_back = v(lerpf(-4, 28, u)); p.fore_back = v(lerpf(-9, 62, u))
			_act_flag.tip = 58 * hump(t, .2, .34, .76, .88)
			_pouring = t > .3 and t < .8
			f.look = Vector2(9, -11 * u); f.brow = Vector2(3, 4) * u
			if t > .84: f.mouth = "grin"
			if t > .86:
				f.eyes = "happy"
				if _once("love"): mark("heart", 190, 1290, 20, 110, 1.4, .85)
		"dance":   # eskista: skuldrene leder, resten følger etter
			var on := hump(t, 0, .06, .93, 1)
			var beat := _act_t * 2.15
			var w := beat * TAU
			var half := floori(beat / 4) % 2 == 1
			var fast := signf(sin(w * (2 if half else 1))) * pow(absf(sin(w * (2 if half else 1))), .55)
			var sway := sin(w / 2)
			_crouch((.16 + .1 * absf(sway)) * on, p)
			p.hip_front.x -= 5 * sway * on; p.hip_back.x -= 5 * sway * on
			p.torso = v((3 * fast + 3 * sway) * on, 9 * fast * on); p.netela = v(3 * fast * on, 5 * fast * on, 6 * absf(fast) * on); p.skirt = v(4 * sway * on, 8 * sway * on)
			p.head = v((-4 * fast - 5 * sway) * on, -9 * fast * on)
			if half:
				p.arm_front = v(lerpf(3, -58, on) + 10 * fast, -9 * fast * on, 17 * fast * on); p.fore_front = v(-62 * on)
				p.arm_back = v(lerpf(-4, -66, on) + 10 * fast, 0, -17 * fast * on); p.fore_back = v(-58 * on); f.hands = "open"
			else:
				p.arm_front = v(lerpf(3, 40, on) + 9 * fast * on, -9 * fast * on, 17 * fast * on); p.fore_front = v(lerpf(-9, -96, on))
				p.arm_back = v(lerpf(-4, -42, on) + 9 * fast * on, -9 * fast * on, -17 * fast * on); p.fore_back = v(lerpf(-9, 98, on))
			f.mouth = "grin"; f.brow = Vector2(4 + 3 * fast, 5 - 3 * fast); f.look = Vector2(8 * sway, 0); f.turn = 6 * sway
			if floori(beat / 2) % 3 == 2: f.eyes = "happy"
			if floori(beat) != _beat:
				_beat = floori(beat)
				if _beat % 2 == 0 and on > .5:
					var right := _beat % 4 != 0
					mark("note", 210 if right else -250, 1230, 45 if right else -45, 130, 1.3, .85)
		"cheer":
			var j := absf(sin(t * PI * 3))
			var on := hump(t, 0, .1, .9, 1)
			_hop = 62 * j * on
			_crouch(.3 * (1 - j) * on, p)
			p.torso = v(-3 * on); p.head = v(-6 * on); p.arm_front = v(-30.0 if carrying else (146 - 16 * j) * on); p.fore_front = v((14 + 24 * (1 - j)) * on)
			p.arm_back = v((-158 + 16 * j) * on); p.fore_back = v((-14 - 24 * (1 - j)) * on)
			f.mouth = "grin"; f.brow = Vector2(8, 9); f.hands = "open"
			if t > .15 and t < .8: f.eyes = "happy"
			if t > .2 and _once("love"):
				mark("heart", 190, 1330, 30, 130, 1.4)
				mark("heart", -230, 1240, -30, 110, 1.2, .7)
		"surprise":
			var on := hump(t, 0, .1, .55, 1)
			_hop = 70 * hump(t, 0, .14, .16, .36)
			_crouch(.25 * hump(t, .3, .42, .5, .9), p)
			p.torso = v(-9 * on); p.head = v(-4 * on); p.arm_front = v(44 * on); p.fore_front = v(-62 * on); p.arm_back = v(-72 * on); p.fore_back = v(-46 * on)
			f.eyes = "wide"; f.mouth = "oh"; f.brow = Vector2(14, 14) * on; f.hands = "open"; f.look = Vector2(4, 0); f.tiny = true
		"no":
			var on := hump(t, 0, .15, .8, 1)
			var w := sin(t * PI * 6)
			p.head = v(3 * w * on); p.torso = v(); p.arm_front = v(18 * on); p.fore_front = v(-52 * on); p.arm_back = v(-22 * on); p.fore_back = v(-50 * on)
			f.turn = 13 * w * on; f.look = Vector2(9 * w * on, -2); f.mouth = "worry"; f.brow = Vector2(-4, 6) * on
			if on > .4: f.hands = "open"


## Det hun finner på mens hun venter.
func _habits(dt: float, small: bool) -> void:
	_idle += dt
	if _habit != "":
		_habit_t += dt
		if _habit_t > HABIT_LENGTH[_habit]:
			_habit = ""
			_next = _idle + 1.8 + randf() * 2.6
		return
	if _idle < _next: return
	var list: Array = HABITS[small].filter(func(n: String) -> bool: return n != _last and (not carrying or n in ["look", "hum", "wonder", "tiptoe", "wave"]))
	_habit = list.pick_random()
	_last = _habit
	_habit_t = 0.0


# ---------- Ett bilde ----------

func update(dt: float, q: Sense) -> void:
	dt = minf(dt, .1)
	_t += dt
	var fwd := q.vx * q.face
	var moving := q.ground and absf(q.vx) > .5
	var p := {}
	var f := Face.new()
	_hop = 0.0
	_pouring = false
	if q.small != _was_small:
		_was_small = q.small
		_flash = .75; _habit = ""; _idle = 0.0; _next = 3.0
	if q.ground and not _was_ground:
		_land = clampf(_fall * 1.7, .25, 1)
		squash(-5.0 * _land)
	if not q.ground and _was_ground and q.vy > 1: squash(4.5)
	if not q.ground and q.vy < 0 and not q.gliding and not q.climbing: _fall += dt
	else: _fall = 0.0 if q.ground else _fall * .9
	_was_ground = q.ground
	_land = maxf(0, _land - dt * 4.2)
	_skid = clampf(_skid + (9 if moving and fwd < -1 else -6) * dt, 0, 1)
	_run = clampf(_run + (9 if moving else -9) * dt, 0, 1)
	if moving and fwd > 0:
		var before := floori(_phase / PI + .5)
		_phase += dt * clampf(absf(q.vx) / (1.5 if q.small else 6.7), .6 if q.small else .35, 3.7 if q.small else 2.4) * TAU
		if floori(_phase / PI + .5) != before: stepped.emit()
	if not moving and _run < .05: _phase = 0.0
	if q.climbing: _climb += q.vy * dt * (4.6 if q.small else 1.1)
	if _act != "":
		_act_t += dt
		if _act_t >= LENGTH[_act] or (_act not in LOCK and _act != "surprise" and (moving or not q.ground) and _act_t > .15):
			_act = ""; _idle = 0.0; _next = 3.0
	if moving or not q.ground or q.climbing or _act != "":
		_idle = 0.0; _habit = ""; _next = 3 + randf() * 1.5
	else: _habits(dt, q.small)

	if q.climbing: _climb_pose(p, f, q)
	elif q.gliding: _glide_pose(p, f)
	elif not q.ground: _air_pose(p, f, q)
	elif moving: _gait(p, f, q.small)
	else: _idle_pose(p, f, q.small)
	if _skid > .05 and q.ground:   # bremser når hun snur
		var k := soft(_skid)
		_crouch(.35 * k, p)
		p.hip_front = v(-46 * k); p.leg_front = v(22 * k); p.foot_front = v(6 * k)
		p.torso = v(-15 * k); p.head = v(9 * k); p.arm_front = v(40 * k); p.arm_back = v(-64 * k)
		f.mouth = "oh"; f.brow = Vector2(7, 8); f.hands = "open"
	if _land > 0 and q.ground and _act == "":
		var k := sin(_land * PI / 2) * (.35 if moving else 1.0)
		if not moving: _crouch(.62 * k, p)
		p.torso = v(p.torso.x + 12 * k); p.arm_front = v(lerpf(p.arm_front.x, 42, k)); p.arm_back = v(lerpf(p.arm_back.x, -46, k))
		if k > .75 and _land > .6: f.eyes = "closed"
	if carrying and _act not in ["pickup", "putdown", "pour", "cheer"]:   # bærer kanna foran seg
		var sway := 3 * sin(_phase * 2) if moving else 0.0
		if not (q.climbing or q.gliding): p.arm_front = v(-24 + sway); p.fore_front = v(-52 - sway)
		if not moving and q.ground and _habit == "": p.arm_back = v(-30); p.fore_back = v(-50)
	if _act != "": _act_pose(p, f)
	if _flash > 0:
		_flash -= dt
		if _act == "":
			var k := hump(1 - _flash / .75, 0, .12, .6, 1)
			f.eyes = "wide" if q.small else "open"; f.mouth = "oh" if q.small else "grin"; f.brow = Vector2(10, 11) * k; f.hands = "open"
			if q.ground and not moving:
				p.arm_front = v(lerpf(3, 66 if q.small else 30, k)); p.arm_back = v(lerpf(-4, -82 if q.small else -36, k)); p.head = v((6 if q.small else -8) * k)
	if q.look != null and _act == "" and _habit == "":
		var d := maxf(.001, (q.look as Vector2).length())
		f.look = Vector2(clampf(q.look.x * q.face / d * 13, -13, 13), clampf(q.look.y / d * 11, -11, 11))
		p.head = v(p.get("head", Vector3.ZERO).x - clampf(q.look.y / d * 8, -8, 8))
		f.brow += Vector2(3, 4)

	# Mykt mot målet. Løping følger tettere enn hvile.
	var rate := 34.0 if _act == "dance" else 40.0 if q.small and moving else 22.0
	var blend := 1 - exp(-rate * dt)
	for n: String in now:
		if springs.has(n) and n != "skirt": continue
		now[n] = (now[n] as Vector3).lerp(p.get(n, Vector3.ZERO), blend)
	var slow := 1 - exp(-14 * dt)
	_eye = _eye.lerp(f.look, slow); _turn = lerpf(_turn, f.turn, slow); _brow = _brow.lerp(f.brow, slow)

	_loose(dt, q, fwd)
	for n: String in now:
		var extra: float = springs[n].a if springs.has(n) and n != "skirt" else 0.0
		var a: Vector3 = now[n]
		bone[n].rotation.z = -deg_to_rad(a.x + extra)
		bone[n].position.x = home[n].x + a.y * PX
		bone[n].position.y = home[n].y + a.z * PX
	_fabric(q, moving)

	# Som liten har hun litt større hode, så uttrykkene synes selv når hun er bitte liten
	_big = lerpf(_big, 1.2 if q.small else 1.0, 1 - exp(-9 * dt))
	bone.head.scale = Vector3(_big, _big, 1)
	_draw_face(dt, f, slow)
	_hands_and_sail(dt, q, f)
	_stand(dt, q, blend)
	_hold_pot(dt)
	_turn_body(dt, q)
	_draw_marks(dt, q)


## Ting som henger, svinger etter.
func _loose(dt: float, q: Sense, fwd: float) -> void:
	var top := 9.5 if q.small else 15.0
	var push := clampf((fwd - _vx) / maxf(dt, .004), -160, 160) / top
	_vx = fwd
	var lag := clampf(fwd / top, -1, 1)
	var fly := clampf(q.vy / 20, -1, 1)
	var lean: float = now.torso.x + now.body.x
	var rest := {
		"netela_tail": lag * 17 + fly * 14 - lean * .7 - (14 if q.gliding else 0), "braid": lag * 13 + fly * 12 - lean * .8 - now.head.x * .8,
		"hair_puff": lag * 2 - now.head.x * .3, "skirt": lag * 3.5, "pot": 0.0,
	}
	var sub := ceili(dt / .012)
	for n: String in springs:
		var s: Spring = springs[n]
		for i in sub:
			s.v += (-s.k * (s.a - rest[n]) - s.c * s.v + push * s.kick * 9) * dt / sub
			s.a += s.v * dt / sub
		s.a = clampf(s.a, -60, 60)
	if _run > .1:
		var w := sin(_phase * 2) * dt
		springs.braid.v += w * 60; springs.hair_puff.v += w * 70; springs.netela_tail.v += w * 60


## Stoffet bøyer seg mer jo lenger ned det henger.
func _fabric(q: Sense, moving: bool) -> void:
	var sway := sin(_t * 1.7)
	_bend("skirt", springs.skirt.a * 3.1 + 3 * sway, 0.0 if q.ground else clampf(-q.vy / 24, 0, 1), _phase if moving else _t * 1.2, 5.0 if moving else 1.5)
	_bend("netela_tail", springs.netela_tail.a * -1.9 + 4 * sway, 0, _t * 3 + _phase, 4 + 7 * _run)
	_bend("braid", springs.braid.a * -.9, 0, _t * 2, 1.5)
	if _sail > .02: _bend("sail", 0, 0, _t * 5, 5)

func _bend(n: String, amount: float, puff: float, phase: float, wave: float) -> void:
	_cloth(n, "cloth", Vector3(amount * PX, puff, wave * PX))
	_cloth(n, "cloth_phase", phase)


func _draw_face(dt: float, f: Face, slow: float) -> void:
	bone.face.position.x += _turn * PX
	bone.pupils.position += Vector3((_eye.x - 2) * .8, _eye.y * .55, 0) * PX
	bone.brow_near.position.y += _brow.x * PX
	bone.brow_far.position.y += _brow.y * PX
	bone.brow_near.rotation.z = deg_to_rad(minf(0, _brow.x) * 1.6)
	bone.brow_far.rotation.z = deg_to_rad(-minf(0, _brow.y) * 1.6)
	_blink -= dt
	if _blink < 0: _blink = 1.6 + randf() * 3.4
	part.lids.visible = f.eyes == "closed" or (_blink < .11 and f.eyes == "open")
	part.lids_happy.visible = f.eyes == "happy"
	_wide = lerpf(_wide, 1.0 if f.eyes == "wide" else 0.0, slow)
	bone.eyes.scale.y = 1 + .07 * _wide
	var tiny := 1 - .16 * _wide * (1.6 if f.tiny else 1.0)
	bone.pupils.scale = Vector3(tiny, tiny, 1)
	for m: String in ["smile", "grin", "oh", "worry", "strain"]: part["mouth_" + m].visible = m == f.mouth


func _hands_and_sail(dt: float, q: Sense, f: Face) -> void:
	for side: String in ["front", "back"]:
		var hand := f.hand_back if side == "back" and f.hand_back != "" else f.hands
		if side == "front" and carrying: hand = "fist"
		for kind: String in ["relax", "fist", "open"]: part["hand_%s_%s" % [side, kind]].visible = kind == hand
	# En løftet arm må foran hodet og sjalet, ellers forsvinner den bak håret
	var above := absf(now.arm_front.x) > 100
	if above != _above:
		_above = above
		for i in rig.parts.size():
			var n: String = rig.parts[i].name
			if n in FRONT_ARM: mat[n].render_priority = 50 + FRONT_ARM.find(n) if above else _slot(i)
	_sail = clampf(_sail + (7 if q.gliding else -9) * dt, 0, 1)
	var s := soft(_sail)
	part.sail.visible = _sail > .02
	part.netela_tail.visible = _sail < .5
	bone.sail.scale = Vector3(lerpf(.25, 1, s), lerpf(.1, 1, s) * (1 + .03 * sin(_t * 5)), 1)
	bone.sail.position.y -= 142 * PX
	bone.sail.rotation.z = deg_to_rad(now.torso.x * .4)


## Den laveste sålen står på gulvet, så føttene aldri svever eller synker.
func _stand(dt: float, q: Sense, blend: float) -> void:
	var lowest: float = maxf(_sole("front"), _sole("back")) - rig.ground_y
	if _fit == INF: _fit = lowest
	_fit = lerpf(_fit, lowest, 1 - exp(-60 * dt)) if q.ground else lerpf(_fit, 0, blend)
	_hop_now = lerpf(_hop_now, _hop, 1 - exp(-40 * dt))
	root.position.y = (_fit + _hop_now) * PX

func _sole(side: String) -> float:
	var a: Array = info["hip_" + side].pivot
	var b: Array = info["leg_" + side].pivot
	var c: Array = info["foot_" + side].pivot
	var a1 := deg_to_rad(now["hip_" + side].x)
	var a2 := a1 + deg_to_rad(now["leg_" + side].x)
	var a3 := a2 + deg_to_rad(now["foot_" + side].x)
	var y: float = a[1] + (b[1] - a[1]) * cos(a1) + (b[0] - a[0]) * sin(a1) + (c[1] - b[1]) * cos(a2) + (c[0] - b[0]) * sin(a2)
	return maxf(y + 82 * cos(a3) - 44 * sin(a3), maxf(y + 84 * cos(a3) + 30 * sin(a3), y + 78 * cos(a3) + 106 * sin(a3)))


## Jebenaen holder seg loddrett i hånda, og kaffen renner i en stråle.
func _hold_pot(dt: float) -> void:
	pot.visible = carrying
	_tip = lerpf(_tip, _act_flag.get("tip", 0.0) if _act == "pour" else 0.0, 1 - exp(-16 * dt))
	if carrying:
		var sum: float = now.torso.x + now.arm_front.x + now.fore_front.x + now.hand_front_fist.x + now.body.x
		pot.rotation.z = deg_to_rad(sum - _tip - springs.pot.a * .5)
	stream.visible = carrying and _pouring
	if stream.visible:
		var at := to_local(spout.global_position)
		var floor_y := (_pour_y - global_position.y) / absf(global_basis.get_scale().y) if _pour_y != INF else 1.3
		_act_flag.long = lerpf(_act_flag.get("long", 0.0), 1, 1 - exp(-14 * dt))
		stream.position = at + Vector3(0, 0, .01)
		stream.scale = Vector3(1, maxf(.1, (at.y - floor_y) * _act_flag.long), 1)


## Hun snur seg som en papirfigur, og strekker og klemmer seg litt når hun hopper og lander.
func _turn_body(dt: float, q: Sense) -> void:
	_face = move_toward(_face, q.face, dt * 15)
	for i in 2:
		_squash_v += (-420 * _squash - 22 * _squash_v) * dt / 2
		_squash += _squash_v * dt / 2
	var s := clampf(_squash, -.22, .22)
	var wide := _face if absf(_face) > .12 else .12 * q.face
	root.scale = Vector3(wide * (1 - s * .7), 1 + s, 1)


func _draw_marks(dt: float, q: Sense) -> void:
	for m in marks:
		m.life -= dt
		var mesh: MeshInstance3D = m.mesh
		mesh.visible = m.life > 0
		if m.life <= 0: continue
		var t: float = 1 - m.life / m.all
		m.x += m.vx * dt
		m.y += m.vy * dt * (1 - t * .6)
		mesh.position = Vector3(m.x * q.face * PX, m.y * PX, .4)
		mesh.scale = Vector3.ONE * m.size * soft(t * 7) * (1.5 if q.small else 1.0)
		mesh.rotation.z = sin(t * 9) * .14
		(mesh.material_override as ShaderMaterial).set_shader_parameter("tint", Color(1, 1, 1, minf(1, (1 - t) * 3.5)))

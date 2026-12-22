@tool
class_name Paint
extends MeshInstance3D
## Et malt utklipp i rommet. Velg bilde og størrelse, og flytt det dit du vil.
## 1 enhet er 10 cm. Lag med høyere [member order] males foran.

const PAINT := preload("res://shaders/paint.gdshader")
const SOLID := preload("res://shaders/solid.gdshader")
const SHADOW := preload("res://shaders/shadow.gdshader")

@export var picture: Texture2D: set = set_picture
@export var size := Vector2.ONE: set = set_size
@export_range(-128, 127) var order := 0: set = set_order
## Ligger flatt, som gulv og tepper.
@export var flat := false: set = set_flat
## Skjuler det som ligger bak, i stedet for å være gjennomsiktig.
@export var solid := false: set = set_solid
## Henger fra toppen og svinger litt.
@export var swing := false: set = set_swing
## Står i bakken og vaier litt.
@export var sway := false: set = set_sway
## Helt foran i bildet. Tones ned når hun er liten.
@export var foreground := false
@export var casts_shadow := false: set = set_casts
## Hvor mye bildet lyser av seg selv.
@export_range(0, 2) var self_light := 0.0: set = set_self_light

var alpha := 1.0: set = set_alpha
var home := Vector3.ZERO
var _twin: MeshInstance3D
var _mat: ShaderMaterial


func _init() -> void:
	cast_shadow = SHADOW_CASTING_SETTING_OFF


func _ready() -> void:
	home = position
	rebuild()


static func make(file: String, area: Vector2, prio := 0) -> Paint:
	var p := Paint.new()
	p.picture = load("res://art/%s.webp" % file)
	p.size = area
	p.order = prio
	return p


func rebuild() -> void:
	if not is_inside_tree() or picture == null:
		return
	var q := QuadMesh.new()
	q.size = size
	if flat:
		q.orientation = PlaneMesh.FACE_Y
	elif swing:
		q.center_offset = Vector3(0, -size.y / 2, 0)
	elif sway:
		q.center_offset = Vector3(0, size.y / 2, 0)
	mesh = q
	_mat = ShaderMaterial.new()
	_mat.shader = SOLID if solid else PAINT
	_mat.render_priority = order
	_mat.set_shader_parameter("tex", picture)
	if not solid:
		_mat.set_shader_parameter("self_light", self_light)
		_mat.set_shader_parameter("tint", Color(1, 1, 1, alpha))
	material_override = _mat
	if _twin:
		_twin.queue_free()
		_twin = null
	if casts_shadow:
		_twin = MeshInstance3D.new()
		_twin.mesh = q
		_twin.cast_shadow = SHADOW_CASTING_SETTING_SHADOWS_ONLY
		_twin.position.z = -0.25   # litt bak bildet, så det ikke skygger for seg selv
		var m := ShaderMaterial.new()
		m.shader = SHADOW
		m.set_shader_parameter("tex", picture)
		_twin.material_override = m
		add_child(_twin)


func set_picture(v: Texture2D) -> void: picture = v; rebuild()
func set_size(v: Vector2) -> void: size = v; rebuild()
func set_flat(v: bool) -> void: flat = v; rebuild()
func set_solid(v: bool) -> void: solid = v; rebuild()
func set_swing(v: bool) -> void: swing = v; rebuild()
func set_sway(v: bool) -> void: sway = v; rebuild()
func set_casts(v: bool) -> void: casts_shadow = v; rebuild()


func set_order(v: int) -> void:
	order = v
	if _mat: _mat.render_priority = v


func set_self_light(v: float) -> void:
	self_light = v
	if _mat and not solid: _mat.set_shader_parameter("self_light", v)


func set_alpha(v: float) -> void:
	if is_equal_approx(v, alpha): return
	alpha = v
	if _mat and not solid: _mat.set_shader_parameter("tint", Color(1, 1, 1, v))

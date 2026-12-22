@tool
class_name Halo
extends OmniLight3D
## Et levende lys: ekte lys på alt rundt, og en myk glød der lyset kommer fra.

@export var glow_size := 10.0: set = set_glow
@export_range(0, 1) var glow := 0.4: set = set_strength
## Hvor mye flammen blafrer.
@export_range(0, 1) var flicker := 0.08

static var _dot: GradientTexture2D
var _disc: MeshInstance3D
var _mat: StandardMaterial3D
var _energy := 1.0
var _t := randf() * 50.0


static func dot() -> GradientTexture2D:
	if _dot == null:
		var g := Gradient.new()
		g.offsets = PackedFloat32Array([0.0, 0.3, 0.65, 1.0])
		g.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 0.42), Color(1, 1, 1, 0.1), Color(1, 1, 1, 0)])
		_dot = GradientTexture2D.new()
		_dot.gradient = g
		_dot.fill = GradientTexture2D.FILL_RADIAL
		_dot.fill_from = Vector2(0.5, 0.5)
		_dot.fill_to = Vector2(1.0, 0.5)
		_dot.width = 128
		_dot.height = 128
	return _dot


static func soft(color: Color, prio: int, add := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if add else BaseMaterial3D.BLEND_MODE_MIX
	m.albedo_texture = dot()
	m.albedo_color = color
	m.render_priority = prio
	return m


func _ready() -> void:
	_energy = light_energy
	_mat = soft(light_color, -10, true)
	_disc = MeshInstance3D.new()
	_disc.mesh = QuadMesh.new()
	_disc.material_override = _mat
	_disc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_disc)
	set_glow(glow_size)
	set_strength(glow)


func set_glow(v: float) -> void:
	glow_size = v
	if _disc: (_disc.mesh as QuadMesh).size = Vector2(v, v)


func set_strength(v: float) -> void:
	glow = v
	if _mat: _mat.albedo_color = Color(light_color, v)


func _process(dt: float) -> void:
	if Engine.is_editor_hint(): return
	_t += dt
	var f := 1.0 + flicker * (0.6 * sin(_t * 5.0) + 0.4 * sin(_t * 11.3 + 1.0) + 0.3 * sin(_t * 23.0))
	light_energy = _energy * f
	_mat.albedo_color.a = glow * f

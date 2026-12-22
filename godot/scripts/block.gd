@tool
class_name Block
extends MeshInstance3D
## Boksen bak et malt bilde, så ting har ekte dybde når kameraet flytter seg.

const BLOCK := preload("res://shaders/block.gdshader")
const WASH := preload("res://art/kitchen_side.webp")

@export var size := Vector3.ONE: set = set_size
@export var top_color := Color.WHITE: set = set_top
@export var side_color := Color.WHITE: set = set_side


func _ready() -> void: rebuild()
func set_size(v: Vector3) -> void: size = v; rebuild()
func set_top(v: Color) -> void: top_color = v; rebuild()
func set_side(v: Color) -> void: side_color = v; rebuild()


func rebuild() -> void:
	if not is_inside_tree(): return
	var b := BoxMesh.new()
	b.size = size
	mesh = b
	var m := ShaderMaterial.new()
	m.shader = BLOCK
	m.set_shader_parameter("tex", WASH)
	m.set_shader_parameter("top_color", top_color)
	m.set_shader_parameter("side_color", side_color)
	material_override = m

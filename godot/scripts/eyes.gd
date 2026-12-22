class_name Eyes
extends Node3D
## Englene i maleriene følger henne med øynene.

var _dots: Array[Dictionary] = []
var _blink := 3.0


## spots er x, y og bredde for hvert øye i maleriet.
func setup(spots: Array[Vector3], depth: float, order: int) -> void:
	for s in spots:
		var white := Paint.make("eye_white", Vector2(s.z, s.z), order)
		white.position = Vector3(s.x, s.y, depth)
		add_child(white)
		var dot := MeshInstance3D.new()
		var ball := SphereMesh.new()
		ball.radius = s.z * .17
		ball.height = s.z * .34
		ball.radial_segments = 12
		ball.rings = 6
		dot.mesh = ball
		dot.scale.z = .05
		var m := Halo.soft(Color("1f1719"), order + 1)
		m.albedo_texture = null
		dot.material_override = m
		dot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(dot)
		_dots.append({"at": Vector3(s.x, s.y, depth + .01), "w": s.z, "white": white, "dot": dot, "look": Vector2.ZERO})


func watch(dt: float, p: Player, glad: bool) -> void:
	_blink -= dt
	var open := .35 if glad else .08 if _blink < .13 else 1.0
	if _blink < 0: _blink = 2.5 + randf() * 4
	for q in _dots:
		var to: Vector2 = Vector2(p.x - q.at.x, p.y + (2 if p.small else 11) - q.at.y).normalized() * Vector2(.2, .1) * q.w
		q.look = (q.look as Vector2).lerp(to, 1 - exp(-5 * dt))
		q.dot.position = q.at + Vector3(q.look.x, q.look.y * open, 0)
		q.dot.scale.y = open
		q.white.scale.y = open

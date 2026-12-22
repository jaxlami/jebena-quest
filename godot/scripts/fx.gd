class_name Fx
extends Node3D
## Partikler: gnister, damp, støv, vann og snø.

const PARTICLES := 100   # males foran helten, bak det aller forreste


static func _curve(points: Array) -> Curve:
	var c := Curve.new()
	c.max_value = 4.0
	for p: Vector2 in points: c.add_point(p)
	return c


static func _fade(color: Color, stops: Array) -> Gradient:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array(stops.map(func(s: Vector2) -> float: return s.x))
	g.colors = PackedColorArray(stops.map(func(s: Vector2) -> Color: return Color(color, color.a * s.y)))
	return g


static func _cloud(o: Dictionary) -> CPUParticles3D:
	var c := CPUParticles3D.new()
	var q := QuadMesh.new()
	q.size = Vector2.ONE
	var m := Halo.soft(Color.WHITE, o.get("order", PARTICLES), o.get("add", false))
	if o.has("picture"): m.albedo_texture = load("res://art/%s.webp" % o.picture)
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	q.material = m
	c.mesh = q
	c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	c.amount = o.get("amount", 16)
	c.lifetime = o.get("life", 1.0)
	c.lifetime_randomness = .5
	c.direction = o.get("direction", Vector3.UP)
	c.spread = o.get("spread", 180.0)
	c.flatness = .7
	c.gravity = o.get("gravity", Vector3.ZERO)
	var v: Vector2 = o.get("speed", Vector2(1, 3))
	c.initial_velocity_min = v.x
	c.initial_velocity_max = v.y
	var d: float = o.get("drag", 0.0)
	c.damping_min = d
	c.damping_max = d * 1.4
	var s: Vector2 = o.get("size", Vector2(.3, .6))
	c.scale_amount_min = s.x
	c.scale_amount_max = s.y
	c.scale_amount_curve = _curve(o.get("grow", [Vector2(0, 1), Vector2(1, .2)]))
	c.color_ramp = _fade(o.get("color", Color.WHITE), o.get("fade", [Vector2(0, 1), Vector2(.6, .8), Vector2(1, 0)]))
	if o.has("spin"):
		c.angle_max = 360
		c.angular_velocity_min = -o.spin
		c.angular_velocity_max = o.spin
	c.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	c.emission_box_extents = o.get("box", Vector3(.1, .1, .1))
	return c


## Ett blaff som rydder seg bort selv.
func burst(at: Vector3, o: Dictionary) -> void:
	var c := _cloud(o)
	c.one_shot = true
	c.explosiveness = o.get("explosive", .95)
	c.position = at
	c.emitting = true
	add_child(c)
	c.finished.connect(c.queue_free)


## Noe som driver hele tiden.
func stream(at: Vector3, o: Dictionary) -> CPUParticles3D:
	var c := _cloud(o)
	c.position = at
	c.preprocess = c.lifetime
	add_child(c)
	return c


func magic(at: Vector3, h: float) -> void:
	burst(at, {"amount": 22, "life": 1.1, "speed": Vector2(1, 6) * h * .16, "drag": h * .5, "size": Vector2(.2, .42) * h, "color": Color(1, .9, .7, .55), "grow": [Vector2(0, .5), Vector2(1, 1.7)], "box": Vector3(.12, .4, .05) * h, "gravity": Vector3(0, h * .25, 0)})
	burst(at, {"amount": 46, "life": 1.3, "speed": Vector2(4, 13) * h * .16, "drag": h * .9, "size": Vector2(.03, .085) * h, "color": Color(1, .8, .35), "add": true, "box": Vector3(.1, .4, .05) * h, "gravity": Vector3(0, h * .2, 0), "order": PARTICLES + 1})


func dust(at: Vector3, h: float, much := 1.0) -> void:
	burst(at, {"amount": int(6 + 10 * much), "life": .7, "direction": Vector3.UP, "spread": 85.0, "speed": Vector2(1, 3.5) * h * .2 * much, "drag": h * .6, "size": Vector2(.08, .16) * h, "color": Color(.93, .82, .64, .4), "grow": [Vector2(0, .6), Vector2(1, 2)], "box": Vector3(.16 * h, .02, .1)})


func splash(at: Vector3, h: float) -> void:
	burst(at, {"amount": 8 + int(h * 2), "life": .9, "spread": 40.0, "speed": Vector2(6, 15), "gravity": Vector3(0, -30, 0), "size": Vector2(.2, .45), "color": Color(.75, .88, 1, .9), "box": Vector3(h * .1 + .4, .1, .3)})


func sparkle(at: Vector3) -> void:
	burst(at, {"amount": 18, "life": .7, "speed": Vector2(2, 7), "drag": 8.0, "size": Vector2(.12, .32), "color": Color(1, .82, .4), "add": true})


func snow(area: Rect2, outdoors: bool) -> CPUParticles3D:
	var depth := 15.0 if outdoors else 6.0
	var c := stream(Vector3(area.get_center().x, area.end.y + 1, -7.0 if outdoors else -16.0), {
		"amount": 380 if outdoors else 220, "life": area.size.y / 2.6, "direction": Vector3.DOWN, "spread": 12.0, "speed": Vector2(1.7, 3.2), "size": Vector2(.18, .5),
		"color": Color(.95, .97, 1, .9), "grow": [Vector2(0, 1), Vector2(1, 1)], "fade": [Vector2(0, 0), Vector2(.05, 1), Vector2(.9, 1), Vector2(1, 0)],
		"box": Vector3(area.size.x / 2, .5, depth), "order": 104 if outdoors else -94,
	})
	c.lifetime_randomness = .2
	return c


## Støv som danser i lampelyset.
func motes(at: Vector3, box: Vector3, color := Color(1, .85, .55, .5)) -> void:
	stream(at, {"amount": 46, "life": 9.0, "speed": Vector2(.15, .5), "size": Vector2(.08, .2), "color": color, "add": true, "box": box, "grow": [Vector2(0, 1), Vector2(1, 1)], "fade": [Vector2(0, 0), Vector2(.3, 1), Vector2(.7, 1), Vector2(1, 0)], "order": 62})


func steam(at: Vector3, width: float, size: float, amount := 12, order := -40) -> CPUParticles3D:
	return stream(at, {"amount": amount, "life": 2.6, "spread": 14.0, "speed": Vector2(1.2, 2.4) * size, "size": Vector2(.7, 1.3) * size, "color": Color(1, .96, .88, .3), "box": Vector3(width, .1, .1), "grow": [Vector2(0, .5), Vector2(1, 2.2)], "fade": [Vector2(0, 0), Vector2(.25, 1), Vector2(1, 0)], "order": order})

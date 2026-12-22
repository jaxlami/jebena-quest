class_name Hud
extends CanvasLayer
## Alt som ligger oppå bildet: startsiden, knappene, meldingene og sluttkortet.

const INK := Color("241a18")
const CREAM := Color("f6e8c6")
const RED := Color("8e2a26")
const GOLD := Color("e0ab46")
const ROOM_BUTTONS := [["kitchen", "Start på kjøkkenet"], ["living_room", "Stua"], ["hallway", "Gangen"], ["veranda", "Verandaen"]]
const HELP := [
	["← →", "Gå (eller A og D)"], ["Mellomrom", "Hopp"], ["Hold Mellomrom", "Svev på sjalet eller klatre, som liten"], ["Q", "Bli liten eller stor"],
	["E", "Dra, løft, ta med og hell når du er stor"], ["F", "Dans eskista. Skjæra liker det"], ["↓", "Hopp ned"],
]
const PAD := [["left", "←"], ["right", "→"], ["down", "↓"], ["dance", "Dans"], ["use", "Bruk"], ["size", "Bli liten"], ["jump", "Hopp"]]

@onready var game: Game = get_parent()
var text_font := FontVariation.new()
var title_font := FontVariation.new()
var root := Control.new()
var _bar := HFlowContainer.new()
var _goal: Label
var _count: Label
var _say: PanelContainer
var _say_text: Label
var _say_t := 0.0
var _prompt: PanelContainer
var _prompt_key: Control
var _prompt_text: Label
var _beats: PanelContainer
var _beat_row := HBoxContainer.new()
var _feather: PanelContainer
var _feather_box: VBoxContainer
var _feather_t := 0.0
var _card: Control
var _shawl: Button
var _mute: Button
var _pad := Control.new()
var _pad_buttons := {}
var _touches := {}
var _touch := false
var _count_n := -1


func _ready() -> void:
	var amharic: Font = load("res://fonts/NotoSerifEthiopic.ttf")
	for f: Array in [[text_font, "res://fonts/Grenze.ttf", 560], [title_font, "res://fonts/GrenzeGotisch.ttf", 640]]:
		f[0].base_font = load(f[1])
		f[0].variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): f[2]}
		f[0].opentype_features = {TextServerManager.get_primary_interface().name_to_tag("lnum"): 1}
		f[0].fallbacks = [amharic, load("res://fonts/Arrows.ttf"), ThemeDB.fallback_font]
	root.theme = _theme()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var paper := ColorRect.new()
	paper.set_anchors_preset(Control.PRESET_FULL_RECT)
	paper.mouse_filter = Control.MOUSE_FILTER_IGNORE
	paper.material = ShaderMaterial.new()
	paper.material.shader = preload("res://shaders/screen.gdshader")
	add_child(paper)
	add_child(root)
	get_window().size_changed.connect(_fit)
	_fit()
	_build_bar()
	_build_messages()
	_build_pad()
	_touch = DisplayServer.is_touchscreen_available() and (OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios"))


## Stående mobil får større knapper og tekst.
func _fit() -> void:
	var w := get_window()
	w.content_scale_factor = 2.4 if w.size.x < w.size.y else 1.0


# ---------- Utseende ----------

static func _box(color: Color, border := INK, pad := Vector2(14, 7), radius := 6) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = color
	s.border_color = border
	s.set_border_width_all(2)
	s.set_corner_radius_all(radius)
	s.content_margin_left = pad.x
	s.content_margin_right = pad.x
	s.content_margin_top = pad.y
	s.content_margin_bottom = pad.y
	return s


func _theme() -> Theme:
	var t := Theme.new()
	t.default_font = text_font
	t.default_font_size = 21
	for state: Array in [["normal", RED], ["hover", Color("a63831")], ["pressed", Color("6f1f1c")], ["focus", Color.TRANSPARENT]]:
		var s := _box(state[1], GOLD if state[0] == "focus" else INK, Vector2(16, 8))
		if state[0] == "focus": s.set_expand_margin_all(3)
		t.set_stylebox(state[0], "Button", s)
	for c: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]: t.set_color(c, "Button", CREAM)
	t.set_stylebox("panel", "PanelContainer", _box(CREAM))
	t.set_color("font_color", "Label", INK)
	return t


func _label(text: String, size := 21, color := INK, wrap := 0.0) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if wrap > 0:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = wrap
	return l


func _button(text: String, act: Callable, quiet := false) -> Button:
	var b := Button.new()
	b.text = text
	b.pressed.connect(act)
	if quiet: b.add_theme_stylebox_override("normal", _box(Color(INK, .35), GOLD, Vector2(16, 8)))
	return b


func _build_bar() -> void:
	_bar.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE, Control.PRESET_MODE_MINSIZE, 14)
	_bar.add_theme_constant_override("h_separation", 8)
	_bar.add_theme_constant_override("v_separation", 8)
	var goal := PanelContainer.new()
	goal.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	_goal = _label("")
	_count = _label("", 21, RED)
	row.add_child(_goal)
	row.add_child(_count)
	goal.add_child(row)
	_bar.add_child(goal)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_bar.add_child(gap)
	_shawl = _button("Bytt sjal", func() -> void: game.press("shawl"))
	_mute = _button("Lyd av", toggle_mute)
	for b: Button in [_shawl, _button("Hint", func() -> void: game.press("hint")), _mute, _button("Start på nytt", func() -> void: game.reset(); play()), _button("Rom", func() -> void: game.menu())]:
		b.focus_mode = Control.FOCUS_NONE
		_bar.add_child(b)
	root.add_child(_bar)


func _build_messages() -> void:
	_say = PanelContainer.new()
	_say.add_theme_stylebox_override("panel", _box(INK, GOLD, Vector2(20, 10)))
	_say_text = _label("", 23, CREAM)
	_say_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_say.add_child(_say_text)
	_prompt = PanelContainer.new()
	var row := HBoxContainer.new()
	_prompt_key = PanelContainer.new()
	_prompt_key.add_theme_stylebox_override("panel", _box(INK, INK, Vector2(10, 0), 4))
	_prompt_key.add_child(_label("E", 20, CREAM))
	_prompt_text = _label("")
	row.add_child(_prompt_key)
	row.add_child(_prompt_text)
	_prompt.add_child(row)
	_beats = PanelContainer.new()
	_beat_row.add_theme_constant_override("separation", 8)
	_beats.add_child(_beat_row)
	_feather = PanelContainer.new()
	_feather.add_theme_stylebox_override("panel", _box(CREAM, INK, Vector2(20, 14)))
	_feather_box = VBoxContainer.new()
	_feather.add_child(_feather_box)
	for c: Control in [_prompt, _beats, _feather, _say]:
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.visible = false
		root.add_child(c)


# ---------- Meldinger ----------

func goal(text: String) -> void: _goal.text = text

func say(text: String, seconds: float) -> void:
	_say_text.text = text
	_say_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if root.size.x < 800 else TextServer.AUTOWRAP_OFF
	_say_text.custom_minimum_size.x = root.size.x * .8 if root.size.x < 800 else 0.0
	_say.reset_size()
	_say.visible = true
	_say.modulate.a = 0.0
	_say_t = seconds


func clear() -> void:
	_say_t = 0.0
	for c: Control in [_say, _prompt, _beats, _feather]: c.visible = false


## Rekken med danseskritt på verandaen. marks: tekst og tilstand ("", "now", "ok") for hvert trinn.
func beats(title: String, marks: Array) -> void:
	_beats.visible = not marks.is_empty()
	for c in _beat_row.get_children(): c.free()
	if marks.is_empty(): return
	_beat_row.add_child(_label(title))
	for m: Array in marks:
		var b := PanelContainer.new()
		b.add_theme_stylebox_override("panel", _box({"now": GOLD, "ok": Color("2f6a55")}.get(m[1], CREAM), INK, Vector2(0, 0), 22))
		b.custom_minimum_size = Vector2(44, 44)
		var l := _label(m[0], 27, CREAM if m[1] == "ok" else INK)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.add_child(l)
		_beat_row.add_child(b)
	_beats.reset_size()


func _proverb(id: String, big: Color, color: Color, width: float) -> VBoxContainer:
	var v := VBoxContainer.new()
	var q: Array = Save.PROVERBS[id]
	v.add_child(_label(q[0], 25, big, width))
	v.add_child(_label(q[1], 23, color, width))
	v.add_child(_label(q[2], 20, color, width))
	return v


func feather(id: String, shawl: Dictionary) -> void:
	for c in _feather_box.get_children(): c.free()
	_feather_box.add_child(_proverb(id, INK, INK, 340))
	_feather_box.add_child(_label("Nytt sjal: %s." % shawl.name, 21, RED))
	_feather.reset_size()
	_feather.visible = true
	_feather_t = 9.0
	_shawl.visible = true


# ---------- Kortene ----------

func _open_card() -> VBoxContainer:
	if _card: _card.queue_free()
	_card = Control.new()
	_card.set_anchors_preset(Control.PRESET_FULL_RECT)
	var shade := TextureRect.new()
	var g := GradientTexture2D.new()
	g.gradient = Gradient.new()
	g.gradient.offsets = PackedFloat32Array([0, .58, 1])
	g.gradient.colors = PackedColorArray([Color(INK, .95), Color(INK, .86), Color(INK, 0)])
	g.fill_to = Vector2(.8, .1)
	if root.size.x < root.size.y:
		g.fill_from = Vector2(0, 1)
		g.fill_to = Vector2(0, .15)
	shade.texture = g
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_card.add_child(shade)
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE, Control.PRESET_MODE_MINSIZE, 44)
	v.alignment = BoxContainer.ALIGNMENT_END
	v.add_theme_constant_override("separation", 12)
	_card.add_child(v)
	root.add_child(_card)
	_bar.visible = false
	_pad.visible = false
	return v


func _title(text: String) -> Label:
	var l := _label(text, 76, GOLD)
	l.add_theme_font_override("font", title_font)
	return l


func _row(parent: Control, buttons: Array) -> void:
	var r := HFlowContainer.new()
	r.add_theme_constant_override("h_separation", 10)
	r.add_theme_constant_override("v_separation", 10)
	r.custom_minimum_size.x = minf(560, root.size.x - 88)
	for b: Button in buttons: r.add_child(b)
	parent.add_child(r)


func menu() -> void:
	clear()
	var width := minf(520, get_viewport().get_visible_rect().size.x - 88)
	var v := _open_card()
	v.add_child(_title("Jebena Quest"))
	v.add_child(_label("Gjestene kommer snart til kaffeseremoni, men kaffebønnene er borte. Bruk den magiske jebenaen til å bli liten og stor, og finn dem rom for rom.", 22, CREAM, width))
	if not _touch:
		var grid := GridContainer.new()
		grid.columns = 2
		grid.add_theme_constant_override("h_separation", 18)
		grid.add_theme_constant_override("v_separation", 2)
		for h: Array in HELP:
			grid.add_child(_label(h[0], 20, GOLD))
			grid.add_child(_label(h[1], 20, CREAM))
		v.add_child(grid)
	var buttons := ROOM_BUTTONS.map(func(r: Array) -> Button: return _button(r[1], func() -> void: game.start(r[0]), r[0] != "kitchen"))
	_row(v, buttons)
	var tally := Game.ROOMS.map(func(id: String) -> String: return "%s %d/6%s" % [Game.NAMES[id], Save.beans(id), " og fjær" if Save.has_feather(id) else ""])
	v.add_child(_label("Løse bønner: " + ", ".join(tally), 19, CREAM, width))
	if Save.feathers() > 0: _row(v, [_button("Skjæras ordtak (%d av 4)" % Save.feathers(), book, true)])
	buttons[0].grab_focus.call_deferred()


func book() -> void:
	var v := _open_card()
	v.add_child(_title("Skjæras ordtak"))
	for id: String in Save.PROVERBS:
		if Save.has_feather(id): v.add_child(_proverb(id, GOLD, CREAM, minf(560, root.size.x - 88)))
	var close := _button("Lukk", menu)
	_row(v, [close])
	close.grab_focus.call_deferred()


func play() -> void:
	if _card: _card.queue_free()
	_card = null
	_bar.visible = true
	_pad.visible = _touch
	_shawl.visible = Save.open_shawls().size() > 1


func finish(room: Room, time: float, beans: int, has_feather: bool) -> void:
	clear()
	var width := minf(520, root.size.x - 88)
	var v := _open_card()
	var s := roundi(time)
	v.add_child(_title(room.won_title))
	v.add_child(_label(room.won_text, 23, CREAM, width))
	v.add_child(_label("Du brukte %s%d sek og fant %d av %d løse bønner på veien. %s" % ["%d min " % (s / 60) if s >= 60 else "", s % 60, beans, room.loose.size(),
		"Skjæra ga deg en fjær." if has_feather else "Skjæra har fortsatt en fjær å gi bort her. Hun er glad i dans."], 21, CREAM, width))
	var id := room.id
	var again := _button("Spill igjen", func() -> void: game.start(id), room.next != "")
	var row: Array = [again, _button("Alle rom", func() -> void: game.menu(), true)]
	if room.next != "":
		var to := room.next
		row.push_front(_button("Gå til " + Game.NAMES[to], func() -> void: game.start(to)))
	_row(v, row)
	_card.modulate.a = 0.0
	var fade := create_tween()
	fade.tween_interval(.9)   # la henne juble først
	fade.tween_property(_card, "modulate:a", 1.0, .5)
	row[0].grab_focus.call_deferred()


func toggle_mute() -> void:
	game.sound.mute(not game.sound.muted)
	_mute.text = "Lyd på" if game.sound.muted else "Lyd av"


# ---------- Knapper på skjermen for mobil ----------

func _build_pad() -> void:
	_pad.set_anchors_preset(Control.PRESET_FULL_RECT)
	_pad.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_pad.visible = false
	root.add_child(_pad)
	for b: Array in PAD:
		var c := PanelContainer.new()
		c.add_theme_stylebox_override("panel", _box(Color(RED, .92), INK, Vector2(14, 8)))
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var l := _label(b[1], 26, CREAM)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		c.add_child(l)
		_pad.add_child(c)
		_pad_buttons[b[0]] = c


func _layout_pad() -> void:
	var s := root.size
	var h := 70.0
	var x := 16.0
	for a: String in ["left", "right", "down"]:
		_pad_buttons[a].position = Vector2(x, s.y - h - 18)
		_pad_buttons[a].size = Vector2(h, h)
		x += h + 10
	for a: Array in [["jump", 0, 0], ["size", 1, 0], ["use", 0, 1], ["dance", 1, 1]]:
		_pad_buttons[a[0]].size = Vector2(112, h)
		_pad_buttons[a[0]].position = Vector2(s.x - 16 - 112 - a[1] * 122, s.y - h - 18 - a[2] * (h + 10))


func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if not _touch:
			_touch = true
			_pad.visible = _card == null
		if e.pressed:
			if not _pad.visible: return
			for a: String in _pad_buttons:
				if _pad_buttons[a].get_global_rect().grow(5).has_point(e.position):
					_touches[e.index] = a
					game.press(a)
					get_viewport().set_input_as_handled()
		elif _touches.has(e.index):
			game.release(_touches[e.index])
			_touches.erase(e.index)


# ---------- Ett bilde ----------

func draw(dt: float, g: Game) -> void:
	var s := root.size
	var narrow := s.x < 800
	if _touch: _layout_pad()
	_say_t -= dt
	_say.modulate.a = move_toward(_say.modulate.a, 1.0 if _say_t > 0 else 0.0, dt * 5)
	_say.visible = _say.modulate.a > 0 and _card == null
	# A wrapped label only knows its height a frame after it got its width.
	if _say.visible: _say.reset_size()
	_say.position = Vector2((s.x - _say.size.x) / 2, 170 if narrow else 78)
	_feather_t -= dt
	_feather.visible = _feather_t > 0 and _card == null
	_feather.position = Vector2(s.x - _feather.size.x - 16, 240 if narrow else 150)
	_beats.position = Vector2((s.x - _beats.size.x) / 2, 236 if narrow else 136)
	_goal.visible = s.x > 1000
	(_pad_buttons.size.get_child(0) as Label).text = "Bli stor" if g.p.small else "Bli liten"
	var n := g.found.count(true)
	if n != _count_n:
		_count_n = n
		_count.text = "Løse bønner: %d av %d" % [n, g.room.loose.size()]
	var c := g.choices() if g.playing and not g.won and g.girl.acting != "dance" else {}
	_prompt.visible = not c.is_empty()
	if c.is_empty(): return
	var heavy: bool = g.p.small and not c.has("light")
	_prompt_text.text = "For tungt som liten" if heavy else c.text
	_prompt_key.visible = not heavy and not _touch
	_prompt.modulate.a = .8 if heavy else 1.0
	_prompt.reset_size()
	var at := g.cam.unproject_position(c.at)
	_prompt.position = Vector2(clampf(at.x - _prompt.size.x / 2, 8, s.x - _prompt.size.x - 8), clampf(at.y - _prompt.size.y * 1.2, 70, s.y - 90))

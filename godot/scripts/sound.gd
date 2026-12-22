class_name Sound
extends Node
## Musikk og lyder. Filene lages av tools/build_sound.py.

const FILES := ["foot_big", "foot_small", "land", "whoosh", "splash", "crackle", "caw", "caw_happy"]
const STRINGS := [48, 60, 72, 84]

var muted := false
var _voices: Array[AudioStreamPlayer] = []
var _next := 0
var _files := {}
var _queue: Array[Dictionary] = []   # toner som venter på tur
var _big := AudioStreamPlayer.new()
var _small := AudioStreamPlayer.new()
var _dance := AudioStreamPlayer.new()
var _wind := AudioStreamPlayer.new()
var _song := ""
var _mix := 0.0      # 0 er stor, 1 er liten
var _mix_to := 0.0
var _level := 0.0
var _hushed := false
var _gust := 0.0
var _gust_to := 0.0
var _started := false


func _ready() -> void:
	for f: String in FILES: _files[f] = load("res://sound/%s.wav" % f)
	for m: int in STRINGS: _files[m] = load("res://sound/string_%d.wav" % m)
	for i in 14:
		var v := AudioStreamPlayer.new()
		add_child(v)
		_voices.append(v)
	for p: AudioStreamPlayer in [_big, _small, _dance, _wind]:
		p.volume_db = -80
		add_child(p)
	_dance.stream = load("res://sound/dance.ogg")
	_wind.stream = load("res://sound/wind.ogg")
	_wind.stream.loop = true


func _voice() -> AudioStreamPlayer:
	_next = (_next + 1) % _voices.size()
	return _voices[_next]


func play(n: String, vol := 1.0, pitch := 1.0) -> void:
	var v := _voice()
	v.stream = _files[n]
	v.volume_db = linear_to_db(vol)
	v.pitch_scale = pitch * randf_range(.95, 1.05)
	v.play()


## Knipser strengene etter tur. Tonene er i hertz.
func pluck(notes: Array, gap := .07, vol := .12) -> void:
	for i in notes.size(): _queue.append({"in": i * gap, "hz": float(notes[i]), "vol": vol * 3.2})


func _pick(freq: float, vol: float) -> void:
	var midi := 69 + 12 * log(freq / 440) / log(2)
	var best := 48
	for m: int in STRINGS:
		if absf(m - midi) < absf(best - midi): best = m
	var v := _voice()
	v.stream = _files[best]
	v.pitch_scale = pow(2, (midi - best) / 12)
	v.volume_db = linear_to_db(vol)
	v.play()


## Nettleseren slipper ikke lyd ut før spilleren har trykket på noe.
func start() -> void:
	if _started: return
	_started = true
	_wind.play()
	if _song != "": _begin()


func room(song: String) -> void:
	_hushed = false
	_dance.stop()
	if song == _song and _big.playing: return
	_song = song
	if _started: _begin()


func _begin() -> void:
	_big.stream = load("res://sound/song_%s.ogg" % _song)
	_big.stream.loop = true
	_level = 0.0
	var light := "res://sound/song_%s_small.ogg" % _song
	_small.stream = load(light) if ResourceLoader.exists(light) else null
	_big.play()
	if _small.stream:
		_small.stream.loop = true
		_small.play()


func size(small: bool) -> void: _mix_to = 1.0 if small else 0.0
func hush(v: bool) -> void: _hushed = v
func wind(v: float) -> void: _gust_to = v
func dance() -> void:
	_dance.volume_db = linear_to_db(.75)
	_dance.play()
func stop_dance() -> void: _dance.stop()
func caw(happy: bool) -> void: play("caw_happy" if happy else "caw", .6)
func mute(v: bool) -> void:
	muted = v
	AudioServer.set_bus_mute(0, v)


func _process(dt: float) -> void:
	for q in _queue:
		q.in -= dt
		if q.in <= 0: _pick(q.hz, q.vol)
	_queue = _queue.filter(func(q: Dictionary) -> bool: return q.in > 0)
	_mix = move_toward(_mix, _mix_to, dt * 2.5)
	_level = move_toward(_level, 0.0 if _hushed or _dance.playing else 1.0, dt * (6 if _dance.playing or _hushed else 1.2))
	_gust = lerpf(_gust, _gust_to, 1 - exp(-7 * dt))
	var alone := _small.stream == null
	_big.volume_db = linear_to_db(maxf(.0001, .5 * _level * (1.0 if alone else cos(_mix * PI / 2))))
	_small.volume_db = linear_to_db(maxf(.0001, .5 * _level * sin(_mix * PI / 2)))
	_wind.volume_db = linear_to_db(maxf(.0001, _gust * .55))
	_wind.pitch_scale = .8 + _gust * .5

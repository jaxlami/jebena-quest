class_name Save
extends RefCounted
## Det som huskes mellom hver gang: bønner, fjærer og sjalet.

const PATH := "user://jebena.json"
static var data := {"beans": {}, "feathers": {}, "shawl": "white"}
static var keep := true   # testene slår av lagringen

static func load_all() -> void:
	if not keep or not FileAccess.file_exists(PATH): return
	var got: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if got is Dictionary:
		for key: String in data:
			if typeof(got.get(key)) == typeof(data[key]): data[key] = got[key]

static func store() -> void:
	if not keep: return
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(data))

static func bean(room: String, i: int) -> void:
	var b: Dictionary = data.beans.get_or_add(room, {})
	if not b.has(str(i)):
		b[str(i)] = true
		store()

static func beans(room: String) -> int: return data.beans.get(room, {}).size()
static func all_beans() -> int:
	var n := 0
	for room: String in data.beans: n += beans(room)
	return n
static func feather(room: String) -> void:
	data.feathers[room] = true
	store()
static func has_feather(room: String) -> bool: return data.feathers.has(room)
static func feathers() -> int: return data.feathers.size()


# ---------- Ordtakene og sjalene ----------

const PROVERBS := {
	"kitchen": ["ቀስ በቀስ እንቁላል በእግሩ ይሄዳል", "Litt etter litt får egget bein å gå på.", "Den som har tålmodighet, kommer fram."],
	"living_room": ["ቡና ዳቦ ነው", "Kaffe er brødet vårt.", "Uten kaffe, ingen gjester og ingen prat."],
	"hallway": ["ሰው የዘራውን ያጭዳል", "Man høster det man sår.", "Vær snill mot en skjære, så får du en venn."],
	"veranda": ["ድር ቢያብር አንበሳ ያስር", "Når edderkoppnett går sammen, kan de binde en løve.", "Sammen klarer vi det meste."],
}
const SHAWLS := [
	{"id": "white", "name": "Hvitt sjal", "color": Color.WHITE},
	{"id": "berbere", "name": "Berbererødt sjal", "color": Color("ee6a52"), "room": "kitchen"},
	{"id": "gold", "name": "Gyllent sjal", "color": Color("f7c14d"), "room": "living_room"},
	{"id": "spruce", "name": "Grangrønt sjal", "color": Color("74bd94"), "room": "hallway"},
	{"id": "aurora", "name": "Nordlyssjal", "room": "veranda"},
	{"id": "dust", "name": "Kaffegull, med gullstøv", "color": Color("f0a63a"), "dust": true},
]

static func open_shawls() -> Array:
	return SHAWLS.filter(func(s: Dictionary) -> bool: return s.id == "white" or (has_feather(s.room) if s.has("room") else all_beans() >= 24))

static func shawl() -> Dictionary:
	for s: Dictionary in open_shawls():
		if s.id == data.shawl: return s
	return SHAWLS[0]

static func next_shawl() -> Dictionary:
	var list := open_shawls()
	data.shawl = list[(list.find(shawl()) + 1) % list.size()].id
	store()
	return shawl()

## Sjalet hører til fjæra i rommet, og tas på med en gang.
static func reward(room: String) -> Dictionary:
	feather(room)
	for s: Dictionary in SHAWLS:
		if s.get("room") == room: data.shawl = s.id
	store()
	return shawl()

static func shawl_color(t: float) -> Color:
	var s := shawl()
	if s.has("color"): return s.color
	var sky := [Color("6fe0ae"), Color("f5cf62"), Color("f07a68")]
	var k := fmod(t * .35, 3)
	return sky[int(k)].lerp(sky[(int(k) + 1) % 3], fmod(k, 1))

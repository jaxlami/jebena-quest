// Usynlig tvilling som bare kaster skygge, klippet etter omrisset av bildet.
shader_type spatial;
render_mode cull_disabled, unshaded;
#include "paint.gdshaderinc"
void vertex() { VERTEX = bend(VERTEX); }
void fragment() { if (texture(tex, UV).a * tint.a < 0.45) discard; ALBEDO = vec3(0.0); }

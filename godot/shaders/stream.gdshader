// Kaffestrålen fra tuten.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
void vertex() {
	float y = -VERTEX.y;
	VERTEX.x = VERTEX.x * 2.0 * (0.085 - 0.03 * y + 0.012 * sin(y * 16.0 - TIME * 40.0)) + 0.1 * sqrt(max(y, 0.0));
}
void fragment() { ALBEDO = mix(vec3(0.075, 0.018, 0.005), vec3(0.3, 0.1, 0.03), smoothstep(0.25, 0.0, abs(UV.x - 0.35))); ALPHA = 0.96; }

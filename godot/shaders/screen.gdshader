// Papirkorn og mørkere hjørner over hele bildet.
shader_type canvas_item;
render_mode blend_mul, unshaded;
uniform float corner = 0.34;
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void fragment() {
	vec2 q = FRAGCOORD.xy;
	float fibre = noise(q * vec2(0.09, 0.5)) * 0.5 + noise(q * 0.55) * 0.5;
	vec2 c = (UV - 0.5) * vec2(1.05, 1.2);
	float dark = 1.0 - corner * smoothstep(0.32, 0.86, length(c));
	COLOR = vec4(vec3(mix(0.955, 1.0, fibre)) * mix(vec3(0.72, 0.62, 0.7), vec3(1.0), dark), 1.0);
}

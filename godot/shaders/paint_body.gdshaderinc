#include "paint.gdshaderinc"
uniform float self_light = 0.0;
uniform float relief = 1.2;
varying vec3 strokes;

void vertex() { VERTEX = bend(VERTEX); }

void fragment() {
	vec4 c = texture(tex, UV) * tint;
	vec2 px = 1.5 / vec2(textureSize(tex, 0));
	const vec3 L = vec3(0.3, 0.59, 0.11);
	float h = dot(texture(tex, UV).rgb, L);
	strokes = vec3(h - dot(texture(tex, UV + vec2(px.x, 0.0)).rgb, L), dot(texture(tex, UV + vec2(0.0, px.y)).rgb, L) - h, 0.0);
	ALBEDO = c.rgb;
	ALPHA = c.a;
	EMISSION = c.rgb * self_light;
}

void light() {
	float brush = clamp(1.0 + dot(strokes.xy, LIGHT.xy) * relief, 0.6, 1.5);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * brush / PI;
}

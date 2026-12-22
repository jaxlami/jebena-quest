// Felles for alle malte flater. cloth bøyer stoff: utslag, løft i kanten og bølge, i enheter.
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 tint : source_color = vec4(1.0);
uniform vec3 cloth = vec3(0.0);
uniform float cloth_phase = 0.0;
uniform float cloth_length = 0.0;
uniform float cloth_up = 0.0;

vec3 bend(vec3 v) {
	if (cloth_length <= 0.0) return v;
	float d = clamp((cloth_up > 0.5 ? v.y : -v.y) / cloth_length, 0.0, 1.0);
	float d2 = d * d;
	vec3 r = v;
	r.x = v.x * (1.0 + 0.16 * cloth.y * d) - cloth.x * d2 * 1.6 + sin(cloth_phase + d * 4.0) * cloth.z * d;
	r.y = v.y + sin(cloth_phase * 1.3 + v.x * 1.1) * cloth.z * 0.7 * d2 + 0.43 * cloth.y * d2 * abs(v.x) / cloth_length * 2.0;
	return r;
}

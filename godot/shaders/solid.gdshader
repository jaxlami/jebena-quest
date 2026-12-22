// Gulv og benkeplater: samme maling, men uten gjennomsiktighet, så de skjuler det som ligger bak.
shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void fragment() { ALBEDO = texture(tex, UV).rgb; }
void light() { DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION / PI; }

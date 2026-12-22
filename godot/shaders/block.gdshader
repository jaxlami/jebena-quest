// Boksene bak skap, skuffer og hyller. Toppen har en egen farge.
shader_type spatial;
render_mode specular_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 top_color : source_color = vec4(1.0);
uniform vec4 side_color : source_color = vec4(1.0);
varying float up;
void vertex() { up = NORMAL.y; }
void fragment() { ALBEDO = texture(tex, UV).rgb * mix(side_color.rgb, top_color.rgb, step(0.9, up)); }
void light() { DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION / PI; }

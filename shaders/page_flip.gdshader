shader_type canvas_item;
// Draws the transition between two rendered spreads.
// "from" is the spread whose right-hand sheet is lifted, "to" is what lies underneath.
// Turning back plays the same motion in reverse.

uniform sampler2D tex_from : repeat_disable, filter_linear;
uniform sampler2D tex_to : repeat_disable, filter_linear;
uniform int mode = 0; // 0 still, 1 slide, 2 cover, 3 fade, 4 curl
uniform float progress = 0.0;
uniform vec2 size = vec2(100.0);
uniform float spine = 0.0; // x of the binding: 0 with one page, the middle with two
uniform vec2 dir = vec2(1.0, 0.0); // unit vector across the fold
uniform float axis = 0.0; // position of the fold along dir
uniform float radius = 1.0; // radius of the paper roll
uniform vec4 paper = vec4(1.0);

bool on_sheet(vec2 q) {
	return q.x >= spine && q.x <= size.x && q.y >= 0.0 && q.y <= size.y;
}

vec3 under(vec2 q) {
	return q.x < spine ? texture(tex_from, q / size).rgb : texture(tex_to, q / size).rgb;
}

vec3 back_side(vec2 q) {
	if (spine > 0.5) { // two pages: the back of the sheet is the next left page
		return texture(tex_to, vec2(2.0 * spine - q.x, q.y) / size).rgb;
	}
	return mix(paper.rgb * 0.97, texture(tex_from, q / size).rgb, 0.10); // show-through
}

vec3 curl(vec2 q) {
	float r = max(radius, 0.01);
	float s = dot(q, dir) - axis;
	if (s > r) {
		float shade = exp(-(s - r) / (r * 0.7 + 6.0)) * 0.38;
		return under(q) * (1.0 - shade);
	}
	if (s > 0.0) {
		float th = asin(clamp(s / r, 0.0, 1.0));
		vec2 q_back = q + dir * (r * (PI - th) - s);
		if (on_sheet(q_back)) {
			return back_side(q_back) * (0.72 + 0.28 * cos(th * 0.95));
		}
		vec2 q_front = q + dir * (r * th - s);
		if (on_sheet(q_front)) {
			return texture(tex_from, q_front / size).rgb * (0.62 + 0.38 * cos(th));
		}
		return under(q) * 0.66;
	}
	vec2 q_back = q + dir * (PI * r - 2.0 * s);
	if (on_sheet(q_back)) {
		float gloss = exp(s / (r * 1.2 + 4.0)) * 0.05;
		return back_side(q_back) * (1.0 - gloss);
	}
	vec3 c = texture(tex_from, q / size).rgb;
	vec2 over = max(max(vec2(spine, 0.0) - q_back, q_back - size), vec2(0.0));
	float shade = exp(-length(over) / 14.0) * 0.26 * smoothstep(0.0, 0.08, progress) * (1.0 - smoothstep(0.92, 1.0, progress));
	return c * (1.0 - shade);
}

void fragment() {
	vec2 q = UV * size;
	vec3 c;
	float x = q.x + progress * size.x;
	if (mode == 1) {
		c = x < size.x ? texture(tex_from, vec2(x, q.y) / size).rgb : texture(tex_to, vec2(x - size.x, q.y) / size).rgb;
	} else if (mode == 2) {
		c = x < size.x ? texture(tex_from, vec2(x, q.y) / size).rgb
				: texture(tex_to, UV).rgb * (1.0 - 0.35 * exp(-(x - size.x) / 14.0) * (1.0 - smoothstep(0.9, 1.0, progress)));
	} else if (mode == 3) {
		c = mix(texture(tex_from, UV).rgb, texture(tex_to, UV).rgb, smoothstep(0.0, 1.0, progress));
	} else if (mode == 4) {
		c = curl(q);
	} else {
		c = texture(tex_from, UV).rgb;
	}
	COLOR = vec4(c, 1.0);
}

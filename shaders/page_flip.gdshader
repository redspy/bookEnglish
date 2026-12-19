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

// How much of a pixel the sheet covers; slanted edges stay smooth.
float cover(vec2 q, float px) {
	vec2 e = min(q, size - q);
	return q.x < spine ? 0.0 : clamp(min(size.x - q.x, e.y) / px + 0.5, 0.0, 1.0);
}

// Distance from the sheet, 0 on it.
float off_sheet(vec2 q) {
	return length(max(max(vec2(spine, 0.0) - q, q - size), vec2(0.0)));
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

vec3 curl(vec2 q, float px) {
	float r = max(radius, 0.01);
	float s = dot(q, dir) - axis;
	float lift = smoothstep(0.0, 0.08, progress) * (1.0 - smoothstep(0.92, 1.0, progress));
	if (s > 0.0) {
		float th = asin(clamp(s / r, 0.0, 1.0));
		// the roll darkens the page below it, but only where there is paper in the roll
		float near = 1.0 - smoothstep(0.0, r * 0.8 + 8.0, off_sheet(q + dir * (r * th - s)));
		float shade = s > r ? exp(-(s - r) / (r * 0.7 + 6.0)) : 1.0;
		vec3 c = under(q) * (1.0 - 0.38 * shade * near);
		if (s < r) {
			vec2 q_front = q + dir * (r * th - s);
			c = mix(c, texture(tex_from, q_front / size).rgb * (0.62 + 0.38 * cos(th)), cover(q_front, px));
			vec2 q_back = q + dir * (r * (PI - th) - s);
			float shine = exp(-pow((th - 0.45) / 0.22, 2.0)) * 0.07 * lift; // light on the bend
			c = mix(c, back_side(q_back) * (0.72 + 0.28 * cos(th * 0.95) + shine), cover(q_back, px));
		}
		return c;
	}
	vec2 q_back = q + dir * (PI * r - 2.0 * s);
	float shade = exp(-off_sheet(q_back) / (7.0 + r * 0.3)) * 0.26 * lift;
	vec3 c = texture(tex_from, q / size).rgb * (1.0 - shade);
	float gloss = exp(s / (r * 1.2 + 4.0)) * 0.05;
	return mix(c, back_side(q_back) * (1.0 - gloss), cover(q_back, px));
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
		c = curl(q, max(length(dFdx(q)), 0.001));
	} else {
		c = texture(tex_from, UV).rgb;
	}
	COLOR = vec4(c, 1.0);
}

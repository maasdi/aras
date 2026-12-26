varying vec2 vSpot;
uniform vec3 base;
uniform float warmth;

float distanceToBox(vec2 spot, vec2 centre, vec2 halfSize) {
  return length(max(abs(spot - centre) - halfSize, 0.));
}

float noise(vec2 spot) {
  return fract(sin(dot(spot, vec2(12.98, 78.23))) * 43758.5);
}

void main() {
  float fromHome = min(
    distanceToBox(vSpot, vec2(2.6, -5.1), vec2(2.6, 5.1)),
    distanceToBox(vSpot, vec2(4.4, -6.35), vec2(4.4, 3.85))
  );
  float fade = mix(.45, 1., smoothstep(26., 3., length(vSpot - vec2(4.4, -5.))));
  float contactShadow = mix(.5, 1., smoothstep(0., .9, fromHome));
  vec3 windowGlow = vec3(1., .55, .24) * warmth * .11 * exp(-fromHome * .9);
  float grain = (noise(gl_FragCoord.xy) - .5) * .004;
  gl_FragColor = vec4(base * fade * contactShadow + windowGlow + grain, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}

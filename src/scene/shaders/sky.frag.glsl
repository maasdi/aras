varying vec3 vDirection;
uniform sampler2D dayView, eveningView;
uniform float evening, brightness;

void main() {
  vec3 direction = normalize(vDirection);
  vec2 spot = vec2(
    atan(direction.x, -direction.z) * .15915494 + .5,
    acos(clamp(direction.y, -1., 1.)) * .31830989
  );
  vec3 day = textureLod(dayView, spot, 0.).rgb;
  vec3 dusk = textureLod(eveningView, spot, 0.).rgb;
  gl_FragColor = vec4(mix(day, dusk, evening) * brightness, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}

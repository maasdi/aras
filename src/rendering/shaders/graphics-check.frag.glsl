uniform sampler2D picture;

void main() {
  vec3 sharp = vec3(0.);
  vec3 blurred = vec3(0.);
  for (int i = 0; i < 256; i++) {
    vec2 spot = (vec2(float(i % 16), float(i / 16)) + .5) / 16.;
    sharp += textureLod(picture, spot, 0.).rgb;
    blurred += textureLod(picture, spot, 3.).rgb;
  }
  gl_FragColor = vec4(min(dot(sharp, vec3(1.)), dot(blurred, vec3(1.))) * .2, 0., 0., 1.);
}

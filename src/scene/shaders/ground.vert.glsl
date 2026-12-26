varying vec2 vSpot;

void main() {
  vSpot = (modelMatrix * vec4(position, 1.)).xz;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
}

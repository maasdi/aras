import { ShaderChunk } from 'three';

ShaderChunk.tonemapping_pars_fragment = ShaderChunk.tonemapping_pars_fragment.replace(
  'vec3 CustomToneMapping( vec3 color ) { return color; }',
  `
vec3 CustomToneMapping( vec3 color ) {
  vec3 c = AgXToneMapping( color );
  c = pow( max( c, 0. ), vec3( 1.32 ) ) * 1.12;
  float grey = dot( c, vec3( .2126, .7152, .0722 ) );
  return saturate( mix( vec3( grey ), c, 1.22 ) );
}`,
);

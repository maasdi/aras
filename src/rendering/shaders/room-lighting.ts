import { ShaderChunk } from 'three';

export interface RoomLightingOptions {
  lightmapped: boolean;
  planar: boolean;
  isFloor: boolean;
  speckleAmount?: number;
}

const LIGHTMAP_RANGE = 8;
const LIGHTMAP_TO_IRRADIANCE = (LIGHTMAP_RANGE * Math.PI).toFixed(4);

const ROOM_SHAPED_REFLECTIONS = ShaderChunk.envmap_physical_pars_fragment.replace(
  'vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );',
  `
  vec3 toMax = ( uBoxMax - vWorldPosition ) / reflectVec;
  vec3 toMin = ( uBoxMin - vWorldPosition ) / reflectVec;
  vec3 furthest = max( toMax, toMin );
  float wallDistance = max( min( min( furthest.x, furthest.y ), furthest.z ), 0.0 );
  vec3 boxed = vWorldPosition + reflectVec * wallDistance - uProbe;
  vec4 envMapColor = textureCubeUV( envMap, envMapRotation * normalize( boxed ), roughness );`,
);

const BAKED_LIGHT = `
  vec3 baked = ( texture2D( tDay, vLightmapUv ).rgb * uDay + texture2D( tLamp, vLightmapUv ).rgb * uLamp ) * ${LIGHTMAP_TO_IRRADIANCE};
  vec3 bump = normal - nonPerturbedNormal;
  float relief = clamp( 1.0 + dot( bump, normalize( vec3( .3, 1., .4 ) ) ) * .9, .55, 1.35 );
  irradiance += baked * relief;
`;

const DIM_REFLECTIONS_IN_SHADE = `
  radiance *= mix( .25, 1., smoothstep( 0.0, .55, dot( baked, vec3( .33 ) ) ) );
`;

const BRIGHTEN_UPWARD_FACES = `
  iblIrradiance *= mix( .5, 1.45, smoothstep( -.7, .9, dot( transformNormalByInverseViewMatrix( normal, viewMatrix ), normalize( vec3( .25, 1., .2 ) ) ) ) );
`;

const GLOSSY_FLOOR = `
  vec4 planarUv = uPlanarM * vec4( vWorldPosition, 1. );
  vec2 wobble = ( normal - nonPerturbedNormal ).xy * .05;
  vec2 blurStep = .0016 * vec2( 1., 1.6 );
  vec3 floorReflection = vec3( 0. );
  for ( int i = 0; i < 9; i ++ ) {
    vec2 offset = vec2( float( i % 3 ) - 1., float( i / 3 ) - 1. ) * blurStep;
    floorReflection += texture2D( tPlanar, planarUv.xy / planarUv.w + offset + wobble ).rgb;
  }
  if ( uPlanarOn > .5 ) radiance = min( floorReflection / 9., vec3( 6. ) );
`;

const MIRROR = `
  vec4 planarUv = uPlanarM * vec4( vWorldPosition, 1. );
  if ( uPlanarOn > .5 ) radiance = texture2D( tPlanar, planarUv.xy / planarUv.w ).rgb;
`;

const speckle = (amount: number) => `
  float speckle = fract( sin( dot( floor( vWorldPosition * 48. ), vec3( 12.98, 78.23, 37.71 ) ) ) * 43758.5 );
  diffuseColor.rgb *= mix( ${(1 - amount * 1.6).toFixed(3)}, ${(1 + amount * 1.3).toFixed(3)}, speckle );
`;

const append = (source: string, include: string, code: string) =>
  source.replace(include, `${include}\n${code}`);

export function addToVertexShader(source: string, { lightmapped }: RoomLightingOptions) {
  const declarations = `
    varying vec3 vWorldPosition;
    ${lightmapped ? 'attribute vec2 uv1; centroid varying vec2 vLightmapUv;' : ''}`;
  const assignments = `
    vWorldPosition = ( modelMatrix * vec4( transformed, 1. ) ).xyz;
    ${lightmapped ? 'vLightmapUv = uv1;' : ''}`;
  return append(
    append(source, '#include <common>', declarations),
    '#include <project_vertex>',
    assignments,
  );
}

function lightingCode({ lightmapped, planar, isFloor, speckleAmount }: RoomLightingOptions) {
  const parts: string[] = [ShaderChunk.lights_fragment_maps];
  if (lightmapped) {
    parts[0] = parts[0].replace('iblIrradiance += getIBLIrradiance( geometryNormal );', '');
    parts.unshift(BAKED_LIGHT);
    parts.push(DIM_REFLECTIONS_IN_SHADE);
  }
  if (speckleAmount !== undefined) parts.push(BRIGHTEN_UPWARD_FACES);
  if (planar) parts.push(isFloor ? GLOSSY_FLOOR : MIRROR);
  return parts.join('\n');
}

export function addToFragmentShader(source: string, options: RoomLightingOptions) {
  const { lightmapped, planar, speckleAmount } = options;
  const declarations = `
    varying vec3 vWorldPosition;
    uniform vec3 uBoxMin, uBoxMax, uProbe, uDay;
    uniform float uLamp;
    ${lightmapped ? 'centroid varying vec2 vLightmapUv; uniform sampler2D tDay, tLamp;' : ''}
    ${planar ? 'uniform sampler2D tPlanar; uniform mat4 uPlanarM; uniform float uPlanarOn;' : ''}`;
  let result = append(source, '#include <common>', declarations)
    .replace('#include <envmap_physical_pars_fragment>', ROOM_SHAPED_REFLECTIONS)
    .replace('#include <lights_fragment_maps>', lightingCode(options));
  if (speckleAmount !== undefined)
    result = append(result, '#include <map_fragment>', speckle(speckleAmount));
  return result;
}

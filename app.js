import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const $ = id => document.getElementById(id);
const STEPS = [[99, 'Opening the front door'], [78, 'Turning on the lights'], [45, 'Placing the furniture'], [0, 'Building the rooms']];
const progress = p => {
  $('load').style.setProperty('--p', p / 100); $('bar').style.width = p + '%'; $('pct').textContent = p + '%';
  const step = $('step'), words = STEPS.find(s => p >= s[0])[1];
  if (step && step.textContent !== words) step.textContent = words;
};
const LIGHTMAP_RANGE = 8;
const EYE = 1.55, BODY = 0.17, CUT_HEIGHT = 2.52;
const touch = matchMedia('(pointer:coarse)').matches;
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const low = touch;
const M = 8.8 / 1143;
const at = (px, py, y = 0) => new THREE.Vector3((px - 278) * M, y, -(1525 - py) * M);

const ROOMS = [
  { id: 'living', note: 'Sofa, TV wall and balcony doors', name: 'Living', pos: [470, 900], look: [545, 330, 1.2], box: [290, 314, 731, 760] },
  { id: 'dining', note: 'Table for six by the light wall', name: 'Dining', pos: [440, 1290], look: [720, 800, 1.1], box: [290, 760, 845, 1165] },
  { id: 'kitchen', note: 'Island, hob and garden window', name: 'Kitchen', pos: [400, 1140], look: [860, 1330, 1.15], box: [290, 1165, 945, 1520] },
  { id: 'hall', note: 'Leads to both bedrooms', name: 'Hallway', pos: [770, 775], look: [1060, 772, 1.3], box: [731, 691, 1068, 853] },
  { id: 'bed2', note: 'Double bed and wardrobe', name: 'Bedroom 2', pos: [1003, 640], look: [890, 300, 1.05], box: [731, 190, 1068, 691] },
  { id: 'master', note: 'Vanity, wardrobe and own bathroom', name: 'Main bedroom', pos: [1122, 790], look: [1275, 330, 1.0], box: [1068, 190, 1432, 956] },
  { id: 'bath1', note: 'Walk-in shower', name: 'Main bathroom', pos: [1135, 992], look: [1310, 1160, 1.05], box: [1068, 956, 1432, 1190] },
  { id: 'bath2', note: 'Wide mirror and black shower', name: 'Bathroom 2', pos: [892, 885], look: [1012, 1078, 1.12], box: [850, 853, 1068, 1190] },
  { id: 'balcony', note: 'Off the living room', name: 'Balcony', pos: [424, 262], look: [424, 100, 1.4], box: [290, 190, 561, 314] },
  { id: 'entry', note: 'Main door', name: 'Entrance', pos: [545, 1165], look: [318, 1262, 1.2], box: [290, 1190, 500, 1428] },
];
const DESIGNS = {
  a: { name: 'Show Unit', dir: '', empty: '', living: 'Sofa, TV wall and balcony doors', dining: 'Table for six by the light wall', kitchen: 'Island, hob and garden window', entry: 'Main door, with free wall beside it', bed2: 'Double bed and wardrobe' },
  c: { name: 'Walnut Café', dir: 'c/', empty: 'c/', film: 'c/film.webp', views: { living: { pos: [654, 856], look: [352, 575, 1.25] }, bed2: { pos: [1003, 640], look: [835, 370, .95] } }, living: 'Olive corner sofa and movie wall', dining: 'Dark round table and plant shelves', kitchen: 'Marble bar with two stools', entry: 'Shoe cabinet and big mirror', bed2: 'Single bed and work desk' },
};
const PROBES = {
  main: { at: [600, 800, 1.35], box: [301, 323, 839, 1408, 2.85] },
  hall: { at: [930, 772, 1.3], box: [743, 701, 1057, 843, 2.5] },
  bed2: { at: [1015, 520, 1.4], box: [743, 220, 1057, 681, 2.85] },
  master: { at: [1130, 700, 1.4], box: [1080, 220, 1421, 947, 2.85] },
  bath1: { at: [1200, 1040, 1.4], box: [1080, 966, 1421, 1181, 2.5] },
  bath2: { at: [940, 1000, 1.4], box: [862, 863, 1057, 1181, 2.5] },
};

const state = { design: 'a', mode: 'over', hour: 19.25, lamps: true, furn: true, movie: true, tape: false };
const U = {
  uDay: { value: new THREE.Color(1, 1, 1) }, uLamp: { value: 1 },
  lmDayFixed: { value: null }, lmLampFixed: { value: null }, lmDayWet: { value: null }, lmLampWet: { value: null }, lmDayLoose: { value: null }, lmLampLoose: { value: null },
};

/* ---------- loading with real progress ---------- */
const FILES = await (await fetch('files.json' + new URL(import.meta.url).search)).json();
const stamp = Object.fromEntries(FILES.map(f => [f.name, f.v]));
const total = FILES.reduce((s, f) => s + (f.lazy ? 0 : f.size), 0);
let got = 0;
async function grab(name, count = true) {
  const r = await fetch(name + '?v=' + stamp[name]);
  if (!r.ok) throw new Error(name + ' ' + r.status);
  const rd = r.body.getReader(), parts = [];
  for (;;) {
    const { done, value } = await rd.read();
    if (done) break;
    parts.push(value);
    if (count) { got += value.length; const p = Math.min(99, Math.round(got / total * 100)); if (!$('load').classList.contains('done')) progress(p); }
  }
  return new Blob(parts);
}
let weak = false;
const viaCanvas = async (blob, size) => {
  const img = new Image(), url = URL.createObjectURL(blob); img.src = url; await img.decode();
  const c = document.createElement('canvas'), k = Math.min(1, size / img.naturalWidth); c.width = Math.round(img.naturalWidth * k); c.height = Math.round(img.naturalHeight * k);
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); URL.revokeObjectURL(url); return c;
};
const viaBitmap = async (blob, size) => {
  const raw = { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }, bmp = await createImageBitmap(blob, raw); if (bmp.width <= size) return bmp;
  const small = await createImageBitmap(bmp, { ...raw, resizeWidth: size, resizeHeight: Math.round(bmp.height * size / bmp.width), resizeQuality: 'high' }); bmp.close(); return small;
};
async function image(name, { srgb = true, repeat = false, max = 4096, count = true, mips = true } = {}) {
  const blob = await grab(name, count), big = !repeat;
  const tries = [[viaBitmap, max], [viaBitmap, 1280], [viaCanvas, 1280], [viaCanvas, 1024], [viaCanvas, 512]];
  for (const [i, [load, size]] of tries.entries()) {
    if (weak && !i && big) continue;
    let source; try { source = await load(blob, size); } catch (e) { if (i === tries.length - 1) throw e; continue; }
    const t = new THREE.Texture(source);
    t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
    if (!mips) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; }
    t.anisotropy = low ? 4 : 8; t.needsUpdate = true;
    if (!big) return t;
    renderer.initTexture(t); const fine = arrived(t); source.close?.();
    if (fine || i === tries.length - 1) return t;
    weak = true; t.dispose();
  }
}

/* ---------- renderer ---------- */
const canvas = $('view');
const renderer = (() => {
  try { return new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' }); } catch { return new THREE.WebGLRenderer({ canvas }); }
})();
renderer.toneMapping = THREE.CustomToneMapping;
renderer.localClippingEnabled = false;
canvas.addEventListener('webglcontextrestored', () => location.reload());
const probeRT = new THREE.WebGLRenderTarget(1, 1), probeScene = new THREE.Scene(), probeCam = new THREE.Camera();
const probeQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
  uniforms: { t: { value: null } }, depthTest: false, vertexShader: 'void main(){gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader: `uniform sampler2D t;void main(){vec3 a=vec3(0.),b=vec3(0.);for(int i=0;i<256;i++){vec2 p=(vec2(float(i%16),float(i/16))+.5)/16.;a+=textureLod(t,p,0.).rgb;b+=textureLod(t,p,3.).rgb;}
    gl_FragColor=vec4(min(dot(a,vec3(1.)),dot(b,vec3(1.)))*.2,0.,0.,1.);}` }));
probeQuad.frustumCulled = false; probeScene.add(probeQuad);
function arrived(texture) {
  const px = new Uint8Array(4); probeQuad.material.uniforms.t.value = texture;
  renderer.setRenderTarget(probeRT); renderer.render(probeScene, probeCam); renderer.readRenderTargetPixels(probeRT, 0, 0, 1, 1, px); renderer.setRenderTarget(null);
  return px[3] < 255 || px[0] > 2;
}
const outside = () => state.mode === 'over' || state.mode === 'plan';
const maxRatio = Math.min(devicePixelRatio || 1, low ? 1.75 : 2);
let ratio = maxRatio;
renderer.setPixelRatio(ratio);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(62, 1, 0.04, 600);
const cutPlane = new THREE.Plane(new THREE.Vector3(0, -1, 0), CUT_HEIGHT);

/* ---------- planar reflections (glossy floor and mirrors) ---------- */
class Planar {
  constructor(point, normal, scale) {
    this.p = point; this.n = normal; this.scale = scale;
    this.rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: low ? 0 : 2 });
    this.cam = new THREE.PerspectiveCamera(); this.matrix = new THREE.Matrix4();
    this.uniforms = { tPlanar: { value: this.rt.texture }, uPlanarM: { value: this.matrix }, uPlanarOn: { value: 0 } };
  }
  resize(w, h) { this.rt.setSize(Math.max(4, w * this.scale | 0), Math.max(4, h * this.scale | 0)); }
  render(cam) {
    const c = this.cam, n = this.n, eye = cam.position;
    const view = this.p.clone().sub(eye);
    if (view.dot(n) > 0) return false;
    view.reflect(n).negate().add(this.p);
    const look = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion).add(eye);
    const target = this.p.clone().sub(look).reflect(n).negate().add(this.p);
    c.position.copy(view); c.up.set(0, 1, 0).applyQuaternion(cam.quaternion).reflect(n); c.lookAt(target);
    c.near = cam.near; c.far = cam.far; c.updateMatrixWorld(); c.projectionMatrix.copy(cam.projectionMatrix);
    this.matrix.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    const pl = new THREE.Plane().setFromNormalAndCoplanarPoint(n, this.p).applyMatrix4(c.matrixWorldInverse);
    const clip = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), P = c.projectionMatrix, e = P.elements;
    const q = new THREE.Vector4((Math.sign(clip.x) + e[8]) / e[0], (Math.sign(clip.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]);
    clip.multiplyScalar(2 / clip.dot(q));
    e[2] = clip.x; e[6] = clip.y; e[10] = clip.z + 1; e[14] = clip.w;
    renderer.setRenderTarget(this.rt); renderer.clear(); renderer.render(scene, c); renderer.setRenderTarget(null);
    return true;
  }
}
const floorMirror = new Planar(new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 1, 0), low ? .4 : .6);
const mirrors = {};

/* ---------- materials ---------- */
const lin = c => new THREE.Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace);
const textures = {};
const litMaterials = [], envUsers = {};
const chunk = THREE.ShaderChunk;
chunk.tonemapping_pars_fragment = chunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }', `
vec3 CustomToneMapping( vec3 color ) {
  vec3 c = AgXToneMapping( color ); c = pow( max( c, 0. ), vec3( 1.32 ) ) * 1.12;
  float l = dot( c, vec3( .2126, .7152, .0722 ) ); return saturate( mix( vec3( l ), c, 1.22 ) );
}`);
const envChunk = chunk.envmap_physical_pars_fragment.replace(
  'vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );',
  `vec3 bA = ( uBoxMax - vWP ) / reflectVec, bB = ( uBoxMin - vWP ) / reflectVec;
   vec3 bM = max( bA, bB ); float bD = max( min( min( bM.x, bM.y ), bM.z ), 0.0 );
   vec3 boxed = vWP + reflectVec * bD - uProbe;
   vec4 envMapColor = textureCubeUV( envMap, envMapRotation * normalize( boxed ), roughness );`);

function patch(mat, { probe, group, planar, floor, vary }) {
  const b = PROBES[probe].box, a = at(b[0], b[3], 0), c = at(b[2], b[1], b[4]), p = at(...PROBES[probe].at);
  const lm = group === 'loose' ? [U.lmDayLoose, U.lmLampLoose] : group === 'fixed' ? [U.lmDayFixed, U.lmLampFixed] : group === 'wet' ? [U.lmDayWet, U.lmLampWet] : null;
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, {
      uBoxMin: { value: new THREE.Vector3(Math.min(a.x, c.x), 0, Math.min(a.z, c.z)) }, uBoxMax: { value: new THREE.Vector3(Math.max(a.x, c.x), b[4], Math.max(a.z, c.z)) },
      uProbe: { value: p }, uDay: U.uDay, uLamp: U.uLamp,
    }, planar ? planar.uniforms : {}, lm ? { tDay: lm[0], tLamp: lm[1] } : {});
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;${lm ? 'attribute vec2 uv1;centroid varying vec2 vLM;' : ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;${lm ? 'vLM=uv1;' : ''}`);
    let f = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;uniform vec3 uBoxMin,uBoxMax,uProbe;uniform vec3 uDay;uniform float uLamp;
      ${lm ? 'centroid varying vec2 vLM;uniform sampler2D tDay,tLamp;' : ''}${planar ? 'uniform sampler2D tPlanar;uniform mat4 uPlanarM;uniform float uPlanarOn;' : ''}`)
      .replace('#include <envmap_physical_pars_fragment>', envChunk);
    let maps = chunk.lights_fragment_maps;
    if (lm) maps = `
      vec3 baked = ( texture2D( tDay, vLM ).rgb * uDay + texture2D( tLamp, vLM ).rgb * uLamp ) * ${(LIGHTMAP_RANGE * Math.PI).toFixed(4)};
      float relief = clamp( 1.0 + ( dot( normal - nonPerturbedNormal, normalize( vec3( .3, 1., .4 ) ) ) ) * .9, .55, 1.35 );
      irradiance += baked * relief;
` + maps.replace('iblIrradiance += getIBLIrradiance( geometryNormal );', '');
    maps += lm ? '\n float occ = smoothstep( 0.0, .55, dot( baked, vec3( .33 ) ) );\n #ifndef FLAT_SPEC\n radiance *= mix( .25, 1., occ );\n #endif\n' : '';
    if (vary !== undefined) {
      maps += `\n iblIrradiance *= mix( .5, 1.45, smoothstep( -.7, .9, dot( transformNormalByInverseViewMatrix( normal, viewMatrix ), normalize( vec3( .25, 1., .2 ) ) ) ) );`;
      f = f.replace('#include <map_fragment>', `#include <map_fragment>\n float tint = fract( sin( dot( floor( vWP * 48. ), vec3( 12.98, 78.23, 37.71 ) ) ) * 43758.5 ); diffuseColor.rgb *= mix( ${(1 - vary * 1.6).toFixed(3)}, ${(1 + vary * 1.3).toFixed(3)}, tint );`);
    }
    if (planar) maps += floor ? `
      vec4 pUv = uPlanarM * vec4( vWP, 1. ); vec2 pq = pUv.xy / pUv.w + normal.xy * 0.0;
      vec3 wob = ( normal - nonPerturbedNormal ); vec2 px = .0016 * vec2( 1., 1.6 );
      vec3 pr = vec3( 0. ); for ( int i = 0; i < 9; i ++ ) { vec2 o = vec2( float( i % 3 ) - 1., float( i / 3 ) - 1. ); pr += texture2D( tPlanar, pq + o * px + wob.xy * .05 ).rgb; }
      if ( uPlanarOn > .5 ) radiance = min( pr / 9., vec3( 6. ) );` : `
      vec4 pUv = uPlanarM * vec4( vWP, 1. ); if ( uPlanarOn > .5 ) radiance = texture2D( tPlanar, pUv.xy / pUv.w ).rgb;`;
    s.fragmentShader = f.replace('#include <lights_fragment_maps>', maps);
  };
  mat.customProgramCacheKey = () => [lm ? 'lm' : 'nl', planar ? (floor ? 'pf' : 'pm') : '', vary].join();
}

function makeMaterial(name, room, group, defs, means) {
  const d = defs[name], probe = PROBES[room] ? room : 'main', k = d.kind;
  if (k === 'cap') return new THREE.MeshBasicMaterial({ color: '#e0bf9c' });
  if (k === 'emit') { const m = new THREE.MeshBasicMaterial({ color: lin(d.color), side: THREE.DoubleSide }); m.userData.glow = m.color.clone().multiplyScalar(d.emit); return m; }
  const m = new THREE.MeshStandardMaterial({ color: lin(d.color), roughness: d.rough, metalness: d.metal, dithering: true });
  if (d.tex) {
    const t = textures[d.tex].clone(); t.repeat.setScalar(d.rep); t.needsUpdate = true; m.map = t;
    const mean = means[d.tex]; m.color.r /= mean[0]; m.color.g /= mean[1]; m.color.b /= mean[2];
    const n = textures[d.tex + '_n']; if (n && d.nrm) { m.normalMap = n.clone(); m.normalMap.repeat.setScalar(d.rep); m.normalMap.needsUpdate = true; m.normalScale.setScalar(d.nrm); }
  }
  const o = { probe, group: ['glass', 'frost', 'mirror', 'probe', 'sheer'].includes(k) ? null : group };
  if (k === 'glass') Object.assign(m, { transparent: true, opacity: d.op, depthWrite: false, side: THREE.DoubleSide });
  if (k === 'frost') { m.emissive = lin([170, 200, 220]); m.userData.sky = .9; }
  if (k === 'sheer') { Object.assign(m, { transparent: true, opacity: .86, side: THREE.DoubleSide, depthWrite: true }); m.emissive = lin([250, 246, 238]); m.userData.sky = .42; }
  if (k === 'probe' || name.startsWith('curtain')) m.side = THREE.DoubleSide;
  if (name === 'paper') { m.emissive = lin([255, 224, 178]); m.side = THREE.DoubleSide; m.userData.paper = true; }
  if (k === 'probe') o.vary = d.vary || 0;
  if (name === 'tile') { o.planar = floorMirror; o.floor = true; }
  if (k === 'mirror') {
    const def = !mirrors[room] && { master: [at(1421, 780, 1.3).add(new THREE.Vector3(-.079, 0, 0)), new THREE.Vector3(-1, 0, 0)], bath1: [at(1130, 1181, 1.5).add(new THREE.Vector3(0, 0, -.034)), new THREE.Vector3(0, 0, -1)], bath2: [at(1057, 905, 1.5).add(new THREE.Vector3(-.0465, 0, 0)), new THREE.Vector3(-1, 0, 0)], main: [at(301, 1215, 1.5).add(new THREE.Vector3(.122, 0, 0)), new THREE.Vector3(1, 0, 0)] }[room];
    if (def) { mirrors[room] = o.planar = new Planar(def[0], def[1], low ? .6 : .85); m.color.set(0xe8eceb); m.roughness = 0; }
  }
  patch(m, o); litMaterials.push(m); (envUsers[probe] ||= []).push(m);
  return m;
}

/* ---------- build ---------- */
const newParts = () => ({ all: [], ceil: [], cap: [], down: [], loose: [], tileFloor: [], mirror: {} });
let parts = newParts(), pickable = [], COL, means;
const pano = {}, madeMaterials = {};
async function build() {
  const texNames = FILES.filter(f => f.name.startsWith('tex/') && f.name.endsWith('.webp')).map(f => f.name);
  const [mj, fj] = await Promise.all([
    grab('tex/mean.json').then(b => b.text()), grab('facade.json').then(b => b.text()), fetchDesign('a'), fetchWet(),
    image('pano_day.webp', { max: low ? 2048 : 4096 }).then(t => { pano.day = t; }), image('pano_eve.webp', { max: low ? 2048 : 4096 }).then(t => { pano.eve = t; }),
    ...texNames.map(n => image(n, { srgb: !n.includes('_n.'), repeat: true, max: low ? 512 : 1024 }).then(t => { textures[n.slice(4, -5)] = t; })),
  ]);
  sky.material.uniforms.a.value = pano.day; sky.material.uniforms.b.value = pano.eve;
  means = JSON.parse(mj); buildFacade(JSON.parse(fj)); await showDesign('a');
}
const lightmap = (name, count) => image(name, { max: low ? 2048 : 4096, count, mips: !low });
async function fetchDesign(id, count = true) {
  const d = DESIGNS[id], g = n => grab(d.dir + n, count);
  const [home, sj] = await Promise.all([g('home.glb').then(b => b.arrayBuffer()), g('scene.json').then(b => b.text()), fetchMaps(d, count)]);
  const { mats, col } = JSON.parse(sj);
  if (d.film) { d.reel = await image(d.film, { repeat: true, count }); d.reel.repeat.set(1, -1); d.reel.offset.set(0, 1); }
  Object.assign(d, { mats, col, gltf: await unpack(home) });
}
async function fetchMaps(d, count = true) {
  const m = []; for (const n of ['fixed_D', 'fixed_L', 'loose_D', 'loose_L']) m.push(await lightmap(d.dir + 'lm_' + n + '.webp', count));
  d.fixed = m.slice(0, 2); d.loose = m.slice(2);
}
const wet = {};
const unpack = home => new GLTFLoader().parseAsync(home, '');
async function fetchWet() {
  const [home, sj, D, L] = await Promise.all([grab('wet/home.glb').then(b => b.arrayBuffer()), grab('wet/scene.json').then(b => b.text()), lightmap('wet/lm_wet_D.webp'), lightmap('wet/lm_wet_L.webp')]);
  Object.assign(wet, JSON.parse(sj), { maps: [D, L], gltf: await unpack(home) });
}
function buildDesign(d) {
  const p = d.parts = newParts(), meshes = []; d.pickable = [];
  for (const s of [d.gltf.scene, wet.gltf.scene]) { s.updateMatrixWorld(true); s.traverse(o => { if (o.isMesh) meshes.push(o); }); }
  const inWet = c => { const a = at(850, 1190, 0), b = at(1068, 853, 0), x = (c[0] + c[2]) / 2, y = -(c[1] + c[3]) / 2; return x > a.x && x < b.x && y < a.z && y > b.z; };
  d.col = [...d.col.filter(c => !inWet(c)), ...wet.col];
  for (const o of meshes) {
    const [name, room, tag] = o.material.name.split('|'), kitchen = tag === 'kit', part = kitchen ? undefined : tag; if (room === 'bath2' && !part) continue;
    let g = o; while (!part && !/^(fixed|loose)_/.test(g.name)) g = g.parent;
    const group = part || (g.name.startsWith('loose') ? 'loose' : 'fixed'), defs = part ? wet.mats : d.mats;
    const mesh = new THREE.Mesh(o.geometry, madeMaterials[[name, room, part ? 'wet' : group]] ||= makeMaterial(name, room, part ? 'wet' : group, defs, means));
    mesh.applyMatrix4(o.matrixWorld); mesh.updateMatrixWorld(); mesh.matrixAutoUpdate = false;
    mesh.userData = { name, room, group, movable: kitchen || group === 'loose' }; p.all.push(mesh);
    if (name === 'sheer') mesh.renderOrder = 1; if (defs[name].kind === 'glass') mesh.renderOrder = 2;
    if (name === 'ceil') p.ceil.push(mesh); if (name === 'cap') p.cap.push(mesh); if (name === 'down') p.down.push(mesh);
    if (mesh.userData.movable) p.loose.push(mesh); if (name === 'tile') p.tileFloor.push(mesh); if (name === 'mirror' && mirrors[room]) p.mirror[room] = mesh;
    if (!['glass', 'cap'].includes(defs[name].kind)) d.pickable.push(mesh);
  }
  delete d.gltf;
}
async function showDesign(id) {
  const d = DESIGNS[id]; if (!d.parts) buildDesign(d);
  if (!state.furn) await emptyMaps(d);
  for (const m of parts.all) scene.remove(m);
  parts = d.parts; pickable = d.pickable; COL = d.col; state.design = id; shown = ''; lit.length = 0;
  for (const m of parts.all) scene.add(m);
  useLightmaps(d);
  if (weak) for (const q of Object.values(DESIGNS)) if (q !== d && q.fixed) { for (const t of [...q.fixed, ...q.loose, ...(q.emptied || [])]) t.dispose(); q.fixed = q.loose = q.emptied = null; }
}
async function emptyMaps(d) {
  const load = p => Promise.all(['D', 'L'].map(n => lightmap(p + 'lm_empty_' + n + '.webp', false)));
  const [e, w] = await Promise.all([d.emptied || load(d.empty), wet.emptied || load('wet/')]); d.emptied = e; wet.emptied = w;
}
function useLightmaps(d) { [U.lmDayWet.value, U.lmLampWet.value] = state.furn ? wet.maps : wet.emptied; [U.lmDayFixed.value, U.lmLampFixed.value] = state.furn ? d.fixed : d.emptied; [U.lmDayLoose.value, U.lmLampLoose.value] = d.loose; }

/* ---------- time of day and lamps ---------- */
const sky = new THREE.Mesh(new THREE.SphereGeometry(300, 48, 32), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, uniforms: { a: { value: null }, b: { value: null }, mixer: { value: 1 }, gain: { value: 1 } },
  vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 d;uniform sampler2D a,b;uniform float mixer,gain;
    void main(){vec3 n=normalize(d);vec2 uv=vec2(atan(n.x,-n.z)*.15915494+.5,acos(clamp(n.y,-1.,1.))*.31830989);
    gl_FragColor=vec4(mix(textureLod(a,uv,0.).rgb,textureLod(b,uv,0.).rgb,mixer)*gain,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }` }));
sky.renderOrder = -5; sky.position.y = 1.5; scene.add(sky);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.ShaderMaterial({
  uniforms: { base: { value: new THREE.Color() }, warm: { value: 1 } },
  vertexShader: 'varying vec2 p;void main(){p=(modelMatrix*vec4(position,1.)).xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec2 p;uniform vec3 base;uniform float warm;
    float box(vec2 q,vec2 c,vec2 h){vec2 e=abs(q-c)-h;return length(max(e,0.));}
    float h(vec2 q){return fract(sin(dot(q,vec2(12.98,78.23)))*43758.5);}
    void main(){float e=min(box(p,vec2(2.6,-5.1),vec2(2.6,5.1)),box(p,vec2(4.4,-6.35),vec2(4.4,3.85)));
    vec3 c=base*mix(.45,1.,smoothstep(26.,3.,length(p-vec2(4.4,-5.))))*mix(.5,1.,smoothstep(0.,.9,e));
    c+=vec3(1.,.55,.24)*warm*.11*exp(-e*.9)+(h(gl_FragCoord.xy)-.5)*.004;gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }` }));
ground.rotation.x = -Math.PI / 2; ground.position.y = -.06; scene.add(ground);

const KEYS = [
  { h: 8, day: [.92, .90, .90], mix: 0, sky: 1.1, lamp: .7, ground: [.40, .36, .31], cap: 1, exp: 1 },
  { h: 12, day: [1, .98, .95], mix: 0, sky: 1.25, lamp: .6, ground: [.46, .41, .35], cap: 1.1, exp: 1 },
  { h: 17, day: [.95, .86, .74], mix: 0, sky: 1.1, lamp: .8, ground: [.38, .30, .23], cap: .95, exp: 1 },
  { h: 18.4, day: [.44, .30, .25], mix: .75, sky: .95, lamp: 1, ground: [.10, .07, .075], cap: .45, exp: 1.05 },
  { h: 19.25, day: [.15, .115, .12], mix: 1, sky: .9, lamp: 1.1, ground: [.022, .021, .036], cap: .26, exp: 1.12 },
  { h: 20.4, day: [.022, .025, .05], mix: 1, sky: .10, lamp: 1.1, ground: [.008, .010, .020], cap: .16, exp: 1.12 },
  { h: 22, day: [.014, .018, .04], mix: 1, sky: .05, lamp: 1.1, ground: [.006, .007, .015], cap: .13, exp: 1.12 },
];
function timeNow() {
  const h = state.hour; let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1].h < h) i++;
  const a = KEYS[i], b = KEYS[i + 1], k = Math.max(0, Math.min(1, (h - a.h) / (b.h - a.h))), f = (x, y) => Array.isArray(x) ? x.map((v, j) => v + (y[j] - v) * k) : x + (y - x) * k;
  return Object.fromEntries(['day', 'mix', 'sky', 'lamp', 'ground', 'cap', 'exp'].map(n => [n, f(a[n], b[n])]));
}
const lit = [];
const shell = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ vertexColors: true })); scene.add(shell);
function buildFacade(quads) {
  const pos = [], col = [];
  for (const [ax, ay, bx, by, z0, z1, nx, ny] of quads) {
    let q = [[ax, z0, -ay], [bx, z0, -by], [bx, z1, -by], [ax, z1, -ay]]; const flip = ((by - ay) * nx - (bx - ax) * ny) < 0; if (flip) q = [q[1], q[0], q[3], q[2]];
    const shade = nx < 0 ? .78 : nx > 0 ? .6 : ny < 0 ? 1 : .7;
    for (const i of [0, 1, 2, 0, 2, 3]) { pos.push(...q[i]); const g = shade * (.55 + .45 * q[i][1] / 3); col.push(g, g, g); }
  }
  const [a, b, c] = [at(514, 1499), at(896, 1454), at(604, 1407)];
  const lid = (p, q) => { for (const [x, z] of [[p.x, p.z], [q.x, p.z], [q.x, q.z], [p.x, p.z], [q.x, q.z], [p.x, q.z]]) { pos.push(x, 2.513, z); col.push(1.25, 1.25, 1.25); } };
  lid(a, new THREE.Vector3(b.x, 0, b.z)); lid(a, c);
  shell.geometry.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); shell.geometry.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
}
function applyLight() {
  const t = timeNow(), on = state.lamps ? 1 : 0;
  U.uDay.value.setRGB(...t.day); U.uLamp.value = t.lamp * on;
  if (!lit.length) scene.traverse(o => { if (o.material?.userData.paper || o.material?.userData.glow || o.material?.userData.sky) lit.push(o.material); });
  const bright = Math.min(1, t.sky * (1 - t.mix * .45));
  for (const m of lit) { if (m.userData.paper) m.emissiveIntensity = on * (.10 + .22 * t.mix); if (m.userData.glow) m.color.copy(m.userData.glow).multiplyScalar(on ? 1 : .04); if (m.userData.sky) { m.emissiveIntensity = m.userData.sky * bright; m.emissive.copy(m.userData.tone ||= m.emissive.clone()).lerp(new THREE.Color('#ff9a80'), t.mix * .55); } }
  for (const m of parts.cap) m.material.color.set('#e0bf9c').multiplyScalar(t.cap * (on || t.mix < .5 ? 1 : .6));
  film.material.opacity = .5 + .46 * t.mix;
  shell.material.color.set('#c9b39a').multiplyScalar(t.cap * .72);
  sky.material.uniforms.mixer.value = t.mix; sky.material.uniforms.gain.value = t.sky;
  ground.material.uniforms.base.value.setRGB(...t.ground); ground.material.uniforms.warm.value = on * (.25 + t.mix * .75);
  renderer.toneMappingExposure = t.exp * (on ? 1 : 1 + t.mix * .9);
}
function dress(out = outside()) {
  sky.visible = !out; ground.visible = shell.visible = out;
  for (const m of [...parts.ceil, ...parts.down]) m.visible = !out;
  for (const m of parts.cap) m.visible = out && (state.furn || !m.userData.movable);
  renderer.clippingPlanes = out ? [cutPlane] : [];
}
function furnish() { for (const m of parts.loose) m.visible = state.furn; dress(); playMovie(); }
const movie = new THREE.Group(), beam = new THREE.MeshBasicMaterial({ color: '#f4f8ff', toneMapped: false });
const film = new THREE.Mesh(new THREE.PlaneGeometry(2.214, 1.245), new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
{
  const wall = at(301, 0).x + .092, lens = new THREE.Mesh(new THREE.CircleGeometry(.024, 24), beam);
  film.rotation.y = Math.PI / 2; film.position.set(wall + .004, 1.5225, -7.5);
  lens.rotation.y = -Math.PI / 2; lens.position.set(at(719, 0).x - .355, 1.732, -7.44); movie.add(film, lens); movie.visible = false; scene.add(movie);
}
function playMovie() {
  const d = DESIGNS[state.design], ready = !!d.reel && state.furn;
  if (d.reel && film.material.map !== d.reel) { film.material.map = d.reel; film.material.needsUpdate = true; }
  movie.visible = ready && state.movie; $('movie').hidden = !ready; $('movie').setAttribute('aria-pressed', state.movie);
}
const pmrem = new THREE.PMREMGenerator(renderer);
const cubeRT = new THREE.WebGLCubeRenderTarget(low ? 128 : 256, { type: THREE.HalfFloatType, generateMipmaps: false });
const cube = new THREE.CubeCamera(.05, 600, cubeRT), envRT = {};
const planarOff = () => { for (const p of [floorMirror, ...Object.values(mirrors)]) p.uniforms.uPlanarOn.value = 0; };
function captureProbes(passes = 1) {
  dress(false); planarOff(); const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping;
  for (let i = 0; i < passes; i++) for (const id in PROBES) {
    cube.position.copy(at(...PROBES[id].at)); cube.updateMatrixWorld(); cube.update(renderer, scene);
    const next = pmrem.fromCubemap(cubeRT.texture), old = envRT[id]; envRT[id] = next;
    for (const m of envUsers[id] || []) { if (!m.envMap) m.needsUpdate = true; m.envMap = next.texture; }
    old?.dispose();
  }
  renderer.toneMapping = tm; dress();
}

/* ---------- walking: grid, path finding ---------- */
const CELL = .05, GW = Math.ceil(9.2 / CELL), GH = Math.ceil(10.4 / CELL);
let grid;
function makeGrid() {
  grid = new Uint8Array(GW * GH);
  const boxes = COL.filter(c => state.furn || c[4] !== 'loose');
  for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) {
    const x = (i + .5) * CELL, y = (j + .5) * CELL; let ok = x > .2 && x < 8.75 && y > (x > 1.8 ? .2 : .9) && y < 10.05;
    if (ok) for (const b of boxes) { const dx = Math.max(b[0] - x, 0, x - b[2]), dy = Math.max(b[1] - y, 0, y - b[3]); if (dx * dx + dy * dy < BODY * BODY) { ok = false; break; } }
    grid[j * GW + i] = ok ? 1 : 0;
  }
  const seen = new Uint8Array(GW * GH), s = nearest(at(470, 900), grid), st = [s]; seen[s] = 1;
  while (st.length) { const c = st.pop(); for (const d of [1, -1, GW, -GW]) if (grid[c + d] && !seen[c + d]) { seen[c + d] = 1; st.push(c + d); } }
  grid = seen;
}
const cellOf = v => [Math.floor(v.x / CELL), Math.floor(-v.z / CELL)];
const free = (x, z) => { const i = Math.floor(x / CELL), j = Math.floor(-z / CELL); return i >= 0 && j >= 0 && i < GW && j < GH && grid[j * GW + i] === 1; };
function nearest(v, g = grid) {
  const [ci, cj] = cellOf(v); let best = -1, bd = 1e9;
  for (let j = 0; j < GH; j++) for (let i = 0; i < GW; i++) if (g[j * GW + i]) { const d = (i - ci) ** 2 + (j - cj) ** 2; if (d < bd) { bd = d; best = j * GW + i; } }
  return best;
}
const centre = c => new THREE.Vector3((c % GW + .5) * CELL, EYE, -(Math.floor(c / GW) + .5) * CELL);
function clear(a, b) { const n = Math.ceil(a.distanceTo(b) / (CELL * .5)); for (let i = 0; i <= n; i++) if (!free(a.x + (b.x - a.x) * i / n, a.z + (b.z - a.z) * i / n)) return false; return true; }
function route(from, to) {
  const s = nearest(from), t = nearest(to), g = new Float32Array(GW * GH).fill(1e9), prev = new Int32Array(GW * GH).fill(-1);
  const tx = t % GW, ty = Math.floor(t / GW), h = c => Math.hypot(c % GW - tx, Math.floor(c / GW) - ty);
  const heap = [[h(s), s]]; g[s] = 0;
  const push = e => { let i = heap.push(e) - 1; while (i) { const p = i - 1 >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
  const pop = () => { const r = heap[0], l = heap.pop(); if (heap.length) { heap[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[i][0] <= heap[c][0]) break; [heap[c], heap[i]] = [heap[i], heap[c]]; i = c; } } return r; };
  while (heap.length) {
    const c = pop()[1]; if (c === t) break;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) {
      const n = c + dx + dy * GW; if (!grid[n] || (dx && dy && (!grid[c + dx] || !grid[c + dy * GW]))) continue;
      const d = g[c] + Math.hypot(dx, dy); if (d < g[n]) { g[n] = d; prev[n] = c; push([d + h(n), n]); }
    }
  }
  const raw = []; for (let c = t; c !== -1; c = prev[c]) raw.push(centre(c)); raw.reverse();
  const out = [raw[0]]; let i = 0;
  while (i < raw.length - 1) { let j = raw.length - 1; while (j > i + 1 && !clear(raw[i], raw[j])) j--; out.push(raw[j]); i = j; }
  return out.slice(1);
}

/* ---------- camera ---------- */
let yaw = 0, pitch = 0, path = [], endLook = null, fly = null, visited = null;
const me = at(470, 900, EYE), vel = new THREE.Vector3(), keys = {}, stick = { x: 0, y: 0 };
const orbit = new OrbitControls(camera, canvas);
Object.assign(orbit, { enableDamping: true, minDistance: 4, maxDistance: 60, maxPolarAngle: 1.3, zoomSpeed: .8 });
const view = { x: 0, y: 0, w: innerWidth, h: innerHeight };
const TARGET = { over: new THREE.Vector3(4.4, -.4, -4.9), plan: new THREE.Vector3(4.4, 0, -5.02) };
const OVER_DIR = new THREE.Vector3(-.46, .98, .62).normalize();
const HOME = [[-.05, .05], [5.18, .05], [8.98, -2.48], [-.05, -10.22], [8.98, -10.22]].flatMap(([x, z]) => [0, CUT_HEIGHT].map(y => new THREE.Vector3(x, y, z).sub(TARGET.over)));
function fitOver() {
  const w = innerWidth, h = innerHeight, wide = w > h, top = wide ? 14 : 76, bottom = h < 480 ? 104 : 116, side = 16, t = Math.tan(21 / 57.3);
  const right = new THREE.Vector3(0, 1, 0).cross(OVER_DIR).normalize(), up = OVER_DIR.clone().cross(right);
  const box = d => { const p = HOME.map(c => { const k = h / 2 / t / (d - c.dot(OVER_DIR)); return [c.dot(right) * k, c.dot(up) * k]; }), xs = p.map(q => q[0]), ys = p.map(q => q[1]); return [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)]; };
  let near = 12, far = 60;
  for (let i = 0; i < 24; i++) { const d = (near + far) / 2, b = box(d); if (b[1] - b[0] > w - 2 * side || b[3] - b[2] > h - top - bottom) near = d; else far = d; }
  const b = box(far); return { d: far, x: (b[0] + b[1]) / 2 / w, y: ((bottom - top) / 2 - (b[2] + b[3]) / 2) / h };
}
function outPose(mode) {
  const a = innerWidth / innerHeight, t = Math.tan(21 / 57.3);
  if (mode === 'plan') { const room = Math.max(.5, 1 - 190 / innerHeight); return new THREE.Vector3(4.4, Math.max(10.6 / 2 / t / room, 9.9 / 2 / t / a) + 1.6, -4.9); }
  return OVER_DIR.clone().multiplyScalar(fitOver().d).add(TARGET.over);
}
const angles = (from, to) => { const d = to.clone().sub(from); return [Math.atan2(-d.x, -d.z), Math.atan2(d.y, Math.hypot(d.x, d.z))]; };
const short = a => Math.atan2(Math.sin(a), Math.cos(a));
const quatOf = (y, p) => new THREE.Quaternion().setFromEuler(new THREE.Euler(p, y, 0, 'YXZ'));
const shift = { x: 0, y: 0 };
const shiftGoal = () => state.mode === 'over' ? [fitOver().x, fitOver().y] : state.mode === 'plan' ? [0, .015] : [0, 0];
function applyShift() { if (outside() || fly) camera.setViewOffset(view.w, view.h, shift.x * view.w, shift.y * view.h, view.w, view.h); else camera.clearViewOffset(); }
function setFov() { const a = view.w / view.h; camera.aspect = a; camera.fov = outside() ? 42 : a < .8 ? 76 : a < 1.2 ? 72 : 60; camera.updateProjectionMatrix(); applyShift(); }
function setMode(m) {
  state.mode = m; document.body.classList.remove('over', 'plan', 'card', 'walking'); document.body.classList.add(m === 'walk' ? 'walking' : m);
  $('over').setAttribute('aria-pressed', m === 'over'); $('plan').setAttribute('aria-pressed', m === 'plan'); $('walk').textContent = m === 'walk' ? 'Leave walk' : 'Walk inside'; $('tape').hidden = m === 'card'; $('mapbtn').hidden = m !== 'walk';
  $('card').hidden = m !== 'card'; openPanel(null); layout();
}
function layout() {
  if (state.mode === 'card') { const c = $('card'), x = c.offsetLeft + $('frame').offsetLeft, y = c.offsetTop + $('frame').offsetTop; Object.assign(view, { x, y, w: Math.max(40, $('frame').offsetWidth), h: Math.max(40, $('frame').offsetHeight) }); }
  else Object.assign(view, { x: 0, y: 0, w: innerWidth, h: innerHeight });
  Object.assign(canvas.style, state.mode === 'card' ? { left: view.x + 'px', top: view.y + 'px', width: view.w + 'px', height: view.h + 'px' } : { left: '', top: '', width: '', height: '' });
  sizeUp();
}
function sizeUp() { renderer.setPixelRatio(ratio); renderer.setSize(view.w, view.h, false); const w = view.w * ratio, h = view.h * ratio; floorMirror.resize(w, h); for (const k in mirrors) mirrors[k].resize(w, h); setFov(); wake(); }
function toOut(mode) {
  if (state.mode === mode && !fly) return;
  const inside = !outside(), from = visited?.r; path = []; endLook = null; clearTape(); setMode(mode); dress();
  if (inside && from) { const c = from.box, p = at((c[0] + c[2]) / 2, (c[1] + c[3]) / 2, 6); camera.position.copy(p); camera.lookAt(p.x, 0, p.z - .01); }
  const p = outPose(mode), tgt = TARGET[mode], q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(p, tgt, new THREE.Vector3(0, 1, 0)));
  orbit.enabled = false;
  fly = { t: 0, d: 1.7, p0: camera.position.clone(), q0: camera.quaternion.clone(), p1: p, q1: q, done() { orbit.target.copy(tgt); orbit.enabled = true; orbit.update(); } }; wake();
}
function place(r) { visited = { r, p: centre(nearest(at(...r.pos, EYE))) }; me.copy(visited.p); [yaw, pitch] = angles(me, at(...r.look)); path = []; endLook = null; vel.set(0, 0, 0); }
let opener = null;
function openCard(r) {
  if (state.mode === 'card') { place(r); nameCard(r); step(.001); wake(); return; }
  if (fly) { const f = fly; fly = null; camera.position.copy(f.p1); camera.quaternion.copy(f.q1); f.done(); }
  opener = document.activeElement; draw(); const b = $('blur'); b.width = Math.min(900, canvas.width); b.height = Math.round(b.width * canvas.height / canvas.width); b.getContext('2d').drawImage(canvas, 0, 0, b.width, b.height);
  cardFrom = outside() ? state.mode : 'plan'; orbit.enabled = false; clearTape(); canvas.style.opacity = 0; place(r); nameCard(r); setMode('card'); dress(); step(.001); draw();
  requestAnimationFrame(() => requestAnimationFrame(() => { canvas.style.opacity = ''; })); $('shut').focus({ preventScroll: true }); wake();
}
let cardFrom = 'plan';
function nameCard(r) { $('cardname').textContent = r.name; $('cardnote').textContent = r.note; $('cardno').textContent = 'Room ' + (ROOMS.indexOf(r) + 1) + ' of ' + ROOMS.length; }
function closeCard() { const m = cardFrom; setMode(m); dress(); camera.position.copy(outPose(m)); orbit.target.copy(TARGET[m]); orbit.enabled = true; camera.lookAt(TARGET[m]); orbit.update(); opener?.focus?.({ preventScroll: true }); wake(); }
function enterWalk(r) {
  orbit.enabled = false; fly = null; clearTape(); if (r) place(r); setMode('walk'); dress(); canvas.focus({ preventScroll: true }); wake();
}
function goTo(pos, look) {
  const dest = centre(nearest(pos)); path = route(me, dest); endLook = look ? angles(dest, look) : null;
  if (calm) { me.copy(dest); path = []; if (endLook) [yaw, pitch] = endLook; endLook = null; } wake();
}
function visit(r) { if (state.mode === 'walk') { visited = { r, p: centre(nearest(at(...r.pos, EYE))) }; goTo(at(...r.pos, EYE), at(...r.look)); } else openCard(r); }

/* ---------- input ---------- */
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
function pick(x, y) {
  ndc.set((x - view.x) / view.w * 2 - 1, 1 - (y - view.y) / view.h * 2); ray.setFromCamera(ndc, camera);
  const hits = ray.intersectObjects(pickable.filter(o => o.visible), false);
  return hits.find(h => (!outside() || h.point.y < CUT_HEIGHT) && (h.object.material.side === THREE.DoubleSide || h.face.normal.clone().transformDirection(h.object.matrixWorld).dot(ray.ray.direction) < 0));
}
const ptr = new Map(); let moved = 0, multi = false;
canvas.addEventListener('pointerdown', e => { canvas.setPointerCapture(e.pointerId); if (!ptr.size) { moved = 0; multi = false; } else multi = true; ptr.set(e.pointerId, [e.clientX, e.clientY]); });
canvas.addEventListener('pointermove', e => {
  const p = ptr.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; moved += Math.abs(dx) + Math.abs(dy); p[0] = e.clientX; p[1] = e.clientY; wake();
  if (outside() || fly) return; const k = camera.fov / 57.3 / view.h * (e.pointerType === 'touch' ? 1.5 : 1.25);
  yaw += dx * k; pitch = Math.max(-1.35, Math.min(1.35, pitch + dy * k)); if (moved > 8) endLook = null;
});
const up = e => {
  if (!ptr.delete(e.pointerId) || e.type === 'pointercancel' || moved > 8 || multi || fly) return;
  const h = pick(e.clientX, e.clientY); if (!h) return;
  if (state.tape && state.mode !== 'card') return tapeAt(h.point);
  if (state.mode === 'walk') return goTo(h.point.clone().setY(EYE), null);
  if (outside()) { const r = roomAt(h.point); if (r) openCard(r); }
};
canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
canvas.addEventListener('wheel', e => { if (state.mode === 'walk') { e.preventDefault(); path = []; vel.add(new THREE.Vector3(-Math.sin(yaw), 0, -Math.cos(yaw)).multiplyScalar(-e.deltaY * .004)); wake(); } }, { passive: false });
const KEY = { KeyW: 'f', ArrowUp: 'f', KeyS: 'b', ArrowDown: 'b', KeyA: 'l', KeyD: 'r', ArrowLeft: 'tl', ArrowRight: 'tr', KeyQ: 'tl', KeyE: 'tr' };
addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; if (e.code === 'Escape') { if (!$('info').hidden) return about(false); const open = panelOpen(); if (open) { openPanel(null); return $(PANELS[open]).focus(); } if (state.mode === 'card') return closeCard(); } const k = KEY[e.code]; if (!k || outside() || (state.mode === 'card' && !k.startsWith('t')) || e.target.id === 'sun') return; keys[k] = 1; path = []; endLook = null; e.preventDefault(); wake(); });
addEventListener('keyup', e => { const k = KEY[e.code]; if (k) keys[k] = 0; });
addEventListener('blur', () => { for (const k in keys) keys[k] = 0; });
{
  const s = $('stick'), knob = s.firstElementChild; let id = null;
  const set = e => { const r = s.getBoundingClientRect(); let x = (e.clientX - r.left - 52) / 40, y = (e.clientY - r.top - 52) / 40; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } stick.x = x; stick.y = y; knob.style.transform = `translate(${x * 34}px,${y * 34}px)`; path = []; endLook = null; wake(); };
  s.addEventListener('pointerdown', e => { id = e.pointerId; s.setPointerCapture(id); set(e); }); s.addEventListener('pointermove', e => { if (e.pointerId === id) set(e); });
  const end = () => { id = null; stick.x = stick.y = 0; knob.style.transform = ''; }; s.addEventListener('pointerup', end); s.addEventListener('pointercancel', end);
  if (touch) document.body.classList.add('touch');
}

const tape = { a: null, objs: new THREE.Group() }; scene.add(tape.objs);
const tapeMat = new THREE.MeshBasicMaterial({ color: '#e0662a', depthTest: false, transparent: true, toneMapped: false });
const say = t => { $('notice').hidden = !t; $('notice').textContent = t || ''; };
function clearTape() { tape.a = null; for (const o of [...tape.objs.children]) { o.geometry.dispose(); tape.objs.remove(o); } $('tapeend').hidden = !state.tape || state.mode === 'card'; document.body.classList.toggle('measuring', !$('tapeend').hidden); say(state.tape && state.mode !== 'card' ? 'Tap the first point' : ''); }
function dot(p) { const d = new THREE.Mesh(new THREE.SphereGeometry(outside() ? .06 : .018, 16, 12), tapeMat); d.position.copy(p); d.renderOrder = 9; tape.objs.add(d); }
function tapeAt(p) {
  if (!tape.a) { clearTape(); tape.a = p.clone(); dot(p); say('Now tap the second point'); } else {
    const a = tape.a, L = a.distanceTo(p); dot(p); const c = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, L, 8), tapeMat), r = outside() ? .02 : .007; c.scale.set(r, 1, r);
    c.position.copy(a).lerp(p, .5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), p.clone().sub(a).normalize()); c.renderOrder = 9; tape.objs.add(c); tape.a = null;
    const inch = Math.round(L / .0254); say(`About ${L.toFixed(2)} m (${Math.floor(inch / 12)} ft ${inch % 12} in)`);
  } wake();
}

/* ---------- buttons, dots, map ---------- */
const num = r => String(ROOMS.indexOf(r) + 1).padStart(2, '0');
const probeRoom = (px, py) => [ROOMS[3], ROOMS[9], ...ROOMS].find(({ box: b }) => px >= b[0] && px <= b[2] && py >= b[1] && py <= b[3]);
const roomAt = v => probeRoom(v.x / M + 278, 1525 + v.z / M);
$('list').innerHTML = ROOMS.map(r => `<button id="go-${r.id}"><span>${num(r)}</span>${r.name}</button>`).join('');
$('dots').innerHTML = ROOMS.map(r => `<button id="dot-${r.id}" aria-label="${r.name}"><i>${num(r)}</i><figure><img alt="" data-t="${r.id}"><figcaption>${r.name}</figcaption></figure></button>`).join('');
const PANELS = { concepts: 'concept', rooms: 'choose', light: 'lightbtn', more: 'morebtn' };
const openPanel = id => { for (const k in PANELS) { $(k).hidden = k !== id; $(PANELS[k]).setAttribute('aria-expanded', k === id); } document.body.classList.toggle('open', !!id); };
const panelOpen = () => Object.keys(PANELS).find(k => !$(k).hidden);
for (const k in PANELS) $(PANELS[k]).onclick = () => openPanel($(k).hidden ? k : null);
addEventListener('pointerdown', e => { if (panelOpen() && !e.target.closest('footer')) { openPanel(null); moved = 99; } });
for (const r of ROOMS) { $('go-' + r.id).onclick = () => { openPanel(null); visit(r); }; $('dot-' + r.id).onclick = () => openCard(r); }
$('over').onclick = () => toOut('over'); $('plan').onclick = () => toOut('plan');
$('walk').onclick = () => state.mode === 'walk' ? toOut('plan') : enterWalk(ROOMS[0]);
$('shut').onclick = closeCard; $('enter').onclick = () => enterWalk();
let probeTimer = 0;
const relight = () => { applyLight(); clearTimeout(probeTimer); probeTimer = setTimeout(() => { captureProbes(); wake(); }, 160); wake(); };
const clockText = h => { const m = Math.round(h * 60 / 5) * 5, H = Math.floor(m / 60); return `${H % 12 || 12}:${String(m % 60).padStart(2, '0')} ${H < 12 ? 'AM' : 'PM'}`; };
$('sun').oninput = e => { state.hour = +e.target.value; $('clock').textContent = clockText(state.hour); e.target.setAttribute('aria-valuetext', clockText(state.hour)); relight(); };
$('lamps').onclick = () => { state.lamps = !state.lamps; $('lamps').setAttribute('aria-pressed', state.lamps); relight(); };
const settled = () => { makeGrid(); furnish(); if (!free(me.x, me.z)) me.copy(centre(nearest(me))); path = []; clearTape(); relight(); };
$('furn').onclick = async () => {
  if (busy) return; busy = true; const d = DESIGNS[state.design];
  try {
    if (state.furn && !d.emptied) { say('Moving the furniture out'); await emptyMaps(d); say(''); }
    state.furn = !state.furn; useLightmaps(d); $('furn').setAttribute('aria-pressed', state.furn); settled();
  } catch (e) { console.error(e); say('The empty rooms could not load. Try again.'); setTimeout(() => say(''), 4000); }
  busy = false;
};
let busy = false;
const designButtons = Object.keys(DESIGNS).map(k => $('d-' + k));
const VIEWS = Object.fromEntries(ROOMS.map(r => [r.id, { pos: r.pos, look: r.look }]));
function markDesign(id) {
  designButtons.forEach(b => b.setAttribute('aria-current', b.id === 'd-' + id));
  const d = DESIGNS[id]; for (const r of ROOMS) { if (d[r.id]) r.note = d[r.id]; Object.assign(r, VIEWS[r.id], d.views?.[r.id]); }
  if (state.mode === 'card' && visited) nameCard(visited.r);
}
async function chooseDesign(id) {
  if (busy || id === state.design) return; busy = true; const d = DESIGNS[id]; markDesign(id);
  try {
    if (!d.parts || !d.fixed) {
      const files = FILES.filter(f => (d.dir ? f.name.startsWith(d.dir) : !f.name.includes('/')) && !f.name.includes('empty')), sum = files.reduce((s, f) => s + f.size, 0), from = got;
      const tell = setInterval(() => say(`Setting up ${d.name}, ${Math.min(99, Math.round((got - from) / sum * 100))}%`), 120);
      try { await (d.gltf || d.parts ? fetchMaps(d) : fetchDesign(id)); } finally { clearInterval(tell); }
    }
    await showDesign(id); sizeUp(); say(''); settled(); if (outside() && !fly) await thumbnails(); draw();
  } catch (e) { console.error(e); markDesign(state.design); say('That design could not load. Try again.'); setTimeout(() => say(''), 4000); }
  busy = false; wake();
}
for (const k in DESIGNS) $('d-' + k).onclick = () => { openPanel(null); chooseDesign(k); };
function about(on) { $('info').hidden = !on; openPanel(null); (on ? $('close') : $('morebtn')).focus(); }
$('about').onclick = () => about($('info').hidden); $('close').onclick = () => about(false);
$('help').textContent = (touch ? 'Tap a room, or pick one under Rooms, then drag to look around. While walking, tap the floor to go there or use the round pad. Pinch to zoom the plan.' : 'Click a room, or pick one under Rooms, then drag to look around. While walking, click the floor to go there, or use the W A S D and arrow keys. Scroll to zoom the plan.');
const measure = on => { state.tape = on; openPanel(null); clearTape(); wake(); };
$('tape').onclick = () => measure(true); $('tapeend').onclick = () => measure(false);
$('movie').onclick = () => { state.movie = !state.movie; playMovie(); wake(); };
$('mapbtn').onclick = () => { const on = $('map').hidden; $('map').hidden = !on; $('mapbtn').setAttribute('aria-pressed', on); };
function makeMap() {
  $('map').innerHTML = `<svg viewBox="-.1 -.1 9.2 10.5" role="img" aria-label="Floor plan with your position">` + ROOMS.map(r => { const [a, b, c, d] = r.box, p = at(a, b), q = at(c, d); return `<rect data-r="${r.id}" x="${p.x}" y="${10.3 + p.z}" width="${q.x - p.x}" height="${q.z - p.z}" fill="#5a4638"/>`; }).join('')
    + COL.filter(c => c[4] === 'wall').map(c => `<rect x="${c[0]}" y="${10.3 - c[3]}" width="${c[2] - c[0]}" height="${c[3] - c[1]}" fill="#f3e9dc"/>`).join('') + `<g id="you"><path d="M0 0L-.55 -1.1L.55 -1.1Z" fill="#f3e9dc" opacity=".55"/><circle r=".26" fill="#eab679" stroke="#241a16" stroke-width=".08"/></g></svg>`;
  for (const r of document.querySelectorAll('[data-r]')) r.onclick = () => visit(ROOMS.find(q => q.id === r.dataset.r));
}
let shown = '';
function whereAmI() {
  if (outside()) { if (shown !== 'out') { shown = 'out'; $('where').textContent = 'Type A, ' + DESIGNS[state.design].name; for (const q of ROOMS) $('go-' + q.id).removeAttribute('aria-current'); } return ''; }
  const real = roomAt(me), r = visited && Math.hypot(me.x - visited.p.x, me.z - visited.p.z) < .5 ? visited.r : real, id = r?.id || '';
  $('you').setAttribute('transform', `translate(${me.x.toFixed(3)} ${(10.3 + me.z).toFixed(3)}) rotate(${(-yaw * 57.2958).toFixed(1)})`);
  if (state.mode === 'card') { const d = (Math.round(-yaw * 57.2958) % 360 + 360) % 360; $('deg').textContent = d + '°'; $('cone').setAttribute('transform', `rotate(${d})`); }
  if (id !== shown && r) { shown = id; $('where').textContent = DESIGNS[state.design].name + ', ' + r.name; for (const q of ROOMS) $('go-' + q.id).setAttribute('aria-current', q.id === id); }
  return real?.id || '';
}
const spots = { living: [510, 600], dining: [630, 995], kitchen: [640, 1330], hall: [900, 772], bed2: [900, 420], master: [1270, 505], bath1: [1215, 1050], bath2: [945, 1010], balcony: [424, 262], entry: [395, 1345] };
function placeDots() {
  if (state.mode !== 'plan') return; const v = new THREE.Vector3();
  for (const r of ROOMS) { v.copy(at(...spots[r.id], .9)).project(camera); const b = $('dot-' + r.id), y = (1 - v.y) / 2 * innerHeight; b.style.transform = `translate(${((v.x + 1) / 2 * innerWidth).toFixed(1)}px,${y.toFixed(1)}px)`; b.classList.toggle('low', y < 260); }
}
async function thumbnails() {
  const keep = { ...view }, stay = [me.clone(), yaw, pitch, camera.position.clone(), camera.quaternion.clone()]; Object.assign(view, { w: 304, h: 200 }); const pr = ratio, mode = state.mode; state.mode = 'walk'; ratio = 1; dress(); sizeUp();
  for (const r of ROOMS) { place(r); camera.position.copy(me); camera.quaternion.copy(quatOf(yaw, pitch)); draw(); const url = canvas.toDataURL('image/jpeg', .84); for (const i of document.querySelectorAll(`[data-t="${r.id}"]`)) i.src = url; }
  me.copy(stay[0]); [yaw, pitch] = stay.slice(1, 3); camera.position.copy(stay[3]); camera.quaternion.copy(stay[4]); visited = null; shown = ''; state.mode = mode; ratio = pr; Object.assign(view, keep); dress(); sizeUp();
}

/* ---------- frame loop ---------- */
let last = 0, idle = 0, slow = 0, running = false;
function wake() { idle = 0; if (!running) { running = true; last = performance.now(); requestAnimationFrame(frame); } }
function resize() { layout(); if (outside() && !fly) { camera.position.copy(outPose(state.mode)); orbit.target.copy(TARGET[state.mode]); orbit.update(); } }
const ease = t => t * t * (3 - 2 * t);
function step(dt) {
  { const [x, y] = shiftGoal(), k = calm || !outside() ? 1 : 1 - Math.exp(-dt * 3); shift.x += (x - shift.x) * k; shift.y += (y - shift.y) * k; if (outside()) applyShift(); }
  if (fly) {
    fly.t = calm ? 1 : Math.min(1, fly.t + dt / fly.d); const k = ease(fly.t); camera.position.lerpVectors(fly.p0, fly.p1, k); camera.quaternion.slerpQuaternions(fly.q0, fly.q1, k);
    if (fly.t >= 1) { const f = fly; fly = null; f.done(); } return true;
  }
  if (outside()) return orbit.update();
  let active = false; const f = (keys.f || 0) - (keys.b || 0) - stick.y, s = (keys.r || 0) - (keys.l || 0) + stick.x, turn = (keys.tl || 0) - (keys.tr || 0);
  if (turn) { yaw += turn * 1.7 * dt; active = true; }
  if (path.length) {
    const t = path[0], d = Math.hypot(t.x - me.x, t.z - me.z), v = Math.min(2.1, .7 + d * 2.2), go = Math.min(d, v * dt);
    if (d > 1e-4) { me.x += (t.x - me.x) / d * go; me.z += (t.z - me.z) / d * go; }
    let ty = path.length === 1 && endLook ? endLook[0] : Math.atan2(me.x - t.x, me.z - t.z); const far = endLook || path.length > 1 || d > 1;
    if (far && (endLook || path.length > 1)) { yaw += short(ty - yaw) * Math.min(1, dt * 3.2); pitch += ((endLook && path.length === 1 ? endLook[1] : -.05) - pitch) * Math.min(1, dt * 2.5); }
    if (d - go < .02) path.shift(); active = true;
  } else if (endLook) { const e = short(endLook[0] - yaw); yaw += e * Math.min(1, dt * 4); pitch += (endLook[1] - pitch) * Math.min(1, dt * 4); if (Math.abs(e) < .004) endLook = null; active = true; }
  const want = new THREE.Vector3(Math.cos(yaw) * s - Math.sin(yaw) * f, 0, -Math.sin(yaw) * s - Math.cos(yaw) * f); if (want.length() > 1) want.normalize();
  vel.lerp(want.multiplyScalar(1.9), 1 - Math.exp(-dt * 9));
  if (vel.lengthSq() > 1e-5) { const nx = me.x + vel.x * dt, nz = me.z + vel.z * dt; if (free(nx, me.z)) me.x = nx; if (free(me.x, nz)) me.z = nz; active = true; }
  camera.position.copy(me); camera.quaternion.copy(quatOf(yaw, pitch)); return active;
}
const frustum = new THREE.Frustum(), pv = new THREE.Matrix4();
function draw() {
  camera.updateMatrixWorld();
  const id = whereAmI(); placeDots(); pv.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); frustum.setFromProjectionMatrix(pv);
  planarOff(); const used = [];
  if (!outside() && !fly) {
    const hide = [...parts.tileFloor]; const inWet = id === 'bath1' || id === 'bath2';
    if (!inWet && id !== 'balcony') { for (const m of hide) m.visible = false; if (floorMirror.render(camera)) used.push(floorMirror); for (const m of hide) m.visible = true; }
    for (const k in mirrors) { const m = parts.mirror[k]; if (!m || !m.visible || !(id === k || (k === 'master' && id === 'hall') || (k === 'bath1' && id === 'master') || (k === 'main' && ['living', 'dining', 'kitchen', 'entry', 'hall'].includes(id)))) continue; if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere(); if (!frustum.intersectsObject(m)) continue; m.visible = false; if (mirrors[k].render(camera)) used.push(mirrors[k]); m.visible = true; }
  }
  for (const p of used) p.uniforms.uPlanarOn.value = 1;
  renderer.render(scene, camera);
}
function frame(t) {
  const raw = (t - last) / 1000, dt = Math.min(.05, Math.max(.001, raw)); last = t;
  const active = step(dt); draw(); idle = active || ptr.size ? 0 : idle + 1;
  if (active && raw < .5) { slow = raw > .034 ? slow + 1 : Math.max(0, slow - 1); if (slow > 25 && ratio > .8) { ratio = Math.max(.8, ratio * .8); slow = 0; sizeUp(); } }
  if (idle < 40) requestAnimationFrame(frame); else { running = false; if (ratio < maxRatio) { const r = ratio; ratio = maxRatio; renderer.setPixelRatio(ratio); renderer.setSize(view.w, view.h, false); draw(); ratio = r; } }
}

try {
  await build(); makeGrid(); makeMap(); applyLight(); furnish(); captureProbes(2); markDesign('a'); await thumbnails();
  const p1 = outPose('over'); camera.position.copy(p1); orbit.target.copy(TARGET.over); orbit.update(); orbit.addEventListener('change', wake); addEventListener('resize', resize); layout(); draw();
  if (!calm) { const q1 = camera.quaternion.clone(), p0 = p1.clone().sub(TARGET.over).applyAxisAngle(new THREE.Vector3(0, 1, 0), -.7).multiplyScalar(1.45).add(TARGET.over), q0 = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(p0, TARGET.over, new THREE.Vector3(0, 1, 0))); orbit.enabled = false; camera.position.copy(p0); fly = { t: 0, d: 2.8, p0, q0, p1, q1, done() { orbit.enabled = true; orbit.update(); } }; wake(); }
  progress(100); $('load').classList.add('done'); window.opened = true; if (/again=/.test(location.search)) history.replaceState(null, '', location.pathname);
  window.home = { state, renderer, scene, camera, draw, pose(p, l) { if (state.mode !== 'walk') enterWalk(ROOMS[0]); path = []; me.copy(at(...p)); [yaw, pitch] = angles(me, at(...l)); step(.001); draw(); } };
} catch (e) { console.error(e); window.stuck(); }

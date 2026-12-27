import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { prune, quantize, reorder, weld } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';

const [input, output] = process.argv.slice(2);
if (!input || !output) {
  throw new Error('Usage: node scripts/optimize-model.ts <input.glb> <output.glb>');
}

await MeshoptEncoder.ready;
const files = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const model = await files.read(input);
await model.transform(
  weld(),
  quantize({
    quantizePosition: 16,
    quantizationVolume: 'scene',
    quantizeNormal: 8,
    quantizeTexcoord: 14,
    pattern: /^(POSITION|NORMAL)$/,
  }),
  prune({ keepAttributes: true }),
  reorder({ encoder: MeshoptEncoder, target: 'size' }),
);
model.createExtension(EXTMeshoptCompression).setRequired(true);
await files.write(output, model);

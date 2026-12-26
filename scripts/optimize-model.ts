import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { prune, quantize, weld } from '@gltf-transform/functions';

const [input, output] = process.argv.slice(2);
if (!input || !output) {
  throw new Error('Usage: node scripts/optimize-model.ts <input.glb> <output.glb>');
}

const files = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const model = await files.read(input);
await model.transform(
  weld(),
  quantize({
    quantizePosition: 14,
    quantizeNormal: 8,
    quantizeTexcoord: 14,
    pattern: /^(POSITION|NORMAL)$/,
  }),
  prune({ keepAttributes: true }),
);
await files.write(output, model);

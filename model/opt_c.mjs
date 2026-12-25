import {NodeIO} from '@gltf-transform/core';import {weld,quantize,dedup,prune} from '@gltf-transform/functions';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);const d=await io.read('../dc/raw.glb');
await d.transform(weld(),quantize({quantizePosition:14,quantizeNormal:8,quantizeTexcoord:14,pattern:/^(POSITION|NORMAL)$/}),prune({keepAttributes:true}));await io.write('../dc/site/home.glb',d);

import {env, pipeline} from '@huggingface/transformers';
import {fileURLToPath} from 'node:url';
import {resolve} from 'node:path';
env.allowRemoteModels = false;
env.useFSCache = false;
env.localModelPath = fileURLToPath(new URL('./models/', import.meta.url));
const classify = await pipeline('zero-shot-image-classification','Xenova/clip-vit-base-patch32',{dtype:'q8',device:'cpu'});
const labels=['a kitten in a gift box','two snowmen','a Christmas tree','an empty room'];
for (const [candidate, path] of process.argv.slice(2).entries()) {
  const scores = await classify(resolve(path),labels);
  console.log(JSON.stringify({candidate,scores}));
}
await classify.dispose();

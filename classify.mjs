// Local zero-shot image classification for preview frames.
// Images stay in the sandbox; only this JSON (labels and scores) is meant to
// leave it. Never writes files and never opens the network.
import {env, pipeline} from '@huggingface/transformers';
import {fileURLToPath} from 'node:url';
import {basename, resolve} from 'node:path';
import {readFileSync} from 'node:fs';

env.allowRemoteModels = false;
env.useFSCache = false;
env.localModelPath = fileURLToPath(new URL('./models/', import.meta.url));

const MODEL = 'Xenova/clip-vit-base-patch32';
const DEFAULT_LABELS = [
  'a kitten in a gift box',
  'two snowmen',
  'a Christmas tree',
  'an empty room',
];
const DEFAULT_CLEAR_SCORE = 0.8;
const DEFAULT_CLEAR_MARGIN = 0.3;

function parseArgs(argv) {
  const opts = {labels: DEFAULT_LABELS, clearScore: DEFAULT_CLEAR_SCORE,
                clearMargin: DEFAULT_CLEAR_MARGIN, files: []};
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--labels') {
      const value = argv[++i];
      if (value === undefined) throw new Error('--labels needs a value');
      opts.labels = value.endsWith('.json')
        ? JSON.parse(readFileSync(value, 'utf8'))
        : value.split(',').map(s => s.trim()).filter(Boolean);
    } else if (arg === '--clear-score') {
      opts.clearScore = Number(argv[++i]);
    } else if (arg === '--clear-margin') {
      opts.clearMargin = Number(argv[++i]);
    } else if (arg.startsWith('--')) {
      throw new Error(`unknown option ${arg}`);
    } else {
      opts.files.push(arg);
    }
  }
  if (!opts.files.length) throw new Error('give at least one image path');
  if (opts.labels.length < 2) throw new Error('give at least two labels');
  return opts;
}

const opts = parseArgs(process.argv.slice(2));
const classify = await pipeline('zero-shot-image-classification', MODEL,
                                {dtype: 'q8', device: 'cpu'});

try {
  for (const [candidate, path] of opts.files.entries()) {
    const scores = await classify(resolve(path), opts.labels);
    const top = scores[0];
    const margin = top.score - (scores[1]?.score ?? 0);
    console.log(JSON.stringify({
      candidate,
      path: basename(path),
      label: top.label,
      score: Number(top.score.toFixed(4)),
      margin: Number(margin.toFixed(4)),
      confidence: top.score >= opts.clearScore && margin >= opts.clearMargin
        ? 'clear' : 'uncertain',
      labels: opts.labels,
      scores: scores.map(s => ({label: s.label, score: Number(s.score.toFixed(4))})),
      model: {name: MODEL, dtype: 'q8', device: 'cpu'},
    }));
  }
} finally {
  await classify.dispose();
}

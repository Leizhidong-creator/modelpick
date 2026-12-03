import test from 'node:test';
import assert from 'node:assert/strict';
import { catalogDiff } from '../../src/commands/update.js';

const model = (slug, input, output = 1) => ({ slug, name: slug.toUpperCase(), provider: { name: 'P' }, pricing: { unit: 'mtok', input, output } });
const media = (slug, amount) => ({ slug, name: slug, provider: { name: 'P' }, pricing: { unit: 'image', variants: [{ label: 'a', amount, default: true }] } });

test('catalogDiff reports added, removed, and re-priced models', () => {
  const before = { models: [model('a', 1), model('b', 2), media('img', 0.04)] };
  const after = { models: [model('a', 1), model('b', 3), model('c', 5), media('img', 0.05)] };
  const diff = catalogDiff(before, after);
  assert.deepEqual(diff.added.map((m) => m.slug), ['c']);
  assert.deepEqual(diff.removed, []);
  assert.deepEqual(diff.priceChanges.map((m) => m.slug).sort(), ['b', 'img']);
});

test('catalogDiff is empty for identical snapshots', () => {
  const snap = { models: [model('a', 1)] };
  const diff = catalogDiff(snap, snap);
  assert.equal(diff.added.length + diff.removed.length + diff.priceChanges.length, 0);
});

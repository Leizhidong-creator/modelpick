import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dirname, '..', '..');
const mp4 = path.join(ROOT, 'assets', 'modelpick-intro.mp4');
const siteMp4 = path.join(ROOT, 'docs', 'assets', 'modelpick-intro.mp4');

/** Browsers need the moov atom before mdat, or playback stalls until the whole file lands. */
function faststart(file) {
  const head = fs.readFileSync(file).subarray(0, 400_000);
  const moov = head.indexOf('moov');
  const mdat = head.indexOf('mdat');
  return moov !== -1 && (mdat === -1 || moov < mdat);
}

test('the intro film is progressive-download ready', () => {
  assert.ok(fs.existsSync(mp4), 'assets/modelpick-intro.mp4 missing');
  assert.ok(faststart(mp4), 'moov atom must precede mdat (re-encode with -movflags +faststart)');
});

test('the site serves the same cut as the repository root', () => {
  assert.ok(fs.existsSync(siteMp4), 'docs/assets/modelpick-intro.mp4 missing');
  assert.equal(fs.statSync(siteMp4).size, fs.statSync(mp4).size, 'docs/ copy has drifted from assets/');
});

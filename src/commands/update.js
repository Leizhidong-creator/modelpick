import fs from 'node:fs';
import { validateCatalog, loadCatalog } from '../core/catalog.js';
import { paths, writeJsonAtomic } from '../core/config.js';
import { ModelPickError } from '../core/errors.js';

const REMOTE_URL = 'https://raw.githubusercontent.com/Leizhidong-creator/modelpick/main/catalog/models.json';

async function fetchCatalog(url) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 20000);
  try {
    const response = await fetch(url, {
      signal: controller.signal,
      headers: { accept: 'application/json', 'user-agent': 'modelpick' }
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return await response.json();
  } finally {
    clearTimeout(timer);
  }
}

export async function runUpdate(ctx) {
  const file = ctx.options.file;
  let next;
  try {
    if (file) {
      next = JSON.parse(fs.readFileSync(file, 'utf8'));
    } else {
      if (ctx.flags.offline) {
        throw new ModelPickError('--offline means there is nothing to fetch.', {
          code: 'ERR_OFFLINE',
          hint: 'Pass --file <path> to import a local snapshot.'
        });
      }
      next = await fetchCatalog(ctx.options.url ?? REMOTE_URL);
    }
  } catch (error) {
    throw new ModelPickError(`Could not fetch a catalog update: ${error.message}`, {
      code: 'ERR_UPDATE_FAILED',
      hint: `Import a local snapshot instead: modelpick update --file <path>`
    });
  }

  try {
    validateCatalog(next);
  } catch (error) {
    throw new ModelPickError(`Remote catalog failed validation: ${error.message}`, {
      code: 'ERR_UPDATE_INVALID',
      hint: 'The snapshot was not written. Nothing changed.'
    });
  }

  const current = loadCatalog();
  const newer = String(next.catalogVersion ?? '') > String(current.catalogVersion ?? '');
  // A version number tells you something moved. This tells you what moved.
  const diff = catalogDiff(current, next);
  const summary = {
    schemaVersion: '1.0',
    kind: 'update',
    from: current.catalogVersion,
    to: next.catalogVersion,
    models: next.models.length,
    newer,
    added: diff.added,
    removed: diff.removed,
    priceChanges: diff.priceChanges,
    path: paths().cache,
    check: Boolean(ctx.flags.check)
  };

  if (!ctx.flags.check) {
    if (!newer) {
      summary.written = false;
      summary.message = 'Already current; cache not rewritten.';
    } else {
      writeJsonAtomic(paths().cache, next);
      summary.written = true;
      summary.message = 'Updated local cache. The bundled snapshot is untouched.';
    }
  }

  if (ctx.json) {
    console.log(JSON.stringify(summary, null, 2));
    return;
  }

  const s = ctx.style;
  console.log(`\n  ${s.bold('Catalog update')}`);
  console.log(`  ${s.dim('installed')} ${current.catalogVersion}  ${s.dim('available')} ${next.catalogVersion} ${s.dim(`(${next.models.length} models)`)}`);
  printDiff(s, diff);
  if (ctx.flags.check) {
    console.log(`  ${newer ? s.yellow('An update is available.') : s.green('You are current.')}\n`);
    return;
  }
  if (!newer) {
    console.log(`  ${s.green('Already current.')}\n`);
    return;
  }
  console.log(`  ${s.green('Updated.')} ${summary.message}`);
  console.log(`  ${s.dim(summary.path)}\n`);
}

function priceKey(model) {
  const p = model.pricing ?? {};
  if (p.unit === 'mtok') return { input: p.input ?? null, output: p.output ?? null };
  const fallback = p.variants?.find((v) => v.default)?.amount ?? p.variants?.[0]?.amount ?? null;
  return { amount: p.amount ?? fallback };
}

/** Added, removed, and re-priced models between two catalog snapshots. */
export function catalogDiff(current, next) {
  const before = new Map((current.models ?? []).map((m) => [m.slug, m]));
  const after = new Map((next.models ?? []).map((m) => [m.slug, m]));
  const added = [...after.keys()].filter((slug) => !before.has(slug)).map((slug) => ({ slug, name: after.get(slug).name, provider: after.get(slug).provider?.name ?? null }));
  const removed = [...before.keys()].filter((slug) => !after.has(slug)).map((slug) => ({ slug, name: before.get(slug).name }));
  const priceChanges = [];
  for (const [slug, model] of after) {
    const old = before.get(slug);
    if (!old) continue;
    const a = priceKey(old);
    const b = priceKey(model);
    const changed = Object.keys({ ...a, ...b }).filter((key) => a[key] !== b[key]);
    if (changed.length) priceChanges.push({ slug, name: model.name, from: a, to: b });
  }
  return { added, removed, priceChanges };
}

function printDiff(s, diff) {
  if (!diff.added.length && !diff.removed.length && !diff.priceChanges.length) return;
  for (const item of diff.added) console.log(`  ${s.green('+')} ${item.name} ${s.dim(item.provider ? `· ${item.provider}` : '')}`);
  for (const item of diff.removed) console.log(`  ${s.red('−')} ${item.name}`);
  for (const item of diff.priceChanges) {
    const fmt = (p) => Object.entries(p).map(([k, v]) => `${k} ${v ?? '—'}`).join(' / ');
    console.log(`  ${s.yellow('~')} ${item.name} ${s.dim(`${fmt(item.from)} → ${fmt(item.to)}`)}`);
  }
}

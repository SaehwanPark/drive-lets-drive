import { session } from '../cars/browser';
import { join } from 'node:path';
import { readFileSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { fleet, carName } from '../../../src/shared/fleet';
import { modelFor } from '../../../src/shared/vehicle-media';
import assert from 'node:assert/strict';
const root = process.argv[2]!;
const read = (name: string) => JSON.parse(readFileSync(join(root, name + '.json'), 'utf8'));
const sha = (f: string) => createHash('sha256').update(readFileSync(f)).digest('hex');
const bank = read('bank') as { id: string; actual: string; path: string; sha256: string }[];
const rows: unknown[] = [];
await session('paddock', async (open) => {
  const p = await open();
  const models = fleet.map((id) => [id, carName(id)] as const);
  const replies = await p.evaluate(
    async ({ models, ui, dom }) => {
      const { render, h } = await import(dom);
      const { Showroom } = await import(ui);
      document.body.style.cssText =
        'margin:0;background:#19344a;color:white;font:700 18px system-ui';
      const list = document.createElement('section');
      list.style.cssText =
        'display:grid;grid-template-columns:repeat(3,1fr);height:900px;text-align:center;align-items:center';
      document.body.replaceChildren(list);
      for (const [model, title] of models) {
        const cell = document.createElement('div');
        list.append(cell);
        render(h(Showroom, { model }), cell);
        cell.append(title);
      }
      const result = [];
      for (const el of Array.from(list.querySelectorAll<HTMLElement>('.ct-showroom'))) {
        el.style.cssText += ';margin:auto;position:static;width:274px';
        const s = getComputedStyle(el),
          url = s.backgroundImage.slice(5, -2);
        const image = new Image();
        image.src = url;
        await image.decode();
        result.push({
          id: el.dataset.car,
          label: el.getAttribute('aria-label'),
          sheet: url.split('/').at(-1)!.split('.')[0]!,
          pos: parseFloat(s.backgroundPositionY),
        });
      }
      return result;
    },
    { models, ui: '/src/hud/CircuitCar.tsx', dom: '/node_modules/preact/dist/preact.module.js' },
  );
  assert.equal(replies.length, models.length);
  for (const [i, cell] of replies.entries()) {
    const id = fleet[i]!;
    const sheet = read(cell.sheet);
    const slot = Math.round(((sheet.rows.length - 1) * cell.pos) / 100);
    const art = sheet.rows[slot];
    assert.equal(cell.label, carName(id));
    assert.equal(cell.id, id);
    assert.equal(art.id, id);
    assert.equal(art.sha256, modelFor(id)!.shell.sha256);
    const audio = bank.find((x) => x.id === id)!;
    assert.equal(audio.actual, id);
    assert.equal(audio.path, 'public/av/ignition/' + id + '.ogg');
    assert.equal(sha(audio.path), audio.sha256);
    rows.push({ ...cell, slot, shell: art.sha256, audio });
  }
  for (const group of new Set(replies.map((x) => x.sheet)))
    assert.equal(sha('public/circuits/' + group + '.webp'), read(group).sha256);
  await p.screenshot({ path: join(root, 'whole/roster.jpg'), quality: 96 });
  await p.close();
});
writeFileSync(join(root, 'whole/roster.json'), JSON.stringify(rows) + '\n');
console.log('Menu row, public identity, shell, sound and departure', rows.length);

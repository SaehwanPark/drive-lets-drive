import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { it, expect } from 'vitest';
import { parseTrack, reverseRoute } from '../src/shared/circuit/track';
import {
  cutFirst,
  cutLast,
  cutSegment,
  cutMirror,
  hasCut,
  valleyBend,
  escarpmentSide,
} from '../src/shared/haruna-section';
import { mirrorSites } from '../src/renderer/haruna-roadside';
import { buried } from '../src/renderer/haruna-spur';
import { transform } from '../src/renderer/haruna-bank';
import { edge } from '../src/shared/circuit/ribbon';
import { bendLengths } from '../src/renderer/haruna-paving';
import { bend, roadside, grove, coppice, wayside } from '../src/shared/haruna-media.json';

const down = parseTrack(JSON.parse(readFileSync('public/circuits/haruna.json', 'utf8')), 'haruna');
const up = reverseRoute(down);
it('joins each existing rail at the same survey station in either direction', () => {
  expect([down, up].every(hasCut)).toBe(true);
  expect(hasCut({ ...down, points: down.points.slice(1) })).toBe(false);
  expect(hasCut({ ...down, version: down.version + 1 })).toBe(false);
  let total = 0;
  for (let i = 0; i < down.points.length - 1; i++) {
    const j = down.points.length - 2 - i;
    if (cutSegment(down, i) !== cutSegment(up, j)) throw Error('reverse seam ' + i);
    if (!cutSegment(down, i)) continue;
    total++;
    for (const d of [-1, 1]) {
      const forward = transform(down, i, d),
        back = transform(up, j, -d);
      for (const y of [0, 1.18]) {
        const a = forward(0, y, 0),
          b = back(0, y, 3);
        if (a.some((v, k) => Math.abs(v - b[k]!) > 1e-6)) throw Error('rail ' + i);
      }
    }
  }
  expect(total).toBe(180);
  expect(mirrorSites(down)).toContainEqual({ index: cutMirror, side: 1 });
});
it('keeps all running surfaces and shoulders clear of the eastern valley cut', () => {
  for (const p of down.points)
    for (const d of [-4, 0, 4]) {
      const r = edge(p, d);
      if (buried(p.x + r * p.rx, p.z + r * p.rz, p.y) !== p.y)
        throw Error('road was excavated ' + p.s);
    }
  expect(escarpmentSide(1909)).toBe(1);
  expect(escarpmentSide(2021)).toBe(-1);
  expect(escarpmentSide(cutMirror)).toBe(0);
  expect(valleyBend(cutMirror)).toBe(true);
  expect(valleyBend(1940)).toBe(false);
});
it('keeps wear, paint and the glass on their downhill stations when reversed', () => {
  const a = bendLengths(down),
    b = bendLengths(up);
  expect(a.sign).toBe(1);
  expect(b.sign).toBe(-1);
  expect(a.span).toBeCloseTo(538.053, 3);
  expect(a.span).toBeCloseTo(b.span, 8);
  expect(a.mirror).toBeCloseTo(b.mirror, 8);
  for (const i of [cutFirst, 1964, cutMirror, 1983, 1998, cutLast]) {
    const s = down.points[i]!.s;
    const u = up.points[down.points.length - 1 - i]!.s;
    expect((s - a.first) * a.sign).toBeCloseTo((u - b.first) * b.sign, 8);
  }
});
it('registers the GT-32 trees, shared roadside and both fallback kits together', () => {
  for (const asset of [roadside, coppice, grove, bend, wayside]) {
    const bytes = readFileSync('public/' + asset.path);
    expect(bytes.length).toBe(asset.bytes);
    expect(createHash('sha256').update(bytes).digest('hex')).toBe(asset.sha256);
  }
});

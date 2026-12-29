import { expect, it } from 'vitest';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as city } from '../src/data/philly-city';
import { marketBridge, bridgeNames } from '../src/renderer/market-bridge';

const bridge = marketBridge(graph, city);
const spans = bridge.fittings.jobs.get('Balusters')!;
const deck = city.street!.borders.props;
const shown = bridge.substitute(deck);

it('covers each Market Street solid exactly, with the broken-post gaps clear', () => {
  expect(bridge.rails).toHaveLength(8);
  const covered = new Set<(typeof spans)[number]>();
  for (const r of bridge.rails) {
    const strips = spans.filter(
      ({ center: [x, , z] }) =>
        Math.abs(z - r.centerZ) < 0.001 && Math.abs(x - r.centerX) < r.halfLengthZ,
    );
    let end = r.centerX - r.halfLengthZ;
    for (const bay of strips) {
      const [x, y] = bay.center;
      const [w, h, d] = bay.size;
      expect(x - w * 1.875).toBeCloseTo(end, 6);
      expect(y).toBe(0);
      expect(h * 1.08).toBeCloseTo(r.heightM, 6);
      expect(d * 0.225).toBeCloseTo(r.halfWidthX, 6);
      end = x + w * 1.875;
      covered.add(bay);
    }
    expect(end).toBeCloseTo(r.centerX + r.halfLengthZ, 6);
  }
  expect(covered.size).toBe(spans.length);
  const kept = new Set(shown);
  const replaced = deck.filter((p) => !kept.has(p));
  expect(replaced.filter((t) => t.size[0] === 0.45)).toHaveLength(16);
  expect(replaced.every((t) => t.color === 0xffc34f || t.size[0] === 0.45)).toBe(true);
});

it('keeps the new lamp feet on coping and the navigation lights on the two river walls', () => {
  for (const name of bridgeNames) expect(bridge.fittings.jobs.get(name)?.length).toBeGreaterThan(0);
  for (const {
    center: [x, y, z],
  } of bridge.fittings.jobs.get('Standard')!) {
    expect(
      bridge.rails.some(
        (r) => Math.abs(r.centerX - x) < r.halfLengthZ - 0.22 && r.centerZ === z && r.heightM === y,
      ),
    ).toBe(true);
  }
  expect(bridge.quay).toHaveLength(2);
  for (const q of bridge.quay) {
    const lights = bridge.fittings.jobs.get('Opal')!.filter((t) => t.center[2] === q.centerZ);
    expect(lights).toHaveLength(3);
    expect(
      lights.every(
        (t) => t.center[1] === q.heightM && Math.abs(t.center[0] - q.centerX) < q.halfLengthZ,
      ),
    ).toBe(true);
  }
});

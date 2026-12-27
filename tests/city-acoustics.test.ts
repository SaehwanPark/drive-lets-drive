import { it, expect } from 'vitest';
import { StreetPosition } from '../src/audio/city-acoustics';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as layout } from '../src/data/philly-city';

it('places returns at the nearest wall faces and gates the relay during pole recovery', () => {
  const mast = layout.street!.signals.find((s) => s.id === 'signal_ns_4_2_0_r')!;
  const x = mast.centerX,
    z = mast.centerZ + 5;
  const space = {
    graph: {
      ...graph,
      buildings: [-1, 1].map((k) => ({
        ...graph.buildings[0]!,
        centerX: x + k * 16,
        centerZ: z,
        halfWidthX: 6,
        halfLengthZ: 8,
        heightM: 24,
        yawRad: 0,
      })),
    },
    masts: [mast],
  };
  const p = new StreetPosition();
  const sample = (tick: number, fallen = false) =>
    p.follow(space, {
      position: { x, y: 0, z },
      rotation: { x: 0, y: 0, z: 0, w: 1 },
      linearVelocity: { x: 0, y: 0, z: 0 },
      simTimeSec: tick / 120,
      poles: {
        fallen: fallen ? [{ id: mast.id, at: 68, dirX: 1, dirZ: 0 }] : [],
        revision: 1,
        hitAt: 68,
        impulse: 1,
      },
    });
  sample(8202);
  expect([...p.range]).toEqual([10, 10]);
  expect([...p.side]).toEqual([-1, 1]);
  sample(8208, true);
  expect(p.click).toBe(0);
  sample(8214);
  expect(p.mast).toBe('');
  p.reset();
  sample(8208);
  expect(p.click).toBe(0);
  sample(8202);
  sample(8208);
  expect(p.mast).toBe(mast.id);
});

it('matches both acoustic portals to opposing quay walls and leaves the diagonal approach open', () => {
  const { spans, rivers } = layout.street!;
  const walls = rivers[0]!.walls;
  const p = new StreetPosition();
  const read = (x: number, z: number) => {
    p.follow(
      { graph, spans, masts: [] },
      {
        position: { x, y: 1, z },
        simTimeSec: 1,
        linearVelocity: { x: 10, y: 0, z: 0 },
        rotation: { x: 0, y: -Math.SQRT1_2, z: 0, w: Math.SQRT1_2 },
      },
    );
    return p.deck;
  };
  expect(spans).toHaveLength(2);
  expect(read(-743.9, -406.8)).toBe(0);
  for (const deck of spans) {
    const { west, east, z, half } = deck;
    for (const s of [-1, 1]) {
      const wall = walls.find(
        (w) =>
          Math.abs(w.centerZ - z - s * half) < 0.01 &&
          w.centerX - w.halfLengthZ <= west &&
          w.centerX + w.halfLengthZ >= east,
      );
      expect(wall?.fixture).toBe('quay');
    }
    expect(read(west, z)).toBeCloseTo(0.5);
    expect(read(west + deck.pitch, z)).toBe(1);
    expect(p.rib).toBeCloseTo(1);
    expect(read(east + 2, z)).toBe(0);
  }
});

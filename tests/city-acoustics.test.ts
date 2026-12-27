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

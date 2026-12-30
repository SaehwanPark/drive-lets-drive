import { expect, it } from 'vitest';
import { PHILLY_WORLD_LAYOUT } from '../src/data/philly-city';
import { railYard } from '../src/renderer/rail-yard';

it('keeps all rail steel, freight and lit windows beyond the western limit', () => {
  const edge = PHILLY_WORLD_LAYOUT.halfExtentM;
  const yard = railYard(edge);
  for (const g of [yard.structure, yard.glass, yard.lamps]) {
    g.computeBoundingBox();
    const box = g.boundingBox!;
    expect(box.max.x).toBeLessThan(-edge - 8);
    expect(box.min.y).toBeGreaterThanOrEqual(-1e-6); // Float32 transformed box vertices
    expect(box.max.y).toBeGreaterThan(100);
    if (g === yard.glass) {
      expect(box.min.x).toBeGreaterThanOrEqual(-edge - 34.5);
      expect(box.max.x).toBeLessThanOrEqual(-edge - 17);
      expect(box.min.z).toBe(-147);
      expect(box.max.z).toBe(-87.5);
      expect(box.min.y).toBeGreaterThan(8.7);
      expect(box.max.y).toBeCloseTo(8.7 + 29 * 3.45);
    }
    g.dispose();
  }
});

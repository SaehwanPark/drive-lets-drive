import { expect, it } from 'vitest';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as layout } from '../src/data/philly-city';
import { cityExposure, streetCrown } from '../src/renderer/city-exposure';
import { parkwayCrown } from '../src/renderer/parkway-crowns';
import { crown } from '../src/renderer/tree-canopy';
import { fixture } from '../src/shared/street-layout';

it('trains only the lower Parkway rows and Logan grove above the original collision stems', () => {
  const { trees, obstacles } = layout.street!;
  const trunks = obstacles.filter((o) => o.fixture === 'tree');
  const avenue = graph.edges.find((e) => e.id === 'parkway_0_0_f')!;
  const survey = cityExposure(layout);
  const selected = new Map<string, number>();
  const floor = (form: Parameters<typeof crown>[0]) => {
    const g = crown(form, true);
    g.computeBoundingBox();
    const min = g.boundingBox!.min.y;
    g.dispose();
    return min;
  };
  for (const [i, t] of trees.entries()) {
    const site = streetCrown(t, survey);
    const trained = parkwayCrown(site, trees, survey, avenue);
    if (site === trained) continue;
    const { form, placement } = trained;
    const [x, , z] = placement.center;
    expect([x, z]).toEqual([trunks[i]!.centerX, trunks[i]!.centerZ]);
    expect({ ...placement, yaw: site.placement.yaw }).toEqual(site.placement);
    expect(Number.isFinite(placement.yaw)).toBe(true);
    if (form === 'lawn' || form === 'sheltered') {
      expect(Math.hypot(x + 320, z + 315)).toBeLessThan(29);
    } else {
      const u = x - avenue.startX,
        v = z - avenue.startZ;
      const d = u * avenue.dirX + v * avenue.dirZ;
      expect(d).toBeGreaterThan(0);
      expect(d).toBeLessThan(avenue.lengthM);
      expect(Math.abs(u * avenue.rightX + v * avenue.rightZ)).toBeCloseTo(
        avenue.roadHalfWidthM + 3.94,
      );
    }
    if (!selected.has(form)) {
      const heel = floor(form);
      expect(heel).toBeGreaterThanOrEqual(floor(site.form));
      expect(heel).toBeLessThan(fixture.treeHeight);
    }
    selected.set(form, (selected.get(form) ?? 0) + 1);
  }
  expect(selected.size).toBe(4);
  expect(selected.get('lawn')! + selected.get('sheltered')!).toBe(38);
  expect(selected.get('arching')! + selected.get('ascending')!).toBe(22);
});

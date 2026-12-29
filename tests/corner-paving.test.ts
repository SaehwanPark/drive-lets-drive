import { expect, it } from 'vitest';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as layout } from '../src/data/philly-city';
import pack from '../src/data/generated/philly-pack.json';
import { cornerPaving } from '../src/renderer/corner-paving';

it('dresses only the four Chestnut corners without altering the solid buildings', () => {
  const tagged = graph.buildings.filter((b) => b.frontage);
  expect(tagged.map((b) => b.id).sort()).toEqual([
    'b_3_4_1_1',
    'b_3_5_1_0',
    'b_4_4_0_1',
    'b_4_5_0_0',
  ]);
  expect(new Set(tagged.map((b) => b.frontage)).size).toBe(4);
  for (const b of tagged) {
    const original = pack.roadGraphDef.buildings.find((v) => v.id === b.id);
    expect(original).toBeDefined();
    expect(b).toEqual({ ...original, frontage: b.frontage });
  }
});

it('follows the existing supports on all four corners and leaves both carriageways open', () => {
  const broad = graph.edges[graph.spawnEdgeIndex]!;
  const node = graph.nodes[broad.toNodeIndex]!;
  const chestnut = graph.edges.find((e) => e.oneWay && e.toNodeIndex === node.index)!;
  const props = layout.street!.borders.props;
  const result = cornerPaving(graph, layout.curbs, props);
  const unchanged = new Set(result.props);
  const removed = props.filter((p) => !unchanged.has(p));
  const geo = result.batch.build();
  const pos = geo.getAttribute('position');
  const normals = geo.getAttribute('normal');
  const corners = new Set<string>();
  const feet = new Set<string>();
  const key = (x: number, z: number) => [x.toFixed(3), z.toFixed(3)].join('/');
  let along = Infinity,
    across = Infinity,
    underside = 1;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i) - node.x,
      z = pos.getZ(i) - node.z;
    if (pos.getY(i) === 0) feet.add(key(pos.getX(i), pos.getZ(i)));
    along = Math.min(along, Math.abs(z) - chestnut.roadHalfWidthM);
    across = Math.min(across, Math.abs(x) - broad.roadHalfWidthM);
    corners.add(Math.sign(x) + '/' + Math.sign(z));
    underside = Math.min(underside, normals.getY(i));
  }
  expect(across).toBeGreaterThan(0);
  expect(along).toBeGreaterThan(0);
  expect(corners.size).toBe(4);
  expect(underside).toBeGreaterThanOrEqual(0);
  expect(removed.length).toBeGreaterThan(0);
  for (const p of removed) {
    const c = Math.cos(p.yaw),
      s = Math.sin(p.yaw);
    for (const a of [-0.5, 0.5])
      for (const b of [-0.5, 0.5]) {
        const x = p.center[0] + a * p.size[0] * c + b * p.size[2] * s;
        const z = p.center[2] - a * p.size[0] * s + b * p.size[2] * c;
        expect(feet.has(key(x, z))).toBe(true);
      }
  }
  geo.dispose();
});

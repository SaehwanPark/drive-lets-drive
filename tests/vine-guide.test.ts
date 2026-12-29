import { expect, it } from 'vitest';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as layout } from '../src/data/philly-city';
import { guideSites } from '../src/renderer/vine-guide';

it('faces the ramp traffic and places both supports entirely on the existing solids', () => {
  const rails = layout.street!.borders.rails;
  const sites = guideSites(graph, rails);
  expect(sites.map((s) => s.first)).toEqual([true, false]);
  for (const s of sites) {
    expect(s.offset + 7.68 / 2).toBeLessThan(s.half);
    const edge = graph.edges.find((e) => e.id === (s.first ? 'ns_0_3_0_r' : 'i676_ramp_w_0_f'))!;
    expect(s.yaw).toBe(edge.yawRad);
    const turns = graph.nodes[edge.toNodeIndex]!.outgoingEdgeIndices.map((i) => graph.edges[i]!.id);
    expect(turns).toEqual(
      expect.arrayContaining(
        s.first ? ['ns_0_2_1_r', 'i676_ramp_w_0_f'] : ['ew_0_2_0_r', 'ew_0_2_1_f'],
      ),
    );
    for (const wall of [s.left, s.right]) {
      expect(wall.fixture).toBe('rail');
      expect(
        guideSites(
          graph,
          rails.filter((r) => r !== wall),
        ).some((g) => g.first === s.first),
      ).toBe(false);
    }
  }
});

import { expect, it } from 'vitest';
import { PHILLY_GRAPH as graph } from '../src/data/philly-city';
import { junctionWear, wearSpan } from '../src/renderer/junction-wear';

it('joins the Broad and Chestnut sweeps and fades out before the local map boundary', () => {
  const map = junctionWear(graph, graph.nodeById.get('n_0_210')!);
  const { data, width } = map.image;
  const index = (m: number) => Math.floor(width * (0.5 + m / wearSpan));
  const at = (x: number, z: number, channel: number) =>
    data![4 * (index(x) + index(z) * width) + channel]!;
  // Local metres. Northbound and westbound wheel paths across the stop-line gap.
  for (const z of [-12, -10.5, -6, 0, 6, 10.5, 12]) expect(at(3.208, z, 0)).toBeGreaterThan(230);
  for (const x of [-12, -6, 0, 6, 12]) expect(at(x, 2.608, 0)).toBeGreaterThan(230);
  // Half-turn sample of the northbound curb lane into westbound lane zero.
  expect(at(-4.6, 6.7, 0)).toBeGreaterThan(130);
  expect(at(7.7, 9, 2)).toBeGreaterThan(at(3.208, 9, 2));
  for (const edge of [-17.9, 17.9]) {
    expect(at(edge, 2.608, 3)).toBe(0);
    expect(at(3.208, edge, 3)).toBe(0);
  }
  map.dispose();
});

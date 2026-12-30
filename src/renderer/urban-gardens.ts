import { insideCourt } from './third-garden';
import { SeededRng, clamp01 } from '../shared/math';
import { inRoad, streets } from '../shared/street-border';
import type { RoadGraph } from '../shared/road-graph';
import type { WorldLayout } from '../shared/world-layout';
import type { cityExposure } from './city-exposure';
import type { Garden, PlantName } from './footway-beds';
import { loganPaths } from './park-walks';

export const promenade = { x: 854.7, frequency: 0.114, sway: 1.24, cycle: 0.186 };
export const furrow = { x: -883, sway: 0.94, frequency: 0.157, width: 1.88 };
export const waterLine = (z: number) => furrow.x + furrow.sway * Math.sin(z * furrow.frequency);

// Radius enclosing each XZ footprint, including the longest projecting blades.
export const clearance = {
  Coneflower: 0.43,
  Sedge: 0.55,
  Liriope: 0.45,
  MownEdge: 0.32,
  WaterStone: 0.44,
};
type Cover = keyof typeof clearance & PlantName;
type Survey = ReturnType<typeof cityExposure>;

export function urbanGardens(parts: Garden, graph: RoadGraph, layout: WorldLayout, survey: Survey) {
  const roads = streets(graph);
  const roots = layout.street?.obstacles ?? [];
  const rng = new SeededRng(29937);
  function place(name: Cover, x: number, z: number, w: number, h: number, ground = 0, shade = 1) {
    const margin = clearance[name] * w;
    if (inRoad(roads, x, z, margin + 3.65)) return;
    if (
      roots.some(
        (t) =>
          Math.hypot(x - t.centerX, z - t.centerZ) <
          margin + Math.max(t.halfWidthX, t.halfLengthZ) + 0.16,
      )
    )
      return;
    const color = shade < 0.6 ? 0xc7d3c5 : shade < 0.9 ? 0xece4c9 : 0xffffff;
    const yaw = rng.range(-Math.PI, Math.PI);
    if (x > 850 && insideCourt(z)) return;
    parts.add(name, [x, ground, z], yaw, [w, h, w], color);
  }

  // The station approach is level. Treat the strip facing the parking
  // court as a rain garden. Leave the drive aisles and pedestrian cuts open.
  for (const sign of [-1, 1]) {
    for (let d = 28; d < 185; d += rng.range(0.38, 0.67)) {
      const z = d * sign;
      if (Math.abs(d - 107) < 6.4) continue;
      const mid = waterLine(z);
      const sun = survey(mid, z, 0.2).light;
      const group = 0.54 + 0.36 * Math.sin(z * 0.209) + 0.19 * Math.cos(z * 0.51);
      const taper = clamp01(Math.min(d - 27, 185 - d, Math.abs(d - 107) - 5.2) / 5);
      if (rng.next() < 0.78)
        place(
          'WaterStone',
          mid - rng.range(0.35, 0.98),
          z,
          rng.range(0.61, 1.27),
          rng.range(0.64, 1.21),
        );
      if (rng.next() < group + 0.32) {
        const size = rng.range(0.78, 1.35) * taper;
        place(
          sun > 0.6 ? 'Sedge' : 'Liriope',
          mid + rng.range(-0.4, 0.62),
          z,
          size,
          size * 1.17,
          0,
          sun,
        );
      }
      if (group > 0.59 && rng.next() < 0.56)
        place(
          sun > 0.7 ? 'Coneflower' : 'Liriope',
          mid + 0.7 + rng.range(-0.24, 0.46),
          z,
          1.11,
          rng.range(0.74, 1.19) * taper,
          0,
          sun,
        );
      if (rng.next() < 0.41) place('MownEdge', mid + 1.68, z, 0.81, taper * 0.74);
    }

    // Group riverbank growth behind the Market bridge, preserving gaps
    // for the highway ramps. Keep the landward strip shorter and drier.
    for (const x of [-838, -799, -682, -642, -881, -897]) {
      const lawn = x < -844;
      const damp = x === -799 || x === -682;
      for (let d = lawn ? 229 : 28; d < (lawn ? 392 : 186); d += rng.range(1.31, 2.64)) {
        if (Math.abs(((d + 20.5) % 85) - 42.5) < 6.6) continue;
        const z = sign * d;
        const vigour = 0.52 + 0.37 * Math.sin(0.175 * z + x);
        if (rng.next() > vigour) continue;
        const mix = survey(x, z, 0.3).light;
        const width = rng.range(0.72, 1.33);
        for (let i = 0; i < 3; i++) {
          const pt = x + rng.range(-0.84, 0.84);
          const name = damp ? 'Sedge' : mix < 0.66 || lawn ? 'Liriope' : 'MownEdge';
          place(name, pt, z + i * 0.45, width, width * vigour, 0, mix);
        }
      }
    }
  }

  // Boathouse Row. The six launch routes have 26 m centres and 9.8 m
  // clear widths. The walk at x = -647 stays clear of the planting.
  for (let i = 0; i < 5; i++) {
    const centre = -782 + i * 26;
    for (const x of [-656.2, -640.3]) {
      const light = survey(x, centre, 0.2).light;
      const span = rng.range(3.65, 6.93);
      for (let j = 0; j < 39; j++) {
        const along = rng.range(-span, span);
        const fraction = 1 - (along / span) ** 2;
        const w = rng.range(0.66, 1.17);
        const side = rng.range(-1, 1) * fraction;
        const kind =
          light > 0.73 && side < 0.18 && rng.next() < 0.31
            ? 'Coneflower'
            : side > 0.62
              ? 'MownEdge'
              : 'Liriope';
        place(kind, x + side * 1.79, centre + along, w, w * (0.74 + fraction * 0.37), 0, light);
      }
    }
  }

  // Short shoots at the outer margin of each Logan walk, with points
  // of bare soil at the corners and no regrowth over the paving.
  const logan = layout.parkZones?.find((a) => a.id === 'park_logan');
  if (logan) {
    for (const { sx, sz, length } of loganPaths) {
      for (const side of [-1, 1]) {
        for (let d = 6.65; d < length - 1.75; d += rng.range(0.26, 0.74)) {
          const rise = 0.5 + 0.45 * Math.sin(d * 0.66 + sx * 5 + side);
          if (rng.next() > rise) continue;
          const offset = side * rng.range(1.88, 2.83);
          place(
            'MownEdge',
            logan.x + sx * d + sz * offset,
            logan.z + sz * d - sx * offset,
            0.86,
            rise * 0.68,
            0.008,
          );
        }
      }
    }
  }

  // Between the Third Street promenade and the public lawn, preserve
  // every crossing. Shoots are lowest beside the swept brick walk.
  for (let d = 7; d < 415; d += rng.range(0.63, 1.47)) {
    if (Math.abs(((d + 52.5) % 105) - 52.5) < 8) continue;
    const x = promenade.x + promenade.sway * Math.sin(promenade.frequency * d);
    const light = survey(x, d, 0.2).light;
    const run = Math.sin(d * promenade.cycle);
    if (run < 0.14) continue;
    place('MownEdge', x - 1.54, d, 1, 0.52 + run * 0.27);
    if (run > 0.45) {
      place('Liriope', x - 0.77, d + 0.35, 0.83, 0.51 + run * 0.28, 0, light);
      place('MownEdge', x + 1.35, d + 0.25, 1, 0.94, 0, light);
    }
    if (run > 0.36)
      place(
        light > 0.72 ? 'Sedge' : 'Liriope',
        x + rng.range(-0.57, 0.94),
        d,
        1.1,
        rng.range(0.53, 0.93),
        0,
        light,
      );
  }
}

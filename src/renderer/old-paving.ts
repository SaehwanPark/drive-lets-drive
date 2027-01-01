import * as T from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { positionWorld, texture, uv, smoothstep, vec3, mix } from 'three/tsl';
import { SeededRng } from '../shared/math';
import { sidewalk, type Placement } from '../shared/street-border';
import type { RoadGraph } from '../shared/road-graph';
import type { Disposable } from './mesh-batch';
import { createCanvas } from './textures';
import { NearbyInstances } from './nearby-instances';
import { streetRanges, type StreetRange } from './street-range';

// Only the existing, raised walks beside the eight north-south segments
// change finish. Kerbs, driveway ramps and the stones under the tyres
// continue to use the original contact and paint coordinates.
export function splitWalks(graph: RoadGraph, entries: readonly Placement[]) {
  const edges = graph.edges.filter(
    (e) =>
      e.district === 'old_city' &&
      e.dirZ > 0.999 &&
      (e.startX === 620 || e.startX === 840) &&
      e.startZ >= 0 &&
      e.startZ < 420,
  );
  const brick: Placement[] = [],
    other: Placement[] = [];
  for (const item of entries) {
    const [x, , z] = item.center;
    const match =
      item.size[1] === sidewalk.height &&
      edges.some(
        (e) =>
          z >= e.startZ &&
          z < e.startZ + e.lengthM &&
          Math.abs(Math.abs(x - e.startX) - e.roadHalfWidthM - sidewalk.offset) < 0.01,
      );
    (match ? brick : other).push(item);
  }
  return { brick, other };
}

export function brickMap() {
  const { canvas, ctx } = createCanvas(512);
  const rng = new SeededRng(81944);
  ctx.fillStyle = '#66574b';
  ctx.fillRect(0, 0, 512, 512);
  // One repeated patch is sixteen brick widths. Each diagonal of
  // four cells starts a horizontal and a vertical paver. Repeat the
  // actual crossing pavers at the edge so they have no extra mortar.
  for (let i = 0; i < 16; i++)
    for (let j = 0; j < 16; j++) {
      const phase = (i + j) % 4;
      if (phase % 2) continue;
      const vertical = phase === 2;
      const w = vertical ? 32 : 64,
        h = vertical ? 64 : 32;
      const hue = rng.range(5, 22),
        sat = rng.range(28, 48),
        light = rng.range(38, 56);
      for (const u of i === 15 ? [i, -1] : [i])
        for (const v of j === 15 ? [j, -1] : [j]) {
          const x = u * 32,
            y = v * 32;
          ctx.fillStyle = 'hsl(' + hue + ' ' + sat + '% ' + light + '%)';
          ctx.beginPath();
          ctx.roundRect(x + 1, y + 1, w - 2, h - 2, 3.1);
          ctx.fill();
          ctx.fillStyle = '#ffcda26c';
          ctx.fillRect(x + 3, y + 1, w - 6, 1.68);
          ctx.fillRect(x + 1, y + 2, 1.5, h - 6);
          ctx.fillStyle = '#431e1a80';
          ctx.fillRect(x + 3, y + h - 3, w - 4, 1.9);
          ctx.fillRect(x + w - 3, y + 4, 1.8, h - 6);
        }
    }
  for (let j = 0; j < 24194; j++) {
    ctx.fillStyle = j % 3 ? '#3519162a' : '#ffe5c54e';
    ctx.fillRect(
      rng.range(0, 512),
      rng.range(0, 512),
      rng.range(0.73, 2.964),
      rng.range(0.88, 1.95),
    );
  }
  const map = new T.CanvasTexture(canvas);
  map.wrapS = map.wrapT = T.RepeatWrapping;
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 8;
  return map;
}

export function oldPaving(entries: Placement[], range: StreetRange, resources: Disposable[]) {
  const map = brickMap();
  resources.push(map);
  const material = range.surface(streetRanges.paving, { map, roughness: 0.887 });
  if (material instanceof MeshStandardNodeMaterial) {
    const pavers = texture(map, positionWorld.xz.div(1.748)).rgb;
    const border = smoothstep(0.405, 0.411, uv().x.sub(0.5).abs());
    const run = texture(map, positionWorld.zx.div(1.748).add(0.326)).rgb;
    const lipping = smoothstep(0.001, 0.004, uv().x.sub(0.5).abs().sub(0.407).abs());
    material.colorNode = mix(pavers, run.mul(vec3(0.713, 0.817, 0.885)), border).mul(
      lipping.mul(0.469).add(0.531),
    );
  }
  return new NearbyInstances(entries, new T.BoxGeometry(), material, streetRanges.paving);
}

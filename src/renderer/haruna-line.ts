import type * as T from 'three';
import type { Track } from '../shared/circuit/track';
import { edge } from '../shared/circuit/ribbon';
import { cutFirst } from '../shared/haruna-section';
import { openingEnd } from './haruna-opening';
import { highlandJoint, wireHeights } from './haruna-terminal';
import { transform } from './haruna-bank';
import { offset } from './circuit-location';
import type { Placement } from './haruna-feeders';
import type { RoadKit } from './haruna-hardware';
import { repeat, type WaysideKit } from './haruna-wayside';
import { attach, RoadLayer } from './haruna-mesh';
import { StripMesh } from './haruna-sweep';
import type { Disposable } from './mesh-batch';

export function mount(track: Track, i: number, side: number): Placement {
  const p = track.points[i]!;
  return (x, y, z) => offset(p, edge(p, 4 * side) + x * side, y + p.grade * side * z, -side * z);
}

export function routeEdge(i: number) {
  return i < cutFirst || i >= openingEnd;
}

export function routeLine(
  track: Track,
  kit: RoadKit,
  path: WaysideKit,
  scene: T.Scene,
  resources: Disposable[],
  coating: T.Material,
  fixtures: T.Material,
  retro: T.Material,
  lines: T.Material,
) {
  const inst = repeat(scene, resources);
  const wires = new StripMesh();
  for (const side of [-1, 1]) {
    // Seen from the lake-bound car, cable is on the left and the
    // rectangular amber markers are opposite. Both point along the rail.
    for (let i = 0; i < highlandJoint; i++) {
      const at = mount(track, i, side);
      if (side < 0) {
        if (i % 4 === 1) {
          inst.place('marker', path.Upright, fixtures, at);
          inst.place('amber', path.Oblong, retro, at);
        }
        continue;
      }
      if (i % 2 === 0) {
        inst.place('wire fitting', path.CableShoe, fixtures, at);
        inst.place('wire reflector', path.CableEye, retro, at);
      }
      const a = transform(track, i, side);
      for (const h of wireHeights) {
        const t = i % 2;
        wires.strand(
          [
            a(0.023, h - 0.029 * t, 0),
            a(0.023, h - 0.02175, 1.5),
            a(0.023, h - 0.029 * (1 - t), 3),
          ],
          0.014,
          0x4b4b46,
          5,
        );
      }
    }
    // The existing measured D/E posts own their two exact tie-in stations.
    // Split at station boundaries, keeping the folded metal continuous.
    for (let start = highlandJoint; start < track.points.length - 1; start += 64) {
      const layer = new RoadLayer<keyof RoadKit>();
      let used = false;
      for (let i = start; i < Math.min(track.points.length - 1, start + 64); i++) {
        if (!routeEdge(i)) continue;
        const along = transform(track, i, side);
        const damp = 0.881 + 0.047 * Math.sin(i * 0.61 + side) + 0.044 * Math.cos(i * 0.14 - side);
        layer.add('Beam', along, 0xffffff, damp, i);
        used = true;
        const at = mount(track, i, side);
        if (i !== openingEnd) inst.place('post', kit.Stanchion, fixtures, at, 0xffffff, damp);
        if (i % 3 === 0) layer.add('Splice', along, 0xffffff, damp, i);
        if (i % 5 === 3) {
          inst.place('marker', kit.Stud, fixtures, at);
          inst.place('button', kit.StudGlass, retro, at);
        }
      }
      if (used)
        attach(scene, resources, 'guard ' + side + ' · ' + start, layer.build(kit), coating);
    }
    inst.place('last post', kit.Stanchion, fixtures, mount(track, track.points.length - 1, side));
  }
  inst.finish();
  attach(scene, resources, 'highland wire', wires.geometry(), lines);
}

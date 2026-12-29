import * as T from 'three';
import type { Track } from '../shared/circuit/track';
import type { Disposable, Point } from './mesh-batch';
import type { Placement } from './haruna-feeders';
import { repeat, type WaysideKit } from './haruna-wayside';
import { mount } from './haruna-line';
import { offset } from './circuit-location';
import { StripMesh, type Knot } from './haruna-sweep';
import { attach } from './haruna-mesh';

// The steps climb away from the arriving car. The stair and the gallery
// share the same landing. Both modules use metres from their own sill.
export const hotelStation = 3170;
export function stairs(track: Track) {
  const p = track.points[hotelStation]!;
  const step: Placement = (x, y, z) =>
    offset(p, 5.38 + 0.8 * x, 0.11 + 1.21 * y + 0.849 * p.grade * z, -0.849 * z);
  const gallery: Placement = (x, y, z) => step(12.62 + x, 3.4 + y, z);
  return { step, gallery };
}

export function onsen(
  track: Track,
  kit: WaysideKit,
  scene: T.Scene,
  resources: Disposable[],
  grit: T.Texture,
) {
  const { step, gallery } = stairs(track);
  const base = { vertexColors: true, side: T.DoubleSide };
  const stone = new T.MeshStandardMaterial({
    ...base,
    roughness: 0.933,
    map: grit,
    bumpMap: grit,
    bumpScale: 0.009,
  });
  const bronze = new T.MeshStandardMaterial({ ...base, metalness: 0.32, roughness: 0.48 });
  const glass = new T.MeshStandardMaterial({ ...base, metalness: 0.21, roughness: 0.19 });
  const shell = new T.MeshStandardMaterial({ ...base, roughness: 0.73 });
  const lamps = new T.MeshBasicMaterial(base);
  const rooms = new T.MeshBasicMaterial(base);
  resources.push(stone, bronze, glass, shell, lamps, rooms);
  const blocks = repeat(scene, resources);
  const house = blocks.place;
  house('recessed gallery', kit.Balcony, shell, gallery);
  house('rails', kit.Rails, bronze, gallery);
  house('dark panes', kit.Shoji, glass, gallery);
  house('occupied rooms', kit.Lamps, rooms, gallery);
  house('double stair', kit.Stairs, stone, step);
  house('rill', kit.Runlet, glass, step);
  house('landing lanterns', kit.StepLight, lamps, step);
  blocks.finish();

  // Two lengths of pedestrian paving join the low, staggered eaves.
  const path = new StripMesh();
  for (const side of [-1, 1])
    for (let i = side < 0 ? 3140 : 3162; i < track.points.length - 1; i++) {
      const end = side > 0 && i >= 3168 && i <= 3171;
      for (let j = 0; j < 4; j++) {
        const f = j / 4;
        const light = 0.827 + 0.13 * Math.cos(0.217 * (i + j * 0.25) + side);
        function knot(u: number, x: number, h: number, g: number): Knot {
          const a = mount(track, i, side)(x, h, 0),
            b = mount(track, i + 1, side)(x, h, 0);
          const p: Point = [
            a[0] + u * (b[0] - a[0]),
            a[1] + u * (b[1] - a[1]),
            a[2] + u * (b[2] - a[2]),
          ];
          return [p, (i + u) * 2, x * 0.71, light * g];
        }
        const verts = (u: number) => [
          knot(u, 0.405, -0.37, 0.46),
          knot(u, 0.405, 0.117, 0.83),
          knot(u, 0.425, 0.136, 1.02),
          knot(u, 0.575, 0.136, 0.93),
          knot(u, end ? 1.431 : 2.69, 0.134, 0.84),
          knot(u, end ? 1.431 : 2.69, -1.77, 0.56),
        ];
        const a = verts(f),
          b = verts(f + 0.248);
        for (let k = 1; k < a.length; k++)
          path.face(k === 4 ? 0x958b7d : 0xafab9c, a[k - 1]!, a[k]!, b[k]!, b[k - 1]!);
      }
    }
  attach(scene, resources, 'spa walk', path.geometry(), stone);
  return (night: number) => {
    // Warm panes remain recessed behind mullions. The stone stair and
    // the glass facing the road receive the actual moving headlamps.
    lamps.color.setScalar(0.126 + night * 1.18);
    rooms.color.setScalar(0.137 + night * 0.833);
  };
}

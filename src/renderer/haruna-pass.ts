import * as T from 'three';
import type { Track } from '../shared/circuit/track';
import type { grove } from './circuit-grove';
import type { relief } from './circuit-relief';
import type { Disposable } from './mesh-batch';
import { plantForest, type GroveKit } from './haruna-forest';
import { fitHillside, clearBend } from './haruna-earth';
import { fitSteel, type RoadKit } from './haruna-hardware';
import { outcrops } from './haruna-humus';
import { layVerge } from './haruna-verge';
import { undergrowth } from './haruna-undergrowth';
import { buildWalls } from './haruna-revetment';
import { attach } from './haruna-mesh';
import { mineral } from './haruna-mineral';
import { larch, rim } from './haruna-spur';
import { meadow } from './haruna-meadow';
import { eastSlope } from './haruna-hills';

export function installPass(
  parts: RoadKit,
  trees: GroveKit,
  track: Track,
  field: ReturnType<typeof relief>,
  stands: ReturnType<typeof grove>,
  scene: T.Scene,
  resources: Disposable[],
) {
  // Retain the background outside the bend and its deterministic plantings.
  const east = eastSlope(rim, stands);
  meadow(field, stands);
  const terrace = larch(stands, east.ground);
  const hill = fitHillside(track, field, east.ground);
  clearBend(hill, stands);
  const base = { vertexColors: true, side: T.DoubleSide };
  const rooms = new T.MeshBasicMaterial(base);
  attach(
    scene,
    resources,
    'terrace',
    terrace.houses.build(),
    new T.MeshLambertMaterial(base),
    false,
  );
  attach(scene, resources, 'lights', terrace.lights.build(), rooms, false);
  const soil = mineral(resources, 'soil');
  const earth = new T.MeshStandardMaterial({
    ...base,
    map: soil,
    roughness: 0.94,
    bumpMap: soil,
    bumpScale: 0.012,
  });
  attach(scene, resources, 'survey', hill.surface, earth);
  const hardware = fitSteel(parts, track, hill, scene, resources);
  const coping = buildWalls(track, hill, scene, resources, hardware.face, hardware.grit, soil);
  undergrowth(track, hill, scene, resources, coping, hardware.power);
  layVerge(track, hill, soil, scene, resources, hardware.power);
  outcrops(track, hill, scene, resources, hardware.grit);
  return {
    crowns: plantForest(trees, track, hill, hardware.poles, scene, resources),
    land: [east.geo],
    illuminate: hardware.illuminate,
    light(night: number) {
      hardware.light(night);
      rooms.color.setScalar(0.026 + night * 0.92);
    },
  };
}

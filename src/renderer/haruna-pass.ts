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
import { blades, undergrowth } from './haruna-undergrowth';
import { buildWalls } from './haruna-revetment';
import { attach } from './haruna-mesh';
import { mineral } from './haruna-mineral';
import { larch, rim } from './haruna-spur';
import { meadow } from './haruna-meadow';
import { eastSlope } from './haruna-hills';
import { plantRavine, ravineHeight } from './haruna-ravine';
import type { Canopy } from './haruna-canopy';
import type { WaysideKit } from './haruna-wayside';
import { embankments } from './haruna-embankment';
import { summitWood, apron } from './haruna-summit';
import { treebelt } from './haruna-treebelt';
import { woodline } from './haruna-woodline';
import { forestBed } from './haruna-forest-bed';
import { outlookTrees, shadeFlank } from './haruna-outlook';
import { layTrail } from './haruna-trail';
import { onsen } from './haruna-onsen';

export function installPass(
  parts: RoadKit,
  trees: GroveKit,
  path: WaysideKit,
  canopy: Canopy | undefined,
  track: Track,
  field: ReturnType<typeof relief>,
  stands: ReturnType<typeof grove>,
  scene: T.Scene,
  resources: Disposable[],
) {
  // Retain the background outside the bend and its deterministic plantings.
  summitWood(stands, field);
  const basin = apron(track, field, stands);
  const east = eastSlope(rim, stands, ravineHeight);
  meadow(field, stands);
  const terrace = larch(stands, east.ground);
  plantRavine(stands, east.ground);
  const hill = fitHillside(track, field, east.ground);
  clearBend(hill, stands);
  shadeFlank(track, stands);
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
  const ground = {
    ...base,
    map: soil,
    roughness: 0.94,
    bumpMap: soil,
    bumpScale: 0.012,
  };
  const earth = canopy?.surface(ground) ?? new T.MeshStandardMaterial(ground);
  attach(scene, resources, 'survey', hill.surface, earth);
  layTrail(field, scene, resources, soil);
  const hardware = fitSteel(parts, path, track, hill, scene, resources, canopy);
  const bank = embankments(
    track,
    field,
    hill,
    path,
    scene,
    resources,
    soil,
    hardware.grit,
    hardware.face,
    blades(hardware.power, 2.8, canopy),
  );
  const windows = onsen(track, path, scene, resources, hardware.grit);
  const coping = buildWalls(
    track,
    hill,
    scene,
    resources,
    hardware.face,
    hardware.grit,
    soil,
    canopy,
  );
  const edge = woodline(
    track,
    treebelt(track, field, hill).concat(basin, bank.shrubs, outlookTrees(track, field)),
  );
  // Existing furrows keep their random variants on the rest of the pass.
  const floor = forestBed(track, field, hill, edge);
  bank.growth.push(...edge.herbs, ...floor.herbs);
  attach(scene, resources, 'woodland litter', floor.litter, earth, false);
  undergrowth(track, hill, scene, resources, coping, hardware.power, canopy, bank.growth);
  layVerge(track, hill, soil, scene, resources, hardware.power, canopy);
  outcrops(track, hill, scene, resources, hardware.grit, canopy);
  return {
    crowns: plantForest(trees, track, hill, hardware.poles, scene, resources, edge.trees, canopy),
    land: [east.geo],
    illuminate: hardware.illuminate,
    light(night: number) {
      if (canopy) canopy.night.value = night;
      hardware.light(night);
      windows(night);
      rooms.color.setScalar(0.026 + night * 0.92);
    },
  };
}

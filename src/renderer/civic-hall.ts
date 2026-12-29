import { cityPavilions } from './city-pavilions';
import { municipalTower } from './municipal-tower';
import { stateHouse } from './state-house';
import { independenceSteeple } from './independence-steeple';
import type { HallFinish } from './hall-atlas';
import { addClockHands } from './tower-clock';
import type { LandmarkDef } from '../shared/city-pack';
import type { MeshBatch } from './mesh-batch';

export function civicHall(
  lm: LandmarkDef,
  wall: MeshBatch,
  glow: MeshBatch,
  finish: HallFinish = [],
) {
  if (lm.kind === 'city_hall') {
    municipalTower(wall, glow, lm);
    cityPavilions(lm, wall, finish);
  } else {
    stateHouse(lm, wall, finish);
    independenceSteeple(lm, wall, glow);
  }
  return addClockHands(glow, lm.heightM);
}

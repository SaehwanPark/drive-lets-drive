import type { Track } from '../../shared/circuit/track';
import type { DriveView } from '../../shared/drive-view';
import type { NpcRenderBuffer } from '../../shared/phase2-types';
import type { VehicleSnapshot } from '../../shared/types';
import { Scatter } from './scatter';
import { corridor } from './corridor';
import { PassTerrain } from './terrain';

// Separate buses keep drive and traffic independent, including their delayed paths.
export class PassSound {
  readonly engine;
  readonly traffic;
  readonly terrain;
  readonly weights;
  constructor(
    ctx: BaseAudioContext,
    local: AudioNode,
    rivals: AudioNode,
    private readonly track: Track,
    capacity: number,
  ) {
    this.terrain = new PassTerrain(track);
    this.engine = new Scatter(ctx, local);
    this.traffic = new Scatter(ctx, rivals, false);
    this.weights = new Float32Array(capacity);
  }

  update(
    v: Readonly<VehicleSnapshot>,
    now: number,
    view: DriveView,
    back: boolean,
    cars?: Readonly<NpcRenderBuffer>,
  ) {
    const p = this.terrain;
    p.sample(v, view, back);
    this.engine.update(p, now);
    this.traffic.update(p, now);
    this.weights.fill(0);
    if (!cars?.routeMetres) return;
    for (let i = 0; i < cars.count; i++) {
      this.weights[i] = corridor(
        this.track,
        p.index,
        p.s,
        v.position,
        cars.routeMetres[i]!,
        cars.posX[i]!,
        cars.posY[i]!,
        cars.posZ[i]!,
      );
    }
  }

  dispose() {
    this.engine.dispose();
    this.traffic.dispose();
  }
}

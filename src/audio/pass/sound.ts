import { hasInstallation } from '../motor/anchors';
import type { Track } from '../../shared/circuit/track';
import type { DriveView } from '../../shared/drive-view';
import type { NpcRenderBuffer } from '../../shared/phase2-types';
import type { VehicleSnapshot } from '../../shared/types';
import { openingEnd } from '../../shared/haruna-districts';
import { smoothstep } from '../../shared/math';
import { cutLast, bendExposure } from '../../shared/haruna-section';
import { Scatter } from './scatter';
import { corridor } from './corridor';
import { PassTerrain } from './terrain';

// Let the local overrun and the one opponent in a duel stay distinct
// from tyre noise. Route attenuation is still applied to each source.
export function passLevel(
  v: Readonly<Pick<VehicleSnapshot, 'mountain' | 'engineLoad' | 'brakingLightsOn'>> | undefined,
  other: boolean,
) {
  if (!v || !hasInstallation(v.mountain)) return 1;
  if (v.brakingLightsOn) return other ? 1.25 : 1.146;
  return 1 + Math.max(0, Math.min(1, v.engineLoad)) * (other ? 0.14 : 0.108);
}

// Carry tyre load, tread and reflections across the old joint. Do not
// alter the original engine, gearbox or chase camera exposure when the
// old approach ends. The fractional station is shared by both directions.
export function roadLevel(station: number, bend: number) {
  return Math.max(
    bend,
    smoothstep(cutLast - 15, cutLast - 10, station) *
      smoothstep(openingEnd, openingEnd - 7, station),
  );
}

// Separate buses keep drive and traffic independent, including their delayed paths.
export class PassSound {
  private readonly exposure;
  amount = 0;
  rolling = 0;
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
    this.exposure = bendExposure(track);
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
    this.amount = v.mountain?.id === 'r32' ? this.exposure(p.s) : 0;
    this.rolling = v.mountain?.id === 'r32' ? roadLevel(p.station, this.amount) : 0;
    this.engine.update(p, now, this.amount);
    this.traffic.update(p, now);
    this.engine.input.gain.setTargetAtTime(passLevel(v, false), now, 0.037);
    const rival = cars?.count === 1 ? cars.powertrains?.[0] : undefined;
    this.traffic.input.gain.setTargetAtTime(passLevel(rival, true), now, 0.037);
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

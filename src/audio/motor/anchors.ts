import type { DriveView } from '../../shared/drive-view';
import type { MountainSpec } from '../../shared/types';

export function hasSix(spec?: MountainSpec): spec is MountainSpec {
  return spec?.id === 'r32' || spec?.id === 'nsx';
}

// Z is positive rearward. Coordinates are relative to the axle midpoint.
// The player's eye and hood anchors share the 66A/66B model coordinates.
export class EngineAnchors {
  readonly block;
  readonly outlet;
  x = 0;
  z = 0;
  endX = 0;
  endZ = 0;
  constructor(spec: MountainSpec) {
    this.block = spec.position === 'mid' ? 0.91 : -1.08;
    this.outlet = spec.position === 'mid' ? 2.11 : 2.19;
  }
  locate(view: DriveView, listener: MountainSpec | undefined, turn: number, x = 0, z = 0, yaw = 0) {
    const mid = listener?.position === 'mid';
    const eye = view === 'cockpit';
    const dx = x - (eye ? (mid ? 0.344 : 0.343) : 0);
    const dz =
      z - (eye ? (mid ? 0.025 : 0.214) : view === 'chase' ? 6.905 : mid ? -0.855 : -0.9125);
    const sin = Math.sin(yaw - turn),
      cos = Math.cos(yaw - turn);
    const side = dx * Math.cos(turn) - dz * Math.sin(turn);
    const back = dx * Math.sin(turn) + dz * Math.cos(turn);
    this.x = side + sin * this.block;
    this.z = back + cos * this.block;
    this.endX = side + sin * this.outlet;
    this.endZ = back + cos * this.outlet;
  }
}

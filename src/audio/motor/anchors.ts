import type { DriveView } from '../../shared/drive-view';
import type { MountainSpec } from '../../shared/types';

// Listener offsets and emitters in metres, relative to the axle midpoint.
// Z is positive rearward. Match each authored cabin and hood camera.
const layouts = {
  ae86: {
    block: -0.981,
    end: 1.984,
    side: -0.512,
    eye: 0.316,
    cockpit: 0.193,
    hood: -0.7425,
    chase: 6.535524339682616,
  },
  evo6: {
    block: -1.15,
    end: 2.14,
    side: -0.589,
    eye: 0.348,
    cockpit: 0.178,
    hood: -0.815,
    chase: 6.823498166495261,
  },
  gc8: {
    block: -1.26,
    end: 2.17,
    side: -0.445,
    eye: 0.335,
    cockpit: 0.16,
    hood: -0.815,
    chase: 6.710331,
  },
  r32: {
    block: -1.08,
    end: 2.19,
    side: 0,
    eye: 0.343,
    cockpit: 0.214,
    hood: -0.9125,
    chase: 6.905,
  },
  nsx: { block: 0.91, end: 2.11, side: 0, eye: 0.344, cockpit: 0.025, hood: -0.855, chase: 6.905 },
};
export function hasInstallation(
  spec?: MountainSpec,
): spec is MountainSpec & { id: keyof typeof layouts } {
  return !!spec && Object.hasOwn(layouts, spec.id);
}
function layout(spec?: MountainSpec) {
  return hasInstallation(spec) ? layouts[spec.id] : layouts.r32;
}

export class EngineAnchors {
  readonly block;
  readonly outlet;
  readonly outletX;
  x = 0;
  z = 0;
  endX = 0;
  endZ = 0;
  constructor(spec: MountainSpec) {
    const source = layout(spec);
    this.block = source.block;
    this.outletX = source.side;
    this.outlet = source.end;
  }
  locate(view: DriveView, listener: MountainSpec | undefined, turn: number, x = 0, z = 0, yaw = 0) {
    const camera = layout(listener);
    const dx = x - (view === 'cockpit' ? camera.eye : 0);
    const dz = z - camera[view];
    const sin = Math.sin(yaw - turn),
      cos = Math.cos(yaw - turn);
    const side = dx * Math.cos(turn) - dz * Math.sin(turn);
    const back = dx * Math.sin(turn) + dz * Math.cos(turn);
    this.x = side + sin * this.block;
    this.z = back + cos * this.block;
    this.endX = side + sin * this.outlet + cos * this.outletX;
    this.endZ = back + cos * this.outlet - sin * this.outletX;
  }
}

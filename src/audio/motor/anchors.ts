import type { DriveView } from '../../shared/drive-view';
import type { MotorSpec } from './spec';

// Listener offsets and emitters in metres, relative to the axle midpoint.
// Z is positive rearward. Match each authored cabin and hood camera.
const layouts = {
  gt2: {
    block: 1.57,
    end: 2.26,
    side: 0,
    eye: -0.342,
    cockpit: 0.19,
    hood: -0.9145,
    chase: 7.0376708858343004,
  },
  gt3: {
    block: 1.55,
    end: 2.27,
    side: 0,
    eye: -0.348,
    cockpit: 0.147,
    hood: -0.926,
    chase: 7.069137772259969,
  },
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
  spec?: MotorSpec,
): spec is MotorSpec & { id: keyof typeof layouts } {
  return !!spec && Object.hasOwn(layouts, spec.id);
}
export type ListeningPosition = MotorSpec | 'idr' | 'one' | 'evo';
const evo = {
  block: -1.44,
  end: 2.19,
  side: 0,
  eye: 0.092,
  cockpit: 0.062,
  hood: -1.179,
  chase: 7.322137772259969,
};
const one = {
  block: -1.31,
  end: 2.373,
  side: 0,
  eye: -0.308,
  cockpit: 0.035,
  hood: -1.018,
  chase: 7.26646713378,
};
const idr = {
  block: -1.385,
  end: 1.465,
  side: 0,
  eye: -0.048,
  cockpit: 0.057,
  hood: -1.2495,
  chase: 7.781917789385112,
};
function layout(spec?: ListeningPosition) {
  if (spec === 'idr') return idr;
  if (spec === 'one') return one;
  if (spec === 'evo') return evo;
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
  constructor(spec: ListeningPosition) {
    const source = layout(spec);
    this.block = source.block;
    this.outletX = source.side;
    this.outlet = source.end;
  }
  locate(
    view: DriveView,
    listener: ListeningPosition | undefined,
    turn: number,
    x = 0,
    z = 0,
    yaw = 0,
  ) {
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

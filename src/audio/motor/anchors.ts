import type { DriveView } from '../../shared/drive-view';
import type { MotorSpec } from './spec';

// Listener offsets and emitters in metres, relative to the axle midpoint.
// Z is positive rearward. Match each authored cabin and hood camera.
const layouts = {
  ff_compact: {
    block: -1.22,
    end: 2.114,
    side: 0.559,
    eye: -0.352,
    cockpit: 0.16,
    hood: -0.79,
    chase: 7.5012435061386356,
  },
  ff_exec: {
    block: -1.27,
    end: 2.263,
    side: 0,
    eye: -0.374,
    cockpit: 0.245,
    hood: -1.02,
    chase: 4.904571428571428,
  },
  fr_coupe: {
    block: -1.246,
    end: 2.215,
    side: -0.4855,
    eye: -0.351,
    cockpit: 0.265,
    hood: -0.89,
    chase: 4.747714285714286,
  },
  fr_grand: {
    block: -1.249,
    end: 2.202,
    side: -0.701,
    eye: -0.364,
    cockpit: 0.288,
    hood: -0.98,
    chase: 4.8914285714285715,
  },
  awd_hatch: {
    block: -1.336,
    end: 2.132815,
    side: 0,
    eye: -0.37,
    cockpit: 0.154,
    hood: -0.82,
    chase: 4.655229792986932,
  },
  awd_rally: {
    block: -1.545,
    end: 2.135,
    side: 0,
    eye: -0.357,
    cockpit: 0.138,
    hood: -0.84,
    chase: 4.724571428571428,
  },
  rr_targa: {
    block: 1.463,
    end: 2.0775,
    side: 0,
    eye: -0.343,
    cockpit: 0.04,
    hood: -0.82,
    chase: 4.632917625593378,
  },
  rr_classic: {
    block: 1.463,
    end: 2.015,
    side: 0.603,
    eye: -0.338,
    cockpit: 0.065,
    hood: -0.8,
    chase: 4.6129176255933775,
  },
  gt2: {
    block: 1.57,
    end: 2.176,
    side: 0,
    eye: -0.342,
    cockpit: 0.19,
    hood: -0.9145,
    chase: 4.799071428571429,
  },
  // Acoustic centre of the 992 pair at x = ±0.065 m.
  gt3: {
    block: 1.55,
    end: 2.22,
    side: 0,
    eye: -0.348,
    cockpit: 0.147,
    hood: -0.926,
    chase: 4.837428571428571,
  },
  ae86: {
    block: -0.981,
    end: 2.015,
    side: -0.512,
    eye: 0.316,
    cockpit: 0.193,
    hood: -0.7425,
    chase: 4.4525,
  },
  evo6: {
    block: -1.15,
    end: 2.14,
    side: -0.508,
    eye: 0.348,
    cockpit: 0.178,
    hood: -0.815,
    chase: 4.571699468399418,
  },
  gc8: {
    block: -1.26,
    end: 2.153,
    side: -0.446,
    eye: 0.335,
    cockpit: 0.16,
    hood: -0.815,
    chase: 4.525,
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
  // Acoustic centre of the two equal outlets at x = ±0.611 m.
  nsx: {
    block: 0.91,
    end: 2.174,
    side: 0,
    eye: 0.344,
    cockpit: 0.025,
    hood: -0.855,
    chase: 4.656724188937795,
  },
};
export function hasInstallation(
  spec?: MotorSpec,
): spec is MotorSpec & { id: keyof typeof layouts } {
  return !!spec && Object.hasOwn(layouts, spec.id);
}
export type ListeningPosition = MotorSpec | 'idr' | 'one' | 'evo';
// Front rotor axis and midpoint of the two flared outlets in the rear deck.
const evo = {
  block: -1.525,
  end: 1.6884375,
  side: 0,
  eye: 0.092,
  cockpit: 0.062,
  hood: -1.179,
  chase: 5.090428571428571,
};
// Midpoint of the two machines, middle pair of ignition coils and the
// rolled lip of the large central exhaust on the Race Plus assembly.
const one = {
  block: -1.382,
  end: 2.372,
  side: 0,
  eye: -0.308,
  cockpit: 0.035,
  hood: -1.018,
  chase: 5.0771428571428565,
};
const idr = {
  block: -1.385,
  end: 1.465,
  side: 0,
  eye: -0.048,
  cockpit: 0.057,
  hood: -1.2495,
  chase: 5.765214285714286,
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
  private readonly blend;
  private readonly fork;
  get lipX() {
    return (this.endZ - this.z) * this.fork;
  }
  get lipZ() {
    return (this.x - this.endX) * this.fork;
  }
  get bayX() {
    return this.x + this.blend * (this.endX - this.x);
  }
  get bayZ() {
    return this.z + this.blend * (this.endZ - this.z);
  }
  x = 0;
  z = 0;
  endX = 0;
  endZ = 0;
  constructor(spec: ListeningPosition) {
    const source = layout(spec);
    this.blend =
      spec === 'evo'
        ? (0.919 - evo.block) / (evo.end - evo.block)
        : spec === 'one'
          ? (0.94 - one.block) / (one.end - one.block)
          : 0.68;
    this.fork = spec === 'evo' ? 0.35012 / (source.end - source.block) : 0;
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
    bend = 0,
    speedKmh = 0,
  ) {
    const camera = layout(listener);
    const dx = x - (view === 'cockpit' ? camera.eye : 0);
    // For the local coupe the bumper, pipe centre and hood mount come
    // from the assembled shell. The chase estimate follows the measured
    // horizontal offsets of the standard lens in the bend.
    let offset = camera[view];
    if (bend && view !== 'cockpit') {
      const aim = view === 'hood' ? -0.6575 : 5.83 - 0.32 * Math.min(1, speedKmh / 150);
      offset += bend * (aim - offset);
    }
    const dz = z - offset;
    const end = this.outlet + bend * (2.1705 - this.outlet);
    const pipe = this.outletX + bend * (-0.519 - this.outletX);
    const sin = Math.sin(yaw - turn),
      cos = Math.cos(yaw - turn);
    const side = dx * Math.cos(turn) - dz * Math.sin(turn);
    const back = dx * Math.sin(turn) + dz * Math.cos(turn);
    this.x = side + sin * this.block;
    this.z = back + cos * this.block;
    this.endX = side + sin * end + cos * pipe;
    this.endZ = back + cos * end - sin * pipe;
  }
}

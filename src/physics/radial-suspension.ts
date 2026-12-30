import type { SuspensionConfig } from '../shared/presets';

// A massless wheel between a radial tire spring and a damped suspension.
// At the end of the step, with suspension travel x and total travel d,
// kt max(0, d-x) = ks x + c (x-prev)/dt + bar (x-other).
// The rebounding strut can still be short when the tire loses its load.
function stroke(
  s: SuspensionConfig,
  dt: number,
  kt: number,
  bar: number,
  d: number,
  prev: number,
  other: number,
) {
  let k = s.springRateNm + bar;
  let rhs = bar * other;
  // Test at x=d. If the unconstrained strut would extend farther,
  // the tire is compressed. Otherwise only the free strut recovers.
  const atContact = d >= prev ? s.bumpDampingNsM : s.reboundDampingNsM;
  if (k * d + (atContact * (d - prev)) / dt > rhs) {
    k += kt;
    rhs += kt * d;
  }
  const damping = (rhs >= k * prev ? s.bumpDampingNsM : s.reboundDampingNsM) / dt;
  return (rhs + damping * prev) / (k + damping);
}

export class RadialSuspension {
  readonly travelM = new Float64Array(4);
  readonly strokeM = new Float64Array(4);
  readonly supportN = new Float64Array(4);

  constructor(
    private readonly s: SuspensionConfig,
    private readonly kt: number,
    staticStroke: number,
  ) {
    this.reset(staticStroke);
  }

  reset(staticStroke: number) {
    this.strokeM.fill(staticStroke);
    this.travelM.fill(0);
    this.supportN.fill(0);
  }

  step(dt: number, compression: Float64Array, springN: Float64Array) {
    const s = this.s;
    for (let l = 0; l < 4; l += 2) {
      const r = l + 1;
      const bar = l === 0 ? s.antiRollFrontNm : s.antiRollRearNm;
      const a = this.strokeM[l]!,
        b = this.strokeM[r]!;
      let x = a,
        y = b;
      // Symmetric fixed point. At 120 Hz the Evo's largest coupling
      // is 24 / (248 + 24 + 7.35*120) < .021 per iteration.
      for (let j = 0; j < 8; j++) {
        const next = stroke(s, dt, this.kt, bar, this.travelM[l]!, a, y);
        y = stroke(s, dt, this.kt, bar, this.travelM[r]!, b, x);
        x = next;
      }
      for (let i = l; i <= r; i++) {
        const now = i === l ? x : y;
        const velocity = (now - this.strokeM[i]!) / dt;
        const damping = velocity < 0 ? s.reboundDampingNsM : s.bumpDampingNsM;
        this.strokeM[i] = now;
        // Even the maximum ray compression limits this 919 strut to
        // kt/(kt+ks) of its travel, below both progressive stop thresholds.
        compression[i] = now / s.maxTravelM;
        springN[i] = s.springRateNm * now + damping * velocity;
        this.supportN[i] = this.kt * Math.max(0, this.travelM[i]! - now);
      }
    }
  }
}

import { clamp01 } from '../../shared/math';

// Estimated arrivals at the collector after the two banks merge. Six
// pressure fronts in 720 crank degrees. Each gets a weaker rarefaction,
// then an attenuated reflection. Keep their phase at every harmonic.
// These are acoustic delays, not a claim about the firing sequence.
export function v6Exhaust() {
  const cosine = new Float32Array(55);
  const sine = new Array<number>(cosine.length).fill(0);
  const arrival = [
    [0, 0.98],
    [109, 0.84],
    [237, 1.05],
    [350, 0.91],
    [484, 1],
    [589, 0.9],
  ] as const;
  for (let n = 1; n < cosine.length; n++) {
    let x = 0,
      y = 0;
    const step = (Math.PI * n) / 360;
    for (const [angle, power] of arrival) {
      const a = angle * step;
      const b = a + 42 * step,
        c = a + 93 * step;
      x += power * (Math.cos(a) - 0.71 * Math.cos(b) + 0.24 * Math.cos(c));
      y += power * (Math.sin(a) - 0.71 * Math.sin(b) + 0.24 * Math.sin(c));
    }
    // The turbine rounds off the steep part of each pressure front.
    const filter = 1 / (6 * (1 + (n / 15) ** 2));
    cosine[n] = x * filter;
    sine[n] = y * filter;
  }
  return { cosine, sine };
}

// Engine case on the other side of the seat. The camshaft makes one
// turn in a four-stroke cycle. The 38-tooth mesh and its sidebands are
// illustrative. Crank drive and the front reduction have separate clocks.
export const camTeeth = 38;

export function gearCase() {
  const orders = new Array<number>(2 * camTeeth + 7).fill(0);
  for (const [n, value] of [
    [1, 0.14],
    [2, 0.42],
    [3, 0.29],
    [4, 0.19],
    [5, 0.087],
    [6, 1],
    [7, 0.096],
    [9, 0.171],
    [12, 0.49],
    [15, 0.122],
    [18, 0.32],
    [24, 0.092],
  ] as const)
    orders[n] = value;
  for (const n of [camTeeth, 2 * camTeeth]) {
    const gain = n === camTeeth ? 0.286 : 0.092;
    orders[n] = gain;
    orders[n - 6] = gain * 0.32;
    orders[n + 6] = gain * 0.46;
    orders[n - 2] = gain * 0.22;
    orders[n + 2] = gain * 0.26;
  }
  return orders;
}

// The front axle can keep pulling during the single-clutch interruption.
// Only the rear mechanical and exhaust paths read this transient.
export class RearShift {
  private previous = 0;
  private last = -Infinity;
  private stamp = -Infinity;
  private direction = 0;
  unload = 0;
  blip = 0;
  update(gear: number, now: number) {
    if (now < this.last || now - this.last > 0.29 || gear <= 0 || this.previous <= 0) {
      this.direction = 0;
    } else if (gear !== this.previous) {
      const delta = gear - this.previous;
      this.direction = Math.abs(delta) === 1 ? delta : 0;
      this.stamp = now;
    }
    this.previous = gear;
    this.last = now;
    const age = now - this.stamp;
    this.unload = this.direction === 1 ? clamp01(1 - age / 0.12) ** 2 : 0;
    this.blip = this.direction === -1 ? Math.exp(-age / 0.079) : 0;
  }
}

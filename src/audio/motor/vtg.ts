import { Resonance } from './combustion';

const tau = Math.PI * 2;
const pole = (rate: number, hz: number) => 1 - Math.exp((-tau * hz) / rate);

// Each row of three cylinders pulses into its own turbine. The lengths,
// temperatures and damping are estimates for the 2021 car, not telemetry.
// Keep the two pipe histories alive across rapid PDK load cuts.
class Outlet {
  private readonly slots: Float32Array;
  private cursor = 0;
  private vane = 0;
  private volume = 0;
  private readonly through;
  private readonly decay;
  private readonly lip;
  constructor(rate: number, length: number, mode: number) {
    this.slots = new Float32Array(Math.max(2, Math.round((length * rate) / 536)));
    this.through = pole(rate, 819);
    this.decay = pole(rate, 213);
    this.lip = new Resonance(rate, mode, 0.0017);
  }
  run(pulse: number, flow: number, flap: number) {
    const inlet = this.slots[this.cursor]!;
    this.vane += this.through * (pulse - this.vane);
    this.slots[this.cursor] = this.vane - 0.294 * inlet;
    if (++this.cursor === this.slots.length) this.cursor = 0;
    this.volume += this.decay * (inlet - this.volume);
    const edge = inlet - this.volume;
    return this.volume + (0.31 + 0.69 * flap) * edge + 0.074 * this.lip.ring(edge + flow);
  }
}

export class VariableTurbines {
  private readonly near;
  private readonly far;
  private readonly throat;
  private readonly caseMode;
  private readonly narrow;
  private readonly drum;
  private readonly dt;
  private readonly slew;
  private readonly wind;
  private readonly pipe;
  private readonly blades;
  private readonly servo;
  private readonly ref;
  private rpm = 850;
  private fill = 0;
  private spin = 0;
  private open = 0;
  private hold = 0;
  private pulse = 0;
  private bank = 0;
  private scatter = 0;
  private drift = 0;
  private rumble = 0;
  private rush = 0;
  private pink = 0;
  private shaft = 0;
  private pressure = 0;
  private readonly weights = [1, 0.961, 0.926, 1.014, 1.035, 0.956];
  private seed = 201721;
  engine = 0;
  exhaust = 0;
  constructor(rate: number) {
    this.dt = 1 / rate;
    this.near = new Outlet(rate, 0.865, 521);
    this.far = new Outlet(rate, 0.936, 557);
    this.throat = new Resonance(rate, 689, 0.00119);
    this.caseMode = new Resonance(rate, 1357, 0.00076);
    this.narrow = new Resonance(rate, 274, 0.00234);
    this.drum = new Resonance(rate, 139, 0.0047);
    this.slew = pole(rate, 31);
    this.wind = pole(rate, 6034);
    this.pipe = pole(rate, 1080);
    this.blades = pole(rate, 2.17);
    this.servo = pole(rate, 3.5);
    this.ref = pole(rate, 87);
  }
  sample(target: number, demand: number, charge: number, relief: number) {
    this.rpm += this.slew * (target - this.rpm);
    this.fill += this.slew * (demand - this.fill);
    this.hold += this.blades * (this.fill - this.hold);
    const flow = this.fill,
      high = Math.min(1, this.rpm / 7200);
    const boost = 1.55 * charge;
    const targetFlap = Math.min(1, Math.max(0, (flow - 0.55) * 3.35 + 0.13 * boost));
    this.open += this.servo * (targetFlap - this.open);
    this.spin +=
      this.blades * ((0.18 + 0.82 * high) * (0.17 + 0.29 * flow + 0.35 * boost) - this.spin);
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const air = this.seed / 2147483648;
    this.rush += this.wind * (air - this.rush);
    this.pink += this.pipe * (this.rush - this.pink);
    this.rumble += this.ref * (this.pink - this.rumble);
    const hiss = this.rush - this.pink;
    const breath = this.pink - this.rumble;
    this.drift += this.ref * (this.scatter - this.drift);
    // One event every 120 crank degrees. A slight imbalance between
    // the two rows persists through the common transverse silencer.
    this.pulse += ((this.dt * this.rpm) / 20) * (1 + 0.008 * this.drift);
    let left = 0,
      right = 0;
    if (this.pulse >= 1) {
      this.pulse -= 1;
      this.bank = (this.bank + 1) % 6;
      this.scatter = air;
      const strike = this.weights[this.bank]! * (1 + 0.105 * air);
      const energy =
        (0.29 + 0.71 * flow) * strike + Math.max(0, this.hold - flow) * (0.24 + 0.24 * air);
      if (this.bank % 2 === 0) left = energy;
      else right = energy;
    }
    const fire = tau * this.pulse,
      half = tau * (this.bank + this.pulse) * 0.5;
    const fundamental = Math.sin(fire);
    const press = left + right;
    const row = Math.sin(half - 0.36) + 0.263 * Math.sin(3 * half + 0.49);
    const edge = Math.sin(2 * fire - 0.51);
    // Expansion intake. The long, narrow collector and the short
    // runners respond with opposite pressure at the block.
    const push = this.narrow.ring(press);
    const suck = this.throat.ring(press + breath * 0.077 * flow);
    const clatter = this.caseMode.ring(press + 0.12 * (left - right));
    this.shaft += this.dt * (615 + this.spin * 1811 + this.drift * 24);
    this.shaft -= Math.floor(this.shaft);
    const whine = Math.sin(tau * this.shaft) * (1 + 0.39 * this.pink);
    const dump = Math.max(0, this.hold - flow);
    const returnAir = (relief * 0.126 + dump * 0.079) * (hiss + 0.65 * breath);
    const compressor = this.spin * (0.019 * whine + 0.081 * hiss + 0.045 * breath);
    const core =
      (0.044 + 0.035 * flow) * (fundamental + 0.37 * edge + 0.31 * row) +
      0.035 * push -
      0.042 * suck +
      0.048 * clatter +
      (0.027 + 0.062 * flow) * breath;
    this.engine = 0.63 * Math.tanh((core + compressor + returnAir) / 0.63);
    // Both sides feed the same outlet image. The flap progressively
    // adds the bypass edge, while the chamber retains its low pressure.
    const a = this.near.run(left, breath * 0.043 * flow, this.open);
    const b = this.far.run(right, breath * 0.041 * flow, this.open);
    this.pressure += this.ref * (a + b - this.pressure);
    const ring = this.drum.ring(press + 0.031 * this.pink * flow);
    const blow = (0.068 + 0.092 * flow + 0.021 * boost) * (fundamental + 0.341 * row + 0.22 * edge);
    const shell = (a + b - this.pressure) * 0.54 + ring * 0.041;
    const gas = (0.046 + flow * 0.098) * breath + (0.01 + 0.052 * this.open) * hiss;
    this.exhaust = 0.64 * Math.tanh((blow + shell + gas) / 0.64);
  }
}

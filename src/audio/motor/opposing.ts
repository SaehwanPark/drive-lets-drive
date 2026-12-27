import { Resonance } from './combustion';

// One four-stroke cycle, two banks. The equal-length collectors keep
// the firing interval steady as boost rises. On the rear six a second
// intake path opens with load, with no compressor or belt-driven fan.
export class Opposing {
  private readonly dt;
  private readonly six;
  private readonly plenum;
  private readonly head;
  private readonly drum;
  private readonly edge;
  private readonly chest;
  private readonly runner;
  private readonly outlet;
  private coast = 0;
  private gas = 0;
  private flowNoise = 0;
  private driftLow = 0;
  private cycle = 0;
  private speed = 860;
  private throat = 0;
  private blend = 0;
  private load = 0;
  private valve = 0;
  private boost = 0;
  private bypass = 0;
  private rotor = 0;
  private seed = 404;
  private drift = 0;
  private flow = 0;
  private rumble = 0;
  private mix = 0;
  private tail = 0;
  private near = 0;
  private low = 0;
  private foot = 0;
  engine = 0;
  exhaust = 0;
  constructor(rate: number, spec: { cylinders: 4 | 6 }) {
    this.dt = 1 / rate;
    const rear = spec.cylinders === 6;
    this.chest = new Resonance(rate, rear ? 318 : 246, 0.0057);
    this.runner = new Resonance(rate, rear ? 1290 : 1094, 0.00175);
    this.outlet = new Resonance(rate, rear ? 617 : 454, 0.00225);
    this.six = spec.cylinders === 6;
    this.plenum = new Resonance(rate, this.six ? 812 : 478, 0.0027);
    this.drum = new Resonance(rate, this.six ? 219 : 153, 0.0044);
    this.head = new Resonance(rate, this.six ? 1872 : 1654, 0.0012);
    this.edge = new Resonance(rate, this.six ? 419 : 328, 0.003);
  }
  sample(rpm: number, load: number, pressure: number, relief: number) {
    const t = this.dt;
    const n = this.six ? 3 : 2;
    this.speed += t * 187 * (rpm - this.speed);
    this.load += t * 109 * (load - this.load);
    this.foot += t * 45 * (load - this.foot);
    this.boost += t * 33 * ((this.six ? 0 : pressure) - this.boost);
    this.bypass += t * 123 * ((this.six ? 0 : relief) - this.bypass);
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const gas = this.seed / 2147483648;
    this.drift += t * 344 * (gas - this.drift);
    this.flow += t * 19740 * (gas - this.flow);
    this.rumble += t * 3297 * (this.flow - this.rumble);
    const before = this.cycle * n * 2;
    this.cycle = (this.cycle + (t * this.speed) / 120) % 1;
    const fire = Math.floor(this.cycle * 2 * n) !== Math.floor(before);
    const event = fire ? (1 + 0.137 * gas) * (0.85 + 0.15 * (Math.floor(before) % 2)) : 0;
    this.valve += event - t * 1527 * this.valve;
    const phi = 2 * Math.PI * this.cycle;
    const bank = n * phi;
    const a = 2 * bank + 0.059 * this.drift;
    const v = this.speed / 7550;
    this.blend +=
      t *
      24 *
      ((this.six ? this.foot * Math.min(1, Math.max(0, (v - 0.477) * 4)) : this.boost) -
        this.blend);
    // Keep the opposing runners audible through compression. At high
    // airflow, valve separation adds a hollow roar to the shared plenum.
    const roll = Math.sin(bank - 0.37);
    const lip = Math.sin(3 * bank + 0.51);
    const pulse =
      (this.six ? 0.352 : 0.416) * roll + Math.sin(a) + (0.299 + 0.044 * this.load) * lip;
    const crack =
      (this.six ? 0.673 : 0.43) * Math.sin(2 * a - 1.039) +
      (0.105 + 0.129 * this.blend) * Math.sin(3 * a - 0.661);
    const edges = this.six
      ? 0.172 * Math.sin(4 * a + 0.283) + 0.137 * Math.sin(5 * a - 0.652)
      : 0.056 * Math.sin(4 * a + 0.572);
    const leak = this.six ? 0 : 0.058 * (Math.sin(3 * phi + 0.219) + Math.sin(5 * phi - 0.83));
    // Closing the throttles does not empty the exhaust at once.
    // Overrun excites the short rear silencers. The longer collectors
    // ahead of the turbine swallow more of the valve edge.
    this.coast += t * 7 * (this.load - this.coast);
    const returning = Math.max(0, this.coast - this.load);
    this.gas += t * 7270 * (gas - this.gas);
    this.driftLow += t * 2450 * (gas - this.driftLow);
    this.flowNoise += t * 650 * (this.gas - this.flowNoise);
    const buffeting = this.gas - this.flowNoise;
    const echo = this.chest.ring(event * (0.59 + 0.52 * gas));
    const bark = this.outlet.ring(event * (0.81 + 0.26 * gas));
    const after = this.six ? 0.54 : 0.18;
    const overrun =
      (returning * after + 0.113 * this.foot) * (echo + 0.533 * bark + 0.51 * buffeting);
    const grit = buffeting * (0.226 + 0.363 * this.valve) * (0.33 + 0.92 * this.foot);
    const body = this.drum.ring(event) * 0.385 + this.edge.ring(event) * 0.207;
    const intakeEdge = edges * (0.62 + 0.67 * this.load);
    const pipe =
      (pulse + crack + intakeEdge + leak + body) * (0.315 + 0.739 * this.load + 0.162 * this.boost);
    this.tail += t * 12700 * (pipe + overrun + grit - this.tail);
    this.low += t * 97 * (this.tail - this.low);
    // Leave headroom for the instantaneous shift transient in the worklet.
    this.exhaust = 0.197 * Math.tanh(0.839 * (this.tail - this.low));
    // Port velocity and inlet resonance rise under load. The compressor
    // spins down behind the bypass flap instead of following the gear cut.
    const intake =
      Math.sin(a - 0.372) +
      0.36 * Math.sin(bank - 0.499) +
      0.309 * Math.sin(3 * bank - 0.32) +
      leak +
      intakeEdge;
    const vent = this.runner.ring(
      (this.gas - this.driftLow) * (0.062 * this.valve + 0.139 * this.bypass),
    );
    const box =
      this.plenum.ring(event) * (0.416 + 0.199 * this.blend) +
      this.head.ring(event) * (0.127 + 0.213 * v);
    const inlet = (intake + 0.82 * crack + box) * (0.312 + 0.725 * this.foot);
    const hiss = this.flow - this.rumble;
    const jet =
      hiss *
      ((0.134 + 0.28 * this.valve + 0.216 * v * this.load) * (1 + 0.278 * Math.cos(a)) +
        this.bypass * (1.08 + 0.19 * Math.sin(a)));
    this.rotor = (this.rotor + t * (834 + 1374 * this.boost + 384 * v + 275 * this.drift)) % 1;
    const whine = this.boost * 0.073 * Math.sin(2 * Math.PI * this.rotor);
    const press = this.six ? 0.518 * this.blend * bark + 0.22 * echo : 0.652 * this.bypass * hiss;
    this.throat += t * 17321 * (inlet + whine + jet + vent + press - this.throat);
    this.mix += t * 95 * (this.throat - this.mix);
    this.near += t * 2704 * (this.throat - this.mix - this.near);
    this.engine = 0.175 * Math.tanh(0.928 * (this.throat - this.mix + 0.16 * this.near));
  }
}

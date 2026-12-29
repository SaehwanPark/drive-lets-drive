import { Resonance } from './combustion';

// CL9, naturally aspirated 2.4. One firing per half-turn. The short
// intake leads the two unequal outlet paths. These are listening
// estimates, independent of the simulation's torque and shift points.
export class Collector {
  private readonly dt;
  private readonly plenum;
  private readonly runner;
  private readonly valves;
  private readonly mount;
  private readonly pipe;
  private readonly left;
  private readonly right;
  private readonly diffuser;
  private readonly cast;
  private readonly delay;
  private readonly first;
  private pos = 0;
  private rpm = 780;
  private opening = 0;
  private film = 0;
  private noise = 120237;
  private fast = 0;
  private wash = 0;
  private slow = 0;
  private charge = 0;
  private variation = 0;
  private phase = 0;
  private firing = 0;
  private throat = 0;
  private pulse = 0;
  private previous = 0;
  private readonly trim = [0.945, 1.064, 0.914, 1.077];
  engine = 0;
  exhaust = 0;
  constructor(rate: number) {
    this.dt = 1 / rate;
    this.plenum = new Resonance(rate, 378, 0.00365);
    this.runner = new Resonance(rate, 709, 0.00256);
    this.valves = new Resonance(rate, 1820, 0.00117);
    this.mount = new Resonance(rate, 126, 0.00443);
    this.pipe = new Resonance(rate, 232, 0.00423);
    this.left = new Resonance(rate, 147, 0.0046);
    this.right = new Resonance(rate, 171, 0.00391);
    this.diffuser = new Resonance(rate, 588, 0.0023);
    this.cast = new Resonance(rate, 1038, 0.00141);
    this.delay = new Float32Array(Math.round(0.00752 * rate));
    this.first = Math.round(0.00639 * rate);
  }
  sample(rpm: number, load: number) {
    const dt = this.dt;
    this.rpm += (rpm - this.rpm) * dt * 126;
    this.opening += (load - this.opening) * dt * 67;
    this.film += (this.opening - this.film) * dt * 13;
    const lift = Math.max(0, this.film - this.opening);
    const pull = Math.min(1, this.rpm / 6300);
    this.noise = (Math.imul(this.noise, 1664525) + 1013904223) | 0;
    const random = this.noise / 2147483648;
    this.fast += (random - this.fast) * dt * 13300;
    this.wash += (this.fast - this.wash) * dt * 3030;
    const edge = this.fast - this.wash;
    // Turbulence modulates the outlet edges without exciting the entire bass band.
    this.slow += dt * 1600 * (this.wash - this.slow);
    const rush = this.wash - this.slow;
    const before = this.phase;
    this.phase += ((this.rpm * dt) / 30) * (1 + this.variation * (0.024 - 0.017 * pull));
    const beat = this.phase >= 1;
    if (beat) {
      this.phase--;
      this.firing = (this.firing + 1) & 3;
      this.variation = 0.55 * this.variation + 0.45 * random;
      this.charge = (0.246 + 0.754 * this.opening) * this.trim[this.firing]! * (1 + 0.248 * random);
    }
    const angle = this.phase * Math.PI * 2;
    const filling = this.opening * (0.565 + 0.306 * Math.sin(angle - 0.81));
    const inhale = before < 0.26 && this.phase >= 0.26;
    const seat = before < 0.77 && this.phase >= 0.77;
    // Blend in the shorter, brighter runner over the upper third
    // of the rev range. Keep the long-stroke pulse below the valve noise.
    const high = Math.max(0, Math.min(1, (this.rpm - 4020) / 1490));
    const surge = inhale ? this.charge : 0;
    const air = this.plenum.ring(surge + 0.134 * this.wash * filling);
    const returnWave = this.runner.ring(0.82 * surge + 0.179 * edge * filling);
    const tick = this.valves.ring((seat ? 0.126 + 0.284 * this.charge : 0) + 0.014 * edge);
    const spark = beat ? this.charge : 0;
    const casing = this.mount.ring(spark - 0.26 * surge);
    const force = this.charge * Math.sin(angle - 0.387);
    // Inlet turbulence is gated by the passing valve, with a separate
    // short burst at the closing edge. Keep it off the long tail path.
    const flutter = this.cast.ring((0.054 + 0.179 * filling) * edge + (seat ? 0.14 * random : 0));
    this.throat +=
      dt *
      9650 *
      (0.459 * air +
        (0.348 + 0.322 * high) * returnWave +
        0.474 * tick +
        0.287 * flutter +
        0.18 * casing +
        0.268 * force +
        0.664 * filling * edge +
        0.153 * this.wash -
        this.throat);
    this.engine = 0.224 * Math.tanh(this.throat);

    const n = this.delay.length;
    const a = this.delay[(this.pos + n - this.first) % n]!;
    const b = this.delay[this.pos]!;
    // Both silencers radiate into the one rear bus, centred between
    // the tips. Let the pipe decay after a throttle cut.
    this.delay[this.pos] =
      spark + (beat ? 0.346 * lift : 0) + 0.093 * rush * (lift + filling) - 0.125 * (a + b);
    this.pos = (this.pos + 1) % n;
    const lower = this.left.ring(a);
    const upper = this.right.ring(b);
    const line = this.pipe.ring(0.63 * a + 0.37 * b);
    const shell = this.diffuser.ring(0.59 * a - 0.183 * b + 0.04 * lift * this.wash);
    this.pulse +=
      dt *
      8420 *
      ((0.197 + 0.724 * this.opening) * rush +
        0.409 * lower +
        0.361 * upper +
        0.347 * line +
        0.45 * shell +
        0.338 * force +
        0.106 * Math.sin(angle * 2) * this.charge -
        this.pulse);
    this.previous += dt * 4570 * (this.pulse - this.previous);
    this.exhaust = 0.226 * Math.tanh(this.previous);
  }
}

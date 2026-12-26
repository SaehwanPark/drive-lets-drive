// Damped response to a unit pressure impulse. Use a pair of rotating states
// so the gain is independent of output sample rate. Never restart a tail
// at a gear change or a cycle boundary.
export class Resonance {
  private x = 0;
  private y = 0;
  private readonly cos;
  private readonly sin;
  constructor(rate: number, hz: number, time: number) {
    const theta = (2 * Math.PI * hz) / rate;
    const decay = Math.exp(-1 / (time * rate));
    this.cos = Math.cos(theta) * decay;
    this.sin = Math.sin(theta) * decay;
  }
  ring(impulse: number) {
    const x = this.x + impulse;
    this.x = x * this.cos - this.y * this.sin;
    this.y = x * this.sin + this.y * this.cos;
    return this.y;
  }
}

export class Combustion {
  private readonly low;
  private readonly manifold;
  private readonly throat;
  private readonly valve;
  private readonly overrun;
  private readonly bore;
  private readonly timestep;
  private readonly slew;
  private readonly block;
  private crank = 0;
  private spark = 0;
  private seed = 7457;
  private air = 0;
  private rpm = 850;
  private gas = 0;
  private thump = 0;
  private mean = 0;
  private readonly balance = [1, 0.86, 1.09, 0.93, 0.99, 0.82];
  constructor(
    rate: number,
    private readonly cylinders: number,
  ) {
    this.timestep = 1 / (120 * rate);
    this.slew = 1 - Math.exp(-1 / (0.005 * rate));
    this.block = 1 - Math.exp((-2 * Math.PI * 28) / rate);
    this.low = new Resonance(rate, 105, 0.009);
    this.manifold = new Resonance(rate, 328, 0.0021);
    this.throat = new Resonance(rate, 673, 0.0018);
    this.valve = new Resonance(rate, 2890, 0.00087);
    this.overrun = new Resonance(rate, 92, 0.013);
    this.bore = new Resonance(rate, 1460, 0.0016);
  }

  sample(target: number, demand: number) {
    this.rpm += (target - this.rpm) * this.slew;
    this.gas += (demand - this.gas) * this.slew;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const wind = this.seed / 2147483648;
    this.air += (wind - this.air) * 0.195;
    const prior = this.crank;
    const current = prior + this.rpm * this.cylinders * this.timestep;
    this.crank = current >= 1 ? current - 1 : current;
    const fire = current >= 1;
    if (fire) {
      this.spark = (this.spark + 1) % this.cylinders;
      this.thump = this.balance[this.spark]! * (1 + wind * (0.165 - 0.074 * this.gas));
    }
    const pressure = this.thump * (0.34 + 0.66 * this.gas);
    const spread = 0.54 + this.air * 0.84;
    const impulse = fire ? pressure : 0;
    const open = prior < 0.46 && current >= 0.46;
    const shut = prior < 0.84 && current >= 0.84;
    const exhaust = this.low.ring(impulse) + 0.58 * this.manifold.ring(impulse);
    const breath = this.throat.ring(open ? this.thump * this.gas : 0.022 * this.gas * this.air);
    const casing = this.bore.ring(fire ? pressure * spread : 0);
    const cam = this.valve.ring(shut ? 0.52 + wind * 0.24 : 0);
    const drag = this.overrun.ring(fire ? (1 - this.gas) * this.thump : 0);
    const pulse = 2 * Math.PI * this.crank;
    const shaft =
      Math.sin(pulse) + 0.35 * Math.sin(2 * pulse + 0.65) + 0.16 * Math.sin(3 * pulse + 1.8);
    const rush = this.air * (0.24 + 0.22 * Math.cos(pulse) + 0.08 * Math.sin(pulse * 3)) * this.gas;
    const mix =
      0.45 * exhaust +
      0.45 * pressure * shaft +
      0.32 * breath +
      0.29 * casing +
      0.18 * cam +
      0.43 * drag +
      rush;
    const distorted = Math.tanh(mix * 1.38);
    this.mean += (distorted - this.mean) * this.block;
    return 0.268 * (distorted - this.mean);
  }
}

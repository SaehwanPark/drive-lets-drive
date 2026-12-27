// Parallel delay lines model the large and small openings of a dual
// intake. Its transmission follows valve lift and pressure independently.
class Cavity {
  private readonly pipe;
  private pos = 0;
  private last = 0;
  constructor(rate: number, frequency: number) {
    this.pipe = new Float32Array(Math.round(rate / frequency));
  }
  push(x: number) {
    const tap = this.pipe[this.pos]!;
    const value = 0.55 * tap + 0.45 * this.last;
    this.last = tap;
    this.pipe[this.pos] = x + 0.69 * value;
    this.pos = (this.pos + 1) % this.pipe.length;
    return value;
  }
}
export class Reed {
  private long;
  private short;
  private box;
  private last = 0;
  private needle = 0;
  private wobble = 0;
  private flow = 0;
  private grain = 2343;
  private air = 0;
  private lift = 0;
  private v = 880;
  private velocity = 0;
  private head = 0;
  engine = 0;
  exhaust = 0;
  constructor(private rate: number) {
    this.long = new Cavity(rate, 483);
    this.short = new Cavity(rate, 1449);
    this.box = new Cavity(rate, 237);
  }
  sample(rpm: number, pedal: number) {
    const dt = 1 / this.rate;
    this.v += (rpm - this.v) * dt * 192;
    this.flow += (pedal - this.flow) * dt * 110;
    this.grain = (Math.imul(22695477, this.grain) + 1) | 0;
    const x = this.grain / 2147483648;
    this.air += dt * 7640 * (x - this.air);
    this.lift += dt * 56 * ((this.v > 5140 && this.flow > 0.41 ? 1 : 0) - this.lift);
    const next = this.needle + (this.v * dt) / 30;
    if (Math.floor(next) !== Math.floor(this.needle)) this.wobble = x;
    this.needle = next % 4;
    const a = 2 * Math.PI * this.needle;
    const aperture = 0.5 - 0.48 * Math.cos(a - 0.67);
    const bass = Math.sin(a) + 0.43 * Math.sin(2 * a - 0.6) + 0.07 * Math.sin(0.5 * a);
    const breath = this.flow * (this.air * 0.55 + aperture - 0.5);
    const tube = this.long.push(breath);
    const rail = this.short.push(aperture * (breath + this.grain / 6000000000));
    const pair = 0.35 * tube + (rail - 0.24 * tube) * this.lift;
    const cam = Math.sin(7 * a + Math.sin(a)) * aperture;
    this.head += (pair + 0.58 * breath - this.head) * dt * 16057;
    this.engine = 0.187 * Math.tanh(0.23 * bass + 0.33 * cam + this.head + 0.26 * rail);
    const hot = (1 + 0.17 * this.wobble) * (0.25 + 0.75 * this.flow);
    const throat = hot * (Math.max(0, Math.sin(a)) ** 4 - 0.18 + 0.24 * this.air);
    const echo = this.box.push(throat);
    this.velocity += (echo - this.velocity) * dt * 3167;
    this.last += dt * 162 * (this.velocity - this.last);
    this.exhaust =
      0.192 * Math.tanh(hot * bass + 0.28 * throat + 0.47 * (this.velocity - this.last));
  }
}

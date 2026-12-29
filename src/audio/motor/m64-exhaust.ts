import { Resonance } from './combustion';

// A, pp 22–23. Exhaust from cylinders 4–6 has to cross the rear case
// before the single catalyst. Distances, gas speed and resonances are
// estimates from B223–235 and the installed exchanger and box positions.
const metres = [0.657, 0.538, 0.432, 1.381, 1.268, 1.16];

export class M64Exhaust {
  private readonly delay;
  private readonly buffer;
  private readonly skin;
  private readonly crossover;
  private readonly left;
  private readonly converter;
  private readonly transverse;
  private readonly final;
  private readonly shell;
  private readonly end;
  private readonly cool;
  private readonly scatter;
  private readonly outlet;
  private index = 0;
  private gas = 0;
  private fill = 0;
  private wall = 0;
  private right = 0;
  private direct = 0;
  constructor(rate: number) {
    this.delay = metres.map((m) => (m * rate) / 495);
    this.buffer = new Float32Array(Math.ceil(0.004 * rate) + 2);
    this.skin = new Resonance(rate, 313, 0.00358);
    this.left = new Resonance(rate, 482, 0.00263);
    this.crossover = new Resonance(rate, 289, 0.0038);
    this.converter = new Resonance(rate, 366, 0.00254);
    this.transverse = new Resonance(rate, 139, 0.00597);
    this.final = new Resonance(rate, 241, 0.00386);
    this.shell = new Resonance(rate, 984, 0.00113);
    this.end = new Resonance(rate, 641, 0.00183);
    this.cool = 1 - Math.exp(-1320 / rate);
    this.scatter = 1 - Math.exp(-15530 / rate);
    this.outlet = 1 - Math.exp(-28860 / rate);
  }
  fire(cylinder: number, energy: number, heat: number, jitter: number) {
    const far = cylinder >= 4;
    if (far) this.right += energy;
    else this.direct += energy;
    const lag = this.delay[cylinder - 1]! * (1.114 - 0.173 * heat + 0.016 * jitter);
    const n = Math.floor(lag);
    const i = (this.index + n) % this.buffer.length;
    const j = (i + 1) % this.buffer.length;
    const pulse = energy * (far ? 0.872 : 1);
    const late = pulse * (lag - n);
    this.buffer[i] = this.buffer[i]! + pulse - late;
    this.buffer[j] = this.buffer[j]! + late;
  }
  tick(heat: number, flow: number) {
    // A shorter common path reaches the listener through the sheet
    // metal of both heat exchangers before the longer crossover clears.
    const wrap = this.skin.ring(this.direct + this.right);
    const close = this.left.ring(this.direct);
    const far = this.crossover.ring(this.right);
    this.right = this.direct = 0;
    const entry = this.buffer[this.index]!;
    this.buffer[this.index] = 0;
    this.index = (this.index + 1) % this.buffer.length;
    // Pass a broadened pressure front through a common catalyst. The
    // two boxes ring at different rates even as flow shuts for a shift.
    this.gas += entry - this.cool * this.gas;
    const turbulence = this.gas * flow;
    this.fill += this.scatter * (entry + 0.087 * turbulence - this.fill);
    const main = this.transverse.ring(this.fill);
    const chamber = this.final.ring(this.fill);
    const throat = this.converter.ring(this.fill);
    const sheet = this.shell.ring(entry + 0.097 * turbulence);
    const lip = this.end.ring(this.fill + 0.044 * turbulence);
    // Opposing pressure on the outer wall. The outlet radiates aft.
    const contact = 0.122 * close + 0.154 * far - (0.188 + 0.287 * heat) * wrap;
    const signal =
      (0.633 - 0.226 * heat) * main +
      0.532 * chamber +
      0.339 * throat +
      (0.22 + 0.175 * heat) * lip +
      0.153 * sheet +
      0.347 * turbulence +
      contact;
    this.wall += this.outlet * (signal - this.wall);
    return this.wall;
  }
}

// Acoustic path lengths and damping are estimates for the stock system.
// Each mouth radiates a pressure change. A return from the expansion
// chamber inverts, arriving later than the shorter perforated core.
class Duct {
  private readonly cells;
  private cursor = 0;
  private damped = 0;
  private readonly damping;

  constructor(rate: number, seconds: number, loss: number) {
    this.cells = new Float32Array(Math.max(1, Math.round(seconds * rate)));
    this.damping = 1 - Math.exp(-loss / rate);
  }
  push(pressure: number) {
    const earlier = this.cells[this.cursor]!;
    this.cells[this.cursor] = pressure;
    if (++this.cursor === this.cells.length) this.cursor = 0;
    this.damped += this.damping * (earlier - this.damped);
    return this.damped;
  }
}

class Turbine {
  private readonly pipe;
  private reservoir = 0;
  private flow = 0;
  private wave = 0;
  private readonly dt;
  constructor(rate: number, path: number) {
    this.dt = 1 / rate;
    this.pipe = new Duct(rate, path / 445, 15500);
  }
  push(pulse: number, spill: number) {
    this.reservoir += this.dt * 2490 * (pulse - this.reservoir);
    this.flow += this.dt * 4880 * (this.reservoir - this.flow);
    const direct = this.flow + (pulse - this.flow) * (0.23 + 0.19 * spill);
    this.wave = this.pipe.push(direct - 0.16 * this.wave);
    return this.wave;
  }
}

export class TwinPipe {
  private readonly nose;
  private readonly rear;
  private readonly centre;
  private readonly can;
  private back = 0;
  private balance = 0;
  private drum = 0;
  private shell = 0;
  private returnWave = 0;
  private staticPressure = 0;
  private outlet = 0;
  private readonly dt;
  constructor(rate: number) {
    this.dt = 1 / rate;
    this.nose = new Turbine(rate, 1.21);
    this.rear = new Turbine(rate, 0.93);
    this.centre = new Duct(rate, (2 * 1.17) / 407, 4280);
    this.can = new Duct(rate, (2 * 0.46) / 361, 6910);
  }

  push(front: number, back: number, boost: number) {
    const a = this.nose.push(front, boost);
    const b = this.rear.push(back, boost);
    const merged = a + b;
    this.balance += 1270 * this.dt * (a - b - this.balance);
    this.drum += 910 * this.dt * (this.balance - this.drum);
    this.back = this.centre.push(merged - 0.32 * this.back);
    const pressure = merged - 0.38 * this.back;
    this.returnWave = this.can.push(pressure + 0.27 * this.returnWave);
    const wave = pressure + 0.58 * this.returnWave + this.drum * (0.84 + 0.3 * boost);
    this.staticPressure += 206 * this.dt * (wave - this.staticPressure);
    this.outlet += 4760 * this.dt * (wave - this.staticPressure - this.outlet);
    this.shell += 3150 * this.dt * (this.outlet - this.shell);
    return 0.34 * this.outlet + 0.94 * this.shell;
  }
}

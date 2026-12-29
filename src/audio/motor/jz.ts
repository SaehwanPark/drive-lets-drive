import { Resonance } from './combustion';

const circle = 2 * Math.PI;
function ramp(x: number) {
  const f = Math.min(1, Math.max(0, x));
  return f * f * (3 - 2 * f);
}

// A80 ceramic turbines. The rear three first exhaust through the
// forward wheel. Bypass flow can spool No.2 before its main valve opens.
// Delays, control points and chamber responses are listening estimates.
export class JZ {
  private readonly dt;
  private readonly order = [1, 5, 3, 6, 2, 4];
  private readonly chambers = [0.971, 1.039, 0.994, 1.022, 0.982, 1.012];
  private readonly front;
  private readonly rear;
  private readonly cover;
  private readonly throttle;
  private readonly poppet;
  private readonly elbow;
  private readonly resonance;
  private readonly box;
  private readonly pipe;
  private readonly join;
  private readonly late;
  private cursor = 0;
  private offset = 0;
  private phase = 0;
  private speed = 820;
  private load = 0;
  private air = 0;
  private pulse = 0;
  private variance = 0;
  private weight = 1;
  private seed = 92462;
  private gas = 0;
  private rush = 0;
  private whine = 0;
  private push = 0;
  private first = 0;
  private second = 0;
  private valve = 0;
  private release = 0;
  private leading = 0;
  private trailing = 0;
  private soft = 0;
  private dry = 0;
  private wet = 0;
  engine = 0;
  exhaust = 0;
  constructor(rate: number) {
    this.dt = 1 / rate;
    this.front = new Resonance(rate, 377, 0.00247);
    this.rear = new Resonance(rate, 417, 0.00219);
    this.cover = new Resonance(rate, 802, 0.0017);
    this.throttle = new Resonance(rate, 514, 0.00197);
    this.poppet = new Resonance(rate, 1771, 0.00097);
    this.elbow = new Resonance(rate, 2466, 0.00064);
    this.resonance = new Resonance(rate, 239, 0.00437);
    this.box = new Resonance(rate, 109, 0.00815);
    this.pipe = new Resonance(rate, 464, 0.0026);
    // Approximately 3.6 m of hot pipe plus the shorter return
    // across the two branches of the exhaust manifold.
    this.join = new Float32Array(Math.round(rate * 0.0081));
    this.late = new Float32Array(Math.round(rate * 0.00073));
  }
  sample(rpm: number, load: number, charge: number, relief: number) {
    const dt = this.dt;
    this.speed += dt * 137 * (rpm - this.speed);
    this.load += dt * 123 * (load - this.load);
    this.air += dt * 18 * (this.load - this.air);
    this.push += dt * 45 * (charge - this.push);
    this.release += dt * 93 * (relief - this.release);
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const u = this.seed / 2147483648;
    this.whine += dt * 22660 * (u - this.whine);
    this.rush += dt * 6899 * (this.whine - this.rush);
    this.gas += dt * 2127 * (this.rush - this.gas);
    const jet = this.whine - this.gas;
    const bypass = ramp((this.speed - 3150) / 781) * this.push;
    const open = ramp((this.speed - 3780) / 585) * ramp(this.push / 0.72);
    this.valve += dt * (open > this.valve ? 19 : 8) * (open - this.valve);
    const one = this.push * (1 - 0.159 * this.valve);
    const two = 0.56 * bypass + 0.429 * this.valve;
    this.first += dt * (one > this.first ? 24 : 9) * (one - this.first);
    this.second += dt * (two > this.second ? 14 : 7) * (two - this.second);
    const pressure = 0.76 * this.first + 0.35 * this.second;
    const high = this.speed / 7600;
    const lift = Math.max(0, this.air - this.load);
    const previous = 6 * this.phase;
    this.phase = (this.phase + (dt * this.speed * (1 + this.variance * 0.0091)) / 120) % 1;
    const position = this.phase * 6;
    const step = Math.floor(position);
    const fired = step !== Math.floor(previous);
    const bank = this.order[step]!;
    if (fired) {
      this.variance = 0.39 * u + 0.61 * this.variance;
      this.weight = this.chambers[bank - 1]! * (1 + (0.143 - 0.063 * this.air) * u);
    }
    const fuel = (0.231 + 0.588 * this.load + 0.224 * pressure) * this.weight;
    this.pulse += dt * 1290 * (fuel - this.pulse);
    const impulse = fired ? fuel + lift * (0.634 + 0.33 * u) : 0;
    const front = bank <= 3 ? impulse : 0;
    const rear = bank > 3 ? impulse : 0;
    const crossover = this.late[this.offset]!;
    this.late[this.offset] = rear * (1 - this.valve);
    this.offset = (this.offset + 1) % this.late.length;
    const a = front + 0.916 * crossover;
    const b = rear * this.valve;
    const intake = this.throttle.ring(0.787 * impulse + this.rush * (0.037 + 0.05 * this.air));
    const block = this.cover.ring(0.748 * impulse + 0.047 * this.gas);
    const snap = Math.floor(previous + 0.323) !== Math.floor(position + 0.323);
    const cams = this.poppet.ring(snap ? (0.126 + 0.255 * high) * (0.926 + 0.354 * u) : 0.02 * jet);
    const passage = this.elbow.ring(
      jet * (0.052 * pressure + 0.18 * this.release + 0.058 * bypass),
    );
    const c = circle * position;
    const push = Math.cos(c - 0.43 + 0.163 * Math.sin(c + 0.277) + 0.059 * this.gas);
    const flutter = (this.rush - this.gas) * (0.751 + 0.249 * push);
    this.leading = (this.leading + dt * (561 + 412 * high + 869 * this.first + 138 * this.gas)) % 1;
    this.trailing =
      (this.trailing + dt * (422 + 489 * high + 1058 * this.second + 147 * this.rush)) % 1;
    const compressor =
      (0.033 + 0.077 * flutter) *
      (this.first * Math.cos(circle * this.leading) +
        0.86 * this.second * Math.cos(circle * this.trailing));
    const breath =
      jet * (0.207 * pressure + 0.147 * this.air + 0.88 * this.release) +
      flutter * (0.16 + this.second * 0.27) +
      0.352 * passage;
    const underhood =
      0.394 * intake +
      0.341 * block +
      0.363 * cams +
      compressor +
      breath +
      this.pulse *
        (0.418 * push + 0.127 * Math.sin(2 * c + 0.915) + 0.093 * Math.sin(1.5 * c - 0.817));
    this.dry += dt * 103 * (underhood - this.dry);
    this.engine = 0.246 * Math.tanh(underhood - this.dry);
    const turbine = 0.381 * this.front.ring(a) + 0.406 * this.rear.ring(b);
    this.soft += dt * 10281 * ((0.812 - 0.175 * pressure) * (a + b) - this.soft);
    const source = this.soft + 0.028 * turbine + 0.057 * this.gas * (0.36 + this.air);
    const outlet = this.join[this.cursor]!;
    this.join[this.cursor] = source;
    this.cursor = (this.cursor + 1) % this.join.length;
    const floor = this.box.ring(outlet);
    const bore = this.resonance.ring(outlet);
    const tip = this.pipe.ring(outlet + 0.025 * flutter * this.air);
    const order =
      0.631 * push +
      (0.147 + 0.113 * this.valve) * Math.sin(2 * c - 0.426) +
      (0.112 - 0.035 * high) * Math.sin(c * 0.5 + 0.592) +
      0.112 * Math.cos(c / 3 - 0.176) +
      0.076 * Math.cos(3 * c - 0.997);
    const turbulence =
      (0.678 * this.gas + 0.234 * this.rush + 0.072 * this.whine) *
      (0.392 + this.air + 1.14 * lift);
    const total =
      0.713 * floor +
      0.394 * bore +
      0.332 * tip +
      0.241 * turbine +
      order * this.pulse +
      turbulence;
    this.wet += dt * 117 * (total - this.wet);
    this.exhaust = 0.267 * Math.tanh(total - this.wet);
  }
}

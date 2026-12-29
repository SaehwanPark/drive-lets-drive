import { Resonance } from './combustion';

// US 991.1 4S, 3.8 direct injection, two inlet lengths, independent
// three-into-one banks. Ignition 1-6-2-4-3-5, 120 degrees apart.
// Delay, two-stage changeover and filter values are listening estimates.
const firing = [1, 6, 2, 4, 3, 5] as const;
const chargeByBore = [1.021, 0.987, 0.971, 1.007, 1.018, 0.992];
const passages = [0.00362, 0.00331, 0.00308, 0.00371, 0.00342, 0.00316];

class Side {
  private readonly pipe;
  private readonly box;
  private readonly pair;
  private readonly wall;
  private readonly buffer;
  private air = 0;
  private index = 0;
  private readonly escape;
  constructor(rate: number, offset: number) {
    this.pipe = new Resonance(rate, 217 + offset, 0.00447);
    this.box = new Resonance(rate, 107 - offset * 0.5, 0.00742);
    this.pair = new Resonance(rate, 445 - offset * 1.36, 0.00215);
    this.wall = new Resonance(rate, 879 + offset, 0.00117);
    this.escape = Math.exp(-1 / (rate * 0.00183));
    this.buffer = new Float32Array(Math.ceil(rate * 0.005));
  }
  route(samples: number, pressure: number) {
    // Distribute each firing between adjacent samples at fractional delay.
    const n = Math.floor(samples);
    const a = (this.index + n) % this.buffer.length;
    const b = (a + 1) % this.buffer.length;
    const remainder = samples - n;
    this.buffer[a] = this.buffer[a]! + pressure * (1 - remainder);
    this.buffer[b] = this.buffer[b]! + pressure * remainder;
  }
  emit(flow: number, heat: number) {
    const event = this.buffer[this.index]!;
    this.buffer[this.index] = 0;
    this.index = (this.index + 1) % this.buffer.length;
    this.air = this.air * this.escape + event;
    const hiss = this.air * flow;
    const collector = this.pipe.ring(event + 0.131 * hiss);
    const drum = this.box.ring(event);
    const tips = this.pair.ring(event + 0.067 * hiss);
    const metal = this.wall.ring(event);
    return (
      drum * 0.386 +
      collector * 0.536 +
      tips * (0.201 + 0.189 * heat) +
      metal * (0.072 + 0.094 * heat) +
      0.206 * hiss
    );
  }
}

export class MA103 {
  engine = 0;
  exhaust = 0;
  private readonly bankA;
  private readonly bankB;
  private readonly line;
  private readonly long;
  private readonly short;
  private readonly injector;
  private readonly chamber;
  private readonly valve;
  private readonly rate;
  private readonly close;
  private readonly runner;
  private readonly noise;
  private readonly aspirate;
  private readonly highPass;
  private readonly delays;
  private index = 5;
  private phase = 0;
  private seed = 991103;
  private rpm = 920;
  private charge = 0.23;
  private velocity = 0;
  private flap = 0;
  private draft = 0;
  private hiss = 0;
  private low = 0;
  private back = 0;
  private mean = 0;
  private meanTail = 0;

  constructor(rate: number) {
    this.rate = rate;
    const pole = (hz: number) => 1 - Math.exp((-Math.PI * 2 * hz) / rate);
    this.close = pole(35);
    this.runner = pole(6);
    this.noise = pole(1120);
    this.aspirate = pole(4180);
    this.highPass = pole(21);
    this.delays = passages.map((seconds) => seconds * rate);
    this.bankA = new Side(rate, 4);
    this.bankB = new Side(rate, -7);
    this.line = new Resonance(rate, 324, 0.00291);
    this.long = new Resonance(rate, 186, 0.00373);
    this.short = new Resonance(rate, 569, 0.00229);
    this.injector = new Resonance(rate, 3189, 0.00049);
    this.valve = new Resonance(rate, 1822, 0.00093);
    this.chamber = new Resonance(rate, 751, 0.00197);
  }
  sample(rpm: number, load: number) {
    this.rpm += (rpm - this.rpm) * this.close;
    this.velocity += (load - this.velocity) * this.close;
    const heat = Math.min(1, this.rpm / 7540);
    const open =
      Math.max(0, Math.min(1, (this.rpm - 3910) / 730)) * Math.min(1, 0.14 + 1.39 * this.velocity);
    this.flap += this.runner * (open - this.flap);
    this.seed = (Math.imul(22695477, this.seed) + 1) | 0;
    const jitter = this.seed / 2147483648;
    this.draft += this.noise * (jitter - this.draft);
    this.hiss += this.aspirate * (jitter - this.hiss);
    this.low += this.runner * (this.hiss - this.low);

    const before = this.phase;
    const next = before + this.rpm / (20 * this.rate);
    const burn = next >= 1;
    this.phase = burn ? next - 1 : next;
    if (burn) {
      this.index = (this.index + 1) % 6;
      const cylinder = firing[this.index]!;
      const instability = (0.147 - 0.069 * heat) * jitter + 0.39 * this.low;
      this.charge = chargeByBore[cylinder - 1]! * (1 + instability) * (0.25 + 0.75 * this.velocity);
      const pipe = cylinder <= 3 ? this.bankA : this.bankB;
      const delay = this.delays[cylinder - 1]! * (1.074 - 0.113 * heat + 0.01 * jitter);
      pipe.route(delay, this.charge);
    }
    // On lift the ports quiet first while the chambers keep ringing
    // and both exhaust lines empty. Mechanical ticks lead the next firing.
    const injection = before < 0.753 && next >= 0.753;
    const seat = before < 0.494 && next >= 0.494;
    const impact = burn ? this.charge : 0;
    const inrush = seat ? this.charge : 0;
    const head = this.chamber.ring(impact);
    const direct = this.injector.ring(
      injection ? (0.211 + 0.353 * this.velocity) * (1 + 0.28 * jitter) : 0,
    );
    const tap = this.valve.ring(inrush);
    const resonance = this.long.ring(inrush);
    const inlet = this.short.ring(inrush + 0.027 * this.hiss * this.velocity);
    const draw = this.line.ring(impact + 0.084 * this.velocity * this.draft);
    const intake =
      draw * 0.39 + resonance * (0.52 - 0.38 * this.flap) + inlet * (0.112 + 0.44 * this.flap);
    const cover = (0.29 + 0.147 * heat) * head + 0.161 * tap + 0.137 * direct;
    const wind = (this.hiss - this.draft) * this.velocity * (0.061 + 0.207 * heat);
    const block = Math.tanh(1.32 * (cover + intake + wind) * (1 + 0.21 * this.draft));

    const a = this.bankA.emit(this.draft, heat);
    const b = this.bankB.emit(this.draft, heat);
    const pressure = (a + 0.952 * b) * (1 + 0.112 * this.hiss);
    this.back += this.aspirate * (pressure - this.back);
    const tail = Math.tanh(1.26 * this.back);
    this.mean += this.highPass * (block - this.mean);
    this.meanTail += this.highPass * (tail - this.meanTail);
    this.engine = 0.201 * (block - this.mean);
    this.exhaust = 0.211 * (tail - this.meanTail);
  }
}

import { Resonance } from '../../../src/audio/motor/combustion';

const tau = 2 * Math.PI;
const pulse = [1.04, 0.944, 0.716, 0.652] as const;
const time = [0, 0.00008, 0.00162, 0.00145] as const;

// Each primary is excited in 720 degree phase space. The intake port
// opens on crank time while each exhaust valve has its own transfer time.
export class Ports {
  private phase = 0;
  private shaft = 0;
  private bias = 0;
  private rpm = 860;
  private fuel = 0;
  private intake = 0;
  private port = 0;
  private release = 0;
  private seed = 7932;
  private tip = 0;
  private breath = 0;
  private wind = 0;
  private rumble = 0;
  private metallic = 0;
  private mean = 0;
  private flow = 0;
  private tail = 0;
  private cycle = 0;
  private readonly stack;
  private readonly turbine;
  private readonly portBody;
  private readonly liner;
  engine = 0;
  exhaust = 0;
  constructor(private rate: number) {
    this.stack = new Resonance(rate, 131, 0.0061);
    this.turbine = new Resonance(rate, 338, 0.0031);
    this.portBody = new Resonance(rate, 534, 0.0029);
    this.liner = new Resonance(rate, 2163, 0.00086);
  }
  sample(target: number, load: number, boost: number, relief: number) {
    const dt = 1 / this.rate;
    this.rpm += (target - this.rpm) * dt * 153;
    this.fuel += (load - this.fuel) * dt * 155;
    this.intake += (load - this.intake) * dt * 81;
    this.port += (boost - this.port) * dt * 61;
    this.release += (relief - this.release) * dt * 148;
    this.seed = (Math.imul(1664525, this.seed) + 1013904223) | 0;
    const noise = this.seed / 2147483648;
    this.wind += (noise - this.wind) * dt * 117;
    this.tip += (noise - this.tip) * dt * 14700;
    this.breath += (noise - this.breath) * dt * 3610;
    const gain = 0.043 * this.wind + this.bias;
    const freq = this.rpm / 120;
    const p = this.phase;
    const next = p + dt * freq * (1 + gain);
    const fire = Math.floor(next * 4) !== Math.floor(p * 4);
    this.phase = next >= 1 ? next - 1 : next;
    if (fire) {
      this.bias = noise * (0.012 - 0.007 * this.fuel);
      this.cycle = 1 + 0.121 * noise;
    }
    // Rounded pressure wave with a leading edge and a reflected rarefaction.
    let sum = 0;
    for (let i = 0; i < 4; i++) {
      const a = this.phase - i * 0.25 - freq * time[i]!;
      const x = a - Math.round(a);
      const envelope = 1 / (1 + 1153 * x * x);
      sum += pulse[i]! * envelope * (0.94 + Math.sin(tau * 3 * x) - 0.23 * Math.cos(tau * 5 * x));
    }
    const angle = this.phase * tau;
    const stroke = Math.sin(angle * 4);
    const core = 0.554 * stroke + 0.171 * Math.sin(8 * angle - 0.74);
    const sides =
      0.17 * Math.sin(2 * angle) +
      0.165 * Math.sin(3 * angle - 0.44) +
      0.154 * Math.sin(angle + 0.34);
    const hit = fire ? this.cycle : 0;
    const thud = this.stack.ring(hit) * 0.113 + this.turbine.ring(hit) * 0.151;
    const mix = 1.31 * (sum - 0.21) + core + sides + thud;
    this.rumble += (mix - this.rumble) * dt * 8560;
    this.mean += (this.rumble - this.mean) * dt * 110;
    this.tail +=
      dt *
      4450 *
      ((this.rumble - this.mean) * (0.561 + 0.769 * this.fuel + 0.265 * this.port) - this.tail);
    this.exhaust = 0.231 * Math.tanh(this.tail);
    const speed = this.rpm / 8000;
    this.shaft += dt * (821 + 490 * speed + 1721 * this.port + 434 * this.wind);
    this.shaft -= Math.floor(this.shaft);
    const air = this.tip - this.breath;
    const blade = Math.sin(tau * this.shaft);
    const metal = this.liner.ring(hit) * (0.034 + 0.063 * speed);
    const hiss = air * (0.013 + 0.077 * this.intake + 0.056 * this.port + 0.43 * this.release);
    const hammer = this.portBody.ring(hit) * (0.022 + 0.076 * this.intake);
    const breath =
      (core +
        0.71 * sides +
        0.14 * Math.sin(angle * 5 + 0.92) +
        0.125 * Math.sin(12 * angle - 0.31)) *
      (0.137 + 0.253 * this.intake);
    const compressor = this.port * (0.007 + 0.028 * this.breath) * blade;
    this.metallic += (hammer + hiss + metal + breath + compressor - this.metallic) * dt * 16850;
    this.flow += (this.metallic - this.flow) * dt * 173;
    this.engine = 0.243 * Math.tanh((this.metallic - this.flow) * 2.79);
  }
}

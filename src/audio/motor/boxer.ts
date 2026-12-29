import { Resonance } from './combustion';

const tau = Math.PI * 2;

// Resolve the 1-3 / 2-4 crossover at a common short up-pipe before
// feeding the turbine. The unboosted charge is not pitch shifted.
export class Boxer {
  private readonly line;
  private readonly pulses;
  private readonly silencer;
  private recirculation = 0;
  private readonly box;
  private readonly valve;
  private readonly bell;
  private readonly pit;
  private pos = 0;
  private cycle = 0;
  private speed = 880;
  private charge = 0;
  private air = 0;
  private intake = 0;
  private foot = 0;
  private lift = 0;
  private seed = 132;
  private slow = 0;
  private wash = 0;
  private surge = 0;
  private last = 0;
  private dc = 0;
  private exhaustDc = 0;
  private ring = 0;
  private jitter = 0;
  private rev = 0;
  engine = 0;
  exhaust = 0;
  constructor(protected readonly rate: number) {
    this.line = new Float32Array(Math.round(rate * 0.00153));
    this.pulses = new Float32Array(this.line.length);
    this.silencer = new Resonance(rate, 109, 0.0091);
    this.bell = new Resonance(rate, 181, 0.0047);
    this.pit = new Resonance(rate, 361, 0.0034);
    this.box = new Resonance(rate, 651, 0.0026);
    this.valve = new Resonance(rate, 1928, 0.0011);
  }
  // Intake flow changes sign across the two banks at each pair of port openings.
  // Thermal noise is shaped by gap, then loses the high edge in the plenum.
  private stem = 0;
  private velocity = 0;
  private pressure = 0;
  private click = 0;
  private flutter = 0;
  protected coupling(a: number, fire: number, charge: number, noise: number, rpm: number) {
    const dt = 1 / this.rate;
    this.stem += dt * 1040 * (Math.tanh(3.2 * Math.sin(a + 0.15)) - this.stem);
    this.click = fire ? fire * (0.82 + noise * 0.18) : this.click * (1 - 1390 * dt);
    this.flutter += (noise - this.flutter) * dt * 690;
    this.air += Math.min(1, dt * 16800) * (noise - this.air);
    const jet = (this.air - this.flutter) * (0.158 + 0.614 * this.click + 0.227 * charge);
    const pulse =
      0.27 * Math.sin(2 * a + 0.37) +
      0.464 * this.stem * Math.sin(4 * a - 0.48) +
      0.117 * Math.sin(3 * a - 0.62) +
      0.258 * Math.sin(a + 0.623);
    const mode = 2 * Math.PI * 413 * dt;
    this.velocity += mode * (pulse - this.pressure - 0.689 * this.velocity);
    this.pressure += mode * this.velocity;
    return 0.64 * pulse + 0.41 * this.pressure + jet * (0.47 + rpm / 12700) + this.click * 0.47;
  }
  sample(rpm: number, load: number, boost: number, release: number) {
    const dt = 1 / this.rate;
    this.speed += (rpm - this.speed) * dt * 180;
    this.foot += (load - this.foot) * dt * 192;
    this.intake += (load - this.intake) * dt * 59;
    this.charge += (boost - this.charge) * dt * 42;
    this.lift += (release - this.lift) * dt * 139;
    this.seed = (Math.imul(1103515245, this.seed) + 12345) | 0;
    const gas = this.seed / 2147483648;
    this.slow += (gas - this.slow) * dt * 187;
    this.wash += (gas - this.wash) * dt * 2500;
    this.air += (gas - this.air) * Math.min(1, dt * 13800);
    const hiss = this.air - this.wash;
    const previous = this.cycle;
    this.cycle += ((dt * this.speed) / 120) * (1 + 0.044 * this.slow + this.jitter);
    const fire = Math.floor(4 * this.cycle) !== Math.floor(previous * 4);
    if (this.cycle >= 1) this.cycle -= 1;
    if (fire) this.jitter = gas * (0.013 - 0.009 * this.foot);
    const cylinder = this.cycle * 4;
    const hot = cylinder < 2;
    const theta = this.cycle * tau;
    const head =
      Math.sin(4 * theta) + 0.44 * Math.sin(8 * theta - 0.96) + 0.19 * Math.sin(12 * theta - 0.26);
    const wake = this.line[this.pos]!;
    this.surge += dt * 549 * (Number(hot) - this.surge);
    this.line[this.pos] = head * (1 - this.surge);
    // Send the second bank through the crossover before exciting the
    // tail volume. Keep the firing clock at the engine end of the pipe.
    const beat = fire ? (1 + 0.106 * gas) * (cylinder % 2 < 1 ? 1 : 0.893) : 0;
    const arriving = (hot ? beat : 0) + this.pulses[this.pos]!;
    this.pulses[this.pos] = hot ? 0 : 0.73 * beat;
    const low = this.silencer.ring(arriving);
    if (++this.pos === this.line.length) this.pos = 0;
    const merged = head * this.surge + 0.72 * wake;
    const impulse = fire ? (hot ? 1 : 0.62) * (1 + 0.137 * gas) : 0;
    const pipe = this.bell.ring(impulse) * 0.31 + this.pit.ring(impulse) * 0.275;
    const alternating =
      0.18 * Math.sin(theta * 2 + 0.7) +
      0.159 * Math.sin(theta * 3 - 0.42) +
      0.131 * Math.sin(theta + 0.2);
    const extra = this.coupling(theta, impulse, this.charge, gas, this.speed);
    const bore =
      merged +
      0.26 * head +
      pipe +
      alternating +
      0.46 * extra +
      (0.238 - 0.117 * this.intake) * low;
    this.ring += dt * 7060 * ((0.383 + 0.529 * this.foot + 0.233 * this.charge) * bore - this.ring);
    this.exhaustDc += dt * 105 * (this.ring - this.exhaustDc);
    this.exhaust = 0.236 * Math.tanh(this.ring - this.exhaustDc);
    const t = this.speed / 8000;
    this.rev += dt * (630 + 1307 * this.charge + 448 * t + 246 * this.slow);
    this.rev -= Math.floor(this.rev);
    // An enclosed return path keeps the throttle-lift rush at the nose.
    // Time constants are listening estimates for the standard plumbing.
    this.recirculation += dt * 6800 * (hiss - this.recirculation);
    const rush =
      hiss * (0.044 + 0.051 * t + 0.056 * this.charge) +
      this.lift * (0.125 * hiss + 0.422 * this.recirculation);
    const knock = this.valve.ring(fire ? 0.614 + 0.17 * gas : 0) * (0.037 + 0.05 * t);
    const resonator = this.box.ring(fire ? 1 : 0);
    const block =
      (0.069 + 0.11 * this.intake) *
      (head + extra + 0.22 * pipe + 0.213 * resonator + 0.18 * Math.sin(theta * 2));
    const whine = Math.sin(this.rev * tau) * this.charge * (0.005 + 0.013 * this.wash);
    this.last += Math.min(1, dt * 12740) * (block + knock + rush + whine - this.last);
    this.dc += dt * 119 * (this.last - this.dc);
    this.engine = 0.24 * Math.tanh(3.24 * (this.last - this.dc));
  }
}

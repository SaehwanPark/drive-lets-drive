import { Resonance } from './combustion';

// Six-speed US hatch. The head incorporates a very short exhaust
// collector. Pulse travel, resonance, cam blend and flutter are estimates.
export class EA888 {
  engine = 0;
  exhaust = 0;
  private readonly tick;
  private readonly casting;
  private readonly inlet;
  private readonly scroll;
  private readonly rear;
  private readonly flap;
  private readonly runner;
  private readonly h;
  private readonly smooth;
  private readonly turbine;
  private readonly jet;
  private readonly a;
  private readonly b;
  private readonly c;
  private readonly pipe;
  private ptr = 0;
  private phase = 0;
  private seed = 90553;
  private firing = 3;
  private irregularity = 1;
  private gate = 0;
  private air = 0;
  private wake = 0;
  private swirl = 0;
  private frontDC = 0;
  private backDC = 0;

  constructor(rate: number) {
    this.h = 1 / (30 * rate);
    this.smooth = 1 - Math.exp(-1 / (0.009 * rate));
    this.turbine = 1 - Math.exp((-2 * Math.PI * 785) / rate);
    this.jet = 1 - Math.exp((-2 * Math.PI * 3610) / rate);
    this.casting = new Resonance(rate, 474, 0.00182);
    this.inlet = new Resonance(rate, 292, 0.0032);
    this.tick = new Resonance(rate, 2440, 0.00061);
    this.scroll = new Resonance(rate, 993, 0.00142);
    this.rear = new Resonance(rate, 184, 0.00271);
    this.flap = new Resonance(rate, 327, 0.00194);
    this.runner = new Resonance(rate, 1487, 0.00103);
    // A common pipe, rear box and two unequal pairs of outer/inner exits.
    // Write the furthest path last, reusing its tap as the delay index.
    const m = Math.round(0.00823 * rate);
    this.pipe = new Float32Array(m);
    this.a = m - Math.round(0.00707 * rate);
    this.b = m - Math.round(0.00738 * rate);
    this.c = m - Math.round(0.00786 * rate);
  }

  sample(rpm: number, load: number, charge: number, relief: number) {
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const noise = this.seed / 2147483648;
    this.gate += this.smooth * (load - this.gate);
    this.air += this.jet * (noise - this.air);
    this.swirl += this.turbine * (this.air - this.swirl);
    const rush = this.air - this.swirl;
    const fast = Math.min(1, rpm / 6800);
    const longLift = Math.min(1, Math.max(0, (rpm - 3050) / 1030));
    const work = 0.185 + 0.087 * fast + 0.55 * this.gate + 0.224 * charge;
    const previous = this.phase;
    this.phase += rpm * this.h;
    let strike = 0;
    if (this.phase >= 1) {
      this.phase -= 1;
      this.firing = (this.firing + 1) & 3;
      // 1–3–4–2 casting transfer. The two ends are further from the plenum.
      const end = this.firing % 2 === 0;
      this.irregularity = (end ? 0.954 : 1.046) + noise * (0.131 - 0.07 * this.gate);
      strike = this.irregularity;
    }
    const p = this.phase;
    const inject = previous < 0.857 && p >= 0.857 ? 1 : 0;
    const ex = previous < 0.682 && p >= 0.682 ? this.irregularity : 0;
    const t = p * Math.PI * 2;
    const order = Math.sin(t);
    const higher = Math.sin(2 * t + 0.29);
    const shape = 1 / (1 + 39 * (p - 0.124) ** 2);
    const induction = this.inlet.ring(strike) + 0.31 * this.casting.ring(strike - 0.34 * ex);
    const lifter = this.tick.ring(inject + 0.52 * ex);
    const hiss = this.runner.ring(rush * this.jet);
    const motor =
      work *
        ((0.074 * order + 0.028 * higher + 0.051 * shape) * this.irregularity +
          0.072 * induction +
          (0.021 + 0.084 * shape) * rush) +
      0.023 * lifter +
      (hiss + 0.37 * rush) * (0.023 * charge + 0.105 * relief);
    this.frontDC += this.smooth * 0.37 * (motor - this.frontDC);
    this.engine = 0.265 * Math.tanh((motor - this.frontDC) / 0.265);

    const blow = this.scroll.ring(ex);
    const expansion = this.rear.ring(ex);
    const chamber = this.flap.ring(ex) * (0.016 + 0.028 * longLift);
    const pressure =
      (0.102 * Math.sin(t + 1.47) -
        0.037 * higher +
        0.046 * blow +
        0.078 * expansion +
        chamber +
        (0.116 + 0.094 * shape) * this.swirl) *
      work;
    this.wake += this.turbine * (pressure - this.wake);
    const line = this.pipe;
    const i = this.ptr;
    const n = line.length;
    const pairL = line[(i + this.a) % n]! + line[(i + this.c) % n]!;
    const pairR = line[(i + this.b) % n]! + line[i]!;
    line[i] = this.wake;
    this.ptr = (i + 1) % n;
    const atTip = 0.25 * (pairL + pairR);
    this.backDC += this.smooth * 0.36 * (atTip - this.backDC);
    this.exhaust = 0.254 * Math.tanh((atTip - this.backDC) / 0.254);
  }
}

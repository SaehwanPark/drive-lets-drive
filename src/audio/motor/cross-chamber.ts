import { Resonance } from './combustion';

// Domestic 3 L transverse six. A 30 degree crank-pin offset on the
// 90 degree vee gives a 120 degree cadence. Each bank sees half the
// frequency. The paths join before the single silencer feeds both tips.
const tau = Math.PI * 2;
export class CrossChamber {
  private readonly dt;
  private readonly branch;
  private readonly centre;
  private readonly can;
  private readonly wall;
  private readonly runner;
  private readonly crossover;
  private readonly trumpet;
  private readonly valve;
  private readonly port;
  private readonly induction;
  private readonly delay;
  private readonly breath;
  private readonly rates = [1, 0.984, 1.027, 0.97, 1.013, 0.986];
  private at = 0;
  private seed = 301996;
  private rpm = 850;
  private air = 0;
  private load = 0;
  private pulse = 0;
  private lobe = 0;
  private valveOpen = false;
  private hot = false;
  private flap = 0;
  private lift = 0;
  private flutter = 0;
  private mist = 0;
  private inletAir = 0;
  private cycle = 0;
  private turbulence = 0;
  private noise = 0;
  private exhaustMean = 0;
  private chamberMean = 0;
  private deck = 0;
  private throttle = 0;
  engine = 0;
  exhaust = 0;
  constructor(rate: number) {
    this.dt = 1 / rate;
    this.port = new Resonance(rate, 941, 0.00118);
    this.induction = new Resonance(rate, 1732, 0.00082);
    this.branch = new Resonance(rate, 178, 0.0074);
    this.centre = new Resonance(rate, 312, 0.0045);
    this.can = new Resonance(rate, 118, 0.0097);
    this.wall = new Resonance(rate, 522, 0.0033);
    this.runner = new Resonance(rate, 583, 0.0032);
    this.crossover = new Resonance(rate, 773, 0.0021);
    this.trumpet = new Resonance(rate, 1453, 0.00128);
    this.valve = new Resonance(rate, 3284, 0.00066);
    // Estimated unequal time of flight in the runners, and one
    // round trip from the divider glass to the intake and back.
    this.delay = new Float32Array(Math.round(0.00069 * rate));
    this.breath = new Float32Array(Math.round(0.00224 * rate));
  }

  sample(speed: number, load: number) {
    const h = this.dt;
    this.rpm += (speed - this.rpm) * h * 192;
    this.load += (load - this.load) * h * 166;
    this.air += (load - this.air) * h * (load > this.air ? 71 : 42);
    // The intake shutter is separate from the high cam. The small
    // hysteresis and load-based changeover are audible design choices,
    // not ECU calibration or a change to the engine simulation.
    if (this.rpm > 4800) this.valveOpen = true;
    else if (this.rpm < 4740) this.valveOpen = false;
    const engagement = 5780 + 420 * (1 - this.air);
    if (this.rpm > engagement && this.air > 0.43) this.hot = true;
    else if (this.rpm < engagement - 151 || this.air < 0.2) this.hot = false;
    this.flap += ((this.valveOpen ? 1 : 0) - this.flap) * h * 52;
    this.lift += ((this.hot ? 1 : 0) - this.lift) * h * 38;
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const random = this.seed / 2147483648;
    this.turbulence += (random - this.turbulence) * h * 2570;
    this.noise += (random - this.noise) * h * 11900;
    const hiss = this.noise - this.turbulence;
    const v = this.rpm / 8000;
    const last = this.lobe;
    this.lobe += ((this.rpm * h) / 20) * (1 + this.flutter);
    const fire = Math.floor(last) !== Math.floor(this.lobe);
    const draw = Math.floor(last + 0.38) !== Math.floor(this.lobe + 0.38);
    if (this.lobe >= 6) this.lobe -= 6;
    const index = Math.floor(this.lobe);
    const bank = index % 2 ? -1 : 1;
    if (fire) {
      this.flutter = (0.013 - 0.009 * Math.min(v, 1)) * random;
      this.cycle += (random - this.cycle) * 0.23;
      this.pulse = this.rates[index]! * (1 + 0.154 * random + 0.18 * this.cycle);
    }

    const theta = tau * this.lobe;
    // Slowly correlated variation at the common outlet and high
    // velocity noise during each intake stroke break up a steady note.
    this.mist += (this.turbulence - this.mist) * h * 431;
    this.inletAir += (hiss - this.inletAir) * h * 6170;
    const rush = (this.turbulence - this.mist) * (0.58 + 0.38 * v);
    const split = Math.sin(theta * 0.5 + 0.617);
    const order = Math.sin(theta);
    const first = this.pulse * (0.281 + 0.719 * this.load);
    const hit = fire ? first : 0;
    const k = this.at % this.delay.length;
    const plume = bank > 0 ? hit : 0;
    const joined = plume + this.delay[k]!;
    this.delay[k] = bank < 0 ? hit : 0;
    const secondary = this.branch.ring(bank * hit);
    const caseTone =
      this.can.ring(joined) + 0.56 * this.centre.ring(joined) + 0.41 * this.wall.ring(joined);
    const tip =
      first *
      (0.469 * order +
        0.148 * Math.sin(theta * 2 - 0.67) +
        0.076 * Math.sin(theta * 3 + 0.85) +
        0.22 * split);
    const rasp = this.port.ring((0.028 + 0.068 * this.load) * rush * (0.74 + 0.37 * order));
    const soot = (0.29 + 0.75 * this.air) * rush * (0.89 + 0.43 * order + 0.16 * split);
    const pressure = Math.tanh(
      1.09 * (0.426 * caseTone + 0.193 * secondary + tip + soot + 0.46 * rasp),
    );
    this.exhaustMean += h * 153 * (pressure - this.exhaustMean);
    this.exhaust = 0.242 * (pressure - this.exhaustMean);

    // Each three-cylinder bank fills its own small chamber.
    // Couple the plenums at 4,800. Keep gas release on throttle lift
    // independent from the intake ring-down and the valve-train ticks.
    const intake = draw ? this.pulse : 0;
    const sides = this.runner.ring(bank * intake + 0.012 * this.turbulence);
    const common = this.crossover.ring(intake + 0.014 * hiss);
    const lift = this.trumpet.ring(intake + 0.029 * hiss);
    const click = this.valve.ring(hit + 0.0082 * this.turbulence);
    const horn =
      (0.346 - 0.206 * this.flap) * sides +
      (0.129 + 0.243 * this.flap) * common +
      (0.068 + 0.39 * this.lift) * lift;
    const jet = this.induction.ring(
      (0.017 + 0.055 * this.lift) * this.inletAir * (1 - 0.45 * order),
    );
    const breath =
      this.air *
      (0.91 * horn +
        (0.16 + 0.58 * v + 0.37 * this.lift) * (hiss - 0.37 * this.inletAir) +
        0.68 * jet);
    const cast = first * (0.179 * order + 0.157 * split + 0.071 * Math.sin(2 * theta + 0.14));
    const slot = this.at % this.breath.length;
    this.at = (this.at + 1) % (this.breath.length * this.delay.length);
    const reflection = this.breath[slot]!;
    this.breath[slot] = breath;
    this.throttle +=
      (breath + 0.164 * reflection + 0.082 * click + cast - this.throttle) * h * 16300;
    this.deck += h * 216 * (this.throttle - this.deck);
    const inlet = Math.tanh(1.43 * (this.throttle - this.deck));
    this.chamberMean += h * 92 * (inlet - this.chamberMean);
    this.engine = 0.229 * (inlet - this.chamberMean);
  }
}

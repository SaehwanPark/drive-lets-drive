import { Resonance } from './combustion';

// One 720 degree cycle, six events spaced 120 degrees, two banks of three.
// The spread follows 1-6-2-4-3-5. These are authored relative pressures,
// not measured cylinder or boost data.
const cylinders = [1, 0.93, 1.09, 0.94, 0.96, 1.07];
const tau = Math.PI * 2;
export class RearSix {
  protected event = 0;
  protected rpm = 850;
  protected air = 0;
  private fill = 0;
  protected charge = 0;
  protected bleed = 0;
  private wander = 0;
  private power = 0;
  private rotor = 0;
  private dust = 0;
  private grain = 0;
  private flutter = 0;
  private seed = 731;
  private pressure = 0;
  private chamber = 0;
  private dc = 0;
  private mean = 0;
  protected readonly inv;
  private readonly caseWall;
  private readonly horn;
  private readonly valve;
  private readonly vent;
  private readonly chamberA;
  private readonly chamberB;
  private readonly pair;
  private readonly shell;
  exhaust = 0;
  engine = 0;
  constructor(
    rate: number,
    protected readonly turbo: boolean,
  ) {
    this.inv = 1 / rate;
    this.caseWall = new Resonance(rate, turbo ? 418 : 573, 0.00154);
    this.horn = new Resonance(rate, turbo ? 837 : 1311, 0.00152);
    this.valve = new Resonance(rate, turbo ? 2445 : 3260, 0.00085);
    this.vent = new Resonance(rate, turbo ? 1930 : 2580, 0.0006);
    this.chamberA = new Resonance(rate, turbo ? 146 : 196, 0.0057);
    this.chamberB = new Resonance(rate, turbo ? 331 : 429, 0.00254);
    this.pair = new Resonance(rate, turbo ? 115 : 222, 0.0038);
    this.shell = new Resonance(rate, turbo ? 783 : 978, 0.00172);
  }
  sample(speed: number, load: number, charge: number, relief: number) {
    const dt = this.inv;
    this.rpm += dt * 223 * (speed - this.rpm);
    this.air += dt * (this.turbo ? 76 : 126) * (load - this.air);
    this.fill += dt * 172 * (load - this.fill);
    this.charge += dt * 67 * (charge - this.charge);
    this.bleed += dt * 109 * (relief - this.bleed);
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const x = this.seed / 2147483648;
    this.dust += dt * 15460 * (x - this.dust);
    this.grain += dt * 3950 * (this.dust - this.grain);
    this.flutter += dt * 456 * (this.grain - this.flutter);
    const hiss = this.dust - this.grain;
    const middle = this.grain - this.flutter;
    const lift = Math.max(0, Math.min(1, (this.rpm - 4060) / 3450));
    const previous = this.event;
    const next = previous + ((this.rpm * dt) / 20) * (1 + 0.147 * this.flutter + this.wander);
    this.event = next >= 6 ? next - 6 : next;
    const index = Math.floor(this.event);
    const side = index % 2 ? -1 : 1;
    const fire = Math.floor(previous) !== Math.floor(next);
    if (fire) {
      this.power = cylinders[index]! * (1 + 0.31 * x + 0.28 * middle);
      this.wander = x * (0.022 - 0.013 * lift);
    }
    const inlet = Math.floor(previous + 0.34) !== Math.floor(next + 0.34) ? this.power : 0;
    const tick = Math.floor(previous + 0.71) !== Math.floor(next + 0.71) ? 0.8 + 0.2 * x : 0;
    const push = fire ? this.power : 0;
    const a = tau * this.event;
    const rotor = Math.sin(a) + 0.22 * Math.sin(a * 3 - 0.73);
    const pair = 0.31 * Math.sin(0.5 * a + 0.46) + 0.21 * Math.sin(1.5 * a - 0.27);
    const rasp = Math.sin(2 * a + 0.49);
    const shaft = rotor + pair + rasp * (this.turbo ? 0.45 : 0.66);
    const caseWall = this.caseWall.ring(inlet + 0.043 * middle);
    const horn = this.horn.ring(inlet * (1 + 0.15 * side) + 0.029 * hiss);
    const valve = this.valve.ring(tick);
    const jet = this.vent.ring(0.058 * hiss);
    this.rotor += (910 + 2100 * this.charge + middle * 362) * dt;
    this.rotor -= Math.floor(this.rotor);
    const induction = this.turbo
      ? this.charge * (0.075 * Math.sin(tau * this.rotor) + jet + 0.22 * hiss) +
        this.bleed * (jet * 2.1 + 0.94 * hiss + 0.77 * middle)
      : lift * this.air * (0.17 * Math.sin(a * 4 + 0.3 * rasp) + 0.24 * horn + 0.39 * hiss);
    const mouths =
      0.34 * caseWall + (this.turbo ? 0.19 : 0.35) * horn + (this.turbo ? 0.21 : 0.38) * hiss;
    this.chamber +=
      dt * 16410 * (0.28 * shaft + 0.113 * valve + this.air * mouths + induction - this.chamber);
    const block = Math.tanh(1.3 * this.chamber);
    this.dc += dt * 235 * (block - this.dc);
    this.engine = 0.237 * (block - this.dc);
    const main = this.chamberA.ring(push) + 0.79 * this.chamberB.ring(push + 0.036 * middle);
    const sides = this.pair.ring(push * side);
    const shell = this.shell.ring(push * (0.63 + 0.22 * side) + 0.032 * hiss);
    const heat = 0.34 + 0.56 * this.fill + 0.1 * (this.turbo ? this.charge : lift);
    const body =
      0.78 * shaft +
      0.25 * main +
      0.135 * sides +
      shell * (this.turbo ? 0.13 : 0.26) +
      middle * 0.58;
    const cut = this.turbo ? 7320 + 1540 * this.charge : 11500 + 2870 * lift;
    this.pressure += dt * cut * (body * heat - this.pressure);
    const out = Math.tanh(1.17 * this.pressure);
    this.mean += dt * 172 * (out - this.mean);
    this.exhaust = 0.288 * (out - this.mean);
    this.tract(push, inlet, hiss);
  }
  protected tract(_push: number, _inlet: number, _hiss: number) {}
}

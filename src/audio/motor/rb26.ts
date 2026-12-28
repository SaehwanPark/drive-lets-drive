import { RB26Flow } from './rb26-flow';
import { TwinPipe } from './rb26-pipe';
import { Resonance } from './combustion';

// Front three cylinders and rear three alternate between two turbines.
// Impulses are timed in crank angle. Nothing in the signal chain changes
// the simulation rpm or advances a prerecorded slice with shaft speed.
const order = [1, 5, 3, 6, 2, 4] as const;
const filling = [1.04, 0.99, 0.96, 1.02, 1.025, 0.968] as const;

export class RB26 {
  private readonly flow;
  private readonly pipe;
  private readonly caseMode;
  private readonly lid;
  private readonly duct;
  private readonly valve;
  private readonly snail;
  private readonly scroll;
  private readonly dt;
  private speed = 850;
  private shaft = 0;
  private spark = 0;
  private gas = 0;
  private throttle = 0;
  private inertia = 0;
  private bypass = 0;
  private imbalance = 0;
  private cycle = 0;
  private casing = 0;
  private tunnel = 0;
  private front = 0;
  private rear = 0;
  private breath = 0;
  private seed = 13925;
  private draft = 0;
  private puff = 0;
  private air = 0;
  private rustle = 0;
  private rumble = 0;
  private coarse = 0;
  private hiss = 0;
  private iron = 0;
  private grain = 0;
  private snarl = 0;
  private pressure = 0;
  private swell = 0;
  private bottom = 0;
  engine = 0;
  exhaust = 0;

  constructor(rate: number) {
    this.dt = 1 / rate;
    this.flow = new RB26Flow(rate);
    this.pipe = new TwinPipe(rate);
    this.caseMode = new Resonance(rate, 137, 0.0049);
    this.lid = new Resonance(rate, 327, 0.0033);
    this.duct = new Resonance(rate, 675, 0.0019);
    this.valve = new Resonance(rate, 2380, 0.00071);
    this.snail = new Resonance(rate, 1730, 0.0017);
    this.scroll = new Resonance(rate, 2710, 0.0012);
  }

  private noise() {
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    return this.seed / 2147483648;
  }

  sample(rpm: number, load: number, charge: number, relief: number) {
    const dt = this.dt;
    this.speed += dt * 99 * (rpm - this.speed);
    this.gas += dt * 84 * (load - this.gas);
    this.throttle += dt * (load > this.throttle ? 32 : 16) * (load - this.throttle);
    this.inertia += dt * 17 * (charge - this.inertia);
    this.bypass += dt * 69 * (relief - this.bypass);
    const rev = Math.min(1, this.speed / 8200);
    const idle = Math.max(0, 1 - (this.speed - 850) / 970);
    const flow = this.throttle;
    const turbulence = this.noise();
    this.rumble += dt * 895 * (turbulence - this.rumble);
    this.coarse += dt * 4010 * (turbulence - this.coarse);
    this.hiss += dt * 14290 * (turbulence - this.hiss);
    const wind = this.noise();
    this.draft += dt * 337 * (wind - this.draft);
    this.puff += dt * 1780 * (wind - this.puff);
    this.air += dt * 8200 * (wind - this.air);
    this.rustle += dt * 18800 * (wind - this.rustle);

    // One spark per 120°, six in two revolutions. The small cycle error
    // settles as the engine leaves idle. Keep the shaft running on lift.
    const prev = this.shaft;
    this.shaft += dt * (this.speed / 20) * (1 + this.imbalance + 0.056 * this.draft);
    const strike = Math.floor(prev) !== Math.floor(this.shaft);
    const breath = Math.floor(prev + 0.35) !== Math.floor(this.shaft + 0.35);
    const tick = Math.floor(prev + 0.68) !== Math.floor(this.shaft + 0.68);
    if (this.shaft >= 6) this.shaft -= 6;
    // A closed throttle still drives both banks through the transmission.
    const overrun = Math.min(1, Math.max(0, (this.speed - 1130) / 1250)) * (1 - this.gas);
    const power =
      0.289 + 0.122 * idle + (0.4 + 0.29 * rev) * this.gas + 0.217 * this.inertia + 0.189 * overrun;
    if (strike) {
      const cylinder = order[Math.floor(this.shaft)]!;
      this.cycle = 0.78 * this.cycle + 0.22 * turbulence;
      this.imbalance = (this.noise() + this.cycle) * (0.017 + 0.019 * idle);
      this.spark = filling[cylinder - 1]! * (1 + 0.32 * wind + 0.37 * this.cycle);
      const impulse = this.spark * power;
      if (cylinder <= 3) this.front += impulse;
      else this.rear += impulse;
    }
    const decay = (760 + 660 * rev) * dt;
    this.front *= 1 - decay;
    this.rear *= 1 - decay;
    this.breath += (breath ? this.spark : 0) - this.breath * dt * 1670;
    const puff = this.puff - this.draft;
    const rasp = this.air - this.puff;
    const mix = 1 + 1.25 * puff + 0.69 * rasp;
    const pipe = this.pipe.push(this.front * mix, this.rear * mix, this.inertia);
    this.grain += dt * 1680 * (this.puff - this.grain);
    this.pressure += dt * 114 * (this.grain - this.pressure);
    this.swell += dt * 835 * (this.rumble - this.swell);
    this.snarl += dt * 158 * (this.swell - this.snarl);
    const body = this.grain - this.pressure;
    const growl = this.swell - this.snarl;
    const wash = (0.074 + 0.124 * rev + 0.3 * flow) * (puff + 0.48 * rasp);
    const bark = (this.front + this.rear) * (0.3 * rasp + puff);
    const chargeNoise = (body + 0.63 * growl) * (0.45 + 0.62 * flow + 0.9 * this.inertia);
    const thud = this.caseMode.ring(strike ? this.spark * power : 0);
    const running = this.flow.sample(
      this.speed,
      this.gas,
      this.inertia,
      this.front + this.rear,
      this.breath,
      pipe,
    );
    const tail =
      (1 - running * 0.23) *
      ((1.26 - 0.46 * overrun) * pipe +
        0.23 * thud +
        wash * (1 - 0.57 * overrun) +
        chargeNoise +
        0.63 * bark);
    this.exhaust = 0.326 * Math.tanh(tail + this.flow.exhaust * 0.93);

    const grain = this.coarse - this.rumble;
    const opening = this.hiss - this.coarse;
    const chest = this.lid.ring(strike ? this.spark : 0);
    const port = this.duct.ring(breath ? this.spark + this.puff : 0);
    const cam = this.valve.ring(tick ? 0.6 + wind * 0.53 : 0);
    const induction = (0.39 + 0.92 * this.breath) * (grain + 0.65 * opening);
    const rush = (this.rustle - this.air) * 0.63 + rasp + puff;
    // Recirculated air returns to the inlet. Keep it under the gear
    // engagement even when the listener has just left the cabin.
    const release = this.inertia * 0.13 + this.bypass * (0.32 + 0.28 * this.inertia);
    const spool = this.snail.ring(0.045 * opening) + this.scroll.ring(0.039 * rasp);
    // The mounts and transmission tunnel carry a less directional body
    // resonance from alternating banks, even with little induction air.
    this.casing += dt * 1380 * (this.front - this.rear - this.casing);
    this.tunnel += dt * 924 * (this.casing - this.tunnel);
    const casing =
      (0.35 + 0.41 * rev + 0.64 * overrun) * this.tunnel + (0.22 + 0.16 * this.gas) * pipe;
    const casting = 0.34 * thud + (0.043 + 0.128 * power) * chest + (0.123 + 0.018 * rev) * cam;
    const intake = (0.064 + (0.21 + 0.77 * rev) * flow) * (0.272 * port + induction);
    const mass =
      (0.18 + 0.14 * rev + 0.25 * flow) * (grain + 0.86 * this.rumble) +
      growl * (0.64 + 1.64 * flow + 0.57 * overrun);
    const block =
      casing +
      casting +
      intake +
      rush * (0.051 + release) +
      this.bypass * (0.32 * puff + 0.16 * port) +
      mass +
      spool * (this.inertia + this.bypass);
    this.iron += dt * 16300 * ((1 - running * 0.19) * block + this.flow.intake * 0.85 - this.iron);
    this.bottom += dt * 254 * (this.iron - this.bottom);
    this.engine = 0.331 * Math.tanh(1.38 * (this.iron - this.bottom));
  }
}

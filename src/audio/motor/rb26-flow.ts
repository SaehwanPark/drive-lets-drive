import { Resonance } from './combustion';

// Air in the collector and silencer keeps moving after the butterflies
// close. Decay, pressure and cavity resonances are acoustic estimates.
// No part of this feeds back to the simulated crank or turbochargers.
export class RB26Flow {
  private readonly dt;
  private readonly airbox;
  private readonly caseMode;
  private readonly shell;
  private seed = 71232;
  private draft = 0;
  private drift = 0;
  private charge = 0;
  private inlet = 0;
  private tail = 0;
  private surge = 0;
  private coarse = 0;
  private edge = 0;
  private throat = 0;
  private breath = 0;
  private thrust = 0;
  private release = 0;
  exhaust = 0;
  intake = 0;

  constructor(rate: number) {
    this.dt = 1 / rate;
    this.airbox = new Resonance(rate, 534, 0.0017);
    this.caseMode = new Resonance(rate, 234, 0.0028);
    this.shell = new Resonance(rate, 982, 0.00092);
  }

  sample(rpm: number, gas: number, boost: number, pulse: number, intake: number, pipe: number) {
    const dt = this.dt;
    // Keep the starting and idle voices intact. Let the hotter exhaust
    // fill the chamber quickly but drain slowly on a sustained lift.
    const run = Math.max(0, Math.min(1, (rpm - 1570) / 1030));
    const rev = Math.min(1, rpm / 7500);
    const feed = run * (0.25 + rev * 0.54) * (0.19 + gas * 0.86 + 0.53 * boost);
    this.charge += dt * (feed - this.charge) * (feed > this.charge ? 26 : 3.48);
    const rest = Math.max(0, this.charge - feed);
    this.release += dt * 10.5 * (rest - this.release);

    // Keep turbulent air independent of ignition timing. A slower
    // pressure fluctuation modulates both noise bands.
    this.seed = (Math.imul(this.seed, 1664525) + 1013904223) | 0;
    const n = this.seed / 2147483648;
    this.surge += dt * 130 * (n - this.surge);
    this.draft += dt * 103 * (this.surge - this.draft);
    this.drift += dt * 24 * (this.draft - this.drift);
    this.coarse += dt * 1680 * (n - this.coarse);
    this.edge += dt * 8160 * (n - this.edge);
    const core = this.coarse - this.surge;
    const rim = this.edge - this.coarse;

    // Couple fine grain to valve opening and the separate, delayed
    // return at the tailpipe. Neither source loops an air sample.
    this.inlet += dt * 750 * (intake - this.inlet);
    this.tail += dt * 1650 * (pulse - this.tail);
    this.breath += dt * 169 * (this.inlet - this.breath);
    this.thrust += dt * 380 * (this.tail - this.thrust);
    this.throat += dt * 52 * (pipe - this.throat);
    const back = this.tail - this.thrust + 0.32 * (pipe - this.throat);
    const body = this.caseMode.ring(core * (0.18 + this.tail));
    const grit = this.shell.ring(rim * (0.22 + Math.abs(back)));
    const plenum = this.airbox.ring((core + 0.4 * rim) * (0.22 + this.inlet));

    const flutter = Math.max(0.38, 1 + (this.draft - this.drift) * 6.6);
    const blowing = (this.charge - 0.58 * this.release) * flutter;
    const fall = this.release * (0.27 + 0.28 * flutter);
    this.exhaust =
      (0.13 + blowing) *
        run *
        (0.18 * body +
          0.171 * grit +
          (core + 1.03 * rim) * (0.3 + 0.64 * this.tail) +
          back * (0.24 + 1.28 * rim)) +
      fall * (0.14 * body + 0.21 * grit + 0.78 * core + 1.04 * rim + back * 0.8 * core);
    this.intake =
      run *
        (0.12 + blowing) *
        (0.187 * plenum +
          (1.04 * core + 0.83 * rim) * (0.37 + this.inlet) +
          (0.22 + rim) * (this.inlet - this.breath) * 0.61) +
      fall * (0.165 * plenum + 0.109 * grit + 0.76 * rim + 1.04 * core);
    return run;
  }
}

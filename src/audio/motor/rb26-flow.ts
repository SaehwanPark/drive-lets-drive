import { Resonance } from './combustion';

// Air in the collector and silencer keeps moving after the butterflies
// close. Decay, pressure and cavity resonances are acoustic estimates.
// No part of this feeds back to the simulated crank or turbochargers.
export class RB26Flow {
  private readonly dt;
  private readonly airbox;
  private readonly caseMode;
  private readonly shell;
  private readonly outlet;
  private readonly runner;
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
  private plate = 0;
  private trapped = 0;
  private previous = 0;
  private port = 0;
  exhaust = 0;
  intake = 0;

  constructor(rate: number) {
    this.dt = 1 / rate;
    this.airbox = new Resonance(rate, 534, 0.0017);
    this.caseMode = new Resonance(rate, 234, 0.0028);
    this.shell = new Resonance(rate, 982, 0.00092);
    this.outlet = new Resonance(rate, 146, 0.0051);
    this.runner = new Resonance(rate, 789, 0.0022);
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
    // The throttle moves before the charge in the intake has caught up.
    // Excite the intake runners on reopening. On lift the wheels still
    // turn the crank, but the exhaust radiates through the low cavity.
    this.plate += dt * 7.4 * (gas - this.plate);
    const opening = Math.max(0, gas - this.plate);
    // A long pull fills both intake branches. A brief squeeze after
    // braking leaves much less air to recirculate on the next lift.
    this.trapped += dt * (3.6 * boost + 1.3) * (boost * gas - this.trapped);
    const vent = Math.max(0, this.trapped - gas) * run;
    const coast = (1 - gas) * (1 - gas) * (1 - 0.46 * boost);
    const strike = Math.max(0, pulse - this.previous);
    const gulp = Math.max(0, intake - this.port);
    this.previous = pulse;
    this.port = intake;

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
    const body = this.caseMode.ring(core * (0.16 + this.tail));
    const grit = this.shell.ring(rim * (0.16 + Math.abs(back)) + 0.6 * strike);
    const plenum = this.airbox.ring((core + 0.32 * rim) * (0.16 + this.inlet));
    const horn = this.runner.ring(gulp * (0.43 + opening + 0.24 * boost));
    const chamber = this.outlet.ring(strike * (0.54 + coast) + core * this.release * 0.11);
    const returnAir =
      vent * (plenum * 0.38 + (core + 0.31 * rim) * Math.max(0.23, 0.79 + 4.4 * this.surge));

    const flutter = Math.max(0.38, 1 + (this.draft - this.drift) * 6.6);
    const blowing = (this.charge - 0.68 * this.release) * flutter;
    const fall = this.release * (0.17 + 0.33 * flutter);
    // A lift leaves a short rough tail. As the silencer empties the
    // narrower pulses remain audible below the passing air.
    this.exhaust =
      run *
      ((0.12 + blowing) *
        (0.22 * body +
          (0.12 + 0.14 * gas) * grit +
          (core + 0.45 * rim) * (0.18 + 0.52 * this.tail) +
          back * (0.64 + 0.97 * rim)) +
        chamber * (0.097 + 0.33 * coast + 0.26 * opening) +
        fall * (0.34 * body + 0.18 * grit + 0.49 * core + 0.31 * rim + back * 1.27 * core));
    this.intake =
      run *
      ((0.09 + blowing) *
        (0.2 * plenum +
          (0.93 * core + 0.54 * rim) * (0.31 + this.inlet) +
          (0.26 + rim) * (this.inlet - this.breath) * 0.61) +
        (0.17 * gas + 0.44 * opening) * horn +
        returnAir +
        fall * (0.27 * plenum + 0.093 * grit + 0.42 * rim + 0.91 * core));
    return run;
  }
}

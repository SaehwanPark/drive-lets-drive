const tau = 2 * Math.PI;
// Fourier projection of an unevenly grouped four-stroke cycle. The
// induction path shares the shaft but never the pipe delay.
export class Series {
  private theta = 0;
  private ratePhase = 0;
  private seed = 12;
  private rush = 0;
  private demand = 0;
  private spool = 0;
  private air = 0;
  private speed = 860;
  exhaust = 0;
  engine = 0;
  constructor(private readonly rate: number) {}
  sample(rpm: number, load: number, boost: number, vent: number) {
    const dt = 1 / this.rate;
    this.speed += (rpm - this.speed) * dt * 163;
    this.theta += ((tau * this.speed) / 120) * dt;
    if (this.theta >= tau) this.theta -= tau;
    this.demand += (load - this.demand) * dt * 110;
    this.spool += (boost - this.spool) * dt * 77;
    this.rush += (vent - this.rush) * dt * 154;
    this.seed = (Math.imul(214013, this.seed) + 2531011) | 0;
    const noise = this.seed / 2147483648;
    this.air += (noise - this.air) * dt * 5170;
    const a = this.theta;
    const delay = ((tau * this.speed) / 120) * 0.00138;
    const main = Math.sin(4 * a) + 0.78 * Math.sin(4 * (a - delay));
    const secondary = 0.43 * (Math.sin(8 * a - 0.88) + 0.68 * Math.sin(8 * (a - delay) - 0.88));
    const growl =
      0.37 * Math.sin(a + 0.1) +
      0.32 * Math.sin(3 * a + 1.1) +
      0.226 * Math.sin(5 * a + 0.7) +
      0.132 * Math.sin(7 * a);
    const returnWave = 0.29 * Math.sin(2 * a - 0.77) + 0.11 * Math.sin(6 * a + 0.1);
    const loadTone =
      0.24 * Math.sin(12 * a + 0.51) + 0.155 * Math.sin(16 * a - 0.6) + 0.09 * Math.sin(20 * a);
    this.exhaust =
      0.207 *
      Math.tanh(
        (0.33 + 0.37 * this.demand + 0.125 * this.spool) *
          (main + secondary + growl + returnWave + loadTone),
      );
    this.ratePhase += dt * tau * (1140 + 2180 * this.spool);
    if (this.ratePhase > tau) this.ratePhase -= tau;
    const whistle = 0.014 * this.spool * Math.sin(this.ratePhase);
    const induction =
      0.27 * Math.sin(4 * a - 0.7) +
      0.205 * Math.sin(8 * a - 0.61) +
      0.12 * Math.sin(15 * a) +
      0.07 * Math.sin(23 * a + 0.46);
    this.engine =
      whistle +
      (0.053 + 0.141 * this.demand) * induction +
      this.air * (0.012 + 0.079 * this.demand + 0.263 * this.rush);
  }
}

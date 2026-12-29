import { clamp01 } from '../../shared/math';
import { air, rotor, type Shaft } from './electric';

// One shaft speed in the snapshot, two housings. The split of 8.4 into
// (56/20)(54/18) and the electrical orders are illustrative, not measured
// tooth or pole counts. These values never feed back into wheel torque.
export const meshOrder = [20, (18 * 20) / 56] as const;

export class MotorLoad {
  spin = 0;
  roll = 0;
  velocity = 0;
  demand = 0;
  load = 0;
  coast = 0;
  harvesting = 0;
  wake = 0;
  update(e: Shaft, speed: number) {
    const spin = Math.abs(e.motorRpm) / 60;
    const roll = clamp01((Math.abs(speed) - 0.14) / 2.7);
    const velocity = clamp01(Math.abs(speed) / 79);
    const demand = Math.sqrt(clamp01(e.motorKW / 500));
    const harvesting = Math.sqrt(clamp01(e.regenKW / 320));
    // Estimate the force on the loaded flank from mechanical power. Fade
    // at rest, including with a full battery or a closed brake pedal.
    const rated = Math.max(18, spin * 2 * Math.PI * 0.65);
    const load = Math.sqrt(clamp01(e.motorKW / rated));
    const coast = 1 - Math.max(demand, harvesting);
    const wake = velocity * velocity * (1 - 0.2 * clamp01(e.opening));
    this.spin = spin;
    this.roll = roll;
    this.velocity = velocity;
    this.demand = demand;
    this.harvesting = harvesting;
    this.coast = coast;
    this.load = load;
    this.wake = wake;
  }
}

export class TwinMotor {
  private readonly state = new MotorLoad();
  private readonly front;
  private readonly rear;
  private readonly pinion;
  private readonly counter;
  private readonly returnOrder;
  private readonly drive;
  private readonly pwm;
  private readonly fan;
  private readonly inlet;
  private readonly wing;
  private readonly coil;
  private readonly sources;
  private readonly nose;
  private readonly caseRear;
  constructor(ctx: BaseAudioContext, frontOut: AudioNode, rearOut: AudioNode, noise: AudioBuffer) {
    const nose = (this.nose = ctx.createBiquadFilter());
    const rear = (this.caseRear = ctx.createBiquadFilter());
    nose.type = rear.type = 'peaking';
    nose.frequency.value = 824;
    nose.gain.value = 2.3;
    nose.Q.value = 1.72;
    rear.frequency.value = 1260;
    rear.gain.value = 2.7;
    rear.Q.value = 2.05;
    nose.connect(frontOut);
    rear.connect(rearOut);
    this.front = rotor(ctx, nose, [0, 0.32, 0.41, 0.09, 1, 0.07, 0.19, 0, 0.42, 0, 0.058, 0, 0.17]);
    this.rear = rotor(
      ctx,
      rear,
      [0, 0.23, 0.3, 0.11, 0.53, 0.09, 0.16, 0.13, 1, 0, 0.18, 0.09, 0.45, 0.06, 0, 0, 0.116],
    );
    this.pinion = rotor(ctx, nose, [0, 1, 0.23, 0.049]);
    this.counter = rotor(ctx, rear, [0, 1, 0.48, 0.106, 0.084]);
    this.returnOrder = rotor(
      ctx,
      nose,
      [0, 0.05, 0.12, 0, 0.14, 0.27, 1, 0.054, 0.21, 0.09, 0, 0.082, 0.38],
    );
    // The rear field frequency-modulates an inverter carrier. Keep the clock
    // separate from the descending orders in the gearbox on overrun.
    this.drive = rotor(ctx, rear, [0, 1, 0.066]);
    this.pwm = ctx.createGain();
    this.pwm.gain.value = 0;
    this.rear.source.connect(this.pwm).connect(this.drive.hz);
    this.fan = air(ctx, nose, noise, 0.213, 2.34);
    this.inlet = air(ctx, frontOut, noise, 1.377, 0.83);
    this.wing = air(ctx, rearOut, noise, 2.412, 1.18);
    this.coil = air(ctx, rear, noise, 0.834, 6.64);
    this.sources = [
      this.front,
      this.rear,
      this.pinion,
      this.counter,
      this.returnOrder,
      this.drive,
      this.fan,
      this.inlet,
      this.wing,
      this.coil,
    ];
  }
  get voices() {
    return this.sources.length;
  }
  private pitch(
    t: number,
    band: ReturnType<typeof rotor> | ReturnType<typeof air>,
    hz: number,
    level: number,
    attack: number,
  ) {
    band.hz.setTargetAtTime(hz, t, attack);
    band.level.setTargetAtTime(this.state.roll * level, t, attack * 1.39);
  }
  update(e: Shaft, speed: number, ratio: number, t: number) {
    this.state.update(e, speed);
    const { spin, velocity, demand, load, coast, harvesting, wake } = this.state;
    const shaft = spin * ratio;
    // A narrow mesh line outlasts positive torque. Braking loads the reverse
    // flank and uncovers the sixth order through the forward bulkhead.
    this.pitch(t, this.front, shaft, 0.006 + 0.023 * load + 0.008 * demand, 0.014);
    this.pitch(
      t,
      this.rear,
      shaft,
      0.005 + 0.018 * load + 0.009 * demand + 0.006 * harvesting,
      0.017,
    );
    this.pitch(
      t,
      this.pinion,
      shaft * meshOrder[0],
      (0.0015 + 0.009 * load + 0.0028 * coast) * (1 - 0.51 * velocity),
      0.012,
    );
    this.pitch(
      t,
      this.counter,
      shaft * meshOrder[1],
      0.003 + 0.012 * demand + 0.004 * coast + 0.014 * harvesting,
      0.017,
    );
    this.pitch(t, this.returnOrder, shaft, 0.049 * harvesting, 0.011);
    this.pwm.gain.setTargetAtTime((63 + 104 * demand + 224 * harvesting) * ratio, t, 0.021);
    this.pitch(t, this.drive, 3560 * ratio, 0.00365 * demand + 0.0048 * harvesting, 0.024);
    this.pitch(
      t,
      this.fan,
      ratio * (165 + 2.7 * spin),
      0.083 + 0.072 * demand + 0.086 * harvesting,
      0.029,
    );
    this.pitch(
      t,
      this.inlet,
      ratio * (670 + velocity * 1145),
      0.016 + 0.136 * velocity * velocity,
      0.051,
    );
    this.pitch(
      t,
      this.wing,
      ratio * (251 + velocity * 387),
      0.038 + 0.298 * wake + 0.059 * harvesting,
      0.046,
    );
    this.pitch(
      t,
      this.coil,
      ratio * 139 + shaft * 8,
      0.019 * coast + 0.058 * load + 0.083 * harvesting,
      0.019,
    );
  }
  dispose() {
    for (const { source } of this.sources) {
      source.stop();
      source.disconnect();
    }
    this.pwm.disconnect();
    this.nose.disconnect();
    this.caseRear.disconnect();
  }
}

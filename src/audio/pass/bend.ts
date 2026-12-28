import type { Track } from '../../shared/circuit/track';
import { clamp01 } from '../../shared/math';
import type { VehicleSnapshot } from '../../shared/types';
import { brakingIntensity } from '../contact-sound';
import { band, Verge } from './verge';
import { NearReturns } from './return';
import { PatchCrossings } from './patch';
import type { PassTerrain } from './terrain';

// Listen separately at each side of the car, keeping front and rear
// contact times. Air, paint, load transfer and rolling speed do not share
// a gate with the intermittent braking-assist warning.
class RoadSide {
  private readonly wind;
  private readonly bed;
  private readonly shoulder;
  private readonly tread;
  private readonly edge;
  private readonly decel;
  private readonly carcass;
  private readonly shear;
  private readonly pick;
  private readonly pan;
  private readonly seed;
  private scrub = 0;

  constructor(
    ctx: BaseAudioContext,
    tyre: AudioNode,
    air: AudioNode,
    out: AudioNode,
    private readonly side: number,
  ) {
    this.wind = new Verge(ctx, air, out, side);
    const pan = ctx.createStereoPanner();
    pan.connect(out);
    this.pan = pan.pan;
    const motion = ctx.createDelay(0.16);
    this.seed = motion.delayTime;
    motion.delayTime.value = side > 0 ? 0.046 : 0.071;
    tyre.connect(motion);
    this.bed = band(ctx, motion, pan, 102, 0.89);
    this.shoulder = band(ctx, motion, pan, 231, 0.73);
    this.tread = band(ctx, motion, pan, 853, 1.43);
    this.edge = band(ctx, motion, pan, 2350, 1.91);
    this.decel = band(ctx, motion, pan, 490, 1.85);
    this.carcass = band(ctx, motion, pan, 318, 5.7);
    this.shear = band(ctx, motion, pan, 1080, 3.08);
    this.pick = band(ctx, tyre, pan, 142, 1.21);
  }
  reset() {
    this.scrub = 0;
  }

  update(
    v: Readonly<VehicleSnapshot>,
    patches: PatchCrossings,
    p: PassTerrain,
    now: number,
    dt: number,
    turn: number,
  ) {
    const cabin = p.view === 'cockpit';
    const speed = v.speedMs;
    this.wind.update(p, now, speed, turn);
    let load = 0,
      friction = 0,
      lateral = 0,
      drag = 0,
      ink = 0,
      repair = 0,
      hit = 0,
      front = 0;
    for (let i = this.side > 0 ? 1 : 0; i < 4; i += 2) {
      const w = v.wheels[i]!;
      if (!w.grounded || w.surface !== 'asphalt') continue;
      const weight = Math.min(1.47, Math.max(0, w.normalLoadN / 3700));
      load += weight;
      const shear = Math.abs(w.slipAngleRad) * 8.3 + Math.max(0, -w.slipRatio) * 3;
      friction += weight * clamp01(shear) * clamp01((w.gripUtilization - 0.36) * 1.73);
      // Approximate power dissipated at this patch. A loaded outer
      // shoulder bends sideways while a braking tread drags lengthwise.
      lateral += Math.abs(w.lateralForceN * Math.sin(w.slipAngleRad)) * speed;
      drag += Math.abs(w.longitudinalForceN) * Math.max(0, -w.slipRatio) * speed;
      ink += weight * patches.stripe[i]!;
      repair += weight * patches.cover[i]!;
      hit += patches.edge[i]!;
      if (i < 2) front = weight;
    }
    const y = p.station * 2.99;
    const wave = Math.sin(0.89 * y + this.side * 0.43) * 0.068 + Math.cos(0.14 * y) * 0.09;
    const speedGain = clamp01(speed / 3.5) * Math.min(1.24, Math.sqrt(speed / 24));
    const rolling = speedGain * (load * 0.5 + 0.12 * ink - 0.079 * repair) * (1 + wave);
    const offset = (front - 0.5 * load) * 0.12;
    this.pan.setTargetAtTime(
      (this.side * (cabin ? 0.44 : 0.67) - (cabin ? 0.105 : 0)) * Math.cos(turn) +
        offset * Math.sin(turn),
      now,
      0.018,
    );
    this.seed.setTargetAtTime(
      0.051 + this.side * 0.016 + 0.003 * Math.cos(now * 1.7 + this.side) + 0.009 * wave,
      now,
      0.063,
    );
    this.bed.hz.setTargetAtTime((cabin ? 61 : 81) + speed * 1.31, now, 0.047);
    this.bed.level.setTargetAtTime((cabin ? 0.53 : 0.38) * rolling, now, 0.047);
    this.shoulder.hz.setTargetAtTime(157 + speed * 5.43, now, 0.033);
    this.shoulder.level.setTargetAtTime((cabin ? 0.08 : 0.134) * rolling, now, 0.042);
    // Packed patches lose high texture. The narrow tread band follows
    // wheel speed while the scrape moves up with lateral tyre strain.
    const texture = rolling * (1 - 0.23 * repair + 0.45 * wave);
    this.tread.hz.setTargetAtTime(320 + speed * 16 + this.side * 46, now, 0.027);
    this.tread.level.setTargetAtTime((cabin ? 0.023 : 0.047) * texture, now, 0.063);
    this.edge.level.setTargetAtTime(
      (cabin ? 0.0037 : 0.016) * texture * (0.65 + ink * 0.62),
      now,
      0.087,
    );
    const decel = v.brakingLightsOn
      ? brakingIntensity(v.forwardSpeedMs, v.weightTransfer.longG)
      : 0;
    const cue = v.tireCue === 'scrub' ? clamp01(v.maxGripUtilization) : 0;
    const target = load > 0 ? Math.min(1, 0.43 * cue + 0.58 * friction + 0.29 * decel) : 0;
    this.scrub += (target - this.scrub) * (1 - Math.exp(-dt * (target > this.scrub ? 37 : 8.2)));
    const rubber = load ? this.scrub * speedGain : 0;
    const flex = Math.sqrt(clamp01(lateral / 6500));
    const pull = Math.sqrt(clamp01(drag / 4800));
    this.carcass.hz.setTargetAtTime(238 + 39 * load + 104 * flex + 41 * wave, now, 0.039);
    this.carcass.level.setTargetAtTime(
      (cabin ? 0.21 : 0.35) * flex * speedGain * (0.36 + 0.32 * load),
      now,
      0.046,
    );
    this.decel.hz.setTargetAtTime(172 + speed * 8 + this.side * 27 + 104 * pull, now, 0.054);
    this.decel.level.setTargetAtTime(
      (cabin ? 0.14 : 0.18) * (0.61 * rubber + 0.63 * pull * speedGain),
      now,
      0.042,
    );
    this.shear.hz.setTargetAtTime(682 + speed * 11 + 268 * this.scrub + this.side * 78, now, 0.035);
    this.shear.level.setTargetAtTime((cabin ? 0.047 : 0.094) * rubber, now, 0.041);
    if (hit > 0) {
      this.pick.hz.setTargetAtTime(80 + speed * 3.3, now, 0.004);
      this.pick.level.cancelScheduledValues(now);
      this.pick.level.setTargetAtTime(hit * (cabin ? 2.15 : 1.95), now, 0.003);
      this.pick.level.setTargetAtTime(0, now + 0.01, 0.023);
    }
  }
}

export class BendRoad {
  readonly patches;
  private readonly reflections;
  readonly input;
  private readonly left;
  private readonly right;
  private last = -1;
  private live = false;
  constructor(
    ctx: BaseAudioContext,
    track: Track,
    a: AudioNode,
    b: AudioNode,
    out: AudioNode,
    engine: AudioNode,
  ) {
    this.input = ctx.createGain();
    this.input.gain.value = 0;
    this.input.connect(out);
    this.reflections = new NearReturns(ctx, engine, this.input, out);
    this.patches = new PatchCrossings(track);
    this.left = new RoadSide(ctx, a, b, this.input, -1);
    this.right = new RoadSide(ctx, b, a, this.input, 1);
  }
  dispose() {
    this.reflections.dispose();
    this.input.disconnect();
  }
  silence(now: number) {
    if (!this.live) return;
    this.reflections.silence(now);
    this.input.gain.setTargetAtTime(0, now, 0.012);
    this.live = false;
    this.patches.clear();
    this.left.reset();
    this.right.reset();
    this.last = -1;
  }
  update(v: Readonly<VehicleSnapshot>, p: PassTerrain, now: number, back: boolean, amount: number) {
    if (!amount) return this.silence(now);
    this.live = true;
    this.input.gain.setTargetAtTime(amount, now, 0.019);
    const turn = back ? Math.PI : v.freelookYaw;
    const elapsed = v.simTimeSec - this.last;
    this.last = v.simTimeSec;
    if (elapsed < 0 || elapsed > 0.2) {
      this.left.reset();
      this.right.reset();
    }
    const dt = Math.min(0.12, Math.max(0, elapsed));
    this.patches.update(v, p.index);
    this.reflections.update(p, now, amount, turn);
    this.left.update(v, this.patches, p, now, dt, turn);
    this.right.update(v, this.patches, p, now, dt, turn);
  }
}

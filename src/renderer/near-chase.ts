import { clamp01 } from '../shared/math';
import type { VehiclePreset } from '../shared/presets';

/** Frame the rear of the car without scaling it. The focal length gives
 * a distance for the desired width. Pitch is then constrained by the
 * road just behind the bumper, leaving room for the instruments. */
export class NearChase {
  distance = 0;
  height = 0;
  focus = 0;
  aim = 0;
  fov = 0;
  private rise = 0;

  reset() {
    this.rise = 0;
  }

  constructor(private readonly preset: Readonly<VehiclePreset>) {}

  update(t: number, aspect: number, grade: number, reduced: boolean, dt = 0, bend = 0) {
    const width = this.preset.halfWidthM;
    const delta = width - 0.875;
    const span = 0.184 - 0.019 * t + delta * (delta < 0 ? 0.095 : 0.126);
    this.fov = reduced ? 64 : 57 + (10 - 2.5 * bend) * t;
    const lens = Math.tan((this.fov * Math.PI) / 360);
    // Narrow windows need extra room. An ultrawide screen gets more
    // peripheral vision instead of moving the eye inside the car.
    const field = Math.max(1.35, Math.min(aspect, 1.84));
    const usual = Math.max(4, width / (field * lens * span) - 0.16);
    // Approach the stock wing above the rear axle. Preserve peripheral road
    // width through the turn and the existing safety arm when it is blocked.
    const nearby = Math.max(3.21, width / (field * lens * (0.241 - 0.011 * t)) - 0.1);
    const gap = usual + (nearby - usual) * bend;
    this.distance = this.preset.halfLengthM + gap;
    // Lift on the approach and let the road fall away more slowly.
    // Use seconds rather than frame counts and clear the hold on recovery.
    const climb = clamp01((grade - 0.006) / 0.025);
    this.rise = Math.max(0, this.rise - 0.24 * dt, Math.min(this.rise + 1.32 * dt, climb));
    const flat = 1.65 + 0.2 * t;
    this.height = flat + Math.max(Math.min(1.17, Math.abs(grade) * 15), (3.36 - flat) * this.rise);
    const shoulder =
      0.956 + t * 0.105 + Math.max(Math.min(0.45, Math.abs(grade) * 2.75), 2.063 * this.rise);
    this.height += (shoulder - this.height) * bend;
    this.focus = 5.5 + 4 * t;
    const drop = 0.92 - 0.28 * clamp01((width - 1) / 0.15);
    const pitch =
      Math.atan2(this.height + drop - gap * grade, gap) - Math.atan((0.92 - 0.019 * bend) * lens);
    this.aim = this.height - (this.distance + this.focus) * (Math.tan(pitch) + grade);
  }
}

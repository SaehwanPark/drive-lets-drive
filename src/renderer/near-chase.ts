import { clamp01 } from '../shared/math';
import type { VehiclePreset } from '../shared/presets';

/** Fit the unscaled car and the patch of road just behind the bumper
 * to the full viewport. Apply driver adjustments after speed and grade. */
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
    const span = 0.356 - 0.018 * t + 0.022 * bend + delta * 0.08;
    this.fov = reduced ? 64 : 57 + (10 - 2.5 * bend) * t;
    const lens = Math.tan((this.fov * Math.PI) / 360);
    // Narrow windows need extra room. An ultrawide screen gets more
    // peripheral vision instead of moving the eye inside the car.
    const field = Math.max(1.35, Math.min(aspect, 1.84));
    const gap = Math.max(2.35 * Math.max(1, width / 0.875), width / (field * lens * span) - 0.1);
    this.distance = this.preset.halfLengthM + gap;
    // Lift on the approach and let the road fall away more slowly.
    // Use seconds rather than frame counts and clear the hold on recovery.
    const climb = clamp01((grade - 0.006) / 0.025);
    this.rise = Math.max(0, this.rise - 0.24 * dt, Math.min(this.rise + 1.32 * dt, climb));
    const flat = 0.78 + 0.15 * t;
    this.height = flat + Math.max(Math.min(0.5, Math.abs(grade) * 6), (2.65 - flat) * this.rise);
    const shoulder =
      0.54 + t * 0.105 + Math.max(Math.min(0.28, Math.abs(grade) * 1.25), 1.34 * this.rise);
    this.height += (shoulder - this.height) * bend;
    this.focus = 5.5 + 4 * t;
    const drop = 0.92 - 0.28 * clamp01((width - 1) / 0.15);
    const pitch =
      Math.atan2(this.height + drop - gap * grade, gap) - Math.atan((0.92 - 0.019 * bend) * lens);
    this.aim = this.height - (this.distance + this.focus) * (Math.tan(pitch) + grade);
  }
}

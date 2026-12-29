import { TrackPosition, type Track } from '../../shared/circuit/track';
import { descentLayout, repairLayout, routeLayout } from '../../shared/haruna-repairs';
import { bendLengths } from '../../shared/haruna-section';
import { clamp01 } from '../../shared/math';
import type { VehicleSnapshot, WheelSnapshot } from '../../shared/types';

type Contact = Pick<WheelSnapshot, 'grounded' | 'surface' | 'worldPos' | 'normalLoadN'>;
type Axles = Pick<VehicleSnapshot, 'simTimeSec' | 'speedMs'> & { wheels: readonly Contact[] };

// A contact is projected onto the road by the wheel, including across the
// two arms of the hairpin. A seam is audible at both axles. Reset, loss of
// contact or teleport must never replay all the missed joints.
export class PatchCrossings {
  private readonly loc;
  private readonly road;
  private readonly repairs;
  private readonly previous = new Float64Array(4).fill(NaN);
  private readonly across = new Float64Array(4);
  private time = -1;
  readonly edge = new Float32Array(4);
  readonly cover = new Float32Array(4);
  readonly stripe = new Float32Array(4);

  constructor(track: Track) {
    this.loc = new TrackPosition(track, 0);
    this.road = bendLengths(track);
    this.repairs = repairLayout(this.road.span).patches;
    this.repairs.push(...routeLayout(track).patches);
    for (const patch of descentLayout().patches)
      this.repairs.push({ ...patch, y: this.road.span + patch.y });
  }
  clear() {
    this.previous.fill(NaN);
    this.edge.fill(0);
    this.stripe.fill(0);
    this.cover.fill(0);
    this.time = -1;
  }
  update(v: Axles, hint: number) {
    const { sign, first } = this.road;
    const dt = v.simTimeSec - this.time;
    this.time = v.simTimeSec;
    this.edge.fill(0);
    this.stripe.fill(0);
    this.cover.fill(0);
    for (let i = 0; i < 4; i++) {
      const w = v.wheels[i]!;
      if (!w.grounded || w.surface !== 'asphalt' || w.normalLoadN <= 0) {
        this.previous[i] = NaN;
        continue;
      }
      const p = this.loc.update(w.worldPos, hint);
      const x = p.lateral * sign;
      const y = (p.s - first) * sign;
      const prev = this.previous[i]!;
      const before = this.across[i]!;
      this.previous[i] = y;
      this.across[i] = x;
      // The 225 mm tread meets a 150 mm centre or a 165 mm edge
      // marking, 34 mm inside the paving. Ignore strain below a few cm.
      const distance = Math.abs(Math.abs(x) - (p.width - 0.034 - 0.0825));
      this.stripe[i] = Math.max(
        clamp01((0.1875 - Math.abs(x)) / 0.15),
        clamp01((0.195 - distance) / 0.165),
      );
      const continuous =
        dt > 0 &&
        dt < 0.2 &&
        Number.isFinite(prev) &&
        Math.hypot(x - before, y - prev) < 0.29 + 1.6 * dt * v.speedMs;
      for (let j = 0; j < this.repairs.length; j++) {
        const r = this.repairs[j]!;
        const overlap = clamp01((r.half + 0.1125 - Math.abs(x - r.x)) / 0.225);
        const inside = y >= r.y && y < r.y + r.length;
        if (inside) this.cover[i] = Math.max(this.cover[i]!, overlap);
        if (!continuous) continue;
        const start = y >= r.y !== prev >= r.y;
        const end = y >= r.y + r.length !== prev >= r.y + r.length;
        if (!start && !end) continue;
        const reach = (start ? r.y - prev : r.y + r.length - prev) / (y - prev);
        const side = Math.abs(before + (x - before) * reach - r.x);
        const touched = clamp01((r.half + 0.1125 - side) / 0.225);
        const weight = clamp01(w.normalLoadN / 4200) * clamp01(v.speedMs / 13);
        this.edge[i] = Math.max(this.edge[i]!, touched * weight * (0.39 + r.green / 355));
      }
    }
  }
}

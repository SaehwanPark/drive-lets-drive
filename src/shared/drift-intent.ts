import { Drift } from './drift-input';
import { AUTO_REVERSE_SPEED_MS, type VehicleSnapshot } from './types';

export interface DriftFeedback {
  readonly intent: Readonly<DriftIntent>;
  readonly action: 'input' | 'transfer' | 'turn' | 'recover' | 'release';
  readonly beforeRad: number;
  readonly afterRad: number;
}

// One authorization per physical press, including a press between two held ticks.
export class DriftIntent {
  phase: 'idle' | 'waiting' | 'entry' | 'held' | 'release' | 'blocked' = 'idle';
  direction = 0;
  weight = 0;
  reason = '';
  source = 'keyboard';
  private collisions = -1;

  reset() {
    this.phase = 'idle';
    this.weight = this.direction = 0;
    this.reason = '';
    this.source = 'keyboard';
    this.collisions = -1;
  }

  private stop(reason: string) {
    this.phase = 'blocked';
    this.reason = reason;
    this.weight = this.direction = 0;
  }

  step(bits: number, car: Readonly<VehicleSnapshot>, returning = false) {
    if (!bits || bits & Drift.Cancel) this.reset();
    if (!bits) return;
    const hit = this.collisions >= 0 && car.totalCollisions !== this.collisions;
    this.collisions = car.totalCollisions;
    const held = bits & Drift.Held;
    const left = bits & Drift.Left;
    const right = bits & Drift.Right;
    const turn = left ? 1 : right ? -1 : 0;
    this.source = bits & Drift.Pad ? 'pad' : bits & Drift.Mouse ? 'mouse' : 'keyboard';
    // The request expires after 16 ticks. An early release may still need
    // ordinary steering travel. Keep all cancellation gates until it ends.
    const settling = returning && this.phase === 'release' && !(bits & Drift.Pressed);
    if (this.phase === 'release' && !settling && !this.weight) {
      this.direction = 0;
      this.phase = 'idle';
    }
    if (!held && !this.weight && !settling) {
      this.phase = 'idle';
      this.reason = '';
      return;
    }
    if (bits & Drift.Pressed) {
      this.phase = 'waiting';
      this.weight = this.direction = 0;
      this.reason = '';
    }
    const impact = car.impact;
    if (hit || impact.wall || impact.vehicle || impact.cone || impact.fixture)
      return this.stop('impact');
    if (car.groundedWheels !== 4) return this.stop('contact');
    if (car.gear <= 0 || car.forwardSpeedMs < AUTO_REVERSE_SPEED_MS) return this.stop('speed');
    if (this.source !== 'keyboard') return this.stop('override');
    if (left && right) return this.stop('both');
    if (turn && this.direction && turn !== this.direction) return this.stop('opposite');
    if (this.phase === 'waiting' && turn) {
      this.phase = 'entry';
      this.direction = turn;
      this.weight = 1;
    } else if (settling || (this.weight && (!held || !turn || this.phase === 'release'))) {
      this.phase = 'release';
      this.weight = Math.max(0, this.weight - 1 / 16);
      if (!this.weight && !settling) {
        this.direction = 0;
        if (held) this.stop('repress');
        else this.phase = 'idle';
      }
    } else if (this.weight) this.phase = 'held';
    else if (this.phase === 'idle') this.stop('repress');
  }
}

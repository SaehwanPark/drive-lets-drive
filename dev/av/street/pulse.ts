import { Spool } from '../../../src/audio/motor/spool';

// Preserve the initial split-pulse study.
export class Alternating extends Spool {
  protected override inlet(c: number) {
    return Math.sin(c + 0.3 * Math.cos(c / 2)) + 0.21 * Math.sin(2 * c - 0.6);
  }
  protected override outlet(c: number) {
    return 0.15 * Math.sin(c * 0.5) + 0.26 * Math.sin(3 * c + 0.12) + 0.113 * Math.sin(c * 4);
  }
}
export class Common extends Spool {
  // A single-entry common collector smooths adjacent firing pulses.
  protected override inlet(c: number) {
    return Math.sin(c + 0.082 * Math.cos(0.5 * c)) + 0.362 * Math.sin(2 * c - 0.64);
  }
  protected override outlet(c: number) {
    return (
      0.062 * Math.sin(0.5 * c) +
      0.198 * Math.sin(3 * c + 0.12) +
      0.14 * Math.sin(4 * c) +
      0.089 * Math.sin(6 * c + 0.4)
    );
  }
}

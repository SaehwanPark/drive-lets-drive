import { TwinScroll } from '../../../src/audio/motor/twin-scroll';

export class Rigid extends TwinScroll {
  protected override wall(a: number, _load: number, _charge: number) {
    return (
      0.084 * Math.sin(3 * a - 0.494) +
      0.067 * Math.sin(5 * a - 1.51) +
      0.12 * Math.sin(2 * a + 0.62)
    );
  }
}

export class Elastic extends Rigid {
  protected override wall(a: number, load: number, charge: number) {
    return super.wall(a, load, charge) * (0.105 + 0.381 * load + 0.345 * charge);
  }
}

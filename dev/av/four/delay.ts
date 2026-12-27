import { Boxer } from '../../../src/audio/motor/boxer';
export class Delay extends Boxer {
  protected override coupling(
    _angle: number,
    _fire: number,
    _charge: number,
    _noise: number,
    _speed: number,
  ): number {
    return 0;
  }
}

import type { Object3D } from 'three';
import type { VehicleSnapshot } from '../shared/types';

type State = Pick<VehicleSnapshot, 'brakingLightsOn' | 'speedKmh'>;

// Visual linkage only. The record specification supplies the aerodynamic
// forces independently of asset availability and render interpolation.
export function airBrake(body: Object3D, required: boolean) {
  const pivot = body.getObjectByName('FlapPivot');
  if (!required && !pivot) return;
  const angle: unknown = pivot?.userData.openRadians;
  if (
    !pivot ||
    !pivot.getObjectByName('UpperPlane') ||
    typeof angle !== 'number' ||
    !(angle < 0 && angle >= -Math.PI / 2)
  )
    throw Error('Invalid rear flap');

  let amount: number | undefined;
  return (state: Readonly<State>, seconds: number) => {
    const target = state.brakingLightsOn && state.speedKmh > 55;
    if (amount === undefined) amount = target ? 1 : 0;
    else if (seconds > 0) amount = Math.max(0, Math.min(1, amount + seconds * (target ? 4 : -3)));
    pivot.rotation.x = angle * (amount * amount * (3 - 2 * amount));
  };
}

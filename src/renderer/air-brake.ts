import type { Object3D } from 'three';
import type { VehicleSnapshot } from '../shared/types';

type State = Pick<VehicleSnapshot, 'brakingLightsOn' | 'speedKmh'>;

// The clevis pin rotates about the flap while the gland stays on its
// fixed support. Keep the visible end of the rod on the edge of the eye.
function actuators(pivot: Object3D) {
  return ['L', 'R'].flatMap((side) => {
    const pin = pivot.getObjectByName('PushJoint' + side);
    const gland = pivot.parent?.getObjectByName('RamGland' + side);
    const rod = gland?.getObjectByName('RamRod' + side);
    if (!pin && !gland) return [];
    const reach: unknown = rod?.userData.reach;
    const gap: unknown = rod?.userData.endClearance;
    if (
      !pin ||
      !gland ||
      !rod ||
      pin.parent !== pivot ||
      gland.parent !== pivot.parent ||
      rod.parent !== gland ||
      typeof reach !== 'number' ||
      typeof gap !== 'number' ||
      !Number.isFinite(reach) ||
      !(gap >= 0 && gap < reach)
    )
      throw Error('Invalid flap actuator');
    const travel = pin.position.clone();
    return [
      () => {
        travel
          .copy(pin.position)
          .applyQuaternion(pivot.quaternion)
          .add(pivot.position)
          .sub(gland.position);
        rod.rotation.x = -Math.atan2(travel.y, travel.z);
        rod.scale.z = (travel.length() - gap) / (reach - gap);
      },
    ];
  });
}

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

  const links = actuators(pivot);
  let amount: number | undefined;
  return (state: Readonly<State>, seconds: number) => {
    const target = state.brakingLightsOn && state.speedKmh > 55;
    if (amount === undefined) amount = target ? 1 : 0;
    else if (seconds > 0) amount = Math.max(0, Math.min(1, amount + seconds * (target ? 4 : -3)));
    pivot.rotation.x = angle * (amount * amount * (3 - 2 * amount));
    for (const link of links) link();
  };
}

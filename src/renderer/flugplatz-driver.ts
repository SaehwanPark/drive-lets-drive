import { elbow } from './elbow';
import { cabinLayout } from './cabin-layout';
import { MathUtils, Vector3, type Object3D } from 'three';
import { legendPreset } from '../shared/circuit/legends';
import type { ElectricTelemetry, VehicleSnapshot } from '../shared/types';

const spec = legendPreset('idr').track!;

type Current = Pick<
  ElectricTelemetry,
  'motorKW' | 'regenKW' | 'opening' | 'capacityKWh' | 'energyKWh'
>;

function part(root: Object3D, name: string) {
  const o = root.getObjectByName(name);
  if (!o) throw Error('Missing ID-X part ' + name);
  return o;
}

// One row of ten lenses. Motor output fills from the left, recovered
// mechanical power fills from the right. With neither, leave the row dark.
export function powerRow(wheel: Object3D) {
  const lamps = (key: string) => Array.from({ length: 10 }, (_, i) => part(wheel, key + i));
  const draw = lamps('Draw'),
    regen = lamps('Harvest');
  const charge = part(wheel, 'StateOfCharge'),
    flap = part(wheel, 'FlapTravel');
  const open = part(wheel, 'DRSOn'),
    closed = part(wheel, 'DRSOff');
  function meter(group: Object3D, amount: number) {
    group.visible = amount > 0;
    group.scale.x = MathUtils.clamp(amount, 0.001, 1);
  }
  return (e?: Readonly<Current>) => {
    const sending = Math.ceil(((e?.motorKW ?? 0) * 10) / spec.powerKW);
    const harvesting = Math.ceil(((e?.regenKW ?? 0) * 10) / spec.electric!.chargeKW);
    for (let i = 0; i < 10; i++) {
      draw[i]!.visible = i < sending && !harvesting;
      regen[i]!.visible = 9 - i < harvesting;
    }
    meter(charge, e && e.capacityKWh > 0 ? e.energyKWh / e.capacityKWh : 0);
    meter(flap, e?.opening ?? 0);
    open.visible = (e?.opening ?? 0) >= 0.999;
    closed.visible = !open.visible;
  };
}

type Frame = Pick<
  VehicleSnapshot,
  | 'yawRateRadS'
  | 'steeringAngleRad'
  | 'brakingLightsOn'
  | 'handbrakeActive'
  | 'engineLoad'
  | 'track'
>;

export function flugplatzDriver(cabin: Object3D, wheel: Object3D) {
  const node = (id: string) => part(cabin, id);
  const { clamp, smoothstep } = MathUtils;
  const pilot = node('Pilot'),
    hip = node('Hip'),
    helmet = node('Helmet'),
    column = node('Column');
  const hub = column.position.clone().sub(pilot.position);
  const { ratio } = cabinLayout(legendPreset('idr'));
  const power = powerRow(wheel);
  const axis = new Vector3(0, 0, 1);
  function arm(s: number, k: string) {
    const grip = node('Grip' + k),
      fingers = node('Fingers' + k),
      cuff = node('Cuff' + k).position;
    const wrist = new Vector3();
    const bend = elbow(node('Upper' + k), node('Lower' + k), new Vector3(s * 0.177, -1, 0.14));
    return (lock: number) => {
      // Narrow yoke with two distinct grips. On each half turn the lower
      // hand opens first, travels clear of the face, then plants on the
      // opposite grip before the higher hand leaves. Rewind by geometry.
      const sign = Math.sign(lock),
        phase = Math.abs(lock) % Math.PI;
      const high = s === sign;
      const u = smoothstep(phase, high ? 1.675 : 0.757, high ? 2.526 : 1.631);
      const t = sign * (phase - u * Math.PI);
      const lift = Math.sin(Math.PI * u) ** 2;
      const q = grip.quaternion.setFromAxisAngle(axis, t).premultiply(column.quaternion);
      grip.position
        .set(s * (0.139 + 0.018 * lift), 0, 0.096 * lift)
        .applyQuaternion(q)
        .add(hub);
      fingers.rotation.y = -s * lift * 1.115;
      bend(wrist.copy(cuff).applyQuaternion(q).add(grip.position));
    };
  }
  const left = arm(-1, 'L'),
    right = arm(1, 'R');
  function pedal(id: string, suffix: string) {
    const lever = node(id),
      boot = node('Shoe' + suffix);
    const initial = lever.rotation.x,
      rest = boot.rotation.x;
    return (amount: number) => {
      lever.rotation.x = initial - amount;
      boot.rotation.x = rest - amount;
    };
  }
  const brake = pedal('ServicePedal', 'L'),
    gas = pedal('AcceleratorPedal', 'R');
  function follow(inside: boolean, v?: Readonly<Frame>) {
    pilot.visible = !!v;
    hip.visible = !inside;
    const e = v?.track?.electric;
    const lock = (v?.steeringAngleRad ?? 0) * ratio;
    power(e);
    wheel.rotation.z = lock;
    left(lock);
    right(lock);
    helmet.rotation.y = clamp((v?.yawRateRadS ?? 0) * 0.092, -0.131, 0.131);
    brake(v?.brakingLightsOn && !v.handbrakeActive ? 0.143 : 0);
    gas(0.118 * clamp(v?.engineLoad ?? 0, 0, 1));
  }
  follow(false);
  return follow;
}

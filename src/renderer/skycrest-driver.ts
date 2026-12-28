import { MathUtils, type Object3D, Vector3 } from 'three';
import type { VehicleSnapshot } from '../shared/types';
import { skycrestRatio } from './cabin-layout';

type Motion = Pick<
  VehicleSnapshot,
  'steeringAngleRad' | 'gear' | 'simTimeSec' | 'speedKmh' | 'yawRateRadS'
>;
const smooth = MathUtils.smoothstep;
const lerp = MathUtils.lerp;

// The two hands feed the rim between them. While one hand slides back to
// the next grip, the other advances exactly with the shaft. The return
// follows the same continuous path even if the steering reverses half way.
function feed(hand: Object3D, side: number, angle: number) {
  const sign = Math.sign(angle);
  const push = side === sign;
  const stroke = 0.97;
  const stop = push ? 0.53 : 0.53 + stroke;
  const path = Math.abs(angle) - stop;
  if (path < 0) {
    hand.rotation.z = angle;
    return 0;
  }
  const u = (path / stroke) % 2;
  hand.rotation.z = sign * (stop + stroke * (u - 2 * smooth(u, 0, 1)));
  const slide = u < 1 ? Math.sin(Math.PI * u) : 0;
  return slide * slide;
}

// Solve the elbow as the intersection of spheres about shoulder and
// wrist. The outward pole keeps both elbows below the rim and away from
// the centre stack. Segment lengths and anchors come from the real GLB.
function arm(node: (id: string) => Object3D, side: number, column: Object3D) {
  const suffix = side === 1 ? 'R' : 'L';
  const upper = node('Sleeve' + suffix);
  const fore = node('Forearm' + suffix);
  const grip = node('Grip' + suffix);
  const palm = node('Palm' + suffix);
  const wrist = new Vector3();
  const axis = new Vector3();
  const pole = new Vector3();
  const elbow = new Vector3();
  const bone = new Vector3();
  function locate() {
    wrist.copy(palm.position).applyQuaternion(grip.quaternion).add(grip.position);
    wrist.applyQuaternion(column.quaternion).add(column.position);
  }
  locate();
  const humerus = fore.position.clone().sub(upper.position);
  const radius = wrist.clone().sub(fore.position);
  const a = humerus.length(),
    b = radius.length();
  humerus.normalize();
  radius.normalize();
  return (angle: number, shift: number) => {
    const transfer = feed(grip, side, angle);
    const turn = grip.rotation.z;
    // Relax the contact as a spoke passes underneath the returning glove.
    const radial = side * transfer * 0.022;
    grip.position.set(radial * Math.cos(turn), radial * Math.sin(turn), transfer * 0.029);
    if (shift > 0) {
      // The GT-32 has the lever to the driver's left. The pommel in
      // lever.py is 352 mm inboard of the eye and 585 mm below it.
      grip.rotation.z = lerp(turn, 0.31, shift);
      const cross = 4 * shift * (1 - shift);
      grip.position.x -= 0.175 * shift + 0.037 * cross;
      grip.position.y -= 0.272 * shift;
      grip.position.z += 0.013 * shift + 0.075 * cross;
    }
    locate();
    axis.subVectors(wrist, upper.position);
    const d = Math.min(axis.length(), a + b - 0.00001);
    axis.normalize();
    pole.set(side * 0.29, -1, 0.13);
    pole.addScaledVector(axis, -pole.dot(axis)).normalize();
    const x = (d * d + a * a - b * b) / (2 * d);
    elbow
      .copy(upper.position)
      .addScaledVector(axis, x)
      .addScaledVector(pole, Math.sqrt(Math.max(0, a * a - x * x)));
    upper.quaternion.setFromUnitVectors(
      humerus,
      bone.subVectors(elbow, upper.position).normalize(),
    );
    fore.position.copy(elbow);
    fore.quaternion.setFromUnitVectors(radius, bone.subVectors(wrist, elbow).normalize());
  };
}

export function skycrestDriver(cabin: Object3D, wheel: Object3D) {
  const root = cabin.getObjectByName('Occupant');
  if (!root) return;
  function node(id: string) {
    const part = cabin.getObjectByName(id);
    if (!part) throw Error('Missing GT-32 seat joint ' + id);
    return part;
  }
  const stored = node('Stowed');
  const helmet = node('HelmetPivot');
  const column = node('Arms');
  const left = arm(node, -1, column);
  const right = arm(node, 1, column);
  let gear = 0;
  let changed = -Infinity;
  root.visible = false;
  return (inside: boolean, state?: Motion) => {
    root.visible = !!state;
    stored.visible = !state;
    if (!state) {
      gear = 0;
      changed = -Infinity;
      wheel.rotation.z = 0;
      return;
    }
    helmet.visible = !inside;
    helmet.rotation.y = MathUtils.clamp(state.yawRateRadS * 0.166, -0.17, 0.17);
    const angle = state.steeringAngleRad * skycrestRatio;
    wheel.rotation.z = angle;
    if (gear !== state.gear) {
      if (gear > 0 && state.gear > 0 && state.speedKmh > 3 && Math.abs(angle) < 0.53)
        changed = state.simTimeSec;
      gear = state.gear;
    }
    const t = state.simTimeSec - changed;
    if (t < 0 || state.speedKmh < 1) changed = -Infinity;
    const shift =
      state.speedKmh > 1
        ? smooth(t, 0, 0.154) *
          (1 - smooth(t, 0.228, 0.402)) *
          (1 - smooth(Math.abs(angle), 0.305, 0.53))
        : 0;
    left(angle, shift);
    right(angle, 0);
  };
}

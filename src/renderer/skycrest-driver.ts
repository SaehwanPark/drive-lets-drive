import { MathUtils, type Object3D, Vector3 } from 'three';
import type { VehicleSnapshot } from '../shared/types';
import { skycrestRatio } from './cabin-layout';
import { relaxGlove } from './skycrest-glove';

type Motion = Pick<
  VehicleSnapshot,
  'steeringAngleRad' | 'gear' | 'simTimeSec' | 'speedKmh' | 'yawRateRadS'
>;
const smooth = MathUtils.smoothstep;
const lerp = MathUtils.lerp;
const travel = MathUtils.degToRad(42.5);
const handover = (bend: number) => lerp(0.53, 0.31 + travel, bend);

// The two hands feed the rim between them. While one hand slides back to
// the next grip, the other advances exactly with the shaft. The return
// follows the same continuous path even if the steering reverses half way.
function feed(hand: Object3D, side: number, angle: number, bend: number) {
  const sign = Math.sign(angle);
  const push = side === sign;
  // Feed the lower hand first at this hairpin. The outer hand can then
  // push to twelve o'clock while the inside hand settles above nine.
  // 42.5 degrees per stroke leaves room between the two thumbs and
  // clears the returning horizontal spoke at the next closed grip.
  const stroke = lerp(0.97, travel, bend);
  const firstPush = handover(bend);
  const distance = Math.abs(angle);
  // Enter and leave the measured section with the same alternating
  // strokes. Only the extra initial pull grows during the 29 m taper.
  const pull = push ? 0 : bend * travel * 2;
  if (!push && distance < firstPush) {
    const u = Math.max(0, (distance - 0.31) / (firstPush - 0.31));
    hand.rotation.z = sign * (distance - pull * smooth(u, 0, 1));
    return bend * open(u);
  }
  const stop = firstPush + (push ? 0 : stroke);
  if (distance < stop) {
    hand.rotation.z = sign * (distance - pull);
    return 0;
  }
  const u = ((distance - stop) / stroke) % 2;
  hand.rotation.z = sign * (stop - pull + stroke * (u - 2 * smooth(u, 0, 1)));
  if (u >= 1) return 0;
  const slide = Math.sin(Math.PI * u);
  return lerp(slide * slide, open(u), bend);
}

function open(u: number) {
  return smooth(u, 0, 0.29) * (1 - smooth(u, 0.71, 1));
}

// Solve the elbow as the intersection of spheres about shoulder and
// wrist. The outward pole keeps both elbows below the rim and away from
// the centre stack. Segment lengths and anchors come from the real GLB.
function arm(node: (id: string) => Object3D, side: number, column: Object3D) {
  const suffix = side === 1 ? 'R' : 'L';
  const upper = node('Sleeve' + suffix);
  const fore = node('Forearm' + suffix);
  const grip = node('Grip' + suffix);
  const relax = relaxGlove(grip);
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
  return (angle: number, shift: number, bend: number) => {
    const transfer = feed(grip, side, angle, bend) * (1 - shift);
    const turn = grip.rotation.z;
    // Keep the returning palm on the leather as its fingers uncurl.
    const reach = smooth(shift, 0, 0.065) * (1 - smooth(shift, 0.58, 0.98));
    relax(Math.max(transfer, reach) * bend);
    const radial = side * transfer * lerp(0.022, 0.0009, bend);
    grip.position.set(
      radial * Math.cos(turn),
      radial * Math.sin(turn),
      transfer * lerp(0.029, 0.0014, bend),
    );
    if (shift > 0) {
      // The GT-32 has the lever to the driver's left. The pommel in
      // lever.py is 352 mm inboard of the eye and 585 mm below it.
      // First uncurl, then clear the rim towards the driver. A direct
      // diagonal reach drags the index finger through the leather.
      const along = lerp(shift, smooth(shift, 0.21, 1), bend);
      const cross = 4 * along * (1 - along);
      const lift = smooth(shift, 0.035, 0.235) * (1 - smooth(shift, 0.235, 1));
      const out = 0.014 * bend * smooth(shift, 0.06, 0.13) * (1 - smooth(shift, 0.17, 0.25));
      grip.rotation.z = lerp(turn, 0.31, along);
      grip.position.x -= 0.175 * along + 0.037 * cross + out * Math.cos(0.425 - turn);
      grip.position.y += out * Math.sin(0.425 - turn) - 0.272 * along;
      grip.position.z += 0.013 * along + 0.075 * lerp(cross, lift, bend);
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
  return (inside: boolean, state?: Motion, bend = 1) => {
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
    // On a left turn the right hand pushes with the rim through the
    // first stroke. The free left hand can downshift during that stroke.
    // Bring it back before the supporting hand starts to slide.
    const limit = angle > 0 ? handover(bend) : bend > 0 ? 0.31 : 0.53;
    if (gear !== state.gear) {
      if (gear > 0 && state.gear > 0 && state.speedKmh > 3 && Math.abs(angle) < limit)
        changed = state.simTimeSec;
      gear = state.gear;
    }
    const t = state.simTimeSec - changed;
    if (t < 0 || state.speedKmh < 1) changed = -Infinity;
    const shift =
      state.speedKmh > 1
        ? smooth(t, 0, 0.154) *
          (1 - smooth(t, 0.228, 0.402)) *
          (1 - smooth(Math.abs(angle), limit - lerp(0.225, angle > 0 ? 0.16 : 0.1, bend), limit))
        : 0;
    left(angle, shift, bend);
    right(angle, 0, bend);
  };
}

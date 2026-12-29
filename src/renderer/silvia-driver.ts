import { Euler, MathUtils, Quaternion, Vector3, type Object3D } from 'three';
import { VEHICLE_PRESETS } from '../shared/presets';
import type { VehicleSnapshot } from '../shared/types';
import { cabinLayout } from './cabin-layout';
import { elbow } from './elbow';

const car = VEHICLE_PRESETS.fr_coupe;
const { ratio } = cabinLayout(car);
const { clamp, lerp, smoothstep } = MathUtils;
type Motion = Pick<
  VehicleSnapshot,
  | 'simTimeSec'
  | 'engineRpm'
  | 'speedKmh'
  | 'gear'
  | 'engineLoad'
  | 'steeringAngleRad'
  | 'brakingLightsOn'
  | 'yawRateRadS'
>;
type Part = (name: string) => Object3D;

// On the six-speed S15 the reverse detent is to the RIGHT of sixth.
// ±35 mm along each lane, 28 mm across the gate at a radius of 139 mm.
function linkage(rod: Object3D) {
  let last = -Infinity,
    gear = 0,
    rpm = 0,
    rate = 0,
    change = -Infinity;
  let approaching = 0,
    weight = 0,
    carry = 0,
    across = 0,
    along = 0;
  return (v?: Motion) => {
    if (!v) {
      rod.rotation.set(0, 0, 0);
      last = -Infinity;
      return 0;
    }
    const { simTimeSec: t, gear: g, engineRpm: r } = v,
      dt = t - last;
    if (!dt && gear === g) return weight;
    const lane = g < 0 ? -0.394 : g === 0 ? 0 : 0.203 * (1 - Math.floor((g - 1) / 2));
    const slot = g === 0 ? 0 : g > 0 && g % 2 ? -0.257 : 0.257;
    const available = 1 - smoothstep(Math.abs(v.steeringAngleRad * ratio), 0.22, 0.565);
    if (dt <= 0 || dt > 0.29) {
      rate = weight = carry = approaching = 0;
      change = -Infinity;
    } else if (g !== gear) {
      change = t;
      across = rod.rotation.z;
      along = rod.rotation.x;
      carry = approaching === g && weight > 0.68 && available > 0.91 ? 1 : 0;
      approaching = rate = 0;
    } else if (carry === 0) {
      rate = lerp(rate, (r - rpm) / dt, 1 - Math.exp(-33 * dt));
      const next =
        !v.brakingLightsOn &&
        g < car.drivetrain.gearRatios.length &&
        v.engineLoad > 0.29 &&
        rate > 250
          ? 1
          : v.brakingLightsOn && g > 1 && rate < -160 && v.engineLoad < 0.22
            ? -1
            : 0;
      const toShift = (next === 1 ? car.drivetrain.upshiftRpm : car.drivetrain.downshiftRpm) - r;
      // Only the hand can lead a change. The lever follows the accepted gear.
      const wait = next ? toShift / rate : Infinity;
      const move = t - change > 0.354 && wait > -0.037 && wait < 0.43 && Math.abs(toShift) < 2170;
      approaching = move ? g + next : 0;
      weight = clamp(
        move ? 1 - smoothstep(wait, 0.106, 0.422) : 0,
        weight - 4.9 * dt,
        weight + 5.4 * dt,
      );
    }
    const age = t - change;
    rod.rotation.set(
      along * (1 - smoothstep(age, 0, 0.056)) + slot * smoothstep(age, 0.088, 0.154),
      0,
      lerp(across, lane, smoothstep(age, 0.05, 0.094)),
    );
    if (carry) {
      weight = 1 - smoothstep(age, 0.154, 0.389);
      if (!weight || available < 0.91) carry = 0;
    }
    weight = g > 0 && v.speedKmh > 3.5 ? Math.min(available, weight) : 0;
    last = t;
    gear = g;
    rpm = r;
    return weight;
  };
}

function hand(part: Part, side: 'L' | 'R', centre: Vector3, axis: Vector3) {
  const s = side === 'L' ? -1 : 1;
  const grip = part('Grip' + side),
    fingers = part('Knuckles' + side);
  const offset = grip.position.clone().sub(centre),
    wrist = part('Cuff' + side).position;
  const solve = elbow(part('Upper' + side), part('Lower' + side), new Vector3(s * 0.16, -1, 0.161));
  const pinch = new Quaternion().setFromEuler(new Euler(-0.662, 0.293, 0.743, 'YXZ'));
  const wristPoint = new Vector3();
  return (yaw: number, reach: number, knob: Vector3) => {
    // At lock, the lower glove releases and feeds in alternating 39° arcs.
    const sense = Math.sign(yaw),
      total = Math.abs(yaw),
      feed = 0.687;
    const lead = 0.382 + (s === sense ? 0 : feed),
      u = Math.max(0, (total - lead) / feed) % 2;
    const push = Math.min(total, lead) + feed * (u - 2 * smoothstep(u, 0, 1));
    const peel = u < 1 ? Math.sin(Math.PI * u) ** 2 : 0;
    const roll = grip.quaternion.setFromAxisAngle(axis, sense * push);
    const p = grip.position
      .copy(offset)
      .applyQuaternion(roll)
      .add(centre)
      .addScaledVector(axis, 0.054 * peel);
    const clear = Math.sin(Math.PI * reach);
    fingers.rotation.y = -s * (0.736 * peel + 0.76 * clear + 0.307 * reach);
    if (reach > 0) {
      // Rise over the handbrake before curling over the leather ball.
      p.lerp(knob, reach);
      p.x += 0.018 * clear;
      p.y += 0.069 * clear;
      p.z += 0.058 * clear;
      roll.slerp(pinch, reach);
    }
    solve(wristPoint.copy(wrist).applyQuaternion(roll).add(p));
  };
}

export function silviaDriver(cabin: Object3D, wheel: Object3D) {
  const part: Part = (name) => {
    const o = cabin.getObjectByName(name);
    if (!o) throw Error('Missing S15 assembly ' + name);
    return o;
  };
  const pilot = part('Pilot'),
    hip = part('Hip'),
    head = part('Helmet'),
    column = part('Column');
  const centre = column.position.clone().sub(pilot.position);
  const axis = new Vector3(0, 0, 1).applyQuaternion(column.quaternion);
  const left = hand(part, 'L', centre, axis),
    right = hand(part, 'R', centre, axis);
  const stick = part('Selector'),
    knob = part('Knob'),
    ball = new Vector3();
  const observeShift = linkage(stick);
  pilot.visible = false;
  function animate(inside: boolean, state?: Motion) {
    pilot.visible = !!state;
    hip.visible = !inside;
    const amount = observeShift(state);
    const turn = (state?.steeringAngleRad ?? 0) * ratio;
    wheel.rotation.z = turn;
    if (!state) return;
    head.rotation.y = clamp(state.yawRateRadS * 0.146, -0.224, 0.224);
    ball.copy(knob.position).applyQuaternion(stick.quaternion).add(stick.position);
    left(turn, 0, ball);
    right(turn, amount, ball);
  }
  return Object.assign(animate, { observeShift });
}

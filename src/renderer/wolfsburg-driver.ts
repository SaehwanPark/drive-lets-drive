import { Euler, MathUtils, Quaternion, Vector3, type Object3D } from 'three';
import type { VehicleSnapshot } from '../shared/types';
import { VEHICLE_PRESETS } from '../shared/presets';
import { cabinLayout } from './cabin-layout';
import { elbow } from './elbow';

type Sample = Pick<
  VehicleSnapshot,
  | 'gear'
  | 'engineRpm'
  | 'engineLoad'
  | 'speedKmh'
  | 'steeringAngleRad'
  | 'brakingLightsOn'
  | 'simTimeSec'
  | 'yawRateRadS'
>;
const car = VEHICLE_PRESETS.awd_hatch;
const { ratio } = cabinLayout(car),
  { upshiftRpm, downshiftRpm } = car.drivetrain;
const { smoothstep, lerp, clamp } = MathUtils;

// Initial gear and replay seeks land directly in their slots. For a shift
// the lever first crosses neutral, then takes the fork. Reverse is a fourth
// lane beyond 1/2. Clear the push-down lock before moving across.
function linkage(lever: Object3D) {
  const neutral = lever.position.y;
  let last = -Infinity,
    lastGear = 0,
    lastRpm = 0,
    velocity = 0,
    previousX = 0,
    previousZ = 0,
    previousY = neutral;
  let change = -Infinity,
    expected = 0,
    grasp = false,
    reach = 0;
  return (v?: Sample) => {
    if (!v) {
      last = change = -Infinity;
      lastGear = velocity = expected = reach = 0;
      grasp = false;
      lever.position.y = neutral;
      lever.rotation.set(0, 0, 0);
      return 0;
    }
    const { gear, simTimeSec: t, engineRpm: rpm } = v;
    const step = t - last;
    if (!step && gear === lastGear) return reach;
    const allowance = 1 - smoothstep(Math.abs(v.steeringAngleRad * ratio), 0.277, 0.526);
    if (step <= 0 || step > 0.34) {
      change = -Infinity;
      expected = reach = velocity = 0;
      grasp = false;
      previousX = previousZ = 0;
      previousY = neutral;
    } else if (gear !== lastGear) {
      previousX = lever.rotation.x;
      previousZ = lever.rotation.z;
      previousY = lever.position.y;
      change = t;
      grasp = gear === expected && reach > 0.701 && allowance > 0.916;
      expected = velocity = 0;
    } else if (!grasp) {
      velocity += ((rpm - lastRpm) / step - velocity) * (1 - Math.exp(-step * 29));
      const rising =
        gear > 0 && gear < 6 && velocity > 210 && v.engineLoad > 0.36 && !v.brakingLightsOn;
      const falling = gear > 1 && velocity < -158 && v.engineLoad < 0.25 && v.brakingLightsOn;
      const delta = (rising ? upshiftRpm : downshiftRpm) - rpm;
      const seconds = velocity ? delta / velocity : Infinity;
      const approach =
        (rising || falling) &&
        seconds > -0.051 &&
        seconds < 0.49 &&
        Math.abs(delta) < 2330 &&
        t - change > 0.345;
      expected = approach ? gear + (rising ? 1 : -1) : 0;
      const want = approach ? 1 - smoothstep(seconds, 0.141, 0.459) : 0;
      reach = clamp(want, reach - 5.8 * step, reach + 5.53 * step);
    }

    const age = t - change;
    const down = gear < 0;
    const extended = down || previousY < neutral - 0.002;
    const across = extended ? 0.077 : 0.053;
    const selected = extended ? 0.145 : 0.106;
    const lane = down ? 0.432 : gear === 0 ? 0 : 0.214 * (1 - Math.floor((gear - 1) / 2));
    const fore = gear === 0 ? 0 : down || gear % 2 === 1 ? -0.272 : 0.24;
    lever.rotation.set(
      previousX * (1 - smoothstep(age, 0, 0.055)) +
        fore * smoothstep(age, selected, selected + 0.061),
      0,
      lerp(previousZ, lane, smoothstep(age, across, selected)),
    );
    lever.position.y = lerp(
      previousY,
      neutral - (down ? 0.011 : 0),
      down ? smoothstep(age, 0.024, 0.069) : smoothstep(age, 0.149, 0.199),
    );
    if (grasp) {
      reach = 1 - smoothstep(age, 0.181, 0.377);
      grasp = allowance > 0.91 && reach > 0;
    }
    reach = gear > 0 && Math.abs(v.speedKmh) > 4 ? Math.min(reach, allowance) : 0;
    last = t;
    lastRpm = rpm;
    lastGear = gear;
    return reach;
  };
}

export function wolfsburgDriver(cabin: Object3D, wheel: Object3D) {
  function part(key: string) {
    const n = cabin.getObjectByName(key);
    if (!n) throw Error('Missing Mk7 joint ' + key);
    return n;
  }
  const pilot = part('Pilot'),
    hip = part('Hip'),
    helmet = part('Helmet');
  const selector = part('Selector'),
    knob = part('Knob');
  const column = part('Column'),
    centre = column.position.clone().sub(pilot.position);
  const normal = new Vector3(0, 0, 1).applyQuaternion(column.quaternion);
  const ball = new Vector3();
  const observeShift = linkage(selector);
  const hold = new Quaternion().setFromEuler(new Euler(-0.863, 0.137, 0.589, 'YXZ'));
  function arm(key: 'L' | 'R', side: number) {
    const hand = part('Grip' + key),
      digits = part('Fingers' + key);
    const wrist = part('Cuff' + key).position,
      goal = new Vector3();
    const solve = elbow(
      part('Upper' + key),
      part('Lower' + key),
      new Vector3(side * 0.241, -1, 0.114),
    );
    const start = hand.position.clone().sub(centre);
    return (angle: number, toBall = 0) => {
      // Alternate hands before either wrist reaches the flat. Slide back
      // just clear of the silver thumb pad, regrip, then feed again.
      const dir = Math.sign(angle);
      const turn = Math.abs(angle);
      const arc = 0.603;
      const lead = dir === side ? 0.466 : 0.466 + arc;
      const phase = (Math.max(0, turn - lead) / arc) % 2;
      const slide = phase < 1 ? Math.sin(phase * Math.PI) ** 2 : 0;
      const twist = dir * (Math.min(turn, lead) + (phase - 2 * smoothstep(phase, 0, 1)) * arc);
      const q = hand.quaternion.setFromAxisAngle(normal, twist);
      const p = hand.position
        .copy(start)
        .applyQuaternion(q)
        .add(centre)
        .addScaledVector(normal, 0.064 * slide);
      const bend = Math.sin(toBall * Math.PI);
      digits.rotation.y = -side * (0.91 * slide + 0.58 * bend + 0.278 * toBall);
      if (toBall) {
        p.lerp(ball, toBall);
        p.z += bend * 0.074;
        p.y += bend * 0.041;
        p.x -= bend * 0.014;
        q.slerp(hold, toBall);
      }
      solve(goal.copy(wrist).applyQuaternion(q).add(p));
    };
  }
  const left = arm('L', -1),
    right = arm('R', 1);
  pilot.visible = false;
  function follow(inside: boolean, v?: Sample) {
    pilot.visible = !!v;
    hip.visible = !inside;
    const reach = observeShift(v);
    const angle = (v?.steeringAngleRad ?? 0) * ratio;
    wheel.rotation.z = angle;
    if (!v) return;
    helmet.rotation.y = clamp(v.yawRateRadS * 0.128, -0.25, 0.25);
    ball.copy(knob.position).applyQuaternion(selector.quaternion).add(selector.position);
    left(angle);
    right(angle, reach);
  }
  return Object.assign(follow, { observeShift });
}

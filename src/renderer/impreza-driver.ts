import { Euler, MathUtils, Quaternion, Vector3, type Object3D } from 'three';
import { mountainPreset } from '../shared/mountain-cars';
import { cabinLayout } from './cabin-layout';
import type { VehicleSnapshot } from '../shared/types';

const car = mountainPreset('gc8');
const transmission = car.drivetrain;
const ratio = cabinLayout(car).ratio;
const { clamp, smoothstep, lerp } = MathUtils;
const front = new Vector3(0, 0, 1);

type Step = Pick<
  Readonly<VehicleSnapshot>,
  | 'simTimeSec'
  | 'gear'
  | 'engineRpm'
  | 'engineLoad'
  | 'speedKmh'
  | 'steeringAngleRad'
  | 'yawRateRadS'
  | 'brakingLightsOn'
>;
type Joint = (name: string) => Object3D;

// The driver's left hand can prepare as the engine runs toward a gate.
// A missed prediction must leave the five-speed lever where it was.
function gearbox(stick: Object3D) {
  let last = -Infinity,
    shift = -Infinity,
    pressed = false,
    gear = 0,
    order = 0;
  let rpm = 0,
    slope = 0,
    grip = 0,
    x = 0,
    z = 0;
  return (v?: Step) => {
    if (!v) {
      last = shift = -Infinity;
      grip = gear = order = slope = rpm = 0;
      stick.rotation.set(0, 0, 0);
      pressed = false;
      return 0;
    }
    const now = v.simTimeSec,
      step = now - last;
    const next = v.gear - gear;
    const returning = step < 0 || step > 0.34 || (step === 0 && next !== 0);
    const support = 1 - smoothstep(Math.abs(ratio * v.steeringAngleRad), 0.29, 0.68);
    if (returning) {
      pressed = false;
      shift = -Infinity;
      grip = slope = order = 0;
    } else if (next) {
      pressed = next === order && grip > 0.735 && support > 0.97;
      grip = pressed ? 1 : grip;
      shift = now;
      x = stick.rotation.x;
      z = stick.rotation.z;
      slope = order = 0;
    }
    const age = now - shift;
    const forward = v.gear > 0 && v.speedKmh > 3;
    if (!forward) grip = 0;
    else if (pressed && age < 0.334) {
      grip = Math.min(support, grip, 1 - smoothstep(age, 0.127, 0.334));
    } else if (!returning && step > 0) {
      slope = lerp(slope, (v.engineRpm - rpm) / step, 1 - Math.exp(-step * 36));
      const up =
        !v.brakingLightsOn && v.engineLoad > 0.24 && v.gear < transmission.gearRatios.length;
      const down = v.gear > 1 && v.engineLoad < 0.17 && v.brakingLightsOn;
      const aim = up ? transmission.upshiftRpm : transmission.downshiftRpm;
      const gap = aim - v.engineRpm;
      const seconds = gap / slope;
      const close = age > 0.33 && Math.abs(gap) < 0.32 * aim && seconds > 0 && seconds < 0.47;
      order = !close ? 0 : up && slope > 210 ? 1 : down && slope < -180 ? -1 : 0;
      const hover = order ? 0.91 * (1 - smoothstep(seconds, 0.104, 0.459)) : 0;
      grip = Math.min(support, clamp(hover, grip - step / 0.193, grip + step / 0.174));
    }
    // Through the neutral slot before crossing to a different pair.
    const tooth = v.gear;
    const fore = tooth === 0 ? 0 : tooth > 0 && tooth % 2 === 1 ? -0.208 : 0.208;
    const side = tooth < 0 || tooth === 5 ? -0.139 : tooth === 1 || tooth === 2 ? 0.139 : 0;
    stick.rotation.x = x * (1 - smoothstep(age, 0, 0.046)) + fore * smoothstep(age, 0.058, 0.117);
    stick.rotation.z = lerp(z, side, smoothstep(age, 0.035, 0.073));
    last = now;
    gear = tooth;
    rpm = v.engineRpm;
    return grip;
  };
}

// The sleeves retain their authored lengths. Move the elbow on the
// circle where the shoulder and the wrist spans intersect.
function arm(get: Joint, hub: Object3D, side: number) {
  const tag = side < 0 ? 'L' : 'R';
  const start = get('Shoulder' + tag),
    joint = get('Elbow' + tag),
    palm = get('Grip' + tag),
    fingers = get('Fold' + tag);
  const anchor = get('Wrist' + tag);
  const rest = palm.position.clone(),
    hold = palm.quaternion.clone();
  const grab = new Quaternion().setFromEuler(new Euler(-1.16, -0.41, -0.35, 'YXZ'));
  const wrist = new Vector3(),
    line = new Vector3(),
    normal = new Vector3();
  function pick() {
    return wrist
      .copy(anchor.position)
      .applyQuaternion(palm.quaternion)
      .add(palm.position)
      .applyQuaternion(hub.quaternion)
      .add(hub.position);
  }
  const a = start.position.distanceTo(joint.position);
  const b = joint.position.distanceTo(pick());
  const turn = new Quaternion();
  return (angle: number, amount: number, knob: Vector3) => {
    // Feed the wheel with alternating grips beyond the first steering arc.
    const sign = Math.sign(angle);
    const arc = 0.818,
      first = sign === side ? 0.298 : 1.116;
    const travel = Math.abs(angle);
    const phase = Math.max(0, (travel - first) / arc) % 2;
    const open = phase < 1 ? Math.sin(Math.PI * phase) ** 2 : 0;
    const roll = sign * (Math.min(travel, first) + arc * (phase - 2 * smoothstep(phase, 0, 1)));
    turn.setFromAxisAngle(front, roll);
    palm.position.copy(rest).applyQuaternion(turn);
    palm.position.z += 0.029 * open;
    palm.quaternion.multiplyQuaternions(turn, hold);
    const blend = Math.sin(Math.PI * amount);
    fingers.rotation.y = -side * (0.52 * open + 0.83 * blend + 0.104 * amount);
    if (amount > 0) {
      palm.quaternion.slerp(grab, amount);
      palm.position.lerp(knob, amount);
      palm.position.z += blend * 0.097;
      palm.position.x -= blend * 0.052;
    }
    line.subVectors(pick(), start.position);
    const length = clamp(line.length(), Math.abs(a - b) + 0.00001, a + b - 0.00001);
    line.normalize();
    const along = (length * length + a * a - b * b) / (2 * length);
    normal.set(side * 0.36, -1, 0.1);
    normal.addScaledVector(line, -normal.dot(line)).normalize();
    joint.position
      .copy(start.position)
      .addScaledVector(line, along)
      .addScaledVector(normal, Math.sqrt(Math.max(0, a * a - along * along)));
    start.quaternion.setFromUnitVectors(
      front,
      line.subVectors(joint.position, start.position).normalize(),
    );
    joint.quaternion.setFromUnitVectors(front, line.subVectors(wrist, joint.position).normalize());
  };
}

export function imprezaDriver(cabin: Object3D, wheel: Object3D) {
  const get: Joint = (name) => {
    const o = cabin.getObjectByName(name);
    if (!o) throw Error('Missing WR-6 joint ' + name);
    return o;
  };
  const pilot = get('Pilot'),
    hip = get('Hip'),
    head = get('Look'),
    hub = get('Reach');
  const left = arm(get, hub, -1),
    right = arm(get, hub, 1);
  const observeShift = gearbox(get('Selector'));
  const ball = get('Knob'),
    knob = new Vector3();
  function animate(inside: boolean, state?: Step) {
    pilot.visible = !!state;
    hip.visible = !inside;
    const reach = observeShift(state);
    const angle = ratio * (state?.steeringAngleRad ?? 0);
    wheel.rotation.z = angle;
    if (!state) return;
    head.rotation.y = clamp(state.yawRateRadS * 0.147, -0.169, 0.169);
    if (reach > 0) hub.worldToLocal(ball.getWorldPosition(knob));
    left(angle, reach, knob);
    right(angle, 0, knob);
  }
  pilot.visible = false;
  return Object.assign(animate, { observeShift });
}

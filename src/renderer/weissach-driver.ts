import { Euler, MathUtils, Quaternion, Vector3, type Object3D } from 'three';
import { VEHICLE_PRESETS } from '../shared/presets';
import type { VehicleSnapshot } from '../shared/types';
import { cabinLayout } from './cabin-layout';
import { elbow } from './elbow';

const { clamp, lerp, smoothstep } = MathUtils;
const spec = VEHICLE_PRESETS.rr_classic;
const { ratio } = cabinLayout(spec);
type Frame = Pick<
  VehicleSnapshot,
  | 'simTimeSec'
  | 'speedKmh'
  | 'gear'
  | 'engineRpm'
  | 'engineLoad'
  | 'steeringAngleRad'
  | 'yawRateRadS'
  | 'handbrakeActive'
  | 'brakingLightsOn'
>;

// The deck rack is inclined. Its carriage travels up and aft before
// pitching the painted surround, blades and folded returns as a unit.
export function weissachSpoiler(plate: Object3D) {
  const y = plate.position.y;
  const { raiseMetres, travelRadians } = plate.userData;
  if (
    !(raiseMetres > 0 && travelRadians > 0) ||
    !plate.getObjectByName('IntakeLip') ||
    !plate.getObjectByName('Slat13')
  )
    throw Error('Incomplete 964 intake lift');
  let deployed = false,
    fraction = 0,
    last = -Infinity;
  return (v?: Pick<Frame, 'speedKmh' | 'simTimeSec'>, dt = 0) => {
    if (!v || v.simTimeSec < last) {
      deployed = false;
      fraction = 0;
      last = -Infinity;
    }
    if (v) {
      // Road controller hysteresis. The exact actuator speed is an estimate.
      if (v.speedKmh > 80) deployed = true;
      if (v.speedKmh < 15) deployed = false;
      if (last !== v.simTimeSec)
        fraction = clamp(fraction + Math.max(0, dt) * (deployed ? 0.92 : -1.18), 0, 1);
      last = v.simTimeSec;
    }
    const t = smoothstep(fraction, 0, 1);
    plate.position.y = y + t * raiseMetres;
    plate.rotation.x = -t * travelRadians;
  };
}

function shift(lever: Object3D, clutch: Object3D, length: number) {
  const rest = clutch.rotation.x;
  let stamp = -Infinity,
    last = -Infinity,
    gear = 0,
    rpm = 0,
    slope = 0;
  let grip = 0,
    start = 0,
    side = 0,
    depth = 0,
    previousSide = 0,
    previousDepth = 0;
  const { upshiftRpm, downshiftRpm } = spec.drivetrain;
  function clear() {
    stamp = last = -Infinity;
    gear = rpm = slope = grip = start = side = depth = previousSide = previousDepth = 0;
    clutch.rotation.x = rest;
    lever.rotation.set(0, 0, 0);
  }
  return (v?: Readonly<Frame>) => {
    if (!v) {
      clear();
      return 0;
    }
    const time = v.simTimeSec,
      dt = time - last;
    if (dt === 0 && v.gear === gear) return grip;
    if (dt < 0 || dt > 0.27) clear();
    else if (v.gear !== gear) {
      stamp = time;
      previousSide = side;
      previousDepth = depth;
      start = grip;
      slope = 0;
    }
    gear = v.gear;
    const age = time - stamp;
    const lane = gear === 0 ? 0 : gear < 0 ? -2 : Math.floor((gear - 1) / 2) - 1;
    // G50/10, 104 mm between stops. Return to neutral before crossing
    // the H. Reverse lies left of first. The sim alone has a sixth ratio.
    const row = gear === 0 ? 0 : gear % 2 === 0 ? 1 : -1;
    const catchUp = (1 - start) * 0.156;
    const out = catchUp + 0.064;
    const across = out + (lane === -2 || previousSide < -0.045 ? 0.117 : 0.069);
    const into = across + 0.066;
    depth =
      previousDepth * (1 - smoothstep(age, catchUp, out)) +
      0.052 * row * smoothstep(age, across, into);
    side = lerp(previousSide, 0.031 * lane, smoothstep(age, out, across));
    const gate = -Math.asin(side / length);
    lever.rotation.set(Math.asin(depth / (length * Math.cos(gate))), 0, gate);
    clutch.rotation.x =
      rest -
      0.253 *
        smoothstep(age, catchUp - 0.072, out - 0.016) *
        (1 - smoothstep(age, across + 0.02, into + 0.074));
    if (age < into + 0.215) {
      grip =
        age < catchUp
          ? lerp(start, 1, smoothstep(age, 0, catchUp))
          : 1 - smoothstep(age, into + 0.033, into + 0.215);
    } else if (dt > 0 && dt < 0.27) {
      // Start reaching before the automatic shift only if the current
      // trend is still approaching the corresponding shift point.
      slope = lerp(slope, (v.engineRpm - rpm) / dt, 1 - Math.exp(-dt * 22));
      const up = gear > 0 && gear < 6 && v.engineLoad > 0.33 && slope > 250 && !v.brakingLightsOn;
      const down = gear > 1 && v.engineLoad < 0.31 && slope < -192 && v.brakingLightsOn;
      const distance = (up ? upshiftRpm : downshiftRpm) - v.engineRpm;
      const remaining = distance / slope;
      const ready = (up || down) && remaining > -0.047 && Math.abs(distance) < 1620;
      const target = ready ? 1 - smoothstep(remaining, 0.087, 0.347) : 0;
      grip = clamp(target, grip - dt * 5.43, grip + dt * 6.31);
    }
    grip *= 1 - smoothstep(Math.abs(v.steeringAngleRad * ratio), 0.27, 0.674);
    last = time;
    rpm = v.engineRpm;
    return grip;
  };
}

export function weissachDriver(cabin: Object3D, wheel: Object3D) {
  function node(name: string) {
    const n = cabin.getObjectByName(name);
    if (!n) throw Error('Missing 964 driver part ' + name);
    return n;
  }
  const pilot = node('Pilot'),
    hip = node('Hip'),
    helmet = node('Helmet');
  const column = node('Column'),
    centre = column.position.clone().sub(pilot.position);
  const axis = new Vector3(0, 0, 1).applyQuaternion(column.quaternion);
  const knob = node('Knob'),
    target = new Vector3();
  const hold = new Quaternion().setFromEuler(new Euler(-1.027, -0.174, 0.458, 'ZXY'));
  const observeShift = shift(node('Selector'), node('ClutchPedal'), knob.position.y);
  const foot = node('ServicePedal'),
    gas = node('AcceleratorPedal');
  const neutral = foot.rotation.x,
    idle = gas.rotation.x;
  const lever = node('ParkingBrake'),
    warning = node('ParkingLens'),
    symbol = node('ParkWarning');
  const hour = node('Hour'),
    minute = node('Minute');
  function arm(s: number, k: string) {
    const grip = node('Grip' + k),
      fingers = node('Fingers' + k),
      cuff = node('Cuff' + k).position;
    const offset = grip.position.clone().sub(centre);
    const wrist = new Vector3();
    const flex = elbow(node('Upper' + k), node('Lower' + k), new Vector3(s * 0.269, -1, 0.062));
    return (rotation: number, toGear = 0) => {
      // Only one palm slips to a new sector at a time. A narrow lift
      // above the horn bridges the two horizontal bars on each side.
      const sign = Math.sign(rotation),
        angle = Math.abs(rotation);
      const step = 0.603;
      const reach = sign === s ? 1.053 : 0.45;
      const wave = (Math.max(0, angle - reach) / step) % 2;
      const air = wave < 1 ? Math.sin(Math.PI * wave) ** 2 : 0;
      const turn = sign * (Math.min(angle, reach) + step * (wave - 2 * smoothstep(wave, 0, 1)));
      const rotationQ = grip.quaternion.setFromAxisAngle(axis, turn);
      const hand = grip.position
        .copy(offset)
        .applyQuaternion(rotationQ)
        .add(centre)
        .addScaledVector(axis, 0.061 * air);
      const lift = Math.sin(Math.PI * toGear);
      fingers.rotation.y = -s * (0.787 * air + 0.66 * lift + 0.208 * toGear);
      if (toGear > 0) {
        hand.lerp(target, toGear);
        hand.z += 0.088 * lift;
        hand.y += 0.061 * lift;
        hand.x += 0.018 * lift;
        rotationQ.slerp(hold, toGear);
      }
      flex(wrist.copy(cuff).applyQuaternion(rotationQ).add(hand));
    };
  }
  const left = arm(-1, 'L'),
    right = arm(1, 'R');
  function follow(inside: boolean, v?: Readonly<Frame>) {
    const shiftGrip = observeShift(v);
    pilot.visible = !!v;
    hip.visible = !inside;
    helmet.rotation.y = clamp((v?.yawRateRadS ?? 0) * 0.109, -0.19, 0.19);
    const parked = !!v?.handbrakeActive;
    lever.rotation.x = parked ? 0.259 : 0;
    warning.visible = symbol.visible = parked;
    foot.rotation.x = neutral - (v?.brakingLightsOn && !parked ? 0.221 : 0);
    gas.rotation.x = idle - 0.186 * clamp(v?.engineLoad ?? 0, 0, 1);
    // The small right dial starts at 09:10. Never bind it to wall time.
    const minutes = 550 + (v?.simTimeSec ?? 0) / 60;
    hour.rotation.z = 2 * Math.PI * (0.25 - (minutes % 720) / 720);
    minute.rotation.z = 2 * Math.PI * (0.25 - (minutes % 60) / 60);
    const rotation = (v?.steeringAngleRad ?? 0) * ratio;
    wheel.rotation.z = rotation;
    if (shiftGrip) pilot.worldToLocal(knob.getWorldPosition(target));
    left(rotation);
    right(rotation, shiftGrip);
  }
  follow(false);
  return Object.assign(follow, { observeShift });
}

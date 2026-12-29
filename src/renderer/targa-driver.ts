import { Euler, MathUtils, Quaternion, Vector3, type Object3D } from 'three';
import { VEHICLE_PRESETS } from '../shared/presets';
import type { VehicleSnapshot } from '../shared/types';
import { cabinLayout } from './cabin-layout';
import { elbow } from './elbow';

const { clamp, smoothstep, lerp } = MathUtils;
const car = VEHICLE_PRESETS.rr_targa;
const { ratio } = cabinLayout(car);

type Sample = Pick<
  VehicleSnapshot,
  | 'speedKmh'
  | 'simTimeSec'
  | 'engineRpm'
  | 'engineLoad'
  | 'yawRateRadS'
  | 'steeringAngleRad'
  | 'gear'
  | 'brakingLightsOn'
  | 'handbrakeActive'
  | 'tcsActive'
>;

// The two arms move with the foil. The feet remain fastened to the deck.
// Estimate actuator travel from the raised view. This is a visual device.
export function targaSpoiler(carrier: Object3D) {
  const home = carrier.position.y;
  const { raiseMetres, travelRadians } = carrier.userData;
  if (!(raiseMetres > 0 && travelRadians > 0) || !carrier.getObjectByName('RearWing'))
    throw Error('Disconnected Targa spoiler');
  let last = -Infinity,
    up = false,
    fraction = 0;
  return (v?: Pick<Sample, 'speedKmh' | 'simTimeSec'>, dt = 0) => {
    if (!v || v.simTimeSec < last) {
      up = false;
      fraction = 0;
      last = -Infinity;
    }
    if (v) {
      const speed = Math.abs(v.speedKmh);
      if (speed > 120) up = true;
      if (speed < 80) up = false;
      if (last !== v.simTimeSec)
        fraction = clamp(fraction + Math.max(0, dt) * (up ? 1.11 : -1.29), 0, 1);
      last = v.simTimeSec;
    }
    const position = smoothstep(fraction, 0, 1);
    carrier.position.y = home + raiseMetres * position;
    carrier.rotation.x = -travelRadians * position;
  };
}

// The engraving has a seventh slot. Only drive the six ratios present
// in this car. Reverse is beyond first and uses the forward half.
function linkage(stick: Object3D, clutch: Object3D) {
  const rest = clutch.position.z;
  let last = -Infinity,
    gear = 0,
    stamp = -Infinity,
    rpm = 0,
    trend = 0;
  let oldLane = 0,
    oldSlot = 0,
    hand = 0,
    start = 0;
  function reset() {
    last = stamp = -Infinity;
    gear = rpm = trend = oldLane = oldSlot = hand = start = 0;
    stick.rotation.set(0, 0, 0);
    clutch.position.z = rest;
  }
  return (v?: Sample) => {
    if (!v) {
      reset();
      return 0;
    }
    const dt = v.simTimeSec - last;
    if (dt === 0 && gear === v.gear) return hand;
    const fresh = dt <= 0 || dt > 0.26;
    if (fresh) reset();
    else if (v.gear !== gear) {
      stamp = v.simTimeSec;
      start = hand;
      oldLane = stick.rotation.z;
      oldSlot = stick.rotation.x;
      trend = 0;
    }
    gear = v.gear;
    const toGate = gear < 0 ? 0.346 : gear === 0 ? 0 : 0.169 * (1 - Math.floor((gear - 1) / 2));
    const toSlot = gear === 0 ? 0 : gear % 2 === 0 ? 0.221 : -0.217;
    const age = v.simTimeSec - stamp;
    const reach = 0.158 * (1 - start);
    const slow = gear < 0 || oldLane > 0.29;
    const leave = reach + 0.052;
    const across = leave + (slow ? 0.109 : 0.058);
    const enter = across + 0.067;
    const pull = smoothstep(age, reach, leave);
    const engage = smoothstep(age, across, enter);
    stick.rotation.set(
      oldSlot * (1 - pull) + toSlot * engage,
      0,
      lerp(oldLane, toGate, smoothstep(age, leave, across)),
    );
    const release = 1 - smoothstep(Math.abs(v.steeringAngleRad * ratio), 0.258, 0.612);
    if (age < enter + 0.207) {
      hand =
        (age < reach ? lerp(start, 1, smoothstep(age, 0, reach)) : 1) *
        (1 - smoothstep(age, enter + 0.015, enter + 0.207));
    } else if (!fresh) {
      trend = lerp(trend, (v.engineRpm - rpm) / dt, 1 - Math.exp(-21 * dt));
      const accelerating =
        gear > 0 && gear < 6 && trend > 230 && v.engineLoad > 0.32 && !v.brakingLightsOn;
      const braking = gear > 1 && trend < -185 && v.engineLoad < 0.29 && v.brakingLightsOn;
      const shift =
        (accelerating ? car.drivetrain.upshiftRpm : car.drivetrain.downshiftRpm) - v.engineRpm;
      const seconds = shift / trend;
      const anticipate = (accelerating || braking) && seconds >= -0.055 && Math.abs(shift) < 1940;
      const target = anticipate ? 1 - smoothstep(seconds, 0.109, 0.41) : 0;
      hand = clamp(target, hand - dt * 5.25, hand + dt * 6.39);
    }
    hand = Math.min(hand, release);
    // The sim has no clutch sensor. Visually take up the slack before neutral.
    const depress =
      smoothstep(age, reach - 0.054, leave) * (1 - smoothstep(age, across + 0.011, enter + 0.059));
    clutch.position.z = rest - 0.036 * depress;
    rpm = v.engineRpm;
    last = v.simTimeSec;
    return hand;
  };
}

export function targaDriver(cabin: Object3D, wheel: Object3D) {
  function part(name: string) {
    const node = cabin.getObjectByName(name);
    if (!node) throw Error('Missing open 991 part ' + name);
    return node;
  }
  const pilot = part('Pilot'),
    hip = part('Hip'),
    helmet = part('Helmet');
  const stem = part('Column'),
    centre = stem.position.clone().sub(pilot.position);
  const axis = new Vector3(0, 0, 1).applyQuaternion(stem.quaternion);
  const knob = part('Knob'),
    target = new Vector3(),
    over = new Quaternion().setFromEuler(new Euler(-0.843, -0.229, 0.606, 'ZXY'));
  const observeShift = linkage(part('Selector'), part('ClutchPedal'));
  const gas = part('AcceleratorPedal'),
    foot = part('ServicePedal'),
    service = foot.position.z,
    idle = gas.rotation.x;
  const parking = part('ParkingBrake'),
    led = part('ParkingLED'),
    icon = part('ParkWarning'),
    alarm = part('Alarm'),
    slip = part('Traction');
  const minute = part('Minute'),
    second = part('Second');

  function arm(k: 'L' | 'R', s: number) {
    const palm = part('Grip' + k),
      fingers = part('Fingers' + k),
      cuff = part('Cuff' + k).position;
    const rest = palm.position.clone().sub(centre),
      wrist = new Vector3();
    const solve = elbow(part('Upper' + k), part('Lower' + k), new Vector3(s * 0.248, -1, 0.083));
    return (angle: number, toStick = 0) => {
      // Hand over in alternating arcs. Release before the descending hand
      // reaches the squared bottom of the rim, keeping one hand on at all times.
      const direction = Math.sign(angle);
      const span = 0.516;
      const lead = s === direction ? 0.976 : 0.46;
      const t = Math.abs(angle);
      const part = (Math.max(0, t - lead) / span) % 2;
      const away = part < 1 ? Math.sin(part * Math.PI) ** 2 : 0;
      const roll = direction * (Math.min(lead, t) + span * (part - 2 * smoothstep(part, 0, 1)));
      const grip = palm.quaternion.setFromAxisAngle(axis, roll);
      const glove = palm.position
        .copy(rest)
        .applyQuaternion(grip)
        .add(centre)
        .addScaledVector(axis, 0.057 * away);
      const lift = Math.sin(Math.PI * toStick);
      fingers.rotation.y = -s * (0.81 * away + 0.669 * lift + 0.217 * toStick);
      if (toStick > 0) {
        glove.lerp(target, toStick);
        glove.z += 0.093 * lift;
        glove.y += 0.048 * lift;
        glove.x -= 0.009 * lift;
        grip.slerp(over, toStick);
      }
      solve(wrist.copy(cuff).applyQuaternion(grip).add(glove));
    };
  }
  const left = arm('L', -1),
    right = arm('R', 1);
  function follow(inside: boolean, v?: Readonly<Sample>) {
    const grip = observeShift(v);
    const brake = !!v?.handbrakeActive;
    pilot.visible = !!v;
    hip.visible = !inside;
    helmet.rotation.y = clamp((v?.yawRateRadS ?? 0) * 0.117, -0.233, 0.233);
    alarm.visible = led.visible = icon.visible = brake;
    parking.rotation.x = brake ? 0.21 : 0;
    slip.visible = !!v?.tcsActive;
    gas.rotation.x = idle - 0.204 * clamp(v?.engineLoad ?? 0, 0, 1);
    foot.position.z = service - (v?.brakingLightsOn && !brake ? 0.031 : 0);
    const turns = (v?.simTimeSec ?? 0) / 60;
    second.rotation.z = 2 * Math.PI * (0.25 - (turns % 1));
    minute.rotation.z = 2 * Math.PI * (0.25 - ((turns / 60) % 1));
    const angle = (v?.steeringAngleRad ?? 0) * ratio;
    wheel.rotation.z = angle;
    if (grip) pilot.worldToLocal(knob.getWorldPosition(target));
    left(angle);
    right(angle, grip);
  }
  follow(false);
  return Object.assign(follow, { observeShift });
}

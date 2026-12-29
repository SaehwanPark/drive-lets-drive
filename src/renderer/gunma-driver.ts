import { Euler, MathUtils, Quaternion, Vector3, type Object3D } from 'three';
import type { VehicleSnapshot } from '../shared/types';
import { VEHICLE_PRESETS } from '../shared/presets';
import { cabinLayout } from './cabin-layout';
import { elbow } from './elbow';

type Frame = Pick<
  Readonly<VehicleSnapshot>,
  | 'engineRpm'
  | 'engineLoad'
  | 'simTimeSec'
  | 'gear'
  | 'speedKmh'
  | 'yawRateRadS'
  | 'steeringAngleRad'
  | 'brakingLightsOn'
  | 'handbrakeActive'
>;
const { clamp, smoothstep, lerp } = MathUtils;
const car = VEHICLE_PRESETS.awd_rally;
const { upshiftRpm, downshiftRpm } = car.drivetrain;
const { ratio } = cabinLayout(car);

// Short linkage in the optional 1B kit. R is on a separate rail to the
// right of 6th and requires a raised collar through the lateral movement.
function stick(lever: Object3D, collar: Object3D, clutch: Object3D, charge: Object3D) {
  const rest = collar.position.y,
    foot = clutch.position.z;
  let last = -Infinity,
    change = -Infinity,
    rpm = 0,
    slope = 0,
    gear = 0,
    boost = 0;
  let oldFore = 0,
    oldLane = 0,
    oldLift = 0;
  let approach = 0,
    grip = 0,
    caught = 0;

  function reset() {
    last = change = -Infinity;
    oldFore = oldLane = oldLift = approach = grip = caught = gear = rpm = slope = boost = 0;
    lever.rotation.set(0, 0, 0);
    collar.position.y = rest;
    clutch.position.z = foot;
    charge.rotation.z = 1.15 * Math.PI;
  }
  return (v?: Frame) => {
    if (!v) {
      reset();
      return 0;
    }
    const t = v.simTimeSec;
    const dt = t - last;
    if (!dt && gear === v.gear) return grip;
    const fresh = dt <= 0 || dt > 0.25;
    const free = 1 - smoothstep(Math.abs(v.steeringAngleRad * ratio), 0.279, 0.539);
    if (fresh) reset();
    else if (gear !== v.gear) {
      change = t;
      oldFore = lever.rotation.x;
      oldLane = lever.rotation.z;
      oldLift = collar.position.y - rest;
      caught = approach === v.gear && grip > 0.674 && free > 0.9 ? 1 : grip;
      slope = approach = 0;
    }
    gear = v.gear;
    const age = t - change;
    const reverse = gear < 0;
    const crossing = reverse || oldLift > 0.001;
    const gate = reverse ? -0.36 : gear === 0 ? 0 : 0.174 * (1 - Math.floor((gear - 1) * 0.5));
    const slot = gear === 0 ? 0 : reverse || gear % 2 === 0 ? 0.246 : -0.256;
    const enter = crossing ? 0.081 : 0.042;
    const pick = crossing ? 0.151 : 0.096;
    // Dwell in neutral until the reverse gate has fully opened.
    const clear = smoothstep(age, 0, crossing ? 0.066 : enter);
    const travel = smoothstep(age, enter, pick);
    const select = smoothstep(age, pick, pick + 0.068);
    lever.rotation.set(oldFore * (1 - clear) + slot * select, 0, lerp(oldLane, gate, travel));
    collar.position.y = rest + lerp(oldLift, reverse ? 0.008 : 0, reverse ? clear : select);

    // Estimate spool from the existing load sample. The extra display
    // and the actuator on the sound side both cut charge during shifts.
    if (!fresh) {
      const target =
        age < 0.048 ? 0 : clamp((v.engineRpm - 1700) / 2400, 0, 1) * clamp(v.engineLoad, 0, 1);
      boost += (target - boost) * (1 - Math.exp(-dt / (target > boost ? 0.175 : 0.042)));
      if (age < 0.39) {
        grip = caught * (1 - smoothstep(age, caught === 1 ? 0.183 : 0, 0.39));
      } else {
        slope = lerp(slope, (v.engineRpm - rpm) / dt, 1 - Math.exp(-dt * 29));
        const rising =
          gear > 0 && gear < 6 && v.engineLoad > 0.34 && slope > 226 && !v.brakingLightsOn;
        const falling = gear > 1 && v.engineLoad < 0.29 && slope < -165 && v.brakingLightsOn;
        const delta = (rising ? upshiftRpm : downshiftRpm) - v.engineRpm;
        const eta = slope ? delta / slope : Infinity;
        const close = (rising || falling) && eta >= -0.05 && eta < 0.454 && Math.abs(delta) < 2130;
        approach = close ? gear + (rising ? 1 : -1) : 0;
        const targetGrip = close ? 1 - smoothstep(eta, 0.144, 0.428) : 0;
        grip = clamp(targetGrip, grip - dt * 5.1, grip + dt * 6.04);
      }
    }
    grip = gear <= 0 || Math.abs(v.speedKmh) < 4 ? 0 : Math.min(grip, free);
    // There is no clutch axis in the snapshot. Follow lever travel only.
    clutch.position.z = foot - 0.039 * Math.max(clear * (1 - select), approach ? 0.63 * grip : 0);
    charge.rotation.z = Math.PI * (1.15 - 1.28 * boost);
    rpm = v.engineRpm;
    last = t;
    return grip;
  };
}

export function gunmaDriver(cabin: Object3D, wheel: Object3D) {
  function part(key: string) {
    const value = cabin.getObjectByName(key);
    if (!value) throw Error('Missing VA assembly ' + key);
    return value;
  }
  const pilot = part('Pilot'),
    torso = part('Hip'),
    helmet = part('Helmet');
  const lever = part('Selector'),
    knob = part('Knob'),
    target = new Vector3();
  const handBrake = part('BrakeGrip'),
    service = part('ServicePedal'),
    gas = part('AcceleratorPedal');
  const beam = part('ShiftBar'),
    strips = Array.from({ length: 8 }, (_, i) => part('Load' + i));
  const brakeRest = service.position.z,
    gasRest = gas.position.z;
  const column = part('Column'),
    centre = column.position.clone().sub(pilot.position);
  const axis = new Vector3(0, 0, 1).applyQuaternion(column.quaternion);
  const observeShift = stick(
    lever,
    part('ReverseRing'),
    part('ClutchPedal'),
    part('ChargePointer'),
  );
  const hook = new Quaternion().setFromEuler(new Euler(-0.906, -0.146, 0.738, 'ZXY'));

  function hand(k: 'L' | 'R', side: number) {
    const palm = part('Grip' + k),
      fingers = part('Fingers' + k),
      cuff = part('Cuff' + k).position;
    const start = palm.position.clone().sub(centre);
    const wrist = new Vector3();
    const pose = elbow(part('Upper' + k), part('Lower' + k), new Vector3(0.296 * side, -1, 0.076));
    return (angle: number, shift = 0) => {
      // First change the hand descending towards the flattened sector.
      // Each interval leaves the opposite glove wrapped round the leather.
      const dir = Math.sign(angle);
      const lead = dir === side ? 1.012 : 0.431;
      const span = 0.581;
      const turn = Math.abs(angle);
      const step = (Math.max(0, turn - lead) / span) % 2;
      const lift = step < 1 ? Math.sin(Math.PI * step) ** 2 : 0;
      const twist = dir * (Math.min(turn, lead) + span * (step - 2 * smoothstep(step, 0, 1)));
      const q = palm.quaternion.setFromAxisAngle(axis, twist);
      const pos = palm.position
        .copy(start)
        .applyQuaternion(q)
        .add(centre)
        .addScaledVector(axis, 0.063 * lift);
      const through = Math.sin(Math.PI * shift);
      fingers.rotation.y = -side * (0.897 * lift + 0.57 * through + 0.194 * shift);
      if (shift) {
        pos.lerp(target, shift);
        pos.z += 0.089 * through;
        pos.y += 0.046 * through;
        pos.x -= 0.021 * through;
        q.slerp(hook, shift);
      }
      pose(wrist.copy(cuff).applyQuaternion(q).add(pos));
    };
  }
  const left = hand('L', -1),
    right = hand('R', 1);
  function follow(inside: boolean, v?: Frame) {
    const grip = observeShift(v);
    pilot.visible = !!v;
    torso.visible = !inside;
    handBrake.rotation.x = v?.handbrakeActive ? 0.28 : 0;
    service.position.z = brakeRest - (v?.brakingLightsOn && !v.handbrakeActive ? 0.027 : 0);
    gas.position.z = gasRest - 0.022 * clamp(v?.engineLoad ?? 0, 0, 1);
    beam.visible = !!v && v.engineRpm >= 6700;
    for (let i = 0; i < strips.length; i++) strips[i]!.visible = (v?.engineLoad ?? 0) * 8 > i + 0.5;
    const turn = (v?.steeringAngleRad ?? 0) * ratio;
    wheel.rotation.z = turn;
    if (!v) return;
    helmet.rotation.y = clamp(v.yawRateRadS * 0.121, -0.211, 0.211);
    target.copy(knob.position).applyQuaternion(lever.quaternion).add(lever.position);
    left(turn);
    right(turn, grip);
  }
  follow(false);
  return Object.assign(follow, { observeShift });
}

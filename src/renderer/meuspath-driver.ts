import { MathUtils, Vector3, type Object3D } from 'three';
import type { VehicleSnapshot } from '../shared/types';
import { legendPreset } from '../shared/circuit/legends';
import { cabinLayout } from './cabin-layout';
import { elbow } from './elbow';

const { clamp, smoothstep } = MathUtils;
export type PdkFrame = Pick<
  VehicleSnapshot,
  | 'simTimeSec'
  | 'gear'
  | 'yawRateRadS'
  | 'steeringAngleRad'
  | 'brakingLightsOn'
  | 'handbrakeActive'
  | 'engineLoad'
>;

// The dual-clutch selector stays in D through all seven ratios.
// Follow only adjacent forward shifts. Duplicate reflection and cockpit
// frames must not rewind the press, and seek/reset must release it.
function transmission(node: (key: string) => Object3D, pitch: number) {
  const selector = node('Selector'),
    led = node('Selected');
  const up = node('PaddleR'),
    down = node('PaddleL');
  const drive = selector.position.z,
    mark = led.position.z;
  let stamp = -Infinity,
    previous = 0,
    pressed = -Infinity,
    sign = 0;
  return (frame?: Readonly<PdkFrame>) => {
    const gear = frame?.gear ?? 0,
      now = frame?.simTimeSec ?? -Infinity;
    const step = gear - previous;
    if (!frame || now < stamp || now - stamp > 0.29 || gear <= 0) {
      sign = 0;
      pressed = -Infinity;
    } else if (step) {
      sign = previous > 0 && Math.abs(step) === 1 ? step : 0;
      pressed = now;
    }
    previous = gear;
    stamp = now;
    const offset = pitch * (!frame ? -3 : gear < 0 ? -2 : gear === 0 ? -1 : 0);
    selector.position.z = drive + offset;
    led.position.z = mark + offset;
    const age = now - pressed;
    const click = sign ? smoothstep(age, 0, 0.039) * (1 - smoothstep(age, 0.06, 0.156)) * sign : 0;
    down.rotation.y = Math.max(0, -click) * 0.157;
    up.rotation.y = -Math.max(0, click) * 0.157;
    return click;
  };
}

export function meuspathDriver(cabin: Object3D, wheel: Object3D) {
  return pdkDriver(cabin, wheel, 'gt2');
}

export function pdkDriver(cabin: Object3D, wheel: Object3D, model: 'gt2' | 'gt3') {
  const { ratio } = cabinLayout(legendPreset(model));
  function node(name: string) {
    const part = cabin.getObjectByName(name);
    if (!part) throw Error('Missing ' + model + ' control ' + name);
    return part;
  }
  const pilot = node('Pilot'),
    hip = node('Hip'),
    helmet = node('Helmet');
  const column = node('Column'),
    axis = new Vector3(0, 0, 1).applyQuaternion(column.quaternion);
  const hub = column.position.clone().sub(pilot.position);
  const brake = node('ServicePedal'),
    gas = node('AcceleratorPedal');
  const brakeRest = brake.rotation.x,
    throttleRest = gas.rotation.x;
  const second = node('ChronoSecond'),
    minute = node('ChronoMinute'),
    hour = node('ChronoHour');
  const observeShift = transmission(node, model === 'gt3' ? 0.014 : 0.028);
  function arm(side: number, k: string) {
    const grip = node('Grip' + k),
      fingers = node('Fingers' + k);
    const index = node('Finger' + k + '0'),
      rel = grip.position.clone().sub(hub);
    const wrist = new Vector3(),
      cuff = node('Cuff' + k).position;
    const solve = elbow(node('Upper' + k), node('Lower' + k), new Vector3(side * 0.393, -1, 0.13));
    return (angle: number, click: number) => {
      const a = Math.abs(angle),
        s = Math.sign(angle);
      // At higher lock the high and low hands alternate their return.
      // During ordinary steering both keep the sector with their paddle.
      const reach = s === side ? 0.921 : 0.383;
      const span = 0.538;
      const step = (Math.max(a - reach, 0) / span) % 2;
      const lift = step < 1 ? Math.sin(step * Math.PI) ** 2 : 0;
      const t = s * (Math.min(reach, a) + span * (step - 2 * smoothstep(step, 0, 1)));
      const q = grip.quaternion.setFromAxisAngle(axis, t);
      grip.position
        .copy(rel)
        .applyQuaternion(q)
        .add(hub)
        .addScaledVector(axis, 0.062 * lift);
      fingers.rotation.y = -side * lift * 0.895;
      const touch = 1 - smoothstep(Math.abs(angle - t), 0.05, 0.225);
      index.position.z = 0.0083 * Math.max(0, side * click) * touch;
      solve(wrist.copy(cuff).applyQuaternion(q).add(grip.position));
    };
  }
  const left = arm(-1, 'L'),
    right = arm(1, 'R');
  function follow(inside: boolean, v?: Readonly<PdkFrame>) {
    const click = observeShift(v);
    pilot.visible = !!v;
    hip.visible = !inside;
    const angle = (v?.steeringAngleRad ?? 0) * ratio;
    wheel.rotation.z = angle;
    left(angle, click);
    right(angle, click);
    helmet.rotation.y = clamp((v?.yawRateRadS ?? 0) * 0.104, -0.143, 0.143);
    brake.rotation.x = brakeRest - (v?.brakingLightsOn && !v.handbrakeActive ? 0.149 : 0);
    gas.rotation.x = throttleRest - 0.112 * clamp(v?.engineLoad ?? 0, 0, 1);
    // Seconds accumulated by the current simulation, stopped during pauses.
    const rotations = ((v?.simTimeSec ?? 0) * Math.PI * 2) / 60;
    second.rotation.z = -rotations;
    minute.rotation.z = -rotations / 60;
    hour.rotation.z = -rotations / 720;
  }
  follow(false);
  return Object.assign(follow, { observeShift });
}

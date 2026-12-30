import { MathUtils, Vector3, type Object3D } from 'three';
import { legendPreset } from '../shared/circuit/legends';
import type { VehicleSnapshot } from '../shared/types';
import { cabinLayout } from './cabin-layout';
import { elbow } from './elbow';
import { evoPart, recovery, stepLights } from './schwedenkreuz-display';

type Frame = Pick<
  VehicleSnapshot,
  | 'gear'
  | 'simTimeSec'
  | 'engineRpm'
  | 'track'
  | 'engineLoad'
  | 'brakingLightsOn'
  | 'handbrakeActive'
  | 'yawRateRadS'
  | 'steeringAngleRad'
>;
const { ratio } = cabinLayout(legendPreset('evo'));
const { clamp, smoothstep, lerp } = MathUtils;

export function schwedenkreuzDriver(cabin: Object3D, wheel: Object3D) {
  const node = (name: string) => evoPart(cabin, name);
  const pilot = node('Pilot'),
    hip = node('Hip'),
    helmet = node('Helmet'),
    column = node('Column');
  const hub = column.position.clone().sub(pilot.position);
  const radius = Number(wheel.userData.gripRadius);
  if (!(radius > 0)) throw Error('Missing 919 grip radius');
  const axis = new Vector3(0, 0, 1);
  const observeShift = stepLights(wheel);
  const meter = recovery(wheel);
  function arm(s: number, k: string) {
    const grip = node('Grip' + k),
      fingers = node('Fingers' + k),
      wrist = new Vector3();
    const cuff = node('Cuff' + k).position;
    const index = node('Finger' + k + '0'),
      middle = node('Finger' + k + '1');
    const bend = elbow(node('Upper' + k), node('Lower' + k), new Vector3(s * 0.152, -1, 0.107));
    return (angle: number, pull: number) => {
      // Rest the low hand on the edge of the box while the high hand
      // changes ends. Two hands cannot share a 110 mm rubber grip.
      // Drive the path by angle so unwinding traverses the same contacts.
      const sign = Math.sign(angle),
        phase = Math.abs(angle) % Math.PI;
      const top = s === sign;
      const first = smoothstep(phase, 0.574, 1.303),
        last = smoothstep(phase, 2.114, 2.791);
      const bridge = top ? 0 : first - last;
      const sweep = top ? smoothstep(phase, 1.303, 2.114) : (first + last) * 0.5;
      const lift = Math.sin(Math.PI * sweep * (top ? 1 : 2)) ** 2;
      const upside = Math.floor(Math.abs(angle) / Math.PI) % 2;
      const r = lerp(radius, upside ? 0.086 : 0.082, bridge) + 0.024 * lift;
      const a = sign * (phase - sweep * Math.PI);
      const q = grip.quaternion.setFromAxisAngle(axis, a).premultiply(column.quaternion);
      grip.position
        .set(s * r, 0, 0.108 * lift + 0.006 * bridge)
        .applyQuaternion(q)
        .add(hub);
      fingers.rotation.y = -s * (lift * 1.13 + 0.207 * bridge);
      const paddle = s * Math.cos(angle - a);
      const squeeze =
        Math.max(0, Math.sign(paddle) * pull) *
        smoothstep(Math.abs(paddle), 0.971, 0.999) *
        (1 - lift);
      index.position.z = 0.0071 * squeeze;
      middle.position.z = 0.0064 * squeeze;
      bend(wrist.copy(cuff).applyQuaternion(q).add(grip.position));
    };
  }
  const left = arm(-1, 'L'),
    right = arm(1, 'R');
  function foot(id: string, k: string) {
    const pedal = node(id),
      shoe = node('Shoe' + k);
    return (press: number) => {
      pedal.rotation.x = shoe.rotation.x = -press;
    };
  }
  const brake = foot('ServicePedal', 'L'),
    power = foot('AcceleratorPedal', 'R');
  function pose(inside: boolean, v?: Readonly<Frame>) {
    pilot.visible = !!v;
    hip.visible = !inside;
    meter(v?.track);
    const step = observeShift(v);
    const angle = (v?.steeringAngleRad ?? 0) * ratio;
    wheel.rotation.z = angle;
    left(angle, step);
    right(angle, step);
    helmet.rotation.y = clamp((v?.yawRateRadS ?? 0) * 0.1, -0.114, 0.114);
    brake(v?.brakingLightsOn && !v.handbrakeActive ? 0.134 : 0);
    power(0.124 * clamp(v?.engineLoad ?? 0, 0, 1));
  }
  pose(false);
  return Object.assign(pose, { observeShift });
}

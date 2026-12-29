import { MathUtils, Vector3, type Object3D } from 'three';
import { cabinLayout } from './cabin-layout';
import { elbow } from './elbow';
import { hybridScreens, onePart } from './galgenkopf-screens';
import { legendPreset } from '../shared/circuit/legends';
import type { VehicleSnapshot } from '../shared/types';

const preset = legendPreset('one');
const { gearRatios, upshiftRpm } = preset.drivetrain;
const { ratio } = cabinLayout(preset);
const { clamp, smoothstep, lerp } = MathUtils;

type Timing = Pick<VehicleSnapshot, 'simTimeSec' | 'gear' | 'engineRpm'>;
type Frame = Timing &
  Pick<
    VehicleSnapshot,
    | 'brakingLightsOn'
    | 'handbrakeActive'
    | 'engineLoad'
    | 'yawRateRadS'
    | 'steeringAngleRad'
    | 'track'
  >;

// One sequential single-clutch transmission. Sample at the simulation
// boundary so a change between rendered frames still pulls the paddle.
// Pulse length and the bands on the twelve lenses are our interpretation.
export function sequential(wheel: Object3D) {
  const cells = (name: string) => Array.from({ length: 12 }, (_, i) => onePart(wheel, name + i));
  const lamps = cells('ShiftCell'),
    pulse = cells('ShiftPulse');
  const up = onePart(wheel, 'PaddleR'),
    down = onePart(wheel, 'PaddleL');
  let previous = 0,
    lastRpm = 0,
    last = -Infinity,
    stamp = -Infinity,
    flash = -Infinity,
    side = 0;
  return (v?: Readonly<Timing>) => {
    const gear = v?.gear ?? 0,
      now = v?.simTimeSec ?? 0,
      rpm = v?.engineRpm ?? 0;
    if (!v || now < last || now - last > 0.29 || gear <= 0) {
      side = previous = lastRpm = 0;
      flash = stamp = -Infinity;
    }
    if (gear !== previous) {
      side = previous > 0 && Math.abs(gear - previous) === 1 ? gear - previous : 0;
      stamp = now;
      if (side === 1 && lastRpm >= upshiftRpm - 500 && rpm < lastRpm) flash = now;
    }
    const climb = gear > 0 && gear < gearRatios.length;
    if (climb && rpm >= upshiftRpm - 80 && now - flash > 0.2) flash = now;
    const full = now - flash < 0.102;
    const lit = climb ? Math.floor(12 * clamp((rpm - 5700) / (upshiftRpm - 5900), 0, 1)) : 0;
    for (let i = 0; i < 12; i++) {
      lamps[i]!.visible = i < lit && !full;
      pulse[i]!.visible = full;
    }
    const age = now - stamp;
    const pull = side * smoothstep(age, 0, 0.034) * (1 - smoothstep(age, 0.084, 0.18));
    up.rotation.y = -0.156 * Math.max(0, pull);
    down.rotation.y = 0.156 * Math.max(0, -pull);
    last = now;
    previous = gear;
    lastRpm = rpm;
    return pull;
  };
}

export function galgenkopfDriver(cabin: Object3D, wheel: Object3D) {
  const node = (name: string) => onePart(cabin, name);
  const column = node('Column'),
    pilot = node('Pilot'),
    hip = node('Hip'),
    helmet = node('Helmet');
  const hub = column.position.clone().sub(pilot.position);
  const axis = new Vector3(0, 0, 1);
  const readouts = hybridScreens(cabin);
  const observeShift = sequential(wheel);
  // x,y,z and angle of the local normal. After a half turn the lower
  // shoulder comes up to meet the descending hand. Its curve is shallower.
  function profile(path: unknown): readonly number[] {
    if (!Array.isArray(path) || path.length < 8 || path.length % 4 || !path.every(Number.isFinite))
      throw Error('Missing One Hybrid grip profile');
    return path;
  }
  const upper = profile(wheel.userData.gripPath);
  const lower = profile(wheel.userData.returnPath);
  function hand(s: number, k: string) {
    const grip = node('Grip' + k),
      fingers = node('Fingers' + k),
      index = node('Finger' + k + '0');
    const cuff = node('Cuff' + k).position,
      wrist = new Vector3();
    const reach = elbow(node('Upper' + k), node('Lower' + k), new Vector3(s * 0.26, -1, 0.09));
    return (angle: number, pull: number) => {
      // The descending hand plants on the opposite upper corner first.
      // It walks down the suede until the rising hand has cleared the bar.
      const dir = Math.sign(angle);
      const phase = Math.abs(angle) % Math.PI;
      const trace = Math.floor(Math.abs(angle) / Math.PI) % 2 ? lower : upper;
      const steps = trace.length / 4 - 1;
      const radius = trace[steps * 4]!;
      const high = s === dir;
      const u = high ? smoothstep(phase, 1.64, 2.72) : smoothstep(phase, 0.44, 1.464);
      const lift = Math.sin(Math.PI * u) ** 2;
      const t = high ? steps : steps * smoothstep(phase, 1.676, 2.864);
      const i = Math.min(steps - 1, Math.floor(t));
      const at = (n: number) => lerp(trace[4 * i + n]!, trace[4 * i + 4 + n]!, t - i);
      const x = at(0),
        y = at(1);
      const r = lerp(radius, Math.hypot(x, y), u) + 0.018 * lift;
      const a = dir * (phase - u * (Math.PI - Math.atan2(y, x)));
      const b = dir * (phase - u * (Math.PI - at(3)));
      const q = grip.quaternion.setFromAxisAngle(axis, b).premultiply(column.quaternion);
      grip.position
        .set(s * r * Math.cos(a), s * r * Math.sin(a), at(2) * u + 0.107 * lift)
        .applyQuaternion(column.quaternion)
        .add(hub);
      fingers.rotation.y = -s * 1.025 * lift;
      // Paddles turn with the wheel. Either hand can now be on the right.
      const paddle = s * Math.cos(angle - b);
      const matching = smoothstep(Math.abs(paddle), Math.cos(0.184), Math.cos(0.035));
      index.position.z = 0.0082 * Math.max(0, Math.sign(paddle) * pull) * matching * (1 - lift);
      reach(wrist.copy(cuff).applyQuaternion(q).add(grip.position));
    };
  }
  const left = hand(-1, 'L'),
    right = hand(1, 'R');
  function foot(pedal: string, k: string) {
    const pin = node('PedalPivot' + pedal),
      boot = node('RaceShoe' + k);
    const rest = boot.position.clone();
    return (a: number) => {
      pin.rotation.x = a;
      boot.rotation.x = -a * 0.53;
      boot.position.z = rest.z - 0.29 * Math.sin(a);
      boot.position.y = rest.y + 0.015 * Math.sin(a);
    };
  }
  const brake = foot('Brake', 'L'),
    power = foot('Power', 'R');
  function pose(inside: boolean, v?: Readonly<Frame>) {
    const pull = observeShift(v);
    pilot.visible = !!v;
    hip.visible = !inside;
    readouts(v);
    const angle = (v?.steeringAngleRad ?? 0) * ratio;
    wheel.rotation.z = angle;
    left(angle, pull);
    right(angle, pull);
    helmet.rotation.y = clamp((v?.yawRateRadS ?? 0) * 0.126, -0.165, 0.165);
    brake(v?.brakingLightsOn && !v.handbrakeActive ? 0.111 : 0);
    power(0.094 * clamp(v?.engineLoad ?? 0, 0, 1));
  }
  pose(false);
  return Object.assign(pose, { observeShift });
}

import { Euler, MathUtils, Quaternion, Vector3, type Object3D } from 'three';
import { VEHICLE_PRESETS } from '../shared/presets';
import type { VehicleSnapshot } from '../shared/types';
import { cabinLayout } from './cabin-layout';
import { elbow } from './elbow';

const car = VEHICLE_PRESETS.fr_grand;
const { ratio } = cabinLayout(car);
const { clamp, smoothstep, lerp } = MathUtils;
type Motion = Pick<
  VehicleSnapshot,
  | 'gear'
  | 'speedKmh'
  | 'steeringAngleRad'
  | 'simTimeSec'
  | 'yawRateRadS'
  | 'brakingLightsOn'
  | 'engineRpm'
  | 'engineLoad'
>;
type Find = (name: string) => Object3D;

// The JDM leaf has hysteresis, even if a change of camera interrupts
// deployment. Travel and actuator time are visual estimates only.
export function motomachiSkirt(slide: Object3D) {
  if (!slide.getObjectByName('DamLeaf')) throw Error('Missing front spoiler blade');
  const up = slide.position.y;
  let engaged = false,
    travel = 0,
    last = -Infinity;
  return (v?: Pick<Motion, 'speedKmh' | 'simTimeSec'>, seconds = 0) => {
    if (!v || v.simTimeSec < last) {
      engaged = false;
      travel = 0;
    }
    last = v?.simTimeSec ?? -Infinity;
    const speed = Math.abs(v?.speedKmh ?? 0);
    if (speed > 90) engaged = true;
    else if (speed < 70) engaged = false;
    travel = clamp(travel + Math.max(0, seconds) * (engaged ? 1.63 : -1.93), 0, 1);
    slide.position.y = up - 0.054 * smoothstep(travel, 0, 1);
  };
}

// One shift rail is accepted at a time. Draw the release, lateral
// movement in neutral, and slot engagement separately. The reverse
// lock must lift before crossing the stop to the right of sixth.
function gate(lever: Object3D, ring: Object3D) {
  const rest = ring.position.y;
  let last = -Infinity,
    gear = 0,
    previous = 0,
    change = -Infinity,
    fromX = 0,
    fromZ = 0,
    fromRing = rest;
  let rate = 0,
    rpm = 0,
    reach = 0,
    expect = 0,
    holding = false;
  return (state?: Motion) => {
    if (!state) {
      last = -Infinity;
      ring.position.y = rest;
      lever.rotation.set(0, 0, 0);
      return 0;
    }
    const {
      simTimeSec: t,
      gear: g,
      engineRpm: r,
      steeringAngleRad: turn,
      brakingLightsOn: brake,
      engineLoad: load,
    } = state;
    const dt = t - last;
    if (dt === 0 && gear === g) return reach;
    const clear = 1 - smoothstep(Math.abs(turn * ratio), 0.285, 0.58);
    if (dt <= 0 || dt > 0.34) {
      reach = rate = expect = 0;
      holding = false;
      previous = g;
      change = -Infinity;
    } else if (g !== gear) {
      change = t;
      previous = gear;
      fromX = lever.rotation.x;
      fromZ = lever.rotation.z;
      fromRing = ring.position.y;
      holding = expect === g && reach > 0.64 && clear > 0.9;
      rate = expect = 0;
    } else if (!holding) {
      rate = lerp(rate, (r - rpm) / dt, 1 - Math.exp(-31 * dt));
      const up = rate > 230 && load > 0.35 && !brake && g < car.drivetrain.gearRatios.length;
      const down = rate < -165 && brake && load < 0.24 && g > 1;
      const delta = (up ? car.drivetrain.upshiftRpm : car.drivetrain.downshiftRpm) - r;
      const eta = delta / rate;
      const ready =
        t - change > 0.362 && (up || down) && eta > -0.037 && eta < 0.466 && Math.abs(delta) < 2240;
      expect = ready ? g + (up ? 1 : -1) : 0;
      reach = clamp(
        ready ? 1 - smoothstep(eta, 0.123, 0.451) : 0,
        reach - 5.7 * dt,
        reach + 5.25 * dt,
      );
    }
    const age = t - change;
    const across = g < 0 ? -0.429 : g === 0 ? 0 : 0.224 * (1 - Math.floor((g - 1) / 2));
    const fore = g === 0 ? 0 : g > 0 && g % 2 ? -0.311 : 0.211;
    lever.rotation.set(
      fromX * (1 - smoothstep(age, 0, 0.057)) + fore * smoothstep(age, 0.104, 0.176),
      0,
      lerp(fromZ, across, smoothstep(age, 0.05, 0.109)),
    );
    ring.position.y = lerp(
      fromRing,
      rest + (g < 0 ? 0.013 : 0),
      previous < 0 ? smoothstep(age, 0.116, 0.164) : smoothstep(age, 0, 0.047),
    );
    if (holding) {
      reach = 1 - smoothstep(age, 0.173, 0.392);
      if (clear < 0.9 || !reach) holding = false;
    }
    reach = g > 0 && Math.abs(state.speedKmh) > 4 ? Math.min(clear, reach) : 0;
    last = t;
    rpm = r;
    gear = g;
    return reach;
  };
}

function glove(find: Find, key: 'L' | 'R', c: Vector3, n: Vector3) {
  const s = key === 'L' ? -1 : 1;
  const grip = find('Grip' + key),
    p = grip.position,
    q = grip.quaternion;
  const home = p.clone().sub(c),
    knuckles = find('Fingers' + key);
  const wrist = find('Cuff' + key).position,
    target = new Vector3();
  const solve = elbow(find('Upper' + key), find('Lower' + key), new Vector3(s * 0.214, -1, 0.12));
  const pinch = new Quaternion().setFromEuler(new Euler(-0.678, 0.258, 0.694, 'YXZ'));
  return (angle: number, ball: Vector3, t = 0) => {
    // Two hands alternate the feed. The inside glove opens and lifts
    // clear of the thumb pad during its return stroke.
    const sign = Math.sign(angle),
      arc = 0.655;
    const forward = Math.abs(angle);
    const start = 0.397 + (s === sign ? 0 : arc);
    const step = (Math.max(0, forward - start) / arc) % 2;
    const sweep = Math.min(start, forward) + arc * (step - 2 * smoothstep(step, 0, 1));
    const open = step < 1 ? Math.sin(Math.PI * step) ** 2 : 0;
    q.setFromAxisAngle(n, sign * sweep);
    p.copy(home)
      .applyQuaternion(q)
      .add(c)
      .addScaledVector(n, 0.067 * open);
    const lift = Math.sin(Math.PI * t);
    knuckles.rotation.y = -s * (0.894 * open + 0.295 * t + 0.7 * lift);
    if (t) {
      p.lerp(ball, t);
      p.x -= 0.014 * lift;
      p.z += 0.076 * lift;
      p.y += 0.068 * lift;
      q.slerp(pinch, t);
    }
    solve(target.copy(wrist).applyQuaternion(q).add(p));
  };
}

export function motomachiDriver(cabin: Object3D, wheel: Object3D) {
  const get: Find = (name) => {
    const n = cabin.getObjectByName(name);
    if (!n) throw Error('Missing A80 joint ' + name);
    return n;
  };
  const pilot = get('Pilot'),
    hip = get('Hip'),
    helmet = get('Helmet');
  const column = get('Column');
  const origin = column.position.clone().sub(pilot.position);
  const axis = new Vector3(0, 0, 1).applyQuaternion(column.quaternion);
  const left = glove(get, 'L', origin, axis),
    right = glove(get, 'R', origin, axis);
  const lever = get('Selector'),
    ring = get('LiftRing'),
    base = get('Gate'),
    knob = get('Knob');
  const observeShift = gate(lever, ring);
  const ball = new Vector3();
  pilot.visible = false;
  function follow(inside: boolean, state?: Motion) {
    pilot.visible = !!state;
    hip.visible = !inside;
    const reach = observeShift(state);
    const angle = (state?.steeringAngleRad ?? 0) * ratio;
    wheel.rotation.z = angle;
    if (!state) return;
    helmet.rotation.y = clamp(state.yawRateRadS * 0.139, -0.217, 0.217);
    // Gate and sleeves use the same ground reference. Follow the
    // pedestal tilt as well as the actual rotation of the stick.
    ball
      .copy(knob.position)
      .applyQuaternion(lever.quaternion)
      .add(lever.position)
      .applyQuaternion(base.quaternion)
      .add(base.position);
    left(angle, ball);
    right(angle, ball, reach);
  }
  return Object.assign(follow, { observeShift });
}

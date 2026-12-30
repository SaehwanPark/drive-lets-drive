// Development-only pad and observer. The circuit menu, renderer, input
// adapter, fixed-step loop, vehicle and lap clock remain the normal game.
import type { SessionHooks } from '../../../src/center-session';
import { carId } from '../../../src/shared/fleet';
import { recordRevision } from '../../../src/shared/circuit/revisions';
import type { Setup } from '../../../src/shared/circuit/setup';
import type { LapClock } from '../../../src/shared/circuit/timing';
import type { DriverSettings } from '../../../src/shared/driver-settings';
import type { RawInputFrame } from '../../../src/shared/types';
import { clamp, smoothstep } from '../../../src/shared/math';
import { LimitDriver } from '../driver';
import { instrument } from './sample';
import { instrumentHybrid } from './one-sample';

function attach(
  sim: SessionHooks['sim'],
  renderer: SessionHooks['renderer'],
  clock: LapClock,
  setup: Setup,
  settings: DriverSettings,
  key: string,
) {
  const v = sim.getSnapshot(),
    p = sim.getPreset(),
    track = clock.track;
  const id = carId(p);
  if (
    !setup.attack ||
    setup.practice !== null ||
    track.id !== 'north' ||
    clock.loc.index !== 6308 ||
    !(
      (id === 'idr' && v.track?.motors) ||
      (id === 'one' && v.track?.split) ||
      (id === 'evo' && v.track?.sprint)
    )
  )
    throw Error('Expected the selected stock electric or hybrid at the north flying start');
  const driver = new LimitDriver(track, p, 71, 0.82);
  const logger = id === 'idr' ? instrument(sim, clock) : instrumentHybrid(sim, clock);
  // The heavier hybrid needs more distance to shed speed on the uphill.
  const lift = id === 'one' ? 20430 : id === 'evo' ? 20438 : 20455;
  const braking = id === 'one' ? 20448 : id === 'evo' ? 20455 : 20466;
  const pad = {
    connected: true,
    index: 0,
    mapping: 'standard',
    id: 'Local analog test pad',
    axes: [0, 0, 0, 0],
    buttons: Array.from({ length: 17 }, () => ({ value: 0, pressed: false, touched: false })),
  };
  let driving = false,
    lastTick = -1,
    result: ReturnType<typeof logger.result> | undefined;
  const inputs: number[] = [];
  function gamepads() {
    if (driving && !result && lastTick !== v.tick) {
      lastTick = v.tick;
      const { s, index } = clock.loc;
      const { steer } = driver.drive(v, clock.loc);
      // Lift before the left, then remove enough kinetic energy to enter
      // the tighter right at about 21 m/s. Release as the uphill takes over.
      let gas = s < lift ? 1 : 0,
        brake = 0;
      if (s >= braking && s < 20590) {
        const decel = (v.speedMs ** 2 - 21 ** 2) / (2 * Math.max(3, 20590 - s));
        const coast =
          (p.rollingResistanceN + 0.6125 * p.dragAreaCdA * v.speedMs ** 2) / p.massKg +
          9.81 * track.points[index]!.grade;
        brake = clamp(((decel - coast) * p.massKg) / p.brakeForceMaxN, 0, 0.56);
      } else if (s >= 20590) {
        const unwind = clamp(1 - 4 * Math.abs(v.wheels[0].steerAngleRad), 0.35, 1);
        gas = 0.08 + 0.92 * unwind * smoothstep(20610, 20633, s);
      }
      pad.axes[0] = steer === 0 ? 0 : -Math.sign(steer) * (0.12 + 0.88 * Math.abs(steer));
      pad.buttons[7]!.value = gas;
      pad.buttons[6]!.value = brake;
    }
    return [pad];
  }
  Object.defineProperty(navigator, 'getGamepads', { configurable: true, value: gamepads });
  function sample(raw: Readonly<RawInputFrame>) {
    if (!driving || result) return;
    if (
      raw.handbrake ||
      raw.gearShiftRequest ||
      raw.mouseSteerNorm ||
      raw.freelookYaw ||
      raw.freelookPitch
    )
      throw Error('Unexpected secondary control');
    inputs.push(raw.throttle, raw.brake, raw.steer, +raw.isDigitalSteer, raw.keyboardResponse!);
    if (logger.tick(raw)) {
      result = logger.result();
      pad.axes[0] = pad.buttons[7]!.value = pad.buttons[6]!.value = 0;
    }
  }
  function info() {
    const canvas = renderer.getDomElement();
    return {
      id: carId(p),
      installedKg: sim['rig']['chassisBody'].mass(),
      revision: recordRevision(id),
      ...(id === 'evo'
        ? { suspension: p.suspension, rearLock: p.track!.hybrid!.sprintAxle!.rearLock }
        : {}),
      installedInertia: sim['rig']['chassisBody'].principalInertia(),
      installedCenter: sim['rig']['chassisBody'].localCom(),
      attachment: renderer['media'].current?.id,
      guidePace: setup.guidePace,
      driver: { lift, braking, release: 20590, unwind: [20610, 20633] },
      key,
      track: track.id,
      version: track.version,
      time: setup.time,
      mode: sim.getDrivingMode(),
      assists: settings.assists,
      backend: renderer['renderer'].backendName,
      graphics: settings.graphics,
      muted: settings.muted,
      viewport: [innerWidth, innerHeight, devicePixelRatio],
      canvas: [canvas.width, canvas.height],
      guide: renderer.guide?.enabled,
      view: renderer.view.mode,
      model: renderer['built'].vehicle.bodyTiltGroup.children.length,
      ...logger.stamp(),
    };
  }
  return {
    info,
    start() {
      driving = true;
    },
    sample,
    stamp: logger.stamp,
    result: () => ({ inputs, ...result! }),
    done: () => !!result,
  };
}
declare global {
  interface Window {
    phase79d: ReturnType<typeof attach>;
  }
}
export function observe(...args: Parameters<typeof attach>) {
  window.phase79d = attach(...args);
  return window.phase79d.sample;
}

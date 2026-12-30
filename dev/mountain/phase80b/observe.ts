// Development-only Vite observer. Send keyboard events between frames and
// leave all sampling, the pedal curve and the simulation clock to the game.
import type { SessionHooks } from '../../../src/center-session';
import type { mountainRun } from '../../../src/mountain-run';
import type { DriverSettings } from '../../../src/shared/driver-settings';
import type { ReplayDocument } from '../../../src/core/replay';

export function sample(sim: SessionHooks['sim']) {
  const v = sim.getSnapshot(),
    d = sim.drift;
  return [
    d.intent.phase,
    d.action,
    d.intent.weight,
    d.beforeRad,
    d.afterRad,
    v.steeringAngleRad,
    v.countersteerRad,
    v.yawRateRadS,
    v.slipAngleDeg,
    v.speedKmh,
    v.position.x,
    v.position.y,
    v.position.z,
    v.wheels[0].steerAngleRad,
    v.wheels[1].steerAngleRad,
  ];
}
export function observe(
  run: Awaited<ReturnType<typeof mountainRun>>,
  sim: SessionHooks['sim'],
  renderer: SessionHooks['renderer'],
  settings: DriverSettings,
) {
  const canvas = renderer.getDomElement();
  const trace: ReturnType<typeof sample>[] = [];
  const trial = {
    info: {
      backend: renderer['renderer'].backendName,
      graphics: settings.graphics,
      muted: settings.muted,
      viewport: [innerWidth, innerHeight, devicePixelRatio],
      canvas: [canvas.width, canvas.height],
      start: run.start,
      drill: run.driftDrill,
      unranked: !run.replay && !run.clock.save && !run.clock.clean && !run.trip,
      time: renderer.circuitTime,
    },
    trace,
    tape: null as ReplayDocument | null,
    offset: 0,
    s: 0,
    collisions: 0,
    badge: '',
  };
  window.drift80 = trial;
  function key(code: string, down: boolean) {
    queueMicrotask(() =>
      window.dispatchEvent(
        new KeyboardEvent(down ? 'keydown' : 'keyup', { code, cancelable: true }),
      ),
    );
  }
  return () => {
    if (trial.tape) return;
    const v = sim.getSnapshot();
    trace.push(sample(sim));
    if (v.tick === 450) key('KeyW', false);
    if (v.tick === 489) {
      key('KeyD', true);
      key('KeyX', true);
    }
    if (v.tick === 529) key('Space', true);
    if (v.tick === 591) key('Space', false);
    if (v.tick === 601) {
      key('KeyX', false);
      key('KeyD', false);
    }
    if (v.tick === 575) trial.badge = document.querySelector('.drift-notice')?.textContent ?? '';
    if (run.clock.loc.s >= 6240 || v.totalCollisions || v.tick >= 850) {
      trial.s = run.clock.loc.s;
      trial.offset = run.clock.loc.lateral;
      trial.collisions = v.totalCollisions;
      trial.tape = sim.captureReplay();
    }
  };
}
declare global {
  interface Window {
    drift80: {
      info: {
        backend: string;
        graphics: string;
        muted: boolean;
        viewport: number[];
        canvas: number[];
        start: number;
        drill: string | undefined;
        unranked: boolean;
        time: string;
      };
      trace: ReturnType<typeof sample>[];
      tape: ReplayDocument | null;
      offset: number;
      s: number;
      collisions: number;
      badge: string;
    };
  }
}

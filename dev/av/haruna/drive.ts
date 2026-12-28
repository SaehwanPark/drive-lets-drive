import { h, render } from 'preact';
import { Vector3, Quaternion } from 'three';
import { RendererController } from '../../../src/renderer';
import { parseTrack } from '../../../src/shared/circuit/track';
import { CornerGuide } from '../../../src/shared/circuit/guide';
import { guideProfile } from '../../../src/data/guide-profile';
import type { DriveView } from '../../../src/shared/drive-view';
import { STOCK_ASSISTS } from '../../../src/shared/driver-settings';
import { mountainDash } from '../../../src/hud/MountainDash';
import { RouteMap } from '../../../src/hud/RouteMap';
import { courseMap } from '../../../src/course-map-store';
import '../../../src/hud/styles.css';
import '../../../src/hud/mountain.css';
import { record, section } from './section';

const dt = 1 / 60;
const empty = new Float32Array();

export async function drive(stage: 'midday' | 'late_night', tape?: Float64Array) {
  const track = parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna');
  const controls = tape ?? (await record(track)).controls;
  const key = Array.from(
    new Uint8Array(
      await crypto.subtle.digest(
        'SHA-256',
        new Uint8Array(controls.buffer as ArrayBuffer, controls.byteOffset, controls.byteLength),
      ),
    ),
    (x) => x.toString(16).padStart(2, '0'),
  ).join('');
  let trip = await section(track, controls);
  const canvas = document.querySelector<HTMLElement>('#canvas-root')!;
  const hud = document.querySelector<HTMLElement>('#hud-root')!;
  const renderer = await RendererController.create(canvas, trip.sim.layout, trip.spec);
  renderer.setGraphics('quality');
  renderer.circuitTime = stage;
  renderer.reserveInstruments(true);
  const media = renderer['media'];
  for (let i = 0; i < 750 && media['pending']; i++) await new Promise(requestAnimationFrame);
  if (media.current?.id !== 'r32' || renderer['renderer'].backendName !== 'WebGPU')
    throw Error('Missing car or backend');
  const rig = renderer['cameraRig'],
    position = new Vector3(),
    orientation = new Quaternion();
  const guide = (renderer.guide = new CornerGuide(
    track,
    true,
    guideProfile(trip.spec, 'Sport', STOCK_ASSISTS),
    'safe',
    () => false,
  ));
  renderer.resetVisuals(trip.state);
  async function begin() {
    trip.sim.dispose();
    trip = await section(track, controls);
    renderer.resetVisuals(trip.state);
  }

  // For local examinations keep following every steering, suspension and
  // camera sample, without drawing the entire run to reach a single panel.
  function follow() {
    const v = trip.state;
    position.copy(v.position);
    const q = orientation.copy(v.rotation);
    const i = renderer['road']!.update(position).index;
    // Draw the articulated pose at each camera sample, even between stills.
    if (renderer.view.mode === 'cockpit') {
      const night = stage === 'late_night';
      renderer['reflection']?.update(renderer['road'], Number(night));
      media.current?.animate(renderer.view.cabin, night, dt, v);
    }
    const p = track.points[i]!;
    const grade = 0.7 * p.grade + 0.3 * track.points[i + 6]!.grade;
    const yaw = Math.atan2(2 * (q.w * q.y + q.z * q.x), 1 - 2 * (q.y * q.y + q.x * q.x));
    const slope = grade * Math.cos(yaw - Math.atan2(-p.rz, p.rx));
    rig.update(
      v,
      position,
      q,
      dt,
      slope,
      renderer.hoodView,
      trip.spec.halfLengthM,
      renderer.view.mode === 'cockpit' ? renderer.view.fov : undefined,
      renderer['reflection']?.exposure(renderer['road']!.s),
    );
  }

  async function to(tick: number, view: DriveView, continuous = false) {
    if (tick < 2 || tick % 2 || tick * 3 > controls.length) throw Error('Invalid mark');
    if (tick <= trip.state.tick) await begin();
    await renderer.view.select(view);
    const { state, clock } = trip;
    while (state.tick < tick) {
      for (let i = 0; i < 2; i++) {
        trip.step();
        renderer.observeDriver(state, clock.loc.s);
      }
      guide.update(clock.loc, state.speedMs);
      if (!continuous && state.tick < tick) {
        follow();
        continue;
      }
      renderer.renderFrame(state, 1, dt, 1000 * dt, 1, empty, empty, 0);
      const dash = mountainDash(
        state,
        guide,
        true,
        track.length - clock.loc.s,
        false,
        false,
        renderer.adviceHeight(),
        null,
        false,
      );
      const inset =
        view === 'cockpit' && courseMap.enabled
          ? h(RouteMap, {
              hood: renderer.closeView,
              loc: clock.loc,
              car: state,
              section: null,
              en: false,
            })
          : null;
      render(inset ? h('div', { class: 'mp-hud' }, inset, dash) : dash, hud);
      await renderer.afterSubmission();
    }
    const c = rig.camera;
    return {
      stage,
      view: renderer.view.mode,
      tick,
      station: clock.loc.index,
      s: clock.loc.s,
      kph: state.speedKmh,
      gear: state.gear,
      brake: state.brakingLightsOn,
      position: state.position,
      eye: c.position.toArray(),
      quaternion: c.quaternion.toArray(),
      fov: c.fov,
      aspect: c.aspect,
      near: c.near,
      grounded: state.wheels.map((w) => w.grounded),
      fault: clock.fault,
      continuous,
    };
  }

  function stop() {
    render(null, hud);
    renderer.dispose();
    trip.sim.dispose();
  }
  return {
    to,
    stop,
    renderer,
    track,
    key,
    stage,
    controls,
    get trip() {
      return trip;
    },
  };
}

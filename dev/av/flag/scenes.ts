import * as T from 'three';
import { h, render } from 'preact';
import { RendererController } from '../../../src/renderer';
import { TrackPosition, circuitLayout, parseTrack } from '../../../src/shared/circuit/track';
import { VEHICLE_PRESETS } from '../../../src/shared/presets';
import { raceVerdict } from '../../../src/shared/circuit/finish';
import { RaceBoard } from '../../../src/shared/circuit/race';
import { CleanRun } from '../../../src/shared/circuit/clean-run';
import { DriveTrophy } from '../../../src/drive-trophy';
import { DriveMeter } from '../../../src/hud/DriveMeter';
import { racePanels } from '../../../src/hud/RaceHud';
import { CleanStatus } from '../../../src/hud/CleanStatus';
import { RouteMap } from '../../../src/hud/RouteMap';
import { ensure, until, tick } from '../load/check';
import type { Point } from '../gp/grid';
import '../../../src/hud/styles.css';
import '../../../src/hud/circuit.css';
import '../../../src/hud/contest.css';
import '../../../src/hud/race.css';

export async function stage(points: Record<string, Point>, en: boolean) {
  const spec = VEHICLE_PRESETS.ff_compact;
  const gp = parseTrack(await (await fetch('/circuits/gp.json')).json(), 'gp');
  const anchor = points.brake!;
  const hud = document.querySelector<HTMLElement>('#hud-root')!;
  const world = document.querySelector<HTMLElement>('#canvas-root')!;
  const field = anchor.poses.map((state, j) => ({
    state,
    spec,
    loc: new TrackPosition(gp, anchor.marks[j]!),
  }));
  const r = await RendererController.create(world, circuitLayout(gp, anchor.marks[0]!), spec);
  ensure(
    r['renderer'].backendName === 'WebGPU' &&
      innerWidth === 1440 &&
      innerHeight === 900 &&
      devicePixelRatio === 1,
    'standard',
  );
  r.setGraphics('quality');
  r.circuitTime = 'midday';
  await r.showField(field);
  await until(() => r['rivals'].every((c) => !c['media']['pending']), 'opponents');
  const empty = new Float32Array(0);
  const camera = r['cameraRig'].camera;
  const quiet = () => undefined;
  let retries = 0;
  async function show(key: string, plan: string) {
    const seat = key === 'seat' || key === 'look';
    const result = !seat && key !== 'pass' && key !== 'rear';
    const p = seat ? points.brake! : key === 'pass' ? points.exit! : points.pit!;
    const v = { ...p.poses[0]!, ...(key === 'look' ? { freelookYaw: 0.91 } : {}) };
    for (const [j, c] of field.entries()) {
      c.state = p.poses[j]!;
      c.loc.update(c.state.position, p.marks[j]!);
    }
    await r.view.select(seat ? 'cockpit' : 'chase');
    const a = plan === 'wide',
      b = plan === 'fast';
    r.reserveInstruments(!(a && (seat || result)));
    r.resetVisuals(v);
    r.view.rear = key === 'rear';
    const seatDials = r.view.cabin?.dials;
    if (seatDials) seatDials.mesh.visible = !b;
    const race = new RaceBoard(
      p.distances.map((distance, i) => ({
        distance,
        completed: result ? 1 : 0,
        gate: p.gates[i]!,
        fault: i === 0 && key === 'out' ? 'recovery' : null,
        finish:
          !result || (i === 0 && key === 'out')
            ? -1
            : 18942 + (key === 'tie' && i === 1 ? 0 : i * 95),
      })),
      1,
    );
    const run = new CleanRun();
    const challenge = new DriveTrophy(run, { route: 'gp', car: 'ff_compact' });
    run.begin(0);
    if (key === 'out') run.reject(18940, 'recovery');
    else if (key === 'tie') run.reject(18936, 'vehicle');
    if (result) run.finish(18942, 18942);
    challenge.capture();
    if (challenge.receipt === 'saving')
      await until(() => challenge.receipt !== 'saving', 'receipt');
    // Keep the two designs on the same first-award specimen.
    if (key === 'win') challenge.receipt = 'first';
    const trophy = h(CleanStatus, { challenge, en, report: true });
    const slots = racePanels(
      race,
      0,
      p.tick,
      field.map(() => spec.name),
      {
        gain: key === 'pass' ? 1 : 0,
        en,
        paused: false,
        pad: false,
        waitForFinish: false,
        series: null,
        music: null,
        temporary: false,
        unlocked: false,
        resume: quiet,
        retry: () => retries++,
        retire: quiet,
        leave: quiet,
        trophy,
      },
      null,
    );
    const card = plan === 'stripe';
    const live = !['old', 'wide', 'fast'].includes(plan);
    r.verdict = live && result ? raceVerdict(race) : undefined;
    if (card && seatDials) {
      seatDials.mesh.scale.setScalar(0.98);
      seatDials.mesh.position.y += 0.024;
    }
    render(null, hud);
    render(
      h('div', { class: 'ct-live' }, [
        h('div', { class: 'ct-hud ct-clock' }, slots.status),
        h(RouteMap, { loc: field[0]!.loc, car: v, field, en, hood: seat, section: null }),
        h(
          DriveMeter,
          { source: v, language: en ? 'en' : 'ko', kind: 'ct-speed' },
          result ? null : h(CleanStatus, { challenge, en }),
        ),
        slots.dialog,
      ]),
      hud,
    );
    await document.fonts.ready;
    await tick();
    r.renderFrame(v, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
    if (result && plan === 'rail') {
      camera.clearViewOffset();
      camera.fov = 39;
      const q = new T.Quaternion().copy(v.rotation);
      const x = new T.Vector3().copy(v.position);
      camera.position.set(-3.9, 1.03, 6.66).applyQuaternion(q).add(x);
      camera.lookAt(x);
      camera.setViewOffset(1440, 900, -272, -60, 1440, 900);
      r['renderer'].render(r['built'].scene, camera);
    } else if (result && card) {
      camera.clearViewOffset();
      camera.fov = 34;
      const q = new T.Quaternion().copy(v.rotation);
      const x = new T.Vector3().copy(v.position);
      camera.position.set(4.2, 4.98, 6.15).applyQuaternion(q).add(x);
      camera.lookAt(x);
      camera.setViewOffset(1440, 900, 288, 0, 1440, 900);
      r['renderer'].render(r['built'].scene, camera);
    } else if (result && (a || b)) {
      const pos = new T.Vector3().copy(v.position);
      const rot = new T.Quaternion().copy(v.rotation);
      camera.position
        .set(a ? -4.95 : 2.16, a ? 1.16 : 1.39, a ? 4.56 : 6.18)
        .applyQuaternion(rot)
        .add(pos);
      camera.fov = a ? 32 : 46;
      camera.lookAt(new T.Vector3(a ? -1.11 : 1.32, -0.05, 0).applyQuaternion(rot).add(pos));
      camera.updateProjectionMatrix();
      camera.updateMatrixWorld();
      r['renderer'].render(r['built'].scene, camera);
    }
    await r.afterSubmission();
    await tick();
    for (const item of document.getAnimations())
      if (item.effect?.getTiming().iterations === 1) item.finish();
    return {
      key,
      tick: p.tick,
      pose: camera.position.toArray(),
      v: v.speedKmh,
      gear: v.gear,
      rank: Array.from(race.rank),
      inside: r.view.mode,
      needle: seatDials?.speed,
      tiles: seatDials?.mesh.geometry.drawRange.count,
      css: world.className,
      retries,
      focus: document.activeElement?.className,
      plate: challenge.status,
    };
  }
  return {
    show,
    close() {
      render(null, hud);
      r.dispose();
    },
  };
}

import { HeadlessSimulation } from '../../../src/core/simulation';
import { Scatter } from '../../../src/audio/pass/scatter';
import { PassTerrain } from '../../../src/audio/pass/terrain';
import { parseTrack, trackRotation, circuitLayout } from '../../../src/shared/circuit/track';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { createNpcRenderBuffer } from '../../../src/shared/phase2-types';
import { motorSpec } from '../../../src/audio/motor/spec';
import { DriveSound, loop, motorSample } from '../../../src/audio/drive-sound';
import { TrafficSound } from '../../../src/audio/traffic-sound';
import { straight } from '../../legends/straight';
import type { MountainCar } from '../../../src/shared/mountain-cars';
import { pcm } from '../motor/trace';
import fixtures from './fixtures.json';

type Program = [string, number, number, number, 'chase' | 'cockpit' | 'left' | 'right'];
export type Variation = { drift: number; edge: number; delay: number; phase: number; lead: number };

export async function stand(mountain = false) {
  const track = mountain
    ? parseTrack(await (await fetch('/circuits/haruna.json')).json(), 'haruna')
    : undefined;
  const sim = await HeadlessSimulation.create({
    layout: circuitLayout(straight(), 80),
    presetId: 'fr_coupe',
    seed: 139,
    drivingMode: 'Sport',
  });
  const sample = sim.getSnapshot();
  return {
    async play(id: MountainCar, k: number, variation: Variation, pitch: boolean) {
      const [action, a, b, pedal, view] = fixtures[k] as Program;
      const pass = action === 'pass';
      const camera = view === 'cockpit' ? 'cockpit' : 'chase';
      const preset = mountainPreset(id);
      const model = preset.track?.model;
      const mount = motorSpec(model, preset.mountain, preset.id)!;
      const v = { ...sample, presetId: preset.id, mountain: preset.mountain, gear: 2 };
      const listener = {
        ...sample,
        mountain: undefined,
        position: { x: 0, y: 0, z: 0 },
        rotation: { x: 0, y: 0, z: 0, w: 1 },
        linearVelocity: { x: 0, y: 0, z: 0 },
        freelookYaw: 0,
      };
      // Warm all signal paths, then crop exactly three seconds.
      const ctx = new OfflineAudioContext(2, (360 + variation.lead) * 400, 48000);
      const cars = {
        ...createNpcRenderBuffer(1),
        models: [model],
        powertrains: [v],
        firingHz: new Float32Array(1),
      };
      cars.count = 1;
      const place = track?.points[[1909, 1940, 1981, 2040][k % 4]!];
      const pose = place && { position: place, rotation: trackRotation(place), freelookYaw: 0 };
      const terrain = track && new PassTerrain(track);
      const room = terrain && new Scatter(ctx, ctx.destination, !pass);
      const output = room?.input ?? ctx.destination;
      const local =
        !pitch && !pass
          ? new DriveSound(ctx, output, ctx.createGain(), model, preset.mountain, preset.id)
          : undefined;
      const remote = !pitch && pass ? new TrafficSound(ctx, output, true, cars) : undefined;
      const engine = local?.installation?.source ?? remote?.['rivals']?.[0]?.source;
      if (!pitch) {
        if (!engine) throw Error('No fitted motor');
        await engine.prepare();
        if (!engine['motor']) throw Error('Missing voice');
      }
      const control = pitch
        ? loop(ctx, motorSample(ctx, 120, 0.51), output, variation.phase)
        : undefined;
      for (let i = 0; i < 360 + variation.lead; i += 2) {
        const now = i / 120;
        const t = now - variation.lead / 120;
        const u = Math.max(0, t);
        const change = 1.45 + variation.edge;
        const shift = action === 'shift' && t >= change;
        const exact = a === b;
        v.engineRpm =
          action === 'shift'
            ? shift
              ? b * 0.617 + 460 * (u - change)
              : a + ((b - a) * u) / change
            : a + ((b - a) * u) / 3;
        if (t < -0.23)
          v.engineRpm *= 1 + variation.drift + 0.02 * Math.sin(8 * t + variation.delay);
        if (!exact) v.engineRpm *= 1 + variation.drift + 0.003 * Math.sin(5 * t + variation.delay);
        v.gear = shift ? 3 : 2;
        v.engineLoad =
          action === 'lift' && t >= 0.9 + variation.edge && t < 1.82 + variation.edge ? 0 : pedal;
        if (pedal < 1) v.engineLoad *= 1 + 0.052 * Math.sin(3 * t + variation.delay);
        v.simTimeSec = now;
        v.freelookYaw =
          view === 'cockpit'
            ? u < 0.23
              ? 0
              : u < 1.24
                ? 1.06
                : u < 1.78
                  ? 0
                  : u < 2.76
                    ? -1.06
                    : 0
            : 0;
        const off = view === 'left' ? -3 : 3;
        const gap = 12 * (1.5 + variation.edge - t);
        if (pass) {
          cars.posX[0] = off;
          cars.posZ[0] = gap + 6.905;
          cars.speedMs[0] = 12;
          cars.firingHz[0] = (v.engineRpm * mount.cylinders) / 120;
        }
        if (control) {
          const ratio = pass ? 1 + (12 * gap) / Math.hypot(gap, off) / 343 : 1;
          control.rate.setTargetAtTime(
            ((v.engineRpm * mount.cylinders) / 14400) * ratio,
            now,
            0.006,
          );
          control.level.setTargetAtTime(
            (0.12 + 0.14 * v.engineLoad) * (pass ? 3 / Math.hypot(off, gap) : 1),
            now,
            0.015,
          );
        }
        if (pose && terrain && room) {
          pose.freelookYaw = v.freelookYaw;
          terrain.sample(pose, camera);
          if (Math.abs(terrain.station - [1909, 1940, 1981, 2040][k % 4]!) > 0.01)
            throw Error('Wrong room');
          room.update(terrain, now);
        }
        local?.update(v, now, false, camera);
        remote?.update(listener, now, cars, camera);
      }
      const buffer = await ctx.startRendering();
      if (!pitch && !engine?.['motor']) throw Error('Lost voice');
      local?.installation?.dispose();
      remote?.dispose();
      room?.dispose();
      return pcm(buffer);
    },
    close() {
      sim.dispose();
    },
  };
}

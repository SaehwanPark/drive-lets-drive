import { HeadlessSimulation } from '../../../src/core/simulation';
import { circuitLayout } from '../../../src/shared/circuit/track';
import { legendPreset } from '../../../src/shared/circuit/legends';
import { createNpcRenderBuffer } from '../../../src/shared/phase2-types';
import { DriveSound, loop, motorSample } from '../../../src/audio/drive-sound';
import { TrafficSound } from '../../../src/audio/traffic-sound';
import { straight } from '../../legends/straight';
import { pcm } from '../motor/trace';
import fixtures from './sweeps.json';
import type { Variation } from '../timbre/bench';

type Program = [string, number, number, number, string];

// Measurement rig only. Matched shaft ramps, never a virtual gear change.
// No recorder, UI or road music is connected to this context.
export async function stand() {
  const preset = legendPreset('idr');
  const sim = await HeadlessSimulation.create({
    layout: circuitLayout(straight(), 80),
    seed: 139,
    presetId: preset.id,
    drivingMode: 'Sport',
  });
  sim.loadPreset(preset, true);
  const sample = sim.getSnapshot();
  return {
    async play(k: number, variation: Variation, pitch: boolean) {
      const [action, a, b, pedal, view] = fixtures[k] as Program;
      const pass = action === 'pass';
      const camera = view === 'cockpit' ? 'cockpit' : 'chase';
      const electric = { ...sample.track!.electric! };
      if (!electric.capacityKWh) throw Error('missing electric run');
      const v = { ...sample, gear: 1, track: { ...sample.track!, electric } };
      const listener = {
        ...sample,
        position: { x: 0, y: 0, z: 0 },
        rotation: { x: 0, y: 0, z: 0, w: 1 },
        linearVelocity: { x: 0, y: 0, z: 0 },
        freelookYaw: 0,
      };
      const ctx = new OfflineAudioContext(2, (360 + variation.lead) * 400, 48000);
      const cars = {
        ...createNpcRenderBuffer(1),
        models: ['idr'] as const,
        powertrains: [v],
        firingHz: new Float32Array(1),
      };
      cars.count = 1;
      const remote =
        pass && !pitch ? new TrafficSound(ctx, ctx.destination, true, cars) : undefined;
      const local =
        !pass && !pitch ? new DriveSound(ctx, ctx.destination, ctx.createGain(), 'idr') : undefined;
      const control = pitch
        ? loop(ctx, motorSample(ctx, 120, 0.51), ctx.destination, variation.phase)
        : undefined;
      for (let i = 0; i < 360 + variation.lead; i += 2) {
        const t = i / 120,
          z = t - variation.lead / 120,
          u = Math.max(0, z);
        const rpm =
          (a + ((b - a) * u) / 3) *
          (1 + variation.drift + 0.003 * Math.sin(u * 5 + variation.delay));
        const off = action === 'lift' && u > 0.9 + variation.edge && u < 1.82 + variation.edge;
        const load =
          off || action === 'recover'
            ? 0
            : Math.min(1, pedal * (1 + 0.044 * Math.sin(u * 3 + variation.delay)));
        electric.motorRpm = v.engineRpm = rpm;
        electric.motorKW = Math.min(500, (650 * rpm * Math.PI) / 30000) * load;
        electric.regenKW = action === 'recover' ? 240 * pedal : off && k === 7 ? 173 : 0;
        v.simTimeSec = t;
        v.engineLoad = load;
        v.speedMs = (rpm * 2 * Math.PI * 0.36) / (8.4 * 60);
        v.speedKmh = v.speedMs * 3.6;
        v.freelookYaw =
          camera === 'cockpit'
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
        const side = view === 'left' ? -3 : 3;
        const gap = (side < 0 ? 12 : -12) * (1.5 + variation.edge - z);
        if (pass) {
          cars.posX[0] = side;
          cars.posZ[0] = gap + 6.905;
          cars.speedMs[0] = v.speedMs;
          listener.linearVelocity.z = -(v.speedMs + (side < 0 ? -12 : 12));
        }
        if (control) {
          const ratio = pass ? 1 + ((side < 0 ? 12 : -12) * gap) / Math.hypot(3, gap) / 343 : 1;
          control.rate.setTargetAtTime(((rpm * 4) / 7200) * ratio, t, 0.014);
          control.level.setTargetAtTime(
            (0.09 + 0.14 * load) * (pass ? 3 / Math.hypot(3, gap) : 1),
            t,
            0.015,
          );
        }
        local?.update(v, t, false, camera);
        remote?.update(listener, t, cars, camera);
      }
      const sound = await ctx.startRendering();
      local?.electric?.dispose();
      remote?.dispose();
      return pcm(sound);
    },
    close() {
      sim.dispose();
    },
  };
}

import { HeadlessSimulation } from '../../../src/core/simulation';
import { circuitLayout } from '../../../src/shared/circuit/track';
import { legendPreset } from '../../../src/shared/circuit/legends';
import { createNpcRenderBuffer } from '../../../src/shared/phase2-types';
import { DriveSound, loop, motorSample } from '../../../src/audio/drive-sound';
import { TrafficSound } from '../../../src/audio/traffic-sound';
import { straight } from '../../legends/straight';
import { pcm } from '../motor/trace';
import fixtures from '../timbre/fixtures.json';
import type { Variation } from '../timbre/bench';

type Program = [string, number, number, number, string];

// Two independent dyno rollers. Common road speed keeps the electrical
// order continuous when the four-stroke speed falls.
// No recorder, UI or road music is connected to this context.
export async function stand(model: 'one' | 'evo') {
  const preset = legendPreset(model);
  const sim = await HeadlessSimulation.create({
    layout: circuitLayout(straight(), 80),
    seed: 139,
    presetId: preset.id,
    drivingMode: 'Sport',
  });
  sim.loadPreset(preset, true);
  const sample = sim.getSnapshot();
  const lost = { ...sample };
  delete lost.track;
  return {
    async play(k: number, variation: Variation, pitch: boolean, interrupt = false) {
      const [action, a, b, pedal, view] = fixtures[k] as Program;
      const pass = action === 'pass';
      const camera = view === 'cockpit' ? 'cockpit' : 'chase';
      const electric = { ...sample.track!.electric! };
      if (!electric.capacityKWh) throw Error('missing electric run');
      const hybrid = { ...sample.track!.hybrid! };
      const v = { ...sample, gear: 2, track: { ...sample.track!, electric, hybrid } };
      const six = model === 'one';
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
        models: [model] as const,
        powertrains: [v],
        firingHz: new Float32Array(1),
      };
      cars.count = 1;
      const remote =
        pass && !pitch ? new TrafficSound(ctx, ctx.destination, true, cars) : undefined;
      const local =
        !pass && !pitch ? new DriveSound(ctx, ctx.destination, ctx.createGain(), model) : undefined;
      const control = pitch
        ? loop(ctx, motorSample(ctx, 120, 0.51), ctx.destination, variation.phase)
        : undefined;
      for (let i = 0; i < 360 + variation.lead; i += 2) {
        const t = i / 120,
          z = t - variation.lead / 120,
          u = Math.max(0, z);
        const change = 1.45 + variation.edge;
        const shift = action === 'shift' && u >= change;
        const variationRatio =
          a === b ? 1 : 1 + variation.drift + 0.003 * Math.sin(u * 5 + variation.delay);
        const road =
          action === 'shift'
            ? shift
              ? b + 540 * (u - change)
              : a + ((b - a) * u) / change
            : a + ((b - a) * u) / 3;
        const rpm = (shift ? b * 0.617 + 460 * (u - change) : road) * variationRatio;
        const off = action === 'lift' && u > 0.9 + variation.edge && u < 1.82 + variation.edge;
        const load = off ? 0 : Math.min(1, pedal * (1 + 0.044 * Math.sin(u * 3 + variation.delay)));
        const torque = shift && u < change + 0.057 ? 0 : load;
        v.gear = shift ? 3 : 2;
        v.engineRpm = rpm;
        v.speedMs = road * variationRatio * 0.0039;
        electric.motorRpm =
          (v.speedMs * 60 * (six ? 18 : 14.8)) / (2 * Math.PI * (six ? 0.348 : 0.355));
        const rev = Math.min(1, rpm / 9000);
        hybrid.engineKW = (six ? 422 : 529.56) * torque * rev;
        hybrid.crankKW = six ? Math.min(120, (rpm * Math.PI * 166) / 30000) * torque : 0;
        hybrid.frontKW =
          (six ? 240 : load > 0.7 ? 323.62 : 0) * load * Math.min(1, electric.motorRpm / 10800);
        hybrid.generatorKW = (six ? 90 : 50) * torque * Math.max(0, (rev - 0.48) / 0.52);
        hybrid.compressorKW = six ? 32 * load * Math.max(0, 1 - rev / 0.48) : 0;
        hybrid.outputKW = hybrid.engineKW + hybrid.crankKW + hybrid.frontKW;
        v.track.boost = load * Math.min(1, rev * 2.87);
        electric.motorKW = hybrid.frontKW + hybrid.crankKW;
        electric.regenKW = off && k === 7 ? 173 : 0;
        v.simTimeSec = t;
        v.engineLoad = load;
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
          control.rate.setTargetAtTime(((rpm * (six ? 6 : 4)) / 14400) * ratio, t, 0.014);
          control.level.setTargetAtTime(
            (0.12 + 0.14 * torque) * (pass ? 3 / Math.hypot(3, gap) : 1),
            t,
            0.015,
          );
        }
        if (interrupt && z < -0.38) local?.electric?.local(z < -1.06 ? v : lost, t, camera, false);
        else local?.update(v, t, false, camera);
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

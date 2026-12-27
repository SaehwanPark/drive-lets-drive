import { motorSpec } from '../../../src/audio/motor/spec';
import { MotorControls } from '../../../src/audio/motor/controls';
import { DriveSound } from '../../../src/audio/drive-sound';
import { mountainPreset, type MountainCar } from '../../../src/shared/mountain-cars';
import { pull, pcm } from '../motor/trace';
import { ensure } from '../load/check';

// No rolling noise, music, hybrid telemetry or Doppler. The forced 50 ms
// interruption is given to both drivetrains, including the earlier one.
export async function equalSpeed(id: MountainCar, rpm = 4000) {
  const ctx = new OfflineAudioContext(2, 384000, 48000);
  const preset = mountainPreset(id);
  const mountain = preset.mountain;
  const spec = motorSpec(preset.track?.model, mountain)!;
  const drive = new DriveSound(
    ctx,
    ctx.destination,
    ctx.createGain(),
    preset.track?.model,
    mountain,
  );
  const source = drive.installation?.source;
  if (source) {
    await source.prepare();
    ensure(!!source['motor'], 'processor missing');
  }
  const pressures: number[][] = [];
  const road: number[][] = [];
  const result = await pull(id, (v) => {
    if (v.tick % 2) return;
    const tick = v.tick - 2;
    const now = tick / 120;
    const cut = (tick >= 240 && tick < 246) || (tick >= 640 && tick < 738);
    const fixed = {
      ...v,
      mountain,
      engineRpm: rpm,
      gear: tick < 240 ? 2 : 3,
      engineLoad: cut ? 0 : 1,
      simTimeSec: now,
      freelookYaw: 0,
    };
    delete fixed.track;
    drive.update(fixed, now, false, 'chase');
    const c = source?.['controls'];
    pressures.push([
      tick,
      fixed.gear,
      fixed.engineRpm,
      fixed.engineLoad,
      c?.charge ?? 0,
      c?.relief ?? 0,
    ]);
  });
  const output = await ctx.startRendering();
  if (source) ensure(!!source['motor'], 'processor dropped');
  drive.installation?.dispose();

  // Read the same controls on the unmodified 120 Hz road trace too.
  const control = new MotorControls(spec);
  for (let i = 1; i < result.trace.length; i += 2) {
    const r = result.trace[i]!;
    control.read({ simTimeSec: (i + 1) / 120, gear: r[5]!, engineRpm: r[6]!, engineLoad: r[8]! });
    road.push([i + 1, control.rpm, control.load, control.charge, control.relief]);
  }
  return {
    pressures,
    road,
    raw: pcm(output),
    worklet: !!source,
    induction: spec.induction,
    ...result,
  };
}

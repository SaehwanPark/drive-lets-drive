import type { VehicleId } from '../../../src/shared/types';
import { VEHICLE_PRESETS } from '../../../src/shared/presets';
import { applyUpgradeLoadout } from '../../../src/shared/upgrades';
import { DriveSound } from '../../../src/audio/drive-sound';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { circuitLayout } from '../../../src/shared/circuit/track';
import { straight } from '../../legends/straight';
import { pcm, pull } from '../motor/trace';

export async function drive(id: VehicleId, tuned: boolean, old: boolean) {
  const stock = VEHICLE_PRESETS[id];
  const preset = tuned
    ? applyUpgradeLoadout(stock, { suspension: 2, turbo: 2, tires: 2, brakes: 2 }).preset
    : stock;
  const ctx = new OfflineAudioContext(2, 384000, 48000);
  const voice = new DriveSound(ctx, ctx.destination, ctx.createGain(), undefined, undefined, id);
  const source = voice.installation?.source;
  if (source || !old) {
    await source?.prepare();
    if (!source?.['motor']) throw Error('Missing synthesis');
  }
  const result = await pull(
    id,
    (v) => {
      if (v.presetId !== id) throw Error('model mismatch');
      if (v.tick % 2 === 0) voice.update(v, (v.tick - 2) / 120, false, 'chase');
    },
    false,
    preset,
  );
  const raw = pcm(await ctx.startRendering());
  if (!old && !source?.['motor']) throw Error('worklet failed');
  voice.installation?.dispose();
  return { raw, ...result, preset };
}

// A garage swap can happen with a module request still in flight. Keep the
// new owner and dispose the old one. A loadout change keeps its oscillator.
export async function swap() {
  const ctx = new OfflineAudioContext(2, 24000, 48000);
  const sim = await HeadlessSimulation.create({
    layout: circuitLayout(straight(), 80),
    seed: 71,
    presetId: 'ff_compact',
    drivingMode: 'Sport',
  });
  const motor = new DriveSound(
    ctx,
    ctx.destination,
    ctx.createGain(),
    undefined,
    undefined,
    'ff_compact',
  );
  try {
    const old = motor.installation!.source;
    const pending = old.prepare();
    sim.loadPreset(VEHICLE_PRESETS.rr_classic, true);
    const v = sim.getSnapshot();
    motor.update(v, 0);
    const active = motor.installation!.source;
    sim.loadPreset(
      applyUpgradeLoadout(VEHICLE_PRESETS.rr_classic, {
        suspension: 0,
        turbo: 1,
        tires: 0,
        brakes: 0,
      }).preset,
    );
    motor.update(v, 0.02);
    await Promise.all([pending, active.prepare()]);
    const current = active['controls'].spec.id;
    if (
      current !== 'rr_classic' ||
      motor.installation?.source !== active ||
      !active['motor'] ||
      old.voices
    )
      throw Error('late engine or interrupted parts change');
    const audio = await ctx.startRendering();
    const peak = audio
      .getChannelData(1)
      .slice(12000)
      .reduce((m, n) => Math.max(m, Math.abs(n)), 0);
    if (!(peak > 0 && peak < 1)) throw Error('new engine silent or clipped');
    return { from: old['controls'].spec.id, current, oldVoices: old.voices, peak };
  } finally {
    motor.installation?.dispose();
    sim.dispose();
  }
}

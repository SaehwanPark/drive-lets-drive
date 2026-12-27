import { ProceduralAudioEngine } from '../../../src/audio/audio-engine';
import { DEFAULT_MIX } from '../../../src/shared/audio-mix';
import type { CircuitField } from '../../../src/core/competition/field';
import type { RendererController } from '../../../src/renderer';
import { ensure, tick, until } from '../load/check';

export async function live(field: CircuitField, r: RendererController) {
  const entries = field.sound,
    v = field.cars[0]!.state;
  const audio = new ProceduralAudioEngine(
    undefined,
    'contest',
    field.entries[0]!.preset.mountain,
    entries,
    field.track,
  );
  const base = { ...DEFAULT_MIX, radio: 0, guidance: 0 };
  audio.setMix(base);
  audio.unlock();
  const m = audio['mixer']!,
    pass = m['pass']!,
    ctx = m.ctx;
  await ctx.resume();
  const engines = [m['engine'].installation!.source, m['street']['rivals']![0]!.source];
  const meters = [m['ceiling'], m['drive'], m['traffic']].map((node) => {
    const a = ctx.createAnalyser();
    a.fftSize = 2048;
    node.connect(a);
    const samples = new Float32Array(a.fftSize);
    return () => {
      a.getFloatTimeDomainData(samples);
      return Math.sqrt(samples.reduce((s, n) => s + n * n, 0) / samples.length);
    };
  });
  async function check(phase: string) {
    if (phase === 'fault') engines[1]!['motor']!['node'].dispatchEvent(new Event('processorerror'));
    if (phase === 'retry' || phase === 'restore') audio.retryVehicle();
    const paused = phase === 'pause';
    audio.setMix({
      ...base,
      drive: phase === 'solo' ? 0 : base.drive,
      traffic: phase === 'quiet' ? 0 : base.traffic,
    });
    audio.setPaused(paused);
    await Promise.all([m['effects']!.ready, ...engines.map((e) => e['request'])]);
    const start = ctx.currentTime;
    do {
      audio.update(v, paused, entries, r.view.mode, r.view.rear);
      await tick();
    } while (ctx.currentTime - start < 0.65);
    const rms = meters.map((f) => f());
    const weight = pass.weights[0]!;
    const blocked = phase === 'blocked' || phase === 'retry' || phase === 'fold';
    const voices = engines.map((e) => e.voices);
    const label = JSON.stringify({ phase, rms, weight, voices });
    ensure(m['effects']!.voices === 4 && weight === (blocked ? 0 : 1), label);
    for (const [i, level] of rms.entries()) {
      const off =
        // Pause gates the master. Independent pre-master taps keep oscillating.
        (paused && i === 0) ||
        (i === 1 && phase === 'solo') ||
        (i === 2 && (phase === 'quiet' || blocked));
      ensure(off ? level < 1e-6 : level > 1e-5 && level < 1, label);
    }
    ensure(!audio.getActiveVoiceCount() === paused, label);
    const fail = phase === 'missing' || phase === 'blocked';
    ensure(
      engines.every((e, i) => !!e['motor'] === !(fail || (i === 1 && phase === 'fault'))),
      label,
    );
    if (!blocked)
      ensure(
        voices[0] === (fail ? 4 : 1) && voices[1] === (fail || phase === 'fault' ? 4 : 1),
        label,
      );
    return {
      phase,
      weight,
      rms,
      voices,
      view: r.view.mode,
      rear: r.view.rear,
      station: pass.terrain.station,
      side: pass.terrain.side,
      selected: m['street']['selection'].indices[0],
    };
  }
  async function close() {
    audio.dispose();
    await until(() => ctx.state === 'closed', 'close');
    ensure(
      engines.every((e) => !e.voices),
      'disposed',
    );
    return ctx.state;
  }
  return { check, close };
}

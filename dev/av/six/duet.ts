import { mountainPreset } from '../../../src/shared/mountain-cars';
import { circuitLayout } from '../../../src/shared/circuit/track';
import { DEFAULT_MIX } from '../../../src/shared/audio-mix';
import { ProceduralAudioEngine } from '../../../src/audio/audio-engine';
import { HeadlessSimulation } from '../../../src/core/simulation';
import { CircuitField } from '../../../src/core/competition/field';
import { RendererController } from '../../../src/renderer';
import { straight } from '../../legends/straight';
import { ensure, until, tick } from '../load/check';
import type { Example } from '../motor/trace';
import '../../../src/hud/styles.css';

export async function duet(id: Example | 'gt2' | 'gt3') {
  const p = mountainPreset(id);
  const opponent = id === 'gt2' ? 'gt3' : id === 'gt3' ? 'gt2' : id === 'r32' ? 'nsx' : 'r32';
  const other = mountainPreset(opponent);
  const track = straight(false, 5);
  const layout = circuitLayout(track, 80);
  const sim = await HeadlessSimulation.create({
    layout,
    presetId: p.id,
    seed: 71,
    drivingMode: 'Sport',
  });
  sim.loadPreset(p, true);
  const field = new CircuitField(
    sim,
    track,
    [p, other].map((preset, i) => ({
      preset,
      mode: 'Sport',
      start: 80 + i * 2,
      lateral: i * (p.track ? 2.24 : 1.8),
      speed: 16.6666667,
    })),
    71,
  );
  const v = field.cars[0]!.state,
    w = field.cars[1]!.state;
  const r = await RendererController.create(document.querySelector('#canvas-root')!, layout, p);
  r.setGraphics('quality');
  r.reserveInstruments(false);
  await r.showField(field.cars);
  const local = r['media'],
    rival = r['rivals'][0]!['media'];
  await until(() => !local['pending'] && !rival['pending'], 'both bodies');
  ensure(local.current?.id === id && rival.current?.parts.id === opponent, 'bodies');
  r.resetVisuals(v);
  const audio = new ProceduralAudioEngine(p.track?.model, 'contest', p.mountain, field.sound);
  audio.setMix({ ...DEFAULT_MIX, guidance: 0, radio: 0 });
  audio.unlock();
  const mix = audio['mixer']!,
    ctx = mix.ctx;
  await ctx.resume();
  const player = mix['engine'].installation!,
    remote = mix['street']['rivals']![0]!;
  const engines = [player.source, remote.source];
  const live = () => engines.map((e) => e.voices);
  const empty = new Float32Array(0);
  const meters = [mix['ceiling'], mix['drive'], mix['traffic']].map((n) => {
    const a = ctx.createAnalyser();
    a.fftSize = 1024;
    n.connect(a);
    const samples = new Float32Array(a.fftSize);
    return () => {
      a.getFloatTimeDomainData(samples);
      return Math.sqrt(samples.reduce((v, x) => v + x * x, 0) / samples.length);
    };
  });
  const update = () => audio.update(v, false, field.sound, r.view.mode);
  async function settle() {
    const t = ctx.currentTime;
    do {
      update();
      await tick();
    } while (ctx.currentTime - t < 0.18);
    update();
  }
  const trace: number[][] = [];
  async function show(stage: 'missing' | 'retry' | 'error' | 'restore') {
    const fault = stage === 'missing' || stage === 'error';
    if (stage === 'error')
      player.source['motor']!['node'].dispatchEvent(new Event('processorerror'));
    if (!fault) audio.retryVehicle();
    await Promise.all(engines.map((e) => e['request']));
    await r.view.select(stage === 'missing' || stage === 'restore' ? 'chase' : 'cockpit', 64);
    for (let k = 0; k < 24; k++) {
      field.roll(16.6666667);
      ensure(!v.totalCollisions && !w.totalCollisions && field.sound.powertrains[0] === w, 'field');
      trace.push([v.tick, v.engineRpm, v.gear, w.engineRpm, w.gear, v.position.z, w.position.z]);
      if (k % 2) update();
    }
    r.renderFrame(v, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
    const jpg = r['renderer'].domElement.toDataURL('image/jpeg', 0.95).split(',')[1]!;
    await settle();
    const voices = live();
    ensure(
      voices[0] === (fault ? 4 : 1) && voices[1] === (stage === 'missing' ? 4 : 1),
      'voice handoff ' + voices,
    );
    const rms = meters.map((f) => f());
    ensure(
      rms.every((n) => n > 1e-5 && n < 1),
      'bus levels ' + rms,
    );
    const sources = [player, remote].map((e) => {
      const a = e['anchors'],
        c = e.source['controls'];
      return {
        car: c.spec.id,
        block: [a.x, a.z],
        tail: [a.endX, a.endZ],
        rpm: c.rpm,
        load: c.load,
      };
    });
    ensure(
      sources[0]!.car === id &&
        sources[1]!.car === opponent &&
        sources[0]!.rpm === v.engineRpm &&
        Math.abs(sources[1]!.rpm / w.engineRpm - 1) < 0.03,
      'wrong engine',
    );
    return { jpg, stage, view: r.view.mode, at: v.tick, voices, rms, sources };
  }
  return {
    show,
    async finish() {
      const master = meters[0]!;
      audio.setPaused(true);
      await until(() => master() < 1e-5 && !audio.getActiveVoiceCount(), 'pause');
      const silent = master();
      await settle();
      const resumed = master();
      ensure(resumed > 1e-5, 'resume');
      audio.update(v, false);
      await until(() => remote['block'].input.gain.value < 1e-5, 'rival leaves');
      await settle();
      ensure(remote['block'].input.gain.value > 0.01, 'rival returns');
      audio.dispose();
      await until(() => ctx.state === 'closed', 'close');
      ensure(
        live().every((n) => n === 0),
        'sources leaked',
      );
      const backend = r['renderer'].backendName;
      r.dispose();
      sim.dispose();
      return { trace, backend, silent, resumed, closed: ctx.state };
    },
  };
}

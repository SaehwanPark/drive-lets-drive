import { passLevel } from '../../../src/audio/pass/sound';
import { ProceduralAudioEngine } from '../../../src/audio/audio-engine';
import { DEFAULT_MIX } from '../../../src/shared/audio-mix';
import type { Battle } from '../../../src/core/competition/battle';
import { pcm } from '../motor/trace';
import { ensure, until } from '../load/check';

// The contest and pass have distinct programme choices. Use the exact URL
// selected by the shipped mixer, substituting only the offline transport.
export async function sound(game: Battle, length: number, music: boolean) {
  const { field } = game;
  const car = field.cars[0]!;
  const ctx = new OfflineAudioContext(8, length * 400, 48000);
  let time = 0,
    path = '',
    start: Promise<void> | undefined;
  const output = ctx.createChannelMerger(8);
  output.connect(ctx.destination);
  function tap(node: AudioNode, i: number) {
    const channels = ctx.createChannelSplitter(2);
    node.connect(channels);
    channels.connect(output, 0, i);
    channels.connect(output, 1, i + 1);
  }
  Object.defineProperties(ctx, {
    currentTime: { configurable: true, get: () => time },
    state: { configurable: true, value: 'running' },
    close: { value: async () => {} },
    createMediaElementSource: {
      value: (el: HTMLMediaElement) => {
        const node = ctx.createBufferSource();
        el.play = () =>
          (start ??= (async () => {
            path = new URL(el.src).pathname;
            ensure(path === '/audio/after-hours.ogg' && music, 'local mountain track');
            const response = await fetch(el.src);
            ensure(response.ok, 'music file');
            node.buffer = await ctx.decodeAudioData(await response.arrayBuffer());
            node.loop = el.loop;
            node.start(0);
          })());
        return node;
      },
    },
  });
  const audio = new ProceduralAudioEngine(
    undefined,
    'circuit',
    car.spec.mountain,
    field.sound,
    field.track,
  );
  const Constructor = window.AudioContext;
  try {
    Object.defineProperty(window, 'AudioContext', {
      configurable: true,
      writable: true,
      value: function () {
        return ctx;
      },
    });
    audio.setMix({ ...DEFAULT_MIX, radio: music ? DEFAULT_MIX.radio : 0 });
    audio.unlock();
  } finally {
    window.AudioContext = Constructor;
  }
  const mixer = audio['mixer']!,
    pass = mixer['pass']!;
  const ceiling = mixer['ceiling'];
  ceiling.disconnect();
  tap(ceiling, 0);
  const strip = ctx.createDynamicsCompressor();
  for (const prop of ['threshold', 'knee', 'ratio', 'attack', 'release'] as const)
    strip[prop].value = ceiling[prop].value;
  const master = ctx.createGain();
  master.gain.value = 0;
  master.gain.setTargetAtTime(DEFAULT_MIX.master, 0, 0.016);
  master.connect(strip);
  tap(strip, 2);
  for (const node of [mixer['drive'], mixer['road'], mixer['traffic'], mixer['guidance']])
    node.connect(master);
  tap(mixer['traffic'], 4);
  tap(mixer['radio'], 6);
  const motors = [mixer['engine'].installation!.source, mixer['street']['rivals']![0]!.source];
  await Promise.all([start, mixer['effects']!.ready, ...motors.map((e) => e.prepare())]);
  ensure(mixer['effects']!.voices === 4 && motors.every((e) => e['motor']), 'motors and road');
  audio.update(car.state, false, field.sound);
  await until(() => !mixer.induction['slot']['pending'], 'induction');
  ensure(
    !mixer.induction['slot'].current &&
      mixer.induction['last'] === car.state.mountain?.id &&
      music === !!path,
    'no pilot intake on the sixes and correct radio',
  );
  const shifts: number[] = [];
  const detach = field.sim.eventBus.subscribe((e) => {
    if (e.type === 'shift') shifts.push(game.ticks);
    audio.handleSimEvent(e);
  });
  let data: AudioBuffer;
  return {
    begin() {
      time = game.ticks / 120;
    },
    update(local?: number, other?: number) {
      audio.update(car.state, false, field.sound);
      if (local !== undefined && other !== undefined) {
        pass.engine.input.gain.setTargetAtTime(local, time, 0.037);
        pass.traffic.input.gain.setTargetAtTime(other, time, 0.037);
      }
      return [
        pass.terrain.station,
        pass.terrain.wall,
        pass.terrain.trees,
        pass.terrain.valley,
        pass.terrain.side,
        pass.weights[0]!,
        local ?? passLevel(car.state, false),
        other ?? passLevel(field.cars[1]!.state, true),
      ];
    },
    async finish() {
      detach();
      Reflect.deleteProperty(ctx, 'currentTime');
      Reflect.deleteProperty(ctx, 'state');
      data = await ctx.startRendering();
      ensure(
        motors.every((e) => e['motor']),
        'processor',
      );
      const stats = [];
      for (let channel = 0; channel < 8; channel++) {
        const x = data.getChannelData(channel);
        let peak = 0,
          square = 0;
        for (let i = 0; i < x.length; i++) {
          const v = x[i]!;
          peak = Math.max(peak, Math.abs(v));
          square += v * v;
        }
        stats.push({ peak, rms: Math.sqrt(square / x.length) });
      }
      audio.dispose();
      return { stats, path, shifts };
    },
    extract(pair: number, offset: number, samples: number) {
      const b = ctx.createBuffer(2, samples, 48000);
      for (let i = 0; i < 2; i++)
        b.getChannelData(i).set(
          data.getChannelData(2 * pair + i).subarray(offset, offset + samples),
        );
      return pcm(b);
    },
  };
}

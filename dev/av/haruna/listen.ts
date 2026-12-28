import { ProceduralAudioEngine } from '../../../src/audio';
import { DEFAULT_MIX } from '../../../src/shared/audio-mix';
import type { DriveView } from '../../../src/shared/drive-view';
import { pcm } from '../motor/trace';
import type { drive } from './drive';

// Listen to the actual post-limiter output. The second input is a diagnostic
// tap of the same take without the radio. It never returns to the speakers.
export const observer = `
class Observe extends AudioWorkletProcessor {
  pos = 0;
  start = -1;
  data = Array.from({length:4}, () => new Float32Array(2048));
  process(ins) {
    const main = ins[0], solo = ins[1];
    if (main.length !== 2 || !solo.length) return true;
    if (this.pos === 0) this.start = currentFrame;
    if (currentFrame !== this.start + this.pos) {
      this.port.postMessage([this.start + this.pos, null, currentFrame]);
      this.pos = 0;
      this.start = currentFrame;
    }
    for (let i = 0; i < 2; i++) {
      this.data[i].set(main[i], this.pos);
      this.data[i+2].set(solo[i] || solo[0], this.pos);
    }
    this.pos += main[0].length;
    if (this.pos === 2048) {
      this.port.postMessage([this.start, this.data]);
      this.pos = 0;
    }
    return true;
  }
}
registerProcessor('view-of-pass',Observe)`;
type Run = Awaited<ReturnType<typeof drive>>;

// The two recorded changes in 78H enter the cabin on approach and
// return outside as the wheel unwinds. Keep 78G's fixed views available.
export async function listen(
  game: Run,
  view: DriveView | 'passage' = 'chase',
  end = 2616,
  retry = false,
) {
  const { renderer, trip, controls, key } = game;
  const { sim, state, step, spec, clock } = trip;
  if (state.tick || !end || end * 3 > controls.length || !spec.mountain) throw Error('Check take');
  if (view === 'passage') await renderer.view.select('cockpit');
  await renderer.view.select(view === 'passage' ? 'hood' : view);
  renderer.resetVisuals(state);
  const empty = new Float32Array();
  renderer.renderFrame(state, 1, 1 / 60, 1000 / 60, 1, empty, empty, 0);
  await renderer.afterSubmission();

  const engine = new ProceduralAudioEngine(
    spec.track?.model,
    'circuit',
    spec.mountain,
    undefined,
    sim.layout.circuit,
    spec.id,
  );
  engine.setMix(DEFAULT_MIX);
  engine.unlock();
  const mix = engine['mixer']!;
  const ctx = mix.ctx;
  const rate = ctx.sampleRate;
  const url = URL.createObjectURL(new Blob([observer], { type: 'text/javascript' }));
  try {
    if (rate !== 48000 || ctx.destination.channelCount !== 2 || ctx.state !== 'running')
      throw Error('Expected live 48 kHz stereo');
    const source = mix['engine'].installation!.source;
    await Promise.all([
      mix['effects']!.ready,
      mix.cues.panel.ready,
      ctx.audioWorklet.addModule(url),
    ]);
    const tap = new AudioWorkletNode(ctx, 'view-of-pass', {
      numberOfInputs: 2,
      numberOfOutputs: 1,
      outputChannelCount: [2],
    });
    const diagnostic = ctx.createGain();
    diagnostic.gain.value = DEFAULT_MIX.master;
    for (const node of [mix['drive'], mix['road'], mix['traffic'], mix['guidance']])
      node.connect(diagnostic);
    mix['ceiling'].connect(tap, 0, 0);
    diagnostic.connect(tap, 0, 1);
    tap.connect(ctx.destination);
    const idle = 2.65;
    const length = Math.round(rate * (idle + end / 120));
    const output = [0, 1].map(
      () => new AudioBuffer({ numberOfChannels: 2, length, sampleRate: rate }),
    );
    const start = Math.ceil((ctx.currentTime * rate) / 128 + 8) * 128;
    const time = () => ctx.currentTime - start / rate;
    const events: (number | string)[][] = [];
    const marks: (number | string)[][] = [];
    const terrain = mix['pass']!.terrain;
    const patches = mix['engine'].bendRoad!.patches;
    let captured = 0;
    let gap: string | undefined;
    tap.port.onmessage = ({
      data: [position, data, actual],
    }: {
      data: [number, Float32Array<ArrayBuffer>[] | null, number?];
    }) => {
      if (gap || captured === length) return;
      if (!data) {
        if ((actual ?? 0) > start) gap = 'Clock discontinuity ' + position + ' → ' + actual;
        return;
      }
      const skip = Math.max(0, start - position);
      if (skip >= data[0]!.length) return;
      const offset = position + skip - start;
      if (offset !== captured) {
        gap = 'Missing frames ' + captured + ' → ' + offset;
        return;
      }
      captured = Math.min(length, offset + data[0]!.length - skip);
      for (let i = 0; i < 4; i++) {
        output[i >> 1]!.copyToChannel(data[i]!.subarray(skip), i & 1, offset);
      }
    };
    const drop = sim.eventBus.subscribe((e) => {
      engine.handleSimEvent(e);
      if (e.type === 'shift') events.push([e.type, e.tick, time(), e.previousGear, e.currentGear]);
      else events.push([e.type, state.tick, time()]);
    });
    const music = mix['track'];
    const update = () =>
      engine.update(state, false, undefined, renderer.view.mode, renderer.view.rear);
    update();
    const pause = () => new Promise<void>((resolve) => setTimeout(resolve, 3));
    let voices = -1;
    let tried = false;
    const check = () => {
      if (voices === source.voices) return;
      voices = source.voices;
      events.push(['source', state.tick, time(), voices]);
    };
    const until = async (s: number) => {
      while (time() < s) {
        await pause();
        if (!state.tick) update();
        if (retry && !tried && time() >= 1.25) {
          tried = true;
          events.push(['retry', state.tick, time()]);
          engine.retryVehicle();
        }
        check();
      }
    };
    try {
      await until(idle);
      if (!music.loop || music.paused || !music.src.endsWith('/audio/after-hours.ogg'))
        throw Error('Missing programme');
      const from = music.currentTime;
      while (state.tick < end) {
        if (gap) throw Error(gap);
        await until(idle + state.tick / 120);
        const frame = step();
        if (view === 'passage') {
          const station = clock.loc.index;
          const next = station < 1936 ? 'hood' : station < 1995 ? 'cockpit' : 'chase';
          if (renderer.view.mode !== next) {
            await renderer.view.select(next);
            events.push(['view', state.tick, time(), station, next]);
          }
        }
        update();
        check();
        marks.push([
          state.tick,
          time(),
          clock.loc.index,
          clock.loc.s,
          state.speedKmh,
          state.gear,
          state.engineRpm,
          state.engineLoad,
          frame.throttle,
          frame.brake,
          state.tireCue,
          state.maxGripUtilization,
          state.weightTransfer.longG,
          state.weightTransfer.latG,
          state.groundedWheels,
          terrain.wall,
          terrain.side,
          terrain.valley,
          terrain.trees,
          ...patches.edge,
          ...patches.stripe,
          state.dominantSurface,
        ]);
      }
      await until(length / rate + 0.08);
      if (gap) throw Error(gap);
      if (captured !== length || music.currentTime <= from)
        throw Error('Incomplete take ' + captured + '/' + length);
      return {
        key,
        rate,
        channels: ctx.destination.channelCount,
        length,
        idle,
        view,
        events,
        marks,
        backend: renderer['renderer'].backendName,
        car: spec.mountain.id,
        radio: [from, music.currentTime],
        tyre: mix['effects']!.hasTyre,
        output: pcm(output[0]!),
        road: pcm(output[1]!),
      };
    } finally {
      drop();
      tap.port.close();
      tap.disconnect();
    }
  } finally {
    engine.dispose();
    URL.revokeObjectURL(url);
  }
}

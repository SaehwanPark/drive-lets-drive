import { ProceduralAudioEngine } from '../../../src/audio/audio-engine';
import { DEFAULT_MIX } from '../../../src/shared/audio-mix';
import { parseTrack } from '../../../src/shared/circuit/track';
import { ensure, until } from '../load/check';
import { pcm } from '../motor/trace';
import { score } from './score';
import type { Route } from './route';

// Observe the live HTML media transport without substituting a decoded loop.
// Buffer just the stereo master and the energy of each isolated bus.
const observer = `
class Record extends AudioWorkletProcessor {
 process(inputs){
  if(!inputs[0]?.length)return true;
  const levels=[currentFrame];
  for(const bus of inputs){
   for(let ch=0;ch<2;ch++){
     const values=bus[ch]||bus[0];
     let total=0;
     if(values)for(const x of values)total+=x*x;
     levels.push(total);
   }
  }
  this.port.postMessage([levels,inputs[0]]);
  return true;
 }
}
registerProcessor('mix-check',Record)`;

export async function take(data: Route) {
  const course = parseTrack(await (await fetch('/circuits/gp.json')).json(), 'gp');
  const keys = score(data);
  const audio = new ProceduralAudioEngine(
    undefined,
    'contest',
    undefined,
    undefined,
    course,
    'ff_compact',
  );
  const Context = window.AudioContext,
    ctx = new Context({ sampleRate: 48000 });
  const url = URL.createObjectURL(new Blob([observer], { type: 'text/javascript' }));
  try {
    await ctx.audioWorklet.addModule(url);
    const record = new AudioWorkletNode(ctx, 'mix-check', {
      numberOfInputs: 5,
      numberOfOutputs: 1,
    });
    record.connect(ctx.destination);
    try {
      Object.defineProperty(window, 'AudioContext', {
        configurable: true,
        writable: true,
        value: function () {
          return ctx;
        },
      });
      audio.unlock();
    } finally {
      window.AudioContext = Context;
    }
    const mix = audio['mixer']!,
      effects = mix['effects']!;
    const media = mix['track'],
      output = mix['ceiling'];
    output.disconnect();
    [output, mix['road'], mix['traffic'], mix['radio'], mix['drive']].forEach((n, i) =>
      n.connect(record, 0, i),
    );
    await Promise.all([
      effects.ready,
      mix.cues.panel.ready,
      mix['engine'].installation!.source.prepare(),
    ]);
    ensure(mix.cues.panel.loaded && effects['audience'], 'original effects');
    await until(() => ctx.state === 'running' && media.readyState >= 3 && !media.paused, 'music');
    ensure(media.src.endsWith('/audio/last-apex.ogg') && media.loop, 'contest programme');
    audio.update(keys[0]!.v, false);
    const seek = new Promise<void>((resolve) =>
      media.addEventListener('seeked', () => resolve(), { once: true }),
    );
    media.currentTime = media.duration - 1.11;
    await seek;
    const start = ctx.currentTime,
      origin = Math.round(start * 48000);
    const meters: number[][] = [],
      marks: [string, number, number][] = [],
      events: number[] = [];
    const stereo = new AudioBuffer({
      numberOfChannels: 2,
      sampleRate: 48000,
      length: Math.floor(keys.length * 400),
    });
    record.port.onmessage = ({ data: [levels, samples] }) => {
      const i = levels[0] - origin;
      if (i < 0 || i >= stereo.length) return;
      levels[0] = i;
      meters.push(levels);
      stereo.copyToChannel(samples[0], 0, i);
      stereo.copyToChannel(samples[1] ?? samples[0], 1, i);
    };
    let previous = media.currentTime,
      index = 0,
      paused = false;
    const mark = (s: string) => marks.push([s, ctx.currentTime - start, media.currentTime]);
    mark('start');
    while (index < keys.length) {
      if (ctx.currentTime - start < index / 120) {
        await new Promise((resolve) => setTimeout(resolve, 4));
        continue;
      }
      if (media.currentTime + 0.5 < previous) mark('loop');
      previous = media.currentTime;
      if (index === 398 || index === 630) {
        const on = index === 630;
        audio.setMix({ ...DEFAULT_MIX, radio: on ? DEFAULT_MIX.radio : 0 });
        mark(on ? 'music' : 'off');
      }
      if (index === 543 || index === 589) {
        paused = index === 543;
        audio.setPaused(paused);
        mark(paused ? 'pause' : 'resume');
      }
      if (index === 720 || index === 757) {
        audio.setMuted(index === 720);
        mark(index === 720 ? 'mute' : 'restore');
      }
      const p = keys[index]!;
      for (const event of p.events) {
        if (event.type === 'collision') events.push(ctx.currentTime - start);
        audio.handleSimEvent(event);
      }
      audio.update(p.v, paused);
      index++;
    }
    await until(() => meters.length > 0 && meters.at(-1)![0]! >= stereo.length - 128, 'capture');
    mark('finish');
    return { meters, marks, events, master: pcm(stereo) };
  } finally {
    URL.revokeObjectURL(url);
    audio.dispose();
    if (ctx.state !== 'closed') await ctx.close();
  }
}

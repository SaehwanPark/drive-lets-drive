import type { ProceduralAudioEngine } from '../../../src/audio';
import { observer } from './listen';

// Observe the production audio clock and both of the simultaneous 78G
// taps. No interval drives the simulation here. Each block is numbered by
// the Worklet, so discontinuities remain visible even when copying a frame.
type Block = [number, Float32Array[] | null, number?];
type Mixer = NonNullable<ProceduralAudioEngine['mixer']>;
export async function monitor(mixer: Mixer, master: number) {
  const ctx = mixer.ctx;
  if (ctx.sampleRate !== 48000 || ctx.destination.channelCount !== 2) throw Error('Audio format');
  const url = URL.createObjectURL(new Blob([observer], { type: 'text/javascript' }));
  try {
    await ctx.audioWorklet.addModule(url);
  } finally {
    URL.revokeObjectURL(url);
  }
  const node = new AudioWorkletNode(ctx, 'view-of-pass', {
    numberOfInputs: 2,
    numberOfOutputs: 1,
    outputChannelCount: [2],
  });
  const dry = ctx.createGain();
  dry.gain.value = master;
  const buses = [mixer['drive'], mixer['road'], mixer['traffic'], mixer['guidance']];
  const blocks: Block[] = [];
  let enabled = false;
  let connected = false;
  node.port.onmessage = (e: MessageEvent<Block>) => {
    if (enabled) blocks.push(e.data);
  };
  function span() {
    let start = -1,
      end = -1;
    const gaps: string[] = [];
    const parts: { offset: number; count: number; first: number; end: number }[] = [];
    for (const [offset, [at, data, actual]] of blocks.entries()) {
      if (!data) {
        gaps.push(at + ' → ' + actual);
        continue;
      }
      if (start < 0) start = at;
      if (end > 0 && end !== at) gaps.push(end + ' / ' + at);
      end = at + data[0]!.length;
      // A repeated or missing audio timestamp invalidates the join.
      // Keep each intact region independently with its original time.
      const last = parts.at(-1);
      if (last && last.end === at && last.offset + last.count === offset) {
        last.end = end;
        last.count++;
      } else parts.push({ offset, count: 1, first: at, end });
    }
    return {
      start,
      end,
      gaps,
      parts,
      rate: ctx.sampleRate,
      channels: ctx.destination.channelCount,
      master: dry.gain.value,
    };
  }
  function part(pair: 0 | 1, offset: number, count: number) {
    const chosen = blocks.slice(offset, offset + count);
    const pcm = new Float32Array(chosen.length * 2048 * 2);
    let i = 0;
    for (const [, data] of chosen) {
      if (!data || data.length !== 4 || data.some((channel) => channel.length !== 2048))
        throw Error('Missing block');
      for (let t = 0; t < 2048; t++) {
        pcm[i++] = data[2 * pair]![t]!;
        pcm[i++] = data[2 * pair + 1]![t]!;
      }
    }
    return encode(new Uint8Array(pcm.buffer));
  }
  return {
    span,
    part,
    dry,
    get size() {
      return blocks.length;
    },
    get connected() {
      return connected;
    },
    capture(on: boolean) {
      // Prepare the module before driving, but leave both production
      // paths alone until the comparison without a recorder has ended.
      if (on && !connected) {
        for (const bus of buses) bus.connect(dry);
        mixer['ceiling'].connect(node, 0, 0);
        dry.connect(node, 0, 1);
        node.connect(ctx.destination);
        connected = true;
      }
      enabled = on;
    },
    disconnect() {
      enabled = false;
      if (connected) {
        for (const bus of buses) bus.disconnect(dry);
        mixer['ceiling'].disconnect(node);
        connected = false;
      }
      dry.disconnect();
      node.disconnect();
      node.port.close();
    },
  };
}
export function encode(bytes: Uint8Array) {
  let binary = '';
  for (let i = 0; i < bytes.length; i += 16384)
    binary += String.fromCharCode(...bytes.subarray(i, i + 16384));
  return btoa(binary);
}

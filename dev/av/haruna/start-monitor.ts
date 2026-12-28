import { observer } from './listen';
import { encode } from './monitor';

// The starter is played by the session's own HTML media element before the
// driving mixer unlocks. Only observe this element. The radio, microphone
// and the user's system output are outside this diagnostic.
export async function startMonitor() {
  const ctx = new AudioContext({ sampleRate: 48000 });
  await ctx.resume();
  if (ctx.sampleRate !== 48000 || ctx.destination.channelCount !== 2)
    throw Error('Unexpected starter format');
  const url = URL.createObjectURL(new Blob([observer], { type: 'text/javascript' }));
  try {
    await ctx.audioWorklet.addModule(url);
  } finally {
    URL.revokeObjectURL(url);
  }
  const meter = new AudioWorkletNode(ctx, 'view-of-pass', {
    numberOfInputs: 2,
    numberOfOutputs: 1,
    outputChannelCount: [2],
  });
  const frames: Float32Array[] = [];
  const gaps: number[] = [];
  let start = -1;
  let end = -1;
  let input: MediaElementAudioSourceNode | undefined;
  meter.port.onmessage = ({ data: [at, channels] }) => {
    if (!channels || (end >= 0 && at !== end)) gaps.push(at);
    if (!channels) return;
    if (start < 0) start = at;
    for (const channel of [0, 1]) frames.push(channels[channel]);
    end = at + channels[0].length;
  };
  const original = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () {
    if (!this.src.endsWith('/av/ignition/r32.ogg')) return original.call(this);
    HTMLMediaElement.prototype.play = original;
    // Attach before calling play(). A MediaStream track delivered by a
    // later addtrack event would miss the solenoid and cranking under load.
    input = ctx.createMediaElementSource(this);
    input.connect(ctx.destination);
    input.connect(meter, 0, 0);
    input.connect(meter, 0, 1);
    meter.connect(ctx.destination);
    return original.call(this);
  };
  return async () => {
    HTMLMediaElement.prototype.play = original;
    input?.disconnect();
    meter.disconnect();
    meter.port.close();
    await ctx.close();
    let i = 0;
    const bytes = new Float32Array(frames.length * 2048);
    for (let j = 0; j < frames.length; j += 2) {
      for (let k = 0; k < 2048; k++) {
        bytes[i++] = frames[j]![k]!;
        bytes[i++] = frames[j + 1]![k]!;
      }
    }
    return {
      start,
      end,
      gaps,
      channels: 2,
      rate: ctx.sampleRate,
      data: encode(new Uint8Array(bytes.buffer)),
    };
  };
}

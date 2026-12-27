import { FinishSound } from '../../../src/audio/finish-sound';
import type { Feedback } from '../../../src/shared/circuit/finish';
import { pcm } from '../motor/trace';

// Short relay, friction and a return spring. The number of clicks, weight and pan encode the result.
function relay(ctx: OfflineAudioContext, kind: Feedback, t: number) {
  const data = ctx.createBuffer(2, 0.46 * ctx.sampleRate, ctx.sampleRate);
  let seed = 4856;
  for (let ear = 0; ear < 2; ear++) {
    const out = data.getChannelData(ear);
    const bright = kind === 'award' || kind === 'win',
      hard = kind === 'loss' || kind === 'fault';
    const spacing = kind === 'tie' ? 0.094 : hard ? 0.063 : 0.033;
    const count = kind === 'win' ? 3 : kind === 'pass' || kind === 'loss' ? 1 : 2;
    for (let i = 0; i < count; i++) {
      let low = 0,
        air = 0;
      const shift = Math.floor((i * spacing + 0.003 * ear) * ctx.sampleRate);
      for (let j = 0; j < data.length - shift; j++) {
        const s = j / ctx.sampleRate;
        seed = (Math.imul(seed, 22695477) + 1) >>> 0;
        const n = seed / 2147483648 - 1;
        air += (n - air) * 0.52;
        low += (air - low) * 0.074;
        const k = kind === 'pass' ? (ear ? 0.68 + 2 * s : 1 - 2 * s) : 1;
        const snap = 0.28 * Math.exp(-190 * s) * (air - low);
        const rub = low * Math.exp(-(kind === 'pass' ? 21 : 69) * s);
        const ring =
          0.13 *
          Math.sin((hard ? 695 : bright ? 8383 : 3622) * s) *
          Math.exp(-(kind === 'award' ? 21 : 65) * s);
        out[shift + j]! += k * Math.min(1, 3500 * s) * (snap + rub + ring);
      }
    }
  }
  const src = ctx.createBufferSource();
  src.buffer = data;
  src.connect(ctx.destination);
  src.start(t);
}
const cues: [Feedback, number][] = [
  ['pass', 0.02],
  ['win', 0.47],
  ['award', 0.52],
  ['tie', 1.51],
  ['fault', 1.95],
  ['finish', 2.42],
  ['loss', 2.94],
];
export async function renderCue(which: 'relay' | 'flag' | 'cancel') {
  const ctx = new OfflineAudioContext(2, 48000 * (which === 'cancel' ? 0.45 : 3.4), 48000);
  if (which === 'relay') {
    for (const [kind, t] of cues) relay(ctx, kind, kind === 'award' ? t + 0.173 : t);
  } else {
    const sound = new FinishSound(ctx, ctx.destination);
    if (which === 'cancel') {
      sound.play('win', 1);
      sound.play('award', 1);
      sound.clear();
    } else for (const [kind, t] of cues) sound.play(kind, 1, t);
  }
  const buf = await ctx.startRendering();
  if (which === 'cancel') {
    if (buf.getChannelData(0).some(Boolean) || buf.getChannelData(1).some(Boolean))
      throw Error('restart leaked');
    return '';
  }
  return pcm(buf);
}

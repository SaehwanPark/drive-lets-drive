import type { StreetSound, WindowReturn } from '../../../src/audio/streets';
// Study a block as a single diffuse volume. Preserve the same switch, pass and dry tracks.
export function room(ctx: BaseAudioContext, sound: StreetSound) {
  const ir = ctx.createBuffer(2, Math.floor(0.44 * ctx.sampleRate), ctx.sampleRate);
  let seed = 6341;
  for (let k = 0; k < 2; k++) {
    const data = ir.getChannelData(k);
    for (let i = 0; i < data.length; i++) {
      seed = (Math.imul(seed, 1664525) + 1013904223) | 0;
      const age = i / ctx.sampleRate - 0.036;
      if (age >= 0) data[i] = (seed / 2147483648) * Math.exp(-age * 12) * 0.034;
    }
  }
  function send(track: WindowReturn) {
    const node = ctx.createConvolver();
    node.normalize = false;
    node.buffer = ir;
    const tone = ctx.createBiquadFilter();
    tone.type = 'lowpass';
    tone.frequency.value = 3190;
    const gain = ctx.createGain();
    gain.gain.value = 0;
    track.inlet.connect(tone).connect(node).connect(gain).connect(track.wet);
    return gain.gain;
  }
  // Disable the individual facade sends in this study only.
  const a = send(sound.engine),
    b = send(sound.traffic);
  sound.engine.update = () => {};
  sound.traffic.update = () => {};
  return (t: number) => {
    const levels = sound.position.level;
    const enclosure = Math.hypot(levels[0]!, levels[1]!);
    a.setTargetAtTime(enclosure * 0.23, t, 0.091);
    b.setTargetAtTime(enclosure * 0.37, t, 0.091);
  };
}

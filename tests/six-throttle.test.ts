import { expect, it } from 'vitest';
import { MagneticPaddle } from '../src/audio/motor/magnetic-paddle';
import { SixThrottle } from '../src/audio/motor/six-throttle';

it('retains three pulses per revolution at both ends of the variable intake', () => {
  const rate = 48000;
  for (const rpm of [4000, 8500]) {
    const voice = new SixThrottle(rate);
    let peak = 0,
      x = 0,
      y = 0,
      power = 0,
      coast = 0;
    for (let i = 0; i < rate; i++) {
      const cut = i >= 36000 && i < 38304;
      voice.sample(rpm, cut ? 0 : 1);
      const sample = voice.exhaust + voice.engine;
      peak = Math.max(peak, Math.abs(sample));
      if (i >= 12000 && i < 36000) {
        const phase = (2 * Math.PI * rpm * i) / (20 * rate);
        x += sample * Math.cos(phase);
        y += sample * Math.sin(phase);
        power += sample * sample;
      } else if (cut) coast += sample * sample;
    }
    expect(peak).toBeLessThan(0.9);
    expect(Math.hypot(x, y) / 12000).toBeGreaterThan(0.175);
    expect(coast / 2304).toBeGreaterThan(0.001);
    expect(coast / 2304).toBeLessThan((power / 24000) * 0.69);
  }
});

it('snaps only the selected side in the cockpit, once through duplicate frames', () => {
  const fired: number[] = [];
  const output = {} as AudioNode;
  const rate = 48000;
  let disconnected = 0;
  const ctx = {
    sampleRate: rate,
    createBuffer: (channels: number, size: number) => {
      const pcm = Array.from({ length: channels }, () => new Float32Array(size));
      return { getChannelData: (i: number) => pcm[i]! };
    },
    createBufferSource: () => ({
      buffer: null as AudioBuffer | null,
      connect(destination: AudioNode) {
        expect(destination).toBe(output);
      },
      start() {
        const power = (i: number) =>
          this.buffer!.getChannelData(i).reduce((sum, p) => sum + p * p, 0);
        expect(power(0)).toBeGreaterThan(0.01);
        fired.push(Math.sign(power(1) - power(0)));
      },
      stop() {},
      disconnect() {
        disconnected++;
      },
    }),
  } as unknown as BaseAudioContext;
  const paddle = new MagneticPaddle(ctx, output);
  const tick = (simTimeSec: number, gear: number, cabin = true) =>
    paddle.update({ simTimeSec, gear }, cabin, simTimeSec);
  tick(0, 1);
  tick(0.2, 2, false);
  tick(0.24, 2);
  tick(0.33, 3);
  tick(0.33, 3);
  tick(0.43, 3);
  tick(0.57, 2);
  tick(0.65, 4);
  tick(0.66, 0);
  tick(0.8, 1);
  tick(2, 2);
  tick(0, 1);
  tick(0.14, 2);
  paddle.dispose();
  expect(fired).toEqual([1, -1, 1]);
  expect(disconnected).toBe(3);
});

import { afterEach, expect, it, vi } from 'vitest';
import { Ignition, prepareIgnition } from '../src/audio/ignition';
import { DEFAULT_MIX as mix } from '../src/shared/audio-mix';

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

function media() {
  const files: string[] = [];
  const played = vi.fn(async () => {});
  const pause = vi.fn();
  class Clip {
    private path = '';
    get src() {
      return this.path;
    }
    set src(path: string) {
      files.push(path);
      this.path = path;
    }
    removeAttribute(name: string) {
      if (name === 'src') this.path = '';
    }
    play = played;
    pause = pause;
    load() {}
  }
  vi.useFakeTimers();
  vi.stubGlobal('window', globalThis);
  vi.stubGlobal('document', { baseURI: 'https://example.test/drive/' });
  vi.stubGlobal('Audio', Clip);
  return { files, played, pause };
}

it('plays the preloaded element once, skips on input, and ignores old callbacks', () => {
  const { files, played, pause } = media();
  const ignition = new Ignition();
  const done = vi.fn();
  const clip = prepareIgnition('r32', { muted: false, mix })!;
  vi.advanceTimersByTime(1200);
  expect(played).not.toHaveBeenCalled();
  const skip = ignition.play('r32', mix, done, clip);
  expect(files).toEqual(['https://example.test/drive/av/ignition/r32.ogg']);
  expect(played).toHaveBeenCalledOnce();
  expect(clip.volume).toBeCloseTo(0.507);
  const lateError = clip.onerror as () => void;
  clip.onplaying!.call(clip, new Event('playing'));
  vi.advanceTimersByTime(451);
  expect(done).not.toHaveBeenCalled();
  skip();
  expect(done).toHaveBeenCalledExactlyOnceWith(false);
  expect(pause).toHaveBeenCalledOnce();
  expect(clip.src).toBe('');
  const next = vi.fn();
  ignition.play('r32', mix, next);
  skip();
  lateError();
  expect(next).not.toHaveBeenCalled();
  vi.advanceTimersByTime(451);
  expect(next).toHaveBeenCalledExactlyOnceWith(true);
});

it('neither primes muted starts nor reuses the wrong source, and stops on a zero drive fader', () => {
  const { files, pause } = media();
  expect(prepareIgnition('r32', { muted: true, mix })).toBeUndefined();
  const silent = { ...mix, drive: 0 };
  expect(prepareIgnition('r32', { muted: false, mix: silent })).toBeUndefined();
  expect(files).toHaveLength(0);
  const clip = prepareIgnition('r32', { muted: false, mix })!;
  clip.src = 'https://example.test/drive/stale.ogg';
  const ignition = new Ignition();
  ignition.play('r32', mix, undefined, clip);
  expect(files.at(-1)).toBe(files[0]);
  ignition.balance(silent);
  vi.advanceTimersByTime(1000);
  expect(pause).toHaveBeenCalledOnce();
});

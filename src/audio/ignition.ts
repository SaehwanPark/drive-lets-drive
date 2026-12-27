import type { CarId } from '../shared/fleet';
import type { AudioMix } from '../shared/audio-mix';

// Never queue a late start behind a slow download, an old car or a blocked
// browser gesture. The normal drive engine and first input are independent.
export class Ignition {
  private current?: HTMLAudioElement;
  private finish?: (failed: boolean) => void;
  private timer?: number;

  stop(failed = false) {
    const clip = this.current;
    if (!clip) return;
    delete this.current;
    window.clearTimeout(this.timer);
    clip.onplaying = clip.onended = clip.onerror = null;
    clip.pause();
    clip.removeAttribute('src');
    clip.load();
    const done = this.finish;
    delete this.finish;
    done?.(failed);
  }
  balance(mix: Readonly<AudioMix>) {
    if (!this.current) return;
    if (!mix.master || !mix.drive) this.stop();
    else this.current.volume = mix.master * mix.drive;
  }
  play(id: CarId, mix: Readonly<AudioMix>, done: (failed: boolean) => void = () => undefined) {
    this.stop();
    const clip = new Audio();
    const stop = () => {
      if (clip === this.current) this.stop();
    };
    this.current = clip;
    this.finish = done;
    clip.onplaying = () => {
      if (clip === this.current) window.clearTimeout(this.timer);
    };
    const fail = () => {
      if (clip === this.current) this.stop(true);
    };
    clip.onended = stop;
    clip.onerror = fail;
    this.timer = window.setTimeout(fail, 450);
    clip.src = new URL('av/ignition/' + id + '.ogg', document.baseURI).href;
    this.balance(mix);
    if (this.current === clip) void clip.play().catch(fail);
    return stop;
  }
}

// Menu previews are explicit and share the saved mute and drive fader.
// They do not start the radio or need a live simulation.
export function audition({ muted, mix }: { muted: boolean; mix: Readonly<AudioMix> }) {
  if (muted || !mix.drive || !mix.master) return undefined;
  const preview = new Ignition();
  return (id: CarId, done: (failed: boolean) => void) => preview.play(id, mix, done);
}

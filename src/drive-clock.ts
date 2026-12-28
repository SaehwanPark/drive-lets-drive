// Keep the controls and the sound fed while the reflection views are
// being submitted. A timer and a display request can describe the same
// instant. Only one owns each interval, even when both fire together.
export class DriveClock {
  private timer: number | undefined;
  private last = 0;
  private pending = false;

  constructor(
    private readonly stepSec: number,
    private readonly enabled: () => boolean,
    private readonly move: (dt: number, sampledUntil: number) => void,
  ) {}

  private sample(now: number) {
    const elapsed = now - this.last;
    // Reading the adapter consumes a pending shift. Wait for a whole
    // physics step before sampling it. Keep the fixed loop's 50 ms cap.
    if (elapsed < this.stepSec * 1000) return;
    const span = Math.min(50, elapsed);
    // Drain a short synchronous submission over the following callbacks.
    // Don't accumulate arbitrary wall time across long interruptions.
    this.last = Math.max(this.last + span, now - 100);
    this.move(span / 1000, this.last);
  }

  private readonly pulse = () => {
    if (this.timer === undefined) return;
    if (!this.enabled()) return this.stop();
    this.sample(performance.now());
  };

  service(previous: number, now: number) {
    if (!this.enabled()) {
      this.stop();
      return false;
    }
    if (this.timer === undefined) {
      this.last = previous;
      this.timer = window.setInterval(this.pulse, this.stepSec * 1000);
    }
    this.sample(now);
    return true;
  }

  stop() {
    if (this.timer !== undefined) window.clearInterval(this.timer);
    this.timer = undefined;
  }

  get waiting() {
    return this.pending;
  }

  private readonly release = () => {
    this.pending = false;
  };

  submitted(work: Promise<void> | undefined) {
    if (!work) return;
    this.pending = true;
    // No rendering or timers start from a late completion after disposal.
    void work.then(this.release, this.release);
  }
}

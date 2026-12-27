import { PanelImpact } from './panel-impact';
import type { VehicleSnapshot } from '../shared/types';
import { clamp01, yawFromQuat } from '../shared/math';
import type { TurnManeuver } from '../shared/phase2-types';
import type { SimEvent } from '../shared/types';

export const CUE_VOICES = 5;
export type Target = Readonly<{ x: number; z: number; section: string }>;

// A rough attack that settles into a single falling pitch, centred between
// the directional gate cues. No stereo panning or shared tone automation.
function speedPenaltyBuffer(ctx: BaseAudioContext) {
  const rate = ctx.sampleRate;
  const buffer = ctx.createBuffer(1, Math.round(rate * 0.14), rate);
  const samples = buffer.getChannelData(0);
  const tau = 2 * Math.PI;
  for (let i = 0; i < samples.length; i++) {
    const t = i / rate;
    const phase = tau * (780 * t + 28 * (1 - Math.exp(-38 * t)));
    const rasp = 1.35 * Math.sin(tau * 187 * t) * Math.exp(-34 * t);
    const edge = Math.min(1, t / 0.003, (0.14 - t) / 0.018);
    samples[i] = 0.24 * edge * Math.exp(-18 * t) * Math.sin(phase + rasp);
  }
  return buffer;
}

/** A dedicated channel prevents a collision or a string of relay clicks from
 * cutting off a direction cue. Envelopes run on the audio clock. */
class Tone {
  private readonly hz;
  private readonly volume;

  constructor(ctx: BaseAudioContext, destination: AudioNode, shape: OscillatorType) {
    const source = ctx.createOscillator();
    source.type = shape;
    this.hz = source.frequency;
    const gain = ctx.createGain();
    this.volume = gain.gain;
    this.volume.value = 0;
    source.connect(gain).connect(destination);
    source.start();
  }
  cut(t: number) {
    this.hz.cancelScheduledValues(t);
    this.volume.cancelScheduledValues(t);
    this.volume.setTargetAtTime(0, t, 0.002);
  }
  note(t: number, hz: number, level: number, length: number, end = hz) {
    this.hz.setValueAtTime(hz, t);
    this.hz.exponentialRampToValueAtTime(end, t + length);
    this.volume.setValueAtTime(0, t);
    this.volume.linearRampToValueAtTime(level, t + 0.006);
    this.volume.exponentialRampToValueAtTime(0.0001, t + length);
    this.volume.setValueAtTime(0, t + length + 0.001);
  }
}

export class Cues {
  readonly panel;
  private readonly nav;
  private readonly pan;
  private readonly fare;
  private readonly impact;
  private readonly relay;
  private penaltyBuffer?: AudioBuffer;
  private penalty: AudioBufferSourceNode | undefined;
  private blink = false;
  private nextImpact = 0;
  private nextClick = 0;
  quietUntil = 0;

  constructor(
    ctx: BaseAudioContext,
    private readonly guidance: AudioNode,
    road: AudioNode,
    circuit = false,
  ) {
    const panner = ctx.createStereoPanner();
    panner.connect(guidance);
    this.pan = panner.pan;
    this.panel = new PanelImpact(ctx, road);
    this.impact = new Tone(ctx, road, 'triangle');
    if (!circuit) {
      this.nav = new Tone(ctx, panner, 'sine');
      this.fare = new Tone(ctx, guidance, 'triangle');
      this.relay = new Tone(ctx, road, 'sine');
    }
  }

  private turn(maneuver: TurnManeuver, now: number) {
    if (!this.nav) return;
    this.nav.cut(now);
    const t = now + 0.01;
    const left = maneuver === 'left';
    const right = maneuver === 'right';
    this.pan.setTargetAtTime(left ? -0.76 : right ? 0.76 : 0, now, 0.005);
    if (left || right) {
      // Falling left and rising right are also distinct on a mono speaker.
      this.nav.note(t, left ? 880 : 587, 0.45, 0.155);
      this.nav.note(t + 0.16, left ? 587 : 880, 0.48, 0.31);
    } else if (maneuver === 'arrive') {
      this.nav.note(t, 988, 0.32, 0.15);
      this.nav.note(t + 0.16, 1319, 0.36, 0.44);
    } else if (maneuver === 'uturn') {
      this.nav.note(t, 784, 0.35, 0.14);
      this.nav.note(t + 0.15, 523, 0.35, 0.14);
      this.nav.note(t + 0.3, 784, 0.35, 0.24);
    } else this.nav.note(t, 740, 0.34, 0.28);
    this.quietUntil = now + 0.52;
  }

  speedPenalty() {
    const ctx = this.guidance.context;
    const source = ctx.createBufferSource();
    source.buffer = this.penaltyBuffer ??= speedPenaltyBuffer(ctx);
    source.connect(this.guidance);
    source.start();
    this.penalty = source;
  }

  clearSpeedPenalty() {
    this.penalty?.stop();
    this.penalty = undefined;
  }

  // The next mark changes only on an accepted gate. In particular the
  // first slalom instruction must wait for a successful controlled stop.
  exercise(v: Readonly<VehicleSnapshot>, from: Target, to: Target, now: number) {
    if (!this.nav || !this.fare) return;
    this.nav.cut(now);
    this.fare.cut(now);
    const yaw = yawFromQuat(v.rotation);
    const lateral = (to.x - v.position.x) * Math.cos(yaw) - (to.z - v.position.z) * Math.sin(yaw);
    const pan = Math.min(0.72, Math.max(-0.72, lateral / 7.8));
    const stop = to.section === 'brake' || to.section === 'platform';
    this.pan.setTargetAtTime(stop ? 0 : pan, now, 0.006);
    const t = now + 0.009;
    if (stop) {
      this.nav.note(t, 619, 0.205, 0.17, 343);
      this.fare.note(t + 0.105, 302, 0.104, 0.14, 226);
    } else if (from.section === 'brake') {
      this.fare.note(t, 469, 0.125, 0.095, 664);
      this.nav.note(t + 0.074, 863, 0.187, 0.232, 910);
    } else {
      this.fare.note(t, 261, 0.066, 0.063, 122);
      this.nav.note(t, pan < 0 ? 701 : 793, 0.14, 0.134, pan < 0 ? 583 : 929);
    }
    this.quietUntil = now + (stop || from.section === 'brake' ? 0.234 : 0.128);
    return pan;
  }
  hazard(active: boolean, time: number, now: number) {
    if (!this.relay) return;
    const on = active && Math.floor(time * 4.8) % 2 === 0;
    if (active && on !== this.blink && now >= this.nextClick) {
      this.relay.cut(now);
      this.relay.note(now + 0.008, on ? 1244 : 820, 0.118, 0.039, 390);
    }
    this.blink = on;
  }

  event(e: Readonly<SimEvent>, now: number) {
    const t = now + 0.01;
    switch (e.type) {
      case 'nav_turn_cue':
        this.turn(e.maneuver, now);
        break;
      case 'nav_reroute':
        if (!this.nav || e.reason === 'target_changed' || now < this.quietUntil) return;
        this.nav.cut(now);
        this.pan.setTargetAtTime(0, now, 0.005);
        this.nav.note(t, 392, 0.24, 0.2, 659);
        break;
      case 'curb_stop':
        if (!this.fare || e.phase !== 'waiting') return;
        this.fare.cut(now);
        this.fare.note(t, 980, 0.14, 0.05, 450);
        this.fare.note(t + 0.068, 157, 0.54, 0.24, 47);
        this.fare.note(t + 0.32, e.purpose === 'pickup' ? 784 : 523, 0.21, 0.26);
        this.quietUntil = now + 0.56;
        break;
      case 'settlement':
        if (!this.fare) return;
        this.fare.cut(now);
        this.fare.note(t, 523, 0.32, 0.15);
        this.fare.note(t + 0.16, 659, 0.34, 0.15);
        this.fare.note(t + 0.32, 784, 0.34, 0.17);
        this.fare.note(t + 0.5, e.report.stars >= 4 ? 1175 : 880, 0.31, 0.58);
        this.quietUntil = now + 0.91;
        break;
      case 'collision':
        if (e.impulseNs < 480 || now < this.nextImpact) return;
        this.panel.strike(e, now);
        this.impact.cut(now);
        this.impact.note(
          t,
          e.targetKind === 'cone' ? 341 : e.targetKind === 'npc' ? 107 : 164,
          0.16 + 0.41 * Math.sqrt(clamp01(e.impulseNs / 12000)),
          e.targetKind === 'npc' ? 0.23 : 0.18,
          e.targetKind === 'npc' ? 42 : 53,
        );
        this.nextImpact = now + 0.11;
        break;
      case 'pothole_hit':
        this.impact.cut(now);
        this.impact.note(t, 119, 0.32 + e.severity * 0.11, 0.15, 45);
        this.nextImpact = now + 0.09;
        break;
      case 'near_miss':
        if (!this.relay) return;
        this.relay.cut(now);
        this.relay.note(t, 724, 0.14, 0.31, 220);
        this.nextClick = now + 0.22;
        break;
      case 'shift': {
        if (now < this.nextClick || (!this.relay && now < this.nextImpact)) return;
        const voice = this.relay ?? this.impact;
        voice.cut(now);
        voice.note(t, e.currentGear > e.previousGear ? 146 : 218, 0.19, 0.121, 72);
        this.nextClick = now + 0.087;
      }
    }
  }

  silence(now: number) {
    this.clearSpeedPenalty();
    this.panel.silence(now);
    this.nav?.cut(now);
    this.fare?.cut(now);
    this.impact.cut(now);
    this.relay?.cut(now);
    this.quietUntil = this.nextImpact = this.nextClick = 0;
    this.blink = false;
  }
}

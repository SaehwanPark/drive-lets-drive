import type { Feedback } from '../shared/circuit/finish';
import type { Alongside } from '../shared/circuit/race';
import { AlongsideSound } from './alongside-sound';
import { FinishSound } from './finish-sound';
import { Ignition } from './ignition';
import type { CarId } from '../shared/fleet';
import type { Track } from '../shared/circuit/track';
import { hasCut } from '../shared/haruna-section';
import { ValleyReturns } from './valley-returns';
import { PitReturns } from './gp-pits';
import { PassSound } from './pass/sound';
import type { DriveView } from '../shared/drive-view';
import { Induction } from './induction';
import { CircuitEffects, CIRCUIT_EFFECT_VOICES } from './circuit-effects';
import type { Legend } from '../shared/circuit/legends';
import { DEFAULT_MIX, type AudioMix } from '../shared/audio-mix';
import { clamp01 } from '../shared/math';
import type { NpcRenderBuffer } from '../shared/phase2-types';
import type { SimEvent, VehicleSnapshot, MountainSpec, VehicleId } from '../shared/types';
import { CUE_VOICES, Cues, type Target } from './cues';
import { DRIVE_VOICES, DriveSound, rollingBrake, rollingDrive } from './drive-sound';
import { motorSpec } from './motor/spec';
import { StreetSound } from './streets';
import type { CitySpace } from './city-acoustics';
import { TRAFFIC_VOICES, TrafficSound } from './traffic-sound';

const circuitVoices = DRIVE_VOICES + (TRAFFIC_VOICES - 1) + 2;
export const VOICE_LIMIT =
  Math.max(DRIVE_VOICES + TRAFFIC_VOICES + CUE_VOICES, circuitVoices + CIRCUIT_EFFECT_VOICES) + 1;

function bus(ctx: AudioContext, dest: AudioNode) {
  const node = ctx.createGain();
  node.gain.value = 0;
  node.connect(dest);
  return node;
}

type Scene = 'city' | 'circuit' | 'contest';

class Mixer {
  readonly ctx = new AudioContext();
  private readonly ceiling = this.ctx.createDynamicsCompressor();
  private readonly master = bus(this.ctx, this.ceiling);
  private readonly drive = bus(this.ctx, this.master);
  private readonly road = bus(this.ctx, this.master);
  private readonly traffic = bus(this.ctx, this.master);
  private readonly guidance = bus(this.ctx, this.master);
  private readonly radio = bus(this.ctx, this.master);
  readonly induction = new Induction(this.ctx, this.drive);
  private readonly engine: DriveSound;
  private readonly street: TrafficSound;
  private readonly avenue?: StreetSound;
  private readonly pass?: PassSound;
  private readonly pit?: PitReturns;
  private readonly valley?: ValleyReturns;
  private readonly ringBraking: boolean;
  readonly cues: Cues;
  readonly finish?: FinishSound;
  readonly spotter?: AlongsideSound;
  private effects?: CircuitEffects;
  private readonly track = new Audio();
  private requested = false;
  private ducked = false;
  private live = false;

  constructor(
    private readonly model?: Legend,
    private readonly scene: Scene = 'city',
    spec?: MountainSpec,
    entries?: Readonly<NpcRenderBuffer>,
    private readonly course?: Track,
    street?: VehicleId,
    training = false,
  ) {
    const circuit = this.scene !== 'city';
    this.ringBraking =
      circuit && (course?.id === 'gp' || course?.id === 'north' || course?.id === 'south');
    if (circuit) this.finish = new FinishSound(this.ctx, this.ceiling);
    if (this.scene === 'contest') this.spotter = new AlongsideSound(this.guidance);
    if (circuit && course && hasCut(course))
      this.pass = new PassSound(
        this.ctx,
        this.induction.input,
        this.traffic,
        course,
        entries?.capacity ?? 0,
      );
    if (circuit && course?.id === 'gp')
      this.pit = new PitReturns(this.ctx, course, this.induction.input, this.traffic);
    if (circuit && (course?.id === 'north' || course?.id === 'south'))
      this.valley = new ValleyReturns(this.ctx, course, this.induction.input, this.drive);
    if (!circuit && street)
      this.avenue = new StreetSound(this.ctx, this.induction.input, this.traffic);
    this.street = new TrafficSound(
      this.ctx,
      this.pass?.traffic.input ??
        this.pit?.rivals.input ??
        this.avenue?.traffic.inlet ??
        this.traffic,
      circuit,
      entries,
      model === 'idr' || model === 'one' || model === 'evo'
        ? model
        : motorSpec(model, spec, street),
      this.avenue?.noise,
    );
    this.cues = new Cues(this.ctx, this.guidance, this.road, circuit);
    this.engine = new DriveSound(
      this.ctx,
      this.pass?.engine.input ??
        this.pit?.driver.input ??
        this.avenue?.engine.inlet ??
        this.induction.input,
      this.road,
      model,
      spec,
      street,
      circuit ? course : undefined,
      training,
    );
    this.ceiling.threshold.value = -2;
    this.ceiling.knee.value = 1;
    this.ceiling.ratio.value = 18;
    this.ceiling.attack.value = 0.001;
    this.ceiling.release.value = 0.12;
    this.ceiling.connect(this.ctx.destination);
    this.track.loop = true;
    this.track.preload = 'none';
    this.ctx.createMediaElementSource(this.track).connect(this.radio);
  }

  get musicFailed() {
    return !!this.track.error;
  }
  get needsGesture() {
    return this.requested && this.track.paused && !this.track.error;
  }

  apply(mix: Readonly<AudioMix>, live: boolean, retry = false) {
    const now = this.ctx.currentTime;
    if (!live || !mix.guidance) this.spotter?.clear();
    if (!mix.guidance) this.cues.clearSpeedPenalty();
    this.master.gain.setTargetAtTime(live ? mix.master : 0, now, 0.016);
    if (this.scene !== 'city' && live)
      this.effects ??= new CircuitEffects(
        this.ctx,
        this.road,
        this.pass?.traffic.input ?? this.traffic,
        this.course,
      );
    if (!live && this.live) {
      this.cues.silence(now);
      this.engine.silence(now);
      this.ducked = false;
      this.effects?.silence(now);
      this.pit?.silence(now);
      this.valley?.silence(now);
      this.avenue?.silence(now);
    }
    this.live = live;
    this.road.gain.setTargetAtTime(mix.drive, now, 0.021);
    this.guidance.gain.setTargetAtTime(mix.guidance, now, 0.021);
    this.balance(mix, now, 0.025);
    if (!live || mix.radio === 0 || this.track.error) {
      if (this.requested) this.track.pause();
      this.requested = false;
    } else if (!this.requested || (retry && this.track.paused)) {
      this.requested = true;
      if (!this.track.src) {
        const source = this.scene === 'contest' ? 'audio/last-apex.ogg' : 'audio/after-hours.ogg';
        this.track.src = new URL(source, document.baseURI).href;
      }
      // An embed may deny autoplay. The next gesture can retry without
      // blocking effects, dispatch or the frame loop.
      void this.track.play().catch(() => {});
    }
  }

  private balance(mix: Readonly<AudioMix>, now: number, slew: number) {
    this.drive.gain.setTargetAtTime(
      mix.drive * (this.ducked ? 0.48 : 1),
      now,
      mix.drive === 0 ? 0.016 : slew,
    );
    this.traffic.gain.setTargetAtTime(
      mix.traffic * (this.ducked ? 0.41 : 1),
      now,
      mix.traffic === 0 ? 0.016 : slew,
    );
    this.radio.gain.setTargetAtTime(
      mix.radio * (this.ducked ? 0.29 : 1),
      now,
      mix.radio === 0 ? 0.016 : slew,
    );
  }

  update(
    v: Readonly<VehicleSnapshot>,
    mix: Readonly<AudioMix>,
    cars?: Readonly<NpcRenderBuffer>,
    view?: DriveView,
    back = false,
    space?: CitySpace,
  ) {
    if (!this.live || this.ctx.state !== 'running') return;
    const now = this.ctx.currentTime;
    this.pass?.update(v, now, view ?? 'chase', back, cars);
    // The record prototype can fill the pack before the first downshift.
    // Keep straight braking continuous as mechanical force takes over.
    // Angular slip, lock and spin still have priority.
    const recovering =
      (this.model === 'idr' || this.model === 'one') && (v.track?.electric?.regenKW ?? 0) > 0;
    const service = this.model === 'evo' && (v.track?.electric?.serviceN ?? 0) > 0;
    const softRub =
      ((this.ringBraking || recovering || service) && rollingBrake(v)) ||
      (this.ringBraking && this.course?.id === 'gp' && rollingDrive(v));
    this.engine.update(v, now, this.effects?.hasTyre, view, back, this.pass, softRub);
    const bend = this.pass?.rolling ?? 0;
    const warning = !softRub && v.tireCue !== 'quiet' && (v.tireCue !== 'scrub' || bend < 0.5);
    const duck =
      (mix.guidance > 0 && now < this.cues.quietUntil) ||
      (mix.drive > 0 && (this.engine.contact.priority || (warning && v.maxGripUtilization > 0.81)));
    if (duck !== this.ducked) {
      this.ducked = duck;
      this.balance(mix, now, duck ? 0.016 : 0.24);
    }
    this.induction.update(this.model ?? v.mountain?.id ?? v.presetId);
    this.pit?.update(v, now, view ?? 'chase', back);
    this.valley?.update(v, now, view ?? 'chase', back);
    this.avenue?.update(v, now, space, cars, back, view === 'cockpit');
    this.street.update(v, now, cars, view, back, this.pass?.weights);
    this.effects?.update(v, now, cars, this.pass?.weights, back, bend, softRub);
    this.cues.hazard(v.hazardLightsOn, v.simTimeSec, now);
  }

  event(e: Readonly<SimEvent>) {
    const now = this.ctx.currentTime;
    if (
      e.type === 'shift' &&
      this.effects?.shift(
        e.currentGear > e.previousGear,
        now,
        this.pass?.amount,
        this.pass?.terrain.view === 'cockpit',
      )
    )
      return;
    if (e.type === 'collision') this.engine.contact.strike(e, now);
    this.cues.event(e, now);
  }

  get voices() {
    const sounds =
      this.scene !== 'city'
        ? circuitVoices + (this.effects?.voices ?? 0)
        : DRIVE_VOICES + TRAFFIC_VOICES + CUE_VOICES;
    const source = this.engine.installation?.source;
    return (
      sounds +
      this.street.extraVoices +
      (source ? source.voices - 4 : this.engine.electric ? this.engine.electric.voices - 4 : 0) +
      Number(this.requested && !this.track.error)
    );
  }

  retryVehicle() {
    this.induction.retry();
    void this.engine.installation?.source.prepare();
    this.street.retry();
  }
  dispose() {
    this.engine.bendRoad?.dispose();
    this.engine.installation?.dispose();
    this.engine.electric?.dispose();
    this.street.dispose();
    this.cues.panel.dispose();
    this.pass?.dispose();
    this.pit?.dispose();
    this.valley?.dispose();
    this.avenue?.dispose();
    this.induction.dispose();
    this.effects?.dispose();
    this.track.pause();
    this.track.removeAttribute('src');
    this.track.load();
    void this.ctx.close();
  }
}

export class ProceduralAudioEngine {
  static city(id: VehicleId) {
    return new ProceduralAudioEngine(undefined, 'city', undefined, undefined, undefined, id);
  }
  private mixer?: Mixer;
  private readonly ignition = new Ignition();
  launch(id: CarId, prepared?: HTMLAudioElement) {
    if (this.live && this.mix.drive) this.ignition.play(id, this.mix, undefined, prepared);
  }
  skipLaunch() {
    this.ignition.stop();
  }
  feedback(kind: Feedback) {
    const mixer = this.mixer;
    // The driver bus is already paused on a completed result.
    if (!this.muted && mixer?.ctx.state === 'running' && this.mix.master && this.mix.guidance)
      mixer.finish?.play(kind, this.mix.master * this.mix.guidance);
  }
  clearFeedback() {
    this.mixer?.finish?.clear();
    this.mixer?.spotter?.clear();
  }
  alongside(side: Alongside) {
    const mixer = this.mixer;
    if (!side) mixer?.spotter?.clear();
    else if (this.live && this.mix.guidance && mixer?.ctx.state === 'running')
      mixer.spotter?.play(side);
  }
  private paused = false;
  private muted = false;
  private readonly mix = { ...DEFAULT_MIX };

  constructor(
    private readonly model?: Legend,
    private readonly scene: Scene = 'city',
    private readonly spec?: MountainSpec,
    private readonly entries?: Readonly<NpcRenderBuffer>,
    private readonly course?: Track,
    private readonly street?: VehicleId,
    private readonly training = false,
  ) {}
  unlock() {
    const existing = this.mixer;
    const mixer = (this.mixer ??= new Mixer(
      this.model,
      this.scene,
      this.spec,
      this.entries,
      this.course,
      this.street,
      this.training,
    ));
    if (mixer.ctx.state === 'suspended') void mixer.ctx.resume().catch(() => {});
    if (!existing || (mixer.needsGesture && navigator.userActivation.isActive))
      mixer.apply(this.mix, this.live, true);
  }

  // Polling a controller does not deliver a key or pointer gesture. Try once
  // on entry, then let the HUD offer a real click if Chrome suspended audio.
  startForController() {
    if (!this.live) return true;
    if (!this.mixer) this.unlock();
    return this.mixer?.ctx.state !== 'suspended';
  }

  private get live() {
    return !this.muted && !this.paused && this.mix.master > 0;
  }

  isMuted() {
    return this.muted;
  }

  setMuted(muted: boolean) {
    this.muted = muted;
    if (muted) {
      this.skipLaunch();
      this.clearFeedback();
    }
    this.mixer?.apply(this.mix, this.live);
  }

  setMix(mix: Readonly<AudioMix>) {
    this.mix.master = clamp01(mix.master);
    this.mix.drive = clamp01(mix.drive);
    this.mix.traffic = clamp01(mix.traffic);
    this.mix.guidance = clamp01(mix.guidance);
    this.mix.radio = clamp01(mix.radio);
    this.ignition.balance(this.mix);
    this.mixer?.finish?.volume(this.muted ? 0 : this.mix.master * this.mix.guidance);
    this.mixer?.apply(this.mix, this.live);
  }

  get musicFailed() {
    return this.mixer?.musicFailed ?? false;
  }

  getActiveVoiceCount() {
    return this.mixer && this.live ? this.mixer.voices : 0;
  }

  setPaused(paused: boolean) {
    if (paused === this.paused) return;
    this.paused = paused;
    if (paused) this.skipLaunch();
    this.mixer?.apply(this.mix, this.live);
  }

  update(
    snapshot: Readonly<VehicleSnapshot>,
    paused: boolean,
    cars?: Readonly<NpcRenderBuffer>,
    view?: DriveView,
    back = false,
    space?: CitySpace,
  ) {
    this.setPaused(paused);
    this.mixer?.update(snapshot, this.mix, cars, view, back, space);
  }

  retryVehicle() {
    this.mixer?.retryVehicle();
  }

  exercise(v: Readonly<VehicleSnapshot>, from: Target, to: Target) {
    const mixer = this.mixer;
    if (mixer && this.live && mixer.ctx.state === 'running')
      mixer.cues.exercise(v, from, to, mixer.ctx.currentTime);
  }
  speedPenalty() {
    const mixer = this.mixer;
    if (this.live && this.mix.guidance && mixer?.ctx.state === 'running') mixer.cues.speedPenalty();
  }
  resetExercise() {
    const mixer = this.mixer;
    if (mixer) mixer.cues.silence(mixer.ctx.currentTime);
  }
  handleSimEvent(event: Readonly<SimEvent>) {
    const mixer = this.mixer;
    if (mixer && this.live && mixer.ctx.state === 'running') mixer.event(event);
  }

  dispose() {
    this.skipLaunch();
    this.mixer?.dispose();
    delete this.mixer;
  }
}

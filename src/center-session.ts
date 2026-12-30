import { hideDrift, showDrift } from './hud/drift-notice';
import { firstFrameDrawn, showLoading } from './loading';
import { FinishSequence, type Verdict } from './shared/circuit/finish';
import type { Alongside } from './shared/circuit/race';
import { carId } from './shared/fleet';
import { changeView, restoreView, lookBack } from './drive-camera';
import { DriveClock } from './drive-clock';
import { dismissView } from './hud/view-notice';
import { viewStore } from './view-store';
import type { ChasePreferences, ViewCommand } from './shared/drive-view';
import { ProceduralAudioEngine } from './audio';
import type { CitySpace } from './audio/city-acoustics';
import type { Gate } from './data/skills-course';
import type { HeadlessSimulation } from './core';
import { InputAdapter, type InputAdapterCallbacks } from './input/input-adapter';
import type { RendererController, CityRenderInput } from './renderer';
import type { DriverSettings } from './shared/driver-settings';
import type { RawInputFrame } from './shared/types';

import type { DriveTrophy } from './drive-trophy';

export interface SessionHooks {
  initialHood?: boolean;
  preparedIgnition?: HTMLAudioElement | undefined;
  onViewChange?(): void;
  challenge?: DriveTrophy;
  sim: HeadlessSimulation;
  renderer: RendererController;
  driveWhileReflecting?: (() => boolean) | undefined;
  step(input: Readonly<RawInputFrame>): void;
  blocked(): boolean;
  place?(): number;
  verdict?(): Verdict | undefined;
  canPause?(): boolean;
  keepBrakeOnPause?: boolean;
  /** Optional once-per-frame work after stepping, including results that need an immediate redraw. */
  settle?(): boolean;
  draw(paused: boolean): void;
  restart(): void;
  menu?(event: KeyboardEvent): boolean;
  controls?: InputAdapterCallbacks;
  city?(): CityRenderInput;
  space?: CitySpace;
  exercise?: { readonly gate: Gate } | undefined;
  competitionVolume?: number | undefined;
  competitors?: CityRenderInput['npcs'] | undefined;
}

export function runCenter(settings: DriverSettings, hooks: SessionHooks) {
  const { sim, renderer } = hooks;
  const finish = new FinishSequence();
  restoreView(renderer, settings.language, hooks.initialHood);
  const scene =
    hooks.competitionVolume !== undefined ? 'contest' : sim.layout.circuit ? 'circuit' : 'city';
  const audio = new ProceduralAudioEngine(
    sim.getPreset().track?.model,
    scene,
    sim.getPreset().mountain,
    hooks.competitors,
    sim.layout.circuit,
    sim.getPreset().id,
    !!sim.layout.training,
  );
  function setMusicVolume(radio: number) {
    audio.setMix({ ...settings.mix, radio });
  }
  audio.setMuted(settings.muted);
  setMusicVolume(hooks.competitionVolume ?? settings.mix.radio);
  sim.eventBus.subscribe((event) => audio.handleSimEvent(event));
  const raw: RawInputFrame = {
    throttle: 0,
    brake: 0,
    steer: 0,
    handbrake: 0,
    mouseSteerNorm: 0,
    freelookYaw: 0,
    freelookPitch: 0,
    isDigitalSteer: true,
    gearShiftRequest: 0,
    assists: settings.assists,
  };
  let paused = false,
    last = performance.now(),
    lastView = last,
    lastHUD = -Infinity;
  function toggleMute() {
    audio.setMuted(!audio.isMuted());
  }
  function camera(command: ViewCommand) {
    if (paused || hooks.blocked() || renderer.spectator) return;
    if (command !== 'meter') audio.skipLaunch();
    changeView(renderer, settings.language, command);
    if (command === 'cycle') hooks.onViewChange?.();
  }
  const input = new InputAdapter(renderer.getDomElement(), {
    deferUntilReady: true,
    onRear: (held) => {
      if (held) audio.skipLaunch();
      lookBack(renderer, settings.language, held && !paused && !hooks.blocked());
    },
    onView: camera,
    onToggleAudioMute: toggleMute,
    ...hooks.controls,
    onReset: restart,
    onPauseToggle: toggle,
    canQuietPause: () => !paused && !hooks.blocked() && hooks.canPause?.() !== false,
    onQuietChange: (quiet) => {
      if (quiet) hideDrift();
      drive?.stop();
      lastView = last = performance.now();
      audio.setPaused(quiet);
    },
    onPointerLockLost: () => {
      if (!paused) toggle();
    },
    onMenuKey: (e) => {
      if (hooks.menu?.(e)) return true;
      if (!paused && !hooks.blocked()) return false;
      if (!e.repeat) {
        if (e.code === 'KeyR') restart();
        else if (e.code === 'Escape' || e.code === 'KeyP') toggle();
      }
      return true;
    },
    onUserGesture: () => audio.unlock(),
  });
  function toggle() {
    if (input.quiet || hooks.blocked() || (!paused && hooks.canPause?.() === false)) return;
    renderer.launch.skip();
    audio.clearFeedback();
    paused = !paused;
    dismissView();
    audio.setPaused(paused);
    input.suspend(hooks.keepBrakeOnPause && document.hasFocus());
    if (!paused) {
      audio.unlock();
      input.requestPointerLockIfNeeded();
    }
    drive?.stop();
    lastView = last = performance.now();
    hooks.draw(paused);
  }
  function restart() {
    audio.skipLaunch();
    audio.clearFeedback();
    finish.restart();
    input.suspend();
    hooks.restart();
    if (hooks.exercise) audio.resetExercise();
    audio.retryVehicle();
    renderer.resetVisuals(sim.getSnapshot());
    if (paused) audio.setPaused(false);
    paused = false;
    drive?.stop();
    lastView = last = performance.now();
    hooks.draw(false);
  }
  input.setScheme(settings.scheme);
  input.setDrift(settings);
  input.setControlResponse(settings.keyboard, settings.mouse, settings.freelook);
  const assist = sim.getPreset().assist;
  input.setSteeringAssist(assist);
  renderer.setGraphics(settings.graphics);
  renderer.resetVisuals(sim.getSnapshot());
  if (!hooks.blocked()) {
    renderer.beginLaunch(sim.getSnapshot());
    if (sim.getSnapshot().speedKmh < 0.5)
      audio.launch(carId(sim.getPreset()), hooks.preparedIgnition);
  }
  const count = sim.getConeCount(),
    positions = new Float32Array(count * 3),
    rotations = new Float32Array(count * 4);
  const tick = () => {
    if (hooks.blocked()) return;
    input.advanceTick(raw, sim.getSnapshot());
    if (renderer.launch.onInput(raw)) audio.skipLaunch();
    const before = hooks.exercise?.gate;
    hooks.step(raw);
    const next = hooks.exercise?.gate;
    if (before && next && before !== next) audio.exercise(sim.getSnapshot(), before, next);
  };
  showLoading('frame');
  let firstFrame = true,
    disposed = false;
  function ready() {
    if (disposed) return;
    input.attachAfterLoading();
    lastView = last = performance.now();
    request = requestAnimationFrame(frame);
  }
  let stopped = false,
    request = 0;
  function advance(dt: number) {
    input.readInto(raw, dt);
    if (renderer.launch.onInput(raw)) audio.skipLaunch();
    return sim.loop.advance(dt, tick);
  }
  function sound(still: boolean, city?: CityRenderInput) {
    audio.update(
      sim.getSnapshot(),
      still,
      hooks.competitors ?? city?.npcs,
      renderer.view.mode,
      renderer.view.rear,
      hooks.space,
    );
  }
  const reflecting = hooks.driveWhileReflecting;
  const drive = reflecting
    ? new DriveClock(
        sim.loop.stepSec,
        () => !input.quiet && !paused && !document.hidden && !hooks.blocked() && reflecting(),
        (dt, until) => {
          last = until;
          advance(dt);
          sound(hooks.blocked());
        },
      )
    : undefined;
  function frame(now: number) {
    if (input.quiet) {
      request = requestAnimationFrame(frame);
      return;
    }
    const t0 = performance.now();
    const live = !firstFrame && drive?.service(last, t0);
    if (live && drive?.waiting) {
      request = requestAnimationFrame(frame);
      return;
    }
    const elapsed = live ? t0 - lastView : now - last;
    const dt = Math.max(0, Math.min(0.05, elapsed / 1000));
    lastView = live ? t0 : now;
    let alpha: number;
    if (live) alpha = sim.loop.getAlpha();
    else {
      last = now;
      alpha = firstFrame || paused || hooks.blocked() ? 1 : advance(dt);
    }
    if (!firstFrame) hooks.challenge?.capture();
    const refresh = !firstFrame && !paused && (!stopped || !hooks.blocked()) && hooks.settle?.();
    const still = paused || hooks.blocked();
    const verdict = paused ? undefined : hooks.verdict?.();
    const feedback = paused
      ? undefined
      : finish.read(
          verdict,
          hooks.place?.() ?? 0,
          now / 1000,
          hooks.challenge?.status === 'first',
          hooks.challenge?.run?.completed ?? 0,
        );
    if (feedback) audio.feedback(feedback);
    const changed = renderer.verdict !== verdict;
    if (changed && verdict) dismissView();
    renderer.verdict = verdict;
    if (still && !stopped) input.suspend(paused && hooks.keepBrakeOnPause);
    if (renderer.spectator && renderer.view.rear) lookBack(renderer, settings.language, false);
    const snap = sim.getSnapshot();
    if (!stopped || !still || changed) {
      const physicsMs = performance.now() - t0;
      sim.syncConePoses(positions, rotations);
      const city = hooks.city?.();
      renderer.renderFrame(
        snap,
        alpha,
        dt,
        dt * 1000,
        physicsMs,
        positions,
        rotations,
        count,
        city,
      );
      const submitted = live || firstFrame ? renderer.afterSubmission() : undefined;
      if (live) drive?.submitted(submitted);
      else sound(still, city);
      if (still || refresh || changed || feedback || now - lastHUD >= 50) {
        if (still) hideDrift();
        else showDrift(input.drift, settings.language === 'en', input.steerBeforeDrift, raw.steer);
        lastHUD = now;
        hooks.draw(paused);
      }
      if (firstFrame) {
        firstFrame = false;
        stopped = still;
        firstFrameDrawn(submitted, null, ready);
        return;
      }
    }
    stopped = still;
    request = requestAnimationFrame(frame);
  }
  const resize = () => {
    stopped = false;
  };
  window.addEventListener('resize', resize);
  if (hooks.challenge) hooks.challenge.refresh = resize;
  request = requestAnimationFrame(frame);
  function dispose() {
    disposed = true;
    dismissView();
    drive?.stop();
    cancelAnimationFrame(request);
    if (hooks.challenge) {
      hooks.challenge.capture();
      delete hooks.challenge.refresh;
    }
    window.removeEventListener('resize', resize);
    input.suspend();
    hideDrift();
    input.dispose();
    audio.dispose();
    renderer.dispose();
    sim.dispose();
  }
  return {
    chase: {
      get canPreview() {
        return renderer.view.mode === 'chase' && !renderer.spectator;
      },
      resume: () => {
        if (paused) toggle();
      },
      get view() {
        return viewStore.current;
      },
      get temporary() {
        return viewStore.temporary;
      },
      change(patch: ChasePreferences) {
        if (!paused) return;
        viewStore.change(patch);
        renderer.setChase(viewStore.current);
        // Redraw one frozen frame, without advancing the simulation.
        stopped = false;
      },
    },
    restart,
    alongside: (side: Alongside) => audio.alongside(side),
    speedPenalty() {
      audio.speedPenalty();
      lastHUD = -Infinity;
    },
    handoff() {
      audio.feedback('handoff');
      lastHUD = -Infinity; // Draw GO on the frame that transfers control.
    },
    toggleView: () => camera('cycle'),
    toggle,
    resume: () => {
      if (paused) toggle();
    },
    input,
    dispose,
    toggleMute,
    setMusicVolume,
    musicFailed: () => audio.musicFailed,
    isMuted: () => audio.isMuted(),
    gain: () => finish.gain,
    startForController: () => audio.startForController(),
    enableAudio: () => audio.unlock(),
  };
}

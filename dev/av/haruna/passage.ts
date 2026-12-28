import { HeadlessSimulation } from '../../../src/core';
import { CircuitDriver } from '../../../src/core/competition/driver';
import { RendererController } from '../../../src/renderer';
import { ProceduralAudioEngine } from '../../../src/audio';
import { LapClock } from '../../../src/shared/circuit/timing';
import { hasCut } from '../../../src/shared/haruna-section';
import { monitor } from './monitor';

type Tap = Awaited<ReturnType<typeof monitor>>;
type Row = (string | number | boolean | null)[];
type View = 'midday' | 'late_night';

// Attach to a fresh browser context before pressing Drive. The standard
// input adapter polls this virtual controller on its own control clock.
// Do not step, seek, reset or modify a live car, clock or scene.
export function passage(stage: View, recordAt = 1878) {
  const current: { sim?: HeadlessSimulation; engine?: ProceduralAudioEngine; clock?: LapClock } =
    {};
  let pilot: CircuitDriver | undefined;
  let renderer: RendererController | undefined;
  let tap: Tap | undefined;
  let controls = false;
  let last = -1;
  let recording = false;
  let problem = '';
  let lastZone = -1;
  const shots: Row[] = [];
  const notes: Row[] = [];
  const marks: Row[] = [];
  const views: Row[] = [];
  const inputs: Row[] = [];
  let sampled = -1;
  const startTime = performance.now();
  const audioTime = () => current.engine?.['mixer']?.ctx.currentTime ?? -1;
  const note = (event: string, ...items: Row) =>
    notes.push([
      event,
      current.sim?.getSnapshot().tick ?? 0,
      current.clock?.loc.index ?? 10,
      audioTime(),
      ...items,
    ]);
  const axis = {
    connected: true,
    axes: [0, 0, 0, 0],
    buttons: Array.from({ length: 17 }, () => ({ pressed: false, touched: false, value: 0 })),
  };
  function pad() {
    const live = current.sim?.getSnapshot();
    if (!controls || !live || !current.sim || !pilot || !current.clock) {
      axis.axes[0] = axis.buttons[6]!.value = axis.buttons[7]!.value = 0;
    } else if (last !== live.tick) {
      sampled = performance.now() / 1000;
      last = live.tick;
      const c = pilot.drive(
        [{ state: live, spec: current.sim.getPreset(), loc: current.clock.loc }],
        0,
      );
      axis.axes[0] = -Math.sign(c.steer) * (0.12 + 0.88 * Math.abs(c.steer));
      axis.buttons[6]!.value = c.brake;
      axis.buttons[7]!.value = c.throttle;
    }
    return [axis];
  }
  if (navigator.getGamepads().some((p) => p?.connected)) throw Error('Use an isolated browser');
  Object.defineProperty(navigator, 'getGamepads', { configurable: true, value: pad });
  const load = HeadlessSimulation.prototype.loadPreset;
  HeadlessSimulation.prototype.loadPreset = function (...args) {
    load.apply(this, args);
    const track = this.layout.circuit;
    if (!track || !hasCut(track) || this.getPreset().mountain?.id !== 'r32') return;
    if (current.sim && current.sim !== this) throw Error('One driver only');
    current.sim = this;
    pilot = new CircuitDriver(track, this.getSeed(), 1, undefined, this.getPreset());
    note(
      'car',
      this.getSeed(),
      this.getDrivingMode(),
      track.id,
      track.direction,
      this.getPoseRevision(),
    );
    current.sim.eventBus.subscribe((e) => {
      if (!recording) return;
      if (e.type === 'shift') note('shift', e.tick, e.previousGear, e.currentGear);
      else note(e.type);
    });
  };
  // Observe the values accepted by the real input adapter. Keep its
  // sample time distinct from the application of each fixed step and
  // from a later update of the mixer. Never advance a clock here.
  const step = HeadlessSimulation.prototype.step;
  HeadlessSimulation.prototype.step = function (input, dt) {
    step.call(this, input, dt);
    if (!recording || this !== current.sim) return;
    const v = this.getSnapshot();
    inputs.push([
      v.tick,
      sampled,
      performance.now() / 1000,
      audioTime(),
      !!tap?.connected,
      input.throttle,
      input.brake,
      input.steer,
      v.steeringAngleRad,
      v.gear,
      v.engineRpm,
      v.speedKmh,
      v.engineLoad,
    ]);
  };
  const tick = LapClock.prototype.tick;
  LapClock.prototype.tick = function (v) {
    tick.call(this, v);
    if (current.sim?.getSnapshot() !== v) return;
    current.clock = this;
    if (this.loc.index >= 1878 && !recording && lastZone < 1878) {
      recording = true;
      note('begin', v.totalCollisions, this.fault);
    }
    if (recording && this.loc.index >= recordAt && lastZone < recordAt) {
      tap?.capture(true);
      note('tap', !!tap?.connected, performance.now() / 1000);
    }
    if (recording && this.loc.index >= 2077) {
      note('end', v.totalCollisions, this.fault);
      recording = false;
      tap?.capture(false);
      controls = false;
    }
    lastZone = this.loc.index;
  };
  const create = RendererController.create;
  RendererController.create = async function (...args) {
    const result = await create.apply(this, args);
    if (args[1].circuit && hasCut(args[1].circuit)) {
      renderer = result;
      note(
        'road',
        result['renderer'].backendName,
        result['road']?.index ?? -1,
        result['media'].current?.id ?? 'pending',
      );
    }
    return result;
  };
  // Mixer updates can fall between pictures. Record the state actually
  // given to each camera separately, without waiting for the GPU.
  const draw = RendererController.prototype.renderFrame;
  RendererController.prototype.renderFrame = function (...args) {
    const active = recording && this === renderer && current.clock;
    const start = active ? audioTime() : -1;
    const result = draw.apply(this, args);
    if (active) {
      const v = args[0];
      views.push([
        v.tick,
        active.loc.index,
        this['road']?.index ?? -1,
        this.view.mode,
        start,
        audioTime(),
        v.speedKmh,
        v.gear,
        v.steeringAngleRad,
        v.engineRpm,
        v.brakingLightsOn,
        !!tap?.connected,
      ]);
    }
    return result;
  };
  const unlock = ProceduralAudioEngine.prototype.unlock;
  ProceduralAudioEngine.prototype.unlock = function () {
    unlock.call(this);
    if (!current.sim || current.engine || this['course'] !== current.sim.layout.circuit) return;
    current.engine = this;
    const mix = this['mixer']!;
    note('gesture', mix.ctx.state, mix.ctx.sampleRate, mix.ctx.destination.channelCount);
    void monitor(mix, this['mix'].master).then(
      (x) => {
        tap = x;
      },
      (e) => {
        problem = String(e);
      },
    );
  };
  const update = ProceduralAudioEngine.prototype.update;
  ProceduralAudioEngine.prototype.update = function (...args) {
    update.apply(this, args);
    if (
      !current.sim ||
      !renderer ||
      args[0] !== current.sim.getSnapshot() ||
      !recording ||
      !current.clock
    )
      return;
    const v = args[0],
      mix = this['mixer'],
      pass = mix?.['pass'];
    const t = audioTime(),
      road = current.clock.loc;
    const cam = renderer['cameraRig'].camera;
    marks.push([
      v.tick,
      t,
      road.index,
      road.s,
      renderer['road']?.index ?? -1,
      renderer.view.mode,
      v.speedKmh,
      v.engineRpm,
      v.gear,
      v.engineLoad,
      v.brakingLightsOn,
      v.tireCue,
      v.groundedWheels,
      v.totalCollisions,
      v.dominantSurface,
      current.clock.fault,
      current.sim.getPoseRevision(),
      pass?.amount ?? -1,
      pass?.terrain.side ?? 0,
      pass?.terrain.wall ?? -1,
      pass?.terrain.trees ?? -1,
      mix?.['track'].currentTime ?? -1,
      v.position.x,
      v.position.y,
      v.position.z,
      cam.position.x,
      cam.position.y,
      cam.position.z,
      cam.fov,
      road.lateral,
      v.weightTransfer.longG,
      v.weightTransfer.latG,
      performance.now() / 1000,
      !!tap?.connected,
      ...Array.from(mix?.['engine'].bendRoad?.patches.edge ?? []),
      v.steeringAngleRad,
      mix?.['engine'].installation?.source['controls'].rpm ?? -1,
      mix?.['engine'].installation?.source['controls'].load ?? -1,
      mix?.ctx.state ?? '',
    ]);
  };
  function read() {
    const v = current.sim?.getSnapshot(),
      mix = current.engine?.['mixer'],
      road = current.clock?.loc ?? renderer?.['road'];
    return {
      stage,
      problem,
      recording,
      controls,
      time: audioTime(),
      tick: v?.tick,
      index: road?.index,
      distance: road?.s,
      gear: v?.gear,
      speed: v?.speedKmh,
      ground: v?.groundedWheels,
      crashes: v?.totalCollisions,
      fault: current.clock?.fault,
      clean: current.clock?.clean?.fault,
      revision: current.sim?.getPoseRevision(),
      car: renderer?.['media'].current?.id,
      view: renderer?.view.mode,
      backend: renderer?.['renderer'].backendName,
      actual: renderer?.circuitTime,
      audio: mix?.ctx.state,
      voices: mix?.['engine'].installation?.source.voices,
      track: mix?.['track'].currentSrc.split('/').at(-1),
      tap: !!tap,
      connected: !!tap?.connected,
      blocks: tap?.size,
      paused: !!document.querySelector('.mp-stop'),
    };
  }
  return {
    read,
    start() {
      const state = read();
      if (
        !tap ||
        state.actual !== stage ||
        state.backend !== 'WebGPU' ||
        state.audio !== 'running' ||
        state.car !== 'r32' ||
        state.index !== 10
      )
        throw Error(JSON.stringify(state));
      // The real LapClock receives its first tick with W. The initial
      // throttle comes from the keyboard until that first update.
      controls = true;
      note('armed', state.view ?? '', state.car);
    },
    release() {
      controls = false;
      note('release');
    },
    flag(name: string) {
      const s = read();
      shots.push([
        name,
        s.tick ?? 0,
        s.index ?? 0,
        s.time,
        s.view ?? '',
        s.speed ?? 0,
        s.gear ?? 0,
        s.ground ?? 0,
        s.revision ?? 0,
      ]);
      return s.index;
    },
    summary() {
      return {
        state: read(),
        shots,
        notes,
        marks,
        inputs,
        views,
        span: tap?.span(),
        stage,
        startTime,
      };
    },
    part(channel: 0 | 1, offset: number, count: number) {
      return tap!.part(channel, offset, count);
    },
    disconnect() {
      controls = false;
      tap?.disconnect();
      Reflect.deleteProperty(navigator, 'getGamepads');
      HeadlessSimulation.prototype.loadPreset = load;
      HeadlessSimulation.prototype.step = step;
      LapClock.prototype.tick = tick;
      RendererController.create = create;
      RendererController.prototype.renderFrame = draw;
      ProceduralAudioEngine.prototype.update = update;
      ProceduralAudioEngine.prototype.unlock = unlock;
    },
  };
}

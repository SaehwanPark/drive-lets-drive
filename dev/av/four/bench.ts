import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import { mountainPreset } from '../../../src/shared/mountain-cars';
import { MotorControls } from '../../../src/audio/motor/controls';
import { motorSpec } from '../../../src/audio/motor/spec';
import { Throttle } from './throttle';
import { CrossoverSix } from './crossover-six';
import { Poppet } from '../../../src/audio/motor/six-intake';
import { Columns } from './six-ducts';
import { Titanium } from '../../../src/audio/motor/titanium';
import { Vanes } from './turbine';
import { PressureRipples } from '../../../src/audio/motor/pressure-ripples';
import { Shells } from './colours';
import { Tracts } from './flat-tract';
import { RearSix } from '../../../src/audio/motor/rear-six';
import { Orders, Reflection } from './flat-study';
import { Plenum } from '../../../src/audio/motor/plenum';
import { Crossover } from './crossover';
import { PortWindow } from './port-window';
import { Primaries } from './primaries';
import { Ports } from './ports';
import { Delay } from './delay';
import { Case } from './case';
import { Boxer } from '../../../src/audio/motor/boxer';
import { Pipes } from './pipes';
import { Chambers } from './chambers';
import { TwinScroll } from '../../../src/audio/motor/twin-scroll';
import { Rigid, Elastic } from './pressure';
import { Leaf } from './leaf';
import { Gates } from '../../../src/audio/motor/gates';
import { Fins } from './fins';
import { Sweep } from './sweep';
import { Series } from './series';

export interface Voice {
  engine: number;
  exhaust: number;
  sample(rpm: number, load: number, charge: number, release: number): void;
}
type Model = new (rate: number) => Voice;
const turbo = process.env.DRIVE_AUDIO_CAR === 'gt2';
const sessions: Record<string, Record<string, Model>> = {
  resonators: {
    mouths: class extends Throttle {
      constructor(rate: number) {
        super(rate, turbo);
      }
    },
    bridge: class extends CrossoverSix {
      constructor(rate: number) {
        super(rate, turbo);
      }
    },
  },
  horns: {
    valves: class extends Poppet {
      constructor(rate: number) {
        super(rate, turbo);
      }
    },
    columns: class extends Columns {
      constructor(rate: number) {
        super(rate, turbo);
      }
    },
  },
  silencers: {
    skin: class extends Titanium {
      constructor(rate: number) {
        super(rate, true);
      }
    },
    vanes: class extends Vanes {
      constructor(rate: number) {
        super(rate, true);
      }
    },
  },
  pressure: {
    events: class extends PressureRipples {
      constructor(rate: number) {
        super(rate, turbo);
      }
    },
    walls: class extends Shells {
      constructor(rate: number) {
        super(rate, turbo);
      }
    },
  },
  headers: {
    ports: class extends RearSix {
      constructor(rate: number) {
        super(rate, turbo);
      }
    },
    tracts: class extends Tracts {
      constructor(rate: number) {
        super(rate, turbo);
      }
    },
  },
  banks: {
    orders: class extends Orders {
      constructor(rate: number) {
        super(rate, turbo);
      }
    },
    reflection: class extends Reflection {
      constructor(rate: number) {
        super(rate, turbo);
      }
    },
  },
  tracts: { plenum: Plenum, ducts: Crossover },
  cam: { window: PortWindow, primaries: Primaries },
  liner: { elastic: Elastic, vent: TwinScroll },
  throat: { leaf: Leaf, cavity: Rigid },
  valves: { gates: Gates, fins: Fins },
  scroll: { chambers: Chambers, sweep: Sweep },
  paths: { delay: Delay, ports: Ports },
  mounts: { case: Case, runner: Boxer },
  plans: { pipes: Pipes, series: Series },
};
const [root, stage] = process.argv.slice(2);
const id = process.env.DRIVE_AUDIO_CAR;
assert(
  root &&
    stage &&
    (id === 'gc8' || id === 'evo6' || id === 'ae86' || id === 'gt2' || id === 'gt3') &&
    sessions[stage],
);
const { trace }: { trace: number[][] } = JSON.parse(
  readFileSync(join(root, 'base', id + '.json'), 'utf8'),
);
assert.equal(trace.length, 960);
for (const [name, Model] of Object.entries(sessions[stage]!)) {
  const dir = join(root, stage, name);
  mkdirSync(dir, { recursive: true });
  for (const held of [false, true]) {
    const model = new Model(48000);
    const control = new MotorControls(
      motorSpec(mountainPreset(id).track?.model, mountainPreset(id).mountain)!,
    );
    const data = new Float32Array(384000 * (held ? 1 : 2)),
      dry = new Float32Array(384000 * 2);
    for (let i = 0; i < 960; i += 2) {
      const row = trace[i + 1]!;
      control.read({
        simTimeSec: (i + 2) / 120,
        engineLoad: held ? (i < 480 || i >= 720 ? 1 : 0) : row[8]!,
        engineRpm: held ? 4000 : row[6]!,
        gear: held ? 2 : row[5]!,
      });
      for (let j = 0; j < 800; j++) {
        model.sample(control.rpm, control.load, control.charge, control.relief);
        const k = i * 400 + j;
        const out = model.exhaust + 0.65 * model.engine;
        if (held) data[k] = out;
        else data[k * 2] = data[k * 2 + 1] = out;
        dry[k * 2] = model.engine;
        dry[k * 2 + 1] = model.exhaust;
      }
    }
    assert(data.every((x) => Math.abs(x) < 1) && dry.every((x) => Math.abs(x) < 1));
    writeFileSync(join(dir, held ? 'fixed.pcm' : id + '.pcm'), data);
    writeFileSync(join(dir, held ? 'separate.pcm' : 'dry.pcm'), dry);
  }
}

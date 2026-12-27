import assert from 'node:assert/strict';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import { mkdirSync, writeFileSync } from 'node:fs';
import { HeadlessSimulation, CitySimulation } from '../../../src/core';
import { SkillsTest } from '../../../src/core/skills-test';
import { CENTER_SEED as seed, skillsLayout } from '../../../src/data/skills-course';
import {
  PHILLY_GRAPH as graph,
  PHILLY_CITY_PACK as cityPack,
  PHILLY_WORLD_LAYOUT as layout,
} from '../../../src/data/philly-city';
import { clamp, yawFromQuat } from '../../../src/shared/math';
import type { VehicleSnapshot } from '../../../src/shared/types';
import type { CityRenderInput } from '../../../src/renderer/renderer-controller';
import { keyThrottle } from '../../../src/input/key-throttle';
import { issued } from '../../browser/licensed';
import { makeInput } from '../../headless/scenarios';
import { skillsCommand } from '../../headless/skills-driver';
const root = process.argv[2]!;
mkdirSync(root, { recursive: true });
const want = (tag: string) => !process.argv[3] || process.argv[3] === tag;
export type Frame = {
  v: Readonly<VehicleSnapshot>;
  street?: CityRenderInput;
  positions?: Float32Array;
  rotations?: Float32Array;
  gate?: number;
};
export type Point = {
  v: Readonly<VehicleSnapshot>;
  gate?: number;
  steer: number;
  gas: number;
  brake: number;
};
function save(name: string, rows: unknown) {
  writeFileSync(
    join(root, name + '.json.gz'),
    gzipSync(
      JSON.stringify(rows, (_, x) =>
        ArrayBuffer.isView(x) ? Array.from(x as unknown as number[]) : x,
      ),
      { level: 9 },
    ),
  );
}
for (const road of ['arch', 'merge', 'bank'] as const)
  if (want(road)) {
    const city = await CitySimulation.create({
      layout,
      roadGraph: graph,
      cityPack,
      seed,
      presetId: 'ff_compact',
      drivingMode: 'Comfort',
      timeOfDay: 'midday',
      autoCycleTime: false,
      autoTroubles: false,
      startingProgression: structuredClone(issued),
    });
    const sim = city.sim,
      v = sim.getSnapshot();
    const frames: Record<string, Frame> = {},
      path: Point[] = [];
    const crashes: string[] = [];
    sim.eventBus.subscribe((e) => {
      if (e.type === 'collision') crashes.push(e.targetId ?? e.targetKind);
    });
    function hold(key: string) {
      if (frames[key]) return;
      frames[key] = structuredClone({
        v,
        street: {
          npcs: city.syncNpcRenderBuffer(),
          curbZone: city.getCurbZoneVisual(),
          troubles: city.traffic.getActiveTroubles(),
          guidePoints: city.navigation.getGuidePoints(),
          nav3dEnabled: true,
        },
      });
      console.log(
        key,
        v.tick,
        v.position.x.toFixed(1),
        v.position.z.toFixed(1),
        v.speedKmh.toFixed(1),
      );
    }
    try {
      if (road === 'bank') {
        for (const [key, x, z, yaw] of [
          ['shore', -794, -279, -2.36],
          ['distant', -748, -846, 0],
        ] as const) {
          sim.teleportToPose(x, z, yaw);
          for (let i = 0; i < 32; i++) sim.step(makeInput());
          hold(key);
        }
      } else {
        const merge = road === 'merge';
        const lane = graph.edges.find((e) => e.id === (merge ? 'i676_ramp_w_0_f' : 'ew_0_3_0_f'))!
          .lanes[0]!;
        const offset = merge ? lane.lengthM - 63 : 31;
        sim.teleportToPose(
          lane.startX + offset * lane.dirX,
          lane.startZ + offset * lane.dirZ,
          lane.yawRad,
        );
        for (let k = 0; k < 32; k++) sim.step(makeInput());
        const input = makeInput(0, 0, 0, 0, false);
        for (let j = 0; j < 2400 && v.position.x < -666; j++) {
          const { x, z } = v.position;
          const along = (lane.endX - x) * lane.dirX + (lane.endZ - z) * lane.dirZ;
          const a = merge ? clamp((11 - along) / 17, 0, 1) : 1;
          const targetX = (lane.endX - lane.dirX * (along - 11)) * (1 - a) + (x + 11) * a;
          const targetZ =
            (lane.endZ - lane.dirZ * (along - 11)) * (1 - a) + (merge ? -413.7 : lane.startZ) * a;
          const delta = Math.atan2(x - targetX, z - targetZ) - yawFromQuat(v.rotation);
          input.steer = clamp(1.91 * Math.atan2(Math.sin(delta), Math.cos(delta)), -1, 1);
          const speed = merge && a < 1 ? 37 : 52;
          input.throttle = clamp((speed - v.speedKmh) * 0.119 + 0.092, 0, 0.82);
          sim.step(input);
          if (j % 6 === 5)
            path.push(
              structuredClone({ v, steer: input.steer, gas: input.throttle, brake: input.brake }),
            );
          if (merge) {
            if (z < -388) hold('ramp');
            if (x > -744) hold('join');
            if (x > -719) hold('east');
            if (x > -687) hold('open');
          } else {
            if (x > -809) hold('entry');
            if (x > -772) hold('under');
            if (x > -721) hold('span');
            if (x > -700) hold('exit');
          }
        }
        console.log(road, v.position, crashes.slice(0, 2));
        assert(v.position.x >= -666 && crashes.length === 0);
      }
      save(road, { frames, path });
    } finally {
      city.dispose();
    }
  }
if (want('yard')) {
  const sim = await HeadlessSimulation.create({
    layout: skillsLayout(),
    seed,
    presetId: 'ff_compact',
    drivingMode: 'Comfort',
  });
  const test = new SkillsTest(sim);
  const v = sim.getSnapshot(),
    positions = new Float32Array(3 * sim.getConeCount()),
    rotations = new Float32Array(4 * sim.getConeCount());
  const frames: Record<string, Frame> = {},
    path: Point[] = [];
  function hold(key: string) {
    if (frames[key]) return;
    sim.syncConePoses(positions, rotations);
    frames[key] = structuredClone({ v, positions, rotations, gate: test.index });
    console.log(key, v.tick, v.position.z, test.index);
  }
  try {
    let pedal = 0;
    for (let j = 0; j < 940 && !test.done && !test.fault && test.index < 5; j++) {
      const { gas, brake, turn } = skillsCommand(test, true);
      const input = makeInput(0, +brake, turn, 0, true);
      for (let n = 0; n < 6; n++) {
        pedal = gas ? keyThrottle(pedal, v, input.steer) : 0;
        input.throttle = pedal;
        test.step(input);
      }
      path.push(structuredClone({ v, steer: turn, brake: +brake, gas: pedal, gate: test.index }));
      if (v.tick >= 42) hold('start');
      if (v.position.z < 211) hold('launch');
      if (v.position.z < 172) hold('box');
      if (test.index === 2) hold('release');
      if (v.position.z < 122) hold('weave');
      if (v.position.z < 90) hold('gate');
    }
    assert(!test.fault && test.index === 5);
    save('yard', { frames, path });
  } finally {
    sim.dispose();
  }
}

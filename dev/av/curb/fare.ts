import { CitySimulation } from '../../../src/core';
import type { CityRenderInput } from '../../../src/renderer/renderer-controller';
import type { VehicleSnapshot } from '../../../src/shared/types';
import {
  PHILLY_GRAPH as graph,
  PHILLY_WORLD_LAYOUT as layout,
  PHILLY_CITY_PACK as cityPack,
} from '../../../src/data/philly-city';
import { keyThrottle } from '../../../src/input/key-throttle';
import { drive, stageApproach } from '../../headless/route-driver';
import { makeInput } from '../../headless/scenarios';
import { issued } from '../../browser/licensed';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import { mkdirSync, writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
export type Still = { v: Readonly<VehicleSnapshot>; street: CityRenderInput; phase: string };
const root = process.argv[2]!;
mkdirSync(root, { recursive: true });
const seed = 20261219;
const save = (n: string, o: unknown) =>
  writeFileSync(
    join(root, n + '.json.gz'),
    gzipSync(
      JSON.stringify(o, (_, x) =>
        ArrayBuffer.isView(x) ? Array.from(x as unknown as number[]) : x,
      ),
      { level: 9 },
    ),
  );
const frames: Record<string, Still> = {};
function hold(city: CitySimulation, key: string) {
  const v = city.getVehicleSnapshot();
  const shot = structuredClone({
    v,
    phase: city.dispatch.getPhase(),
    street: {
      npcs: city.syncNpcRenderBuffer(),
      curbZone: city.getCurbZoneVisual(),
      troubles: city.traffic.getActiveTroubles(),
      guidePoints: city.navigation.getGuidePoints(),
      nav3dEnabled: true,
    },
  });
  frames[key] = shot;
  console.log(
    key,
    v.tick,
    v.position.x.toFixed(1),
    v.position.z.toFixed(1),
    shot.phase,
    shot.street.npcs.count,
  );
}
function open() {
  return CitySimulation.create({
    layout,
    roadGraph: graph,
    cityPack,
    seed,
    presetId: issued.activeVehicleId,
    drivingMode: 'Comfort',
    timeOfDay: 'midday',
    autoCycleTime: false,
    autoTroubles: false,
    startingProgression: structuredClone(issued),
  });
}
if (!process.argv[3] || process.argv[3] === 'fare') {
  const city = await open();
  try {
    const offer = city.spawnCall({ tier: 'standard_vip', autoAccept: false });
    assert(offer && city.acceptOffer());
    const anchor = graph.anchorById.get(offer.pickupAnchorId)!;
    console.log(offer);
    const v = city.getVehicleSnapshot(),
      tape = [],
      steps = [],
      sound = [];
    let pedal = 0,
      prior = '',
      pass = Infinity;
    let passState;
    while (city.dispatch.getPhase() !== 'settled' && tape.length < 5200) {
      const cmd = drive(city),
        error = cmd.steer - (0.65 * v.wheels[0].steerAngleRad) / 0.46;
      const steer = Math.abs(error) > 0.075 ? Math.sign(error) : 0;
      const gas = cmd.throttle > 0.1;
      const input = makeInput(Number(gas), Number(cmd.brake > 0.05), steer);
      tape.push((gas ? 'W' : input.brake ? 'S' : '') + (steer > 0 ? 'A' : steer < 0 ? 'D' : ''));
      for (let j = 0; j < 6; j++) {
        pedal = gas && !input.brake ? keyThrottle(pedal, v, steer) : 0;
        input.throttle = pedal;
        city.step(input);
        const phase = city.dispatch.getPhase();
        if (prior !== phase) {
          steps.push([v.tick, phase]);
          prior = phase;
        }
      }
      const d = Math.hypot(anchor.pos.x - v.position.x, anchor.pos.z - v.position.z);
      const phase = city.dispatch.getPhase();
      if (phase === 'to_pickup') {
        for (const [name, n] of [
          ['block', 54],
          ['corner', 31],
          ['near', 16],
          ['pull', 8],
        ] as const) {
          if (!frames[name] && d <= n) hold(city, name);
        }
      }
      if (
        phase === 'pickup_stop' &&
        !frames.stop &&
        city.dispatch.getSnapshot().curbStop.elapsedSec > 0.24
      )
        hold(city, 'stop');
      if (phase === 'to_dropoff' && !frames.gone) hold(city, 'gone');
      if ((d < 62 || phase === 'to_dropoff') && v.tick % 6 === 0) {
        const npcs = city.syncNpcRenderBuffer();
        for (let i = 0; i < npcs.count; i++) {
          const x = npcs.posX[i]! - v.position.x,
            z = npcs.posZ[i]! - v.position.z;
          const span = Math.hypot(x, z);
          if (span < pass && span > 2.6 && npcs.speedMs[i]! > 6 && v.speedMs > 4) {
            pass = span;
            passState = { tick: v.tick, id: npcs.id[i], span };
          }
        }
        sound.push(structuredClone({ v, npcs }));
      }
    }
    const report = city.dispatch.getSnapshot().lastSettlement,
      progression = city.getProgression();
    assert(
      report &&
        report.callId === offer.callId &&
        progression.wallet === issued.wallet + report.totalPayout,
    );
    assert.equal(city.sim.getPoseRevision(), 0);
    assert.equal(progression.completedCalls, issued.completedCalls + 1);
    const story = {
      seed,
      offer,
      tape,
      steps,
      report,
      initial: issued.wallet,
      final: progression.wallet,
      passState,
    };
    console.log(steps, report, passState);
    save('trip', story);
    const mark = passState?.tick ?? 0;
    const passage = sound.filter((f) => f.v.tick >= mark - 270 && f.v.tick < mark + 270);
    const waiting = sound.filter(
      (f) => f.v.tick >= frames.near!.v.tick - 240 && f.v.tick < frames.near!.v.tick + 240,
    );
    save('sound', { passage, waiting });
    if (passage.length) {
      const sample = passage[Math.max(0, passage.findIndex((f) => f.v.tick === mark) - 13)]!;
      frames.pass = {
        v: sample.v,
        street: {
          npcs: sample.npcs,
          guidePoints: [],
          curbZone: { ...frames.gone!.street.curbZone, active: false },
          troubles: [],
          nav3dEnabled: false,
        },
        phase: 'traffic',
      };
    }
    save('fare', frames);
  } finally {
    city.dispose();
  }
}
if (!process.argv[3] || process.argv[3] === 'corner') {
  const city = await open();
  try {
    const pickupAnchorId = 'anc_oc_3rd_elfreth';
    stageApproach(city, pickupAnchorId);
    assert(
      city.spawnCall({
        tier: 'standard_vip',
        pickupAnchorId,
        dropoffAnchorId: 'anc_cc_city_hall_n',
        autoAccept: true,
      }),
    );
    const idle = makeInput();
    for (let i = 0; i < 24; i++) city.step(idle);
    hold(city, 'brick');
    save('corner', { brick: frames.brick });
  } finally {
    city.dispose();
  }
}
if (!process.argv[3] || process.argv[3] === 'pole') {
  const city = await open();
  try {
    const sim = city.sim,
      id = 'signal_ns_3_4_0_r';
    const wall = layout.walls.find((w) => w.id === id)!;
    const v = sim.getSnapshot(),
      idle = makeInput();
    const hits: number[] = [];
    sim.eventBus.subscribe((e) => {
      if (e.type === 'collision' && e.targetId === id) hits.push(v.tick);
    });
    sim.teleportToPose(wall.centerX, wall.centerZ + 8, 0);
    for (let i = 0; i < 30; i++) sim.step(idle);
    hold(city, 'upright');
    const rig = sim['rig'];
    rig['chassisBody'].setLinvel({ x: 0, y: 0, z: -20 }, true);
    rig.snapshot.linearVelocity.z = -20;
    const fallen = () => v.poles!.fallen.some((p) => p.id === id);
    for (let n = 0; n < 90 && !fallen(); n++) sim.step(idle);
    assert(fallen() && hits.length === 1);
    sim.teleportToPose(wall.centerX, wall.centerZ + 8, 0);
    for (let i = 0; i < 193; i++) sim.step(idle);
    assert(fallen());
    hold(city, 'down');
    sim.teleportToPose(2.4, -500, 0);
    for (let i = 0; i < 1200 && fallen(); i++) sim.step(idle);
    assert(!fallen());
    const returnTick = v.tick;
    sim.teleportToPose(wall.centerX, wall.centerZ + 8, 0);
    sim.step(idle);
    hold(city, 'restored');
    assert(hits.length === 1);
    save('pole', {
      id,
      hits,
      returnTick,
      upright: frames.upright,
      down: frames.down,
      restored: frames.restored,
    });
    console.log({ id, hits, returnTick });
  } finally {
    city.dispose();
  }
}

if (!process.argv[3] || process.argv[3] === 'rails') {
  const city = await open();
  try {
    const e = graph.edges.find((e) => e.surface === 'trolley_rail')!;
    city.sim.teleportToPose(
      e.startX + e.rightX * 2.54 + e.dirX * 23,
      e.startZ + e.rightZ * 2.54 + e.dirZ * 23,
      e.yawRad,
    );
    const pedal = makeInput(0.37);
    for (let i = 0; i < 124; i++) city.step(pedal);
    hold(city, 'rail');
    save('rails', { rail: frames.rail });
  } finally {
    city.dispose();
  }
}

import * as THREE from 'three';
import { expect, it } from 'vitest';
import { PHILLY_GRAPH as graph, PHILLY_WORLD_LAYOUT as layout } from '../src/data/philly-city';
import { TrafficSignals } from '../src/renderer/traffic-signals';
import { evaluateSignalAspect } from '../src/shared/road-graph';

it('switches the Broad northbound lens and glow inside the mast refresh interval', () => {
  const edge = graph.edgeById.get('ns_4_5_0_r')!;
  const node = graph.nodes[edge.toNodeIndex]!;
  const mast = layout.street!.signals.find((m) => m.edgeIndex === edge.index)!;
  const signals = new TrafficSignals(graph, new THREE.Group(), false, [mast]);
  try {
    const lens = signals['lights'];
    const glow = signals['bloom'];
    const matrix = new THREE.Matrix4();
    const color = new THREE.Color();
    const check = (tick: number) => {
      const time = tick / 120;
      signals.update(2.32, 233.43, time);
      const aspect = evaluateSignalAspect(node, edge, time);
      const slot = { red: 1, yellow: 0, green: -1 }[aspect];
      for (const mesh of [lens, glow]) {
        expect(mesh.count).toBe(1);
        mesh.getMatrixAt(0, matrix);
        mesh.getColorAt(0, color);
        expect(matrix.elements[13]).toBeCloseTo(5.463 + slot * 0.525, 5);
        expect(color.getHex()).toBe({ red: 0xff4339, yellow: 0xffce22, green: 0x3ffab2 }[aspect]);
      }
      return aspect;
    };
    expect(check(2123)).toBe('red');
    const version = signals['poles'].instanceMatrix.version;
    expect(check(2125)).toBe('green');
    expect(check(2127)).toBe('green');
    expect(signals['poles'].instanceMatrix.version).toBe(version);
  } finally {
    signals.dispose();
  }
});

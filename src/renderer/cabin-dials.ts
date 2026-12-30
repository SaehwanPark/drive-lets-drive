import * as T from 'three';
import type { CabinLayout } from './cabin-layout';
import type { VehicleSnapshot } from '../shared/types';
import {
  displayedGear,
  displayedRpm,
  displayedSpeed,
  gearSymbols,
} from '../shared/instrument-values';

const width = 1024,
  height = 512,
  face = 344;
const from = Math.PI * 0.745,
  sweep = Math.PI * 1.51;
const outer = 139;
const speedX = 179,
  rpmX = width - speedX;
const unit = 0.336 / width;

function centerTach(layout: CabinLayout) {
  return layout.id === 'gt2' || layout.id === 'gt3' || layout.id === 'rr_classic';
}

function dialAtlas(layout: CabinLayout, maxThousands: number) {
  const { style, electric, scale: topSpeed } = layout;
  const accent = '#' + layout.accent.toString(16).padStart(6, '0');
  const rev = centerTach(layout) ? width / 2 : rpmX;
  const classic = style === 'classic';
  const dark = classic ? '#1d1916' : style === 'sport' ? '#171421' : '#080e16';
  const source = document.createElement('canvas');
  source.width = width;
  source.height = height;
  const c = source.getContext('2d')!;
  c.fillStyle = dark;
  c.fillRect(0, 0, width, face);
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  function ring(x: number, r: number, color: string, thick: number, begin = 0, end = Math.PI * 2) {
    c.beginPath();
    c.strokeStyle = color;
    c.lineWidth = thick;
    c.arc(x, 172, r, begin, end);
    c.stroke();
  }
  function text(s: string, x: number, y: number, size: number, tint: string, max: number) {
    c.font =
      '800 ' +
      size +
      (classic && y < face
        ? 'px Georgia, serif'
        : style === 'prototype'
          ? 'px Menlo, monospace'
          : 'px system-ui, sans-serif');
    c.fillStyle = tint;
    c.fillText(s, x, y, max);
  }
  function dial(x: number, limit: number, step: number, legend: string, rpm: boolean) {
    const fade = c.createRadialGradient(x, 172, 25, x, 172, 155);
    fade.addColorStop(0, classic ? '#1b1611' : '#080c15');
    fade.addColorStop(0.8, classic ? '#392f21' : style === 'sport' ? '#432638' : '#1a2a3d');
    fade.addColorStop(1, '#060810');
    c.beginPath();
    c.arc(x, 172, 162, 0, Math.PI * 2);
    c.fillStyle = fade;
    c.fill();
    ring(x, 160, classic ? '#e0ccac' : '#566476', classic ? 10 : 5);
    ring(x, 152, '#0c141b', 8);
    ring(x, outer, accent, 6, from, from + sweep);
    if (rpm && !electric) ring(x, outer, '#ff422d', 11, from + sweep * 0.84, from + sweep);
    const marks = (limit / step) * 5;
    for (let i = 0; i <= marks; i++) {
      const angle = from + (sweep * i) / marks;
      const a = Math.cos(angle),
        b = Math.sin(angle);
      const full = i % 5 === 0;
      const r = full ? 113 : 127;
      c.beginPath();
      c.strokeStyle = full ? '#ffffff' : '#9cbed3';
      c.lineWidth = full ? 5 : 2;
      c.moveTo(x + a * r, 172 + b * r);
      c.lineTo(x + a * 134, 172 + b * 134);
      c.stroke();
      if (full) text(String((i * step) / 5), x + a * 92, 172 + b * 92, 26, '#ffffff', 46);
    }
    text(legend, x, 247, 21, '#cbdde6', 118);
    text(rpm ? (electric ? 'EV' : 'RPM') : 'km/h', x, 279, 24, accent, 100);
  }
  if (style === 'prototype') {
    // The single-seat pods use two vertical strips with fixed graduation
    // marks. Only the filled part of a strip changes during a frame.
    for (const x of [speedX, rpmX]) {
      const left = x === speedX;
      const tint = left ? '#bbd6ef' : accent;
      c.fillStyle = '#243648';
      c.fillRect(x - 51, 40, 102, 245);
      for (let i = 0; i <= 20; i++) {
        const y = 284 - i * 12.2;
        c.fillStyle = !left && !electric && i > 16 ? '#ff593d' : tint;
        c.fillRect(x + (left ? 55 : -55), y, left ? 23 : -23, 3);
        if (i % 5 === 0)
          text(
            String(((left ? topSpeed : maxThousands) * i) / 20),
            x + (left ? -107 : 107),
            y,
            26,
            tint,
            80,
          );
      }
      text(left ? 'km/h' : electric ? 'EV ×1000' : '×1000', x, 314, 23, tint, 140);
    }
  } else {
    dial(speedX, topSpeed, topSpeed / 8, '', false);
    dial(rev, maxThousands, maxThousands > 10 ? 2 : 1, '×1000', true);
    if (style === 'performance') {
      for (const x of [speedX, rev])
        for (let i = 0; i < 15; i++)
          ring(
            x,
            158,
            i >= 12 ? '#ff6742' : accent,
            10,
            from + (sweep * i) / 15,
            from + (sweep * (i + 0.76)) / 15,
          );
    }
  }
  c.save();
  c.translate(rpmX - rev, 0);
  c.fillStyle = accent;
  c.fillRect(357, 25, 310, 6);
  c.fillStyle = '#304156';
  c.fillRect(357, 200, 310, 3);
  text('km/h', 460, 168, 39, '#b0bfcd', 132);
  text('GEAR', 611, 168, 27, accent, 107);
  text(electric ? 'EV RPM' : 'RPM', 615, 267, 28, accent, 99);
  c.strokeStyle = accent;
  c.lineWidth = 5;
  c.strokeRect(564, 52, 92, 90);
  c.restore();
  // Stamp the fixed glyph atlas once. Updating the dash never repaints
  // or reuploads the canvas, including the most rapidly changing RPM.
  for (let i = 0; i < gearSymbols.length; i++)
    text(gearSymbols[i]!, 39 + 78 * i, 428, 136, '#ffffff', 72);
  const map = new T.CanvasTexture(source);
  map.colorSpace = T.SRGBColorSpace;
  map.anisotropy = 4;
  return map;
}

export function setPointer(pivot: T.Object3D, fraction: number) {
  // A shorter printed scale can have a stop before the end of the HUD range.
  const { start, sweep, limitFraction = 1, midFraction } = pivot.userData;
  const reading = T.MathUtils.clamp(fraction, 0, limitFraction);
  // Some faces change graduation at twelve o'clock (80 into 200 mph on
  // the US Mk7). The digital readout and the input remain in km/h.
  const angle =
    midFraction > 0 && midFraction < limitFraction
      ? reading <= midFraction
        ? 0.5 * (reading / midFraction)
        : 0.5 + 0.5 * ((reading - midFraction) / (limitFraction - midFraction))
      : reading;
  pivot.rotation.z = start - sweep * angle;
}

export class CabinDials {
  private readonly rpmLimit: number;
  private fixedPanel = false;
  private lcd?: { mount: T.Object3D; wheel: T.Object3D; column: T.Object3D };
  private movements?: { speed: T.Object3D; rpm: T.Object3D };
  private readonly corner = new T.Vector3();
  private readonly inverse = new T.Quaternion();
  private readonly position = new T.BufferAttribute(new Float32Array(12 * 4 * 3), 3);
  private readonly uv = new T.BufferAttribute(new Float32Array(12 * 4 * 2), 2);
  private readonly geometry = new T.BufferGeometry();
  readonly mesh: T.Mesh<T.BufferGeometry, T.MeshBasicMaterial>;
  speed = -1;
  rpm = -1;
  gear = -1;
  constructor(
    readonly layout: CabinLayout,
    maxRpm: number,
  ) {
    const top = maxRpm > 10000 ? 2 * Math.ceil(maxRpm / 2000) : Math.ceil(maxRpm / 1000);
    this.rpmLimit = top * 1000;
    const map = dialAtlas(layout, top);
    this.geometry.setAttribute('position', this.position.setUsage(T.DynamicDrawUsage));
    this.geometry.setAttribute('uv', this.uv.setUsage(T.DynamicDrawUsage));
    const index = [];
    // Keep the face and analogue needles when the numerical HUD takes over.
    for (const tile of [0, 10, 11, 1, 2, 3, 4, 5, 6, 7, 8, 9]) {
      const i = tile * 4;
      index.push(i, i + 1, i + 2, i + 2, i + 3, i);
    }
    this.geometry.setIndex(index);
    this.rect(0, 0, 0, width, face, 0);
    this.source(0, 0, 0, width, face);
    this.printedFace();
    const offset = centerTach(layout) ? rpmX - width / 2 : 0;
    for (let i = 10; i < 12; i++) this.source(i, offset + 490, 26, 3, 3);
    this.mesh = new T.Mesh(
      this.geometry,
      new T.MeshBasicMaterial({
        map,
        toneMapped: false,
        alphaTest: 0.3,
        fog: false,
        side: T.DoubleSide,
      }),
    );
    this.mesh.position.set(0, -0.292, -0.566);
    this.mesh.rotation.x = -0.19;
    this.mesh.frustumCulled = false;
  }
  private printedFace() {
    const offset = centerTach(this.layout) ? rpmX - width / 2 : 0;
    for (let i = 0; i < 3; i++) this.rect(1 + i, offset + 355 + i * 66, 38, 67, 118, 0.001);
    this.rect(4, offset + 577, 53, 66, 87, 0.001);
    for (let i = 0; i < 5; i++) this.rect(5 + i, offset + 356 + i * 41, 225, 40, 81, 0.001);
  }
  // A physical cluster carries its own printed cards, recesses and pointers.
  // Fit the live digits to their openings in millimetres on the tilted mount.
  bind(cabin?: T.Object3D) {
    const speed = cabin?.getObjectByName('RoadSpeed');
    const rpm = cabin?.getObjectByName('EngineSpeed');
    const mount = cabin?.getObjectByName('DialMount');
    const wheel = mount?.parent,
      column = wheel?.parent;
    const moving = mount?.userData.movingLCD === true;
    const fixed = mount?.userData.fixedLCD === true;
    if (fixed || moving || (speed && rpm)) {
      this.fixedPanel = fixed;
      if (fixed && mount && mount.parent === cabin) {
        this.mesh.quaternion.copy(mount.quaternion);
        delete this.lcd;
        delete this.movements;
      } else if (moving && mount && wheel && column && column.parent === cabin) {
        this.lcd = { mount, wheel, column };
        delete this.movements;
      } else if (speed && rpm) {
        delete this.lcd;
        this.movements = { speed, rpm };
      } else throw Error('Disconnected yoke display');
      const mm = 0.001 / (unit * this.mesh.scale.x);
      const window = (first: number, count: number, x: number, y: number, w: number, h: number) => {
        for (let i = 0; i < count; i++) {
          this.rect(
            first + i,
            width / 2 + (x - w / 2 + (i * w) / count) * mm,
            face / 2 - (y + h / 2) * mm,
            (w * mm) / count,
            h * mm,
            0.0004,
          );
        }
      };
      if (fixed) {
        // Independent of the steering wheel, with the gear on the left.
        window(1, 3, -15, -3, 67, 38);
        window(4, 1, -85, -4, 24, 33);
        window(5, 5, 69, -4, 64, 24);
      } else if (this.lcd && this.layout.id === 'evo') {
        // The right third of the record car's LCD carries the battery,
        // front machine and exhaust recovery bars, even under full lock.
        window(1, 3, -28, 12, 48, 26);
        window(4, 1, 10, 10, 22, 31);
        window(5, 5, -22, -18, 57, 18);
      } else if (this.lcd) {
        window(1, 3, -7, 14, 53, 29);
        window(4, 1, 43, 14, 21, 29);
        window(5, 5, -5, -19, 58.5, 20);
      } else if (speed && rpm) {
        // Authored instruments may put the tachometer to the left of the speedometer.
        window(1, 3, speed.userData.windowX ?? -60, speed.userData.windowY ?? -24.6, 39.6, 16.4);
        window(4, 1, 0, -1, 14, 23);
        window(5, 5, rpm.userData.windowX ?? 60, rpm.userData.windowY ?? -24.6, 43.7, 16);
      }
    } else if (this.movements || this.lcd || this.fixedPanel) {
      this.fixedPanel = false;
      delete this.movements;
      delete this.lcd;
      this.mesh.rotation.set(-0.19, 0, 0);
      this.printedFace();
    } else return;
    this.speed = -1;
    this.numbers(true);
    this.position.needsUpdate = true;
  }
  // Test the actual digit area, including an offset centre tachometer.
  // Camera and dashboard share the driver's eye coordinate system.
  legible(camera: T.PerspectiveCamera, look: T.Quaternion) {
    // Give the fixed HUD the numbers if the screen has rolled too far.
    if (this.lcd && Math.cos(this.lcd.wheel.rotation.z) < 0.8525) return false;
    const shift = centerTach(this.layout) ? rpmX - width / 2 : 0;
    this.inverse.copy(look).invert();
    for (let i = 0; i < 4; i++) {
      if (this.lcd)
        this.corner.set(
          (i & 1 ? 0.06 : -0.06) / this.mesh.scale.x,
          (i & 2 ? 0.031 : -0.031) / this.mesh.scale.y,
          0,
        );
      else if (this.fixedPanel)
        this.corner.set(
          (i & 1 ? 0.103 : -0.101) / this.mesh.scale.x,
          (i & 2 ? 0.019 : -0.022) / this.mesh.scale.y,
          0,
        );
      else if (this.movements)
        this.corner.set(
          (i & 1 ? 0.082 : -0.082) / this.mesh.scale.x,
          (i & 2 ? 0.011 : -0.034) / this.mesh.scale.y,
          0,
        );
      else this.corner.set((shift + (i & 1 ? 150 : -161)) * unit, (i & 2 ? 138 : -136) * unit, 0);
      const q = this.corner
        .multiply(this.mesh.scale)
        .applyQuaternion(this.mesh.quaternion)
        .add(this.mesh.position)
        .applyQuaternion(this.inverse);
      if (q.z >= -camera.near) return false;
      q.applyMatrix4(camera.projectionMatrix);
      if (Math.abs(q.x) > 0.85 || q.y < -0.955 || q.y > 0.94) return false;
    }
    return true;
  }
  numbers(on: boolean) {
    const start = this.movements || this.lcd || this.fixedPanel ? 18 : 0;
    this.mesh.visible = on || !start;
    this.geometry.setDrawRange(start, (on ? 72 : 18) - start);
  }
  private point(index: number, x: number, y: number, z: number) {
    this.position.setXYZ(index, (x - width * 0.5) * unit, (face * 0.5 - y) * unit, z);
  }
  private rect(id: number, x: number, y: number, w: number, h: number, z: number) {
    const i = id * 4;
    this.point(i, x, y, z);
    this.point(i + 1, x, y + h, z);
    this.point(i + 2, x + w, y + h, z);
    this.point(i + 3, x + w, y, z);
  }
  private source(id: number, x: number, y: number, w: number, h: number) {
    const i = 4 * id;
    this.uv.setXY(i, x / width, 1 - y / height);
    this.uv.setXY(i + 1, x / width, 1 - (y + h) / height);
    this.uv.setXY(i + 2, (x + w) / width, 1 - (y + h) / height);
    this.uv.setXY(i + 3, (x + w) / width, 1 - y / height);
  }
  private needle(i: number, x: number, value: number) {
    const ratio = Math.min(1, Math.max(0, value));
    if (this.layout.style === 'prototype') {
      const h = 244 * ratio;
      this.rect(i / 4, x - 46, 284 - h, 92, h, 0.002);
      return;
    }
    const a = from + sweep * ratio;
    const dx = Math.cos(a),
      dy = Math.sin(a);
    this.point(i, x - 20 * dx, 172 - 20 * dy, 0.002);
    this.point(i + 1, x + 9 * dy, 172 - 9 * dx, 0.002);
    this.point(i + 2, x + 134 * dx, 172 + 134 * dy, 0.002);
    this.point(i + 3, x - 9 * dy, 172 + 9 * dx, 0.002);
  }
  private digits(last: number, value: number, count: number) {
    for (let i = 0; i < count; i++) {
      this.source(
        last - i,
        i && value === 0 ? 0 : 78 * (value % 10) + 1,
        i && value === 0 ? 500 : 352,
        76,
        i && value === 0 ? 1 : 150,
      );
      value = Math.floor(value / 10);
    }
  }
  update(v: Readonly<VehicleSnapshot>, glow: number) {
    if (this.lcd) {
      // Stay in the eye frame, even with an unchanged reading or a paused
      // simulation. The mesh still belongs to Cockpit across vehicle swaps.
      const { column, wheel, mount } = this.lcd;
      this.mesh.quaternion.copy(column.quaternion).multiply(wheel.quaternion);
      this.mesh.position
        .copy(mount.position)
        .applyQuaternion(this.mesh.quaternion)
        .add(column.position);
    }
    const speed = displayedSpeed(v.speedKmh);
    const rpm = displayedRpm(v);
    const gear = displayedGear(v.gear, this.layout.electric);
    this.mesh.material.color.setScalar(0.82 + 0.18 * glow);
    if (this.speed === speed && this.rpm === rpm && this.gear === gear) return;
    this.speed = speed;
    this.rpm = rpm;
    this.gear = gear;
    this.digits(3, speed, 3);
    this.source(4, 78 * gear + 1, 352, 76, 150);
    this.digits(9, rpm, 5);
    this.uv.needsUpdate = true;
    if (this.movements) {
      setPointer(this.movements.speed, speed / this.layout.scale);
      setPointer(this.movements.rpm, rpm / this.rpmLimit);
    } else if (!this.lcd && !this.fixedPanel) {
      this.needle(40, speedX, speed / this.layout.scale);
      this.needle(44, centerTach(this.layout) ? width / 2 : rpmX, rpm / this.rpmLimit);
      this.position.needsUpdate = true;
    }
  }
  dispose() {
    this.geometry.dispose();
    this.mesh.material.map!.dispose();
    this.mesh.material.dispose();
  }
}

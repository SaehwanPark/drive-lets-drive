import { Drift } from '../shared/drift-input';
import type { DriverSettings, DriftKey } from '../shared/driver-settings';
import { DriftIntent } from './drift-intent';
import type { ViewCommand } from '../shared/drive-view';
import { connectedPad } from './gamepad-menu';
import { MouseSteering } from './mouse-steering';
import { keyThrottle } from './key-throttle';
import { clamp, clamp01, expDamp } from '../shared/math';
import type { AssistConfig } from '../shared/presets';
import {
  AUTO_REVERSE_SPEED_MS,
  type InputScheme,
  type RawInputFrame,
  type VehicleSnapshot,
} from '../shared/types';

export interface InputAdapterCallbacks {
  deferUntilReady?: boolean;
  onReset?: () => void;
  onPauseToggle?: () => void;
  canQuietPause?: () => boolean;
  onQuietChange?: (quiet: boolean) => void;
  onPointerLockLost?: () => void;
  onDrivingModeKey?: (modeIndex: 0 | 1 | 2) => void;
  onCycleInputScheme?: () => void;
  onToggleTuningPanel?: () => void;
  onToggleAudioMute?: () => void;
  onAcceptOrRequestCall?: () => void;
  onToggleNav3d?: () => void;
  onToggleGarage?: () => void;
  onRear?: (held: boolean) => void;
  onView?: (command: ViewCommand) => void;
  onCycleTimeOfDay?: () => void;
  onUserGesture?: () => void;
  onMenuKey?: (key: KeyboardEvent) => boolean;
}

/**
 * Browser input adapter unifying keyboard, ETS2-style nonlinear mouse steering,
 * mouse freelook (auto-return), Pointer Lock recovery, and Gamepad API.
 * Reads directly into a caller-supplied RawInputFrame to avoid per-tick allocations.
 */
export class InputAdapter {
  private element: HTMLElement;
  private readonly callbacks: InputAdapterCallbacks;
  private readonly keysDown = new Set<string>();

  steerBeforeDrift = 0;
  readonly drift = new DriftIntent();
  private driftKey: DriftKey | undefined;
  private driftButtons = 0;
  private driftEdges = 0;

  setDrift(settings: Pick<DriverSettings, 'driftEnabled' | 'driftKey'>) {
    const key = settings.driftEnabled ? settings.driftKey : undefined;
    if (key === this.driftKey) return;
    this.clearDrift();
    this.driftKey = key;
    if (key) this.keysDown.delete(key);
  }

  private clearDrift() {
    if (this.driftKey) this.keysDown.delete(this.driftKey);
    this.drift.reset();
    this.driftButtons = 0;
    this.driftEdges = this.driftKey ? Drift.Enabled | Drift.Cancel : 0;
  }

  private scheme: InputScheme = 'keyboard';
  private readonly mouse = new MouseSteering();
  private useMouseAxis = false;
  private digitalSteer = true;
  private keyboardResponse = 100;
  private mouseResponse = 1;
  private lookResponse = 1;
  private freelookYaw = 0;
  private freelookPitch = 0;
  private draggingCanvas = false;
  private pendingShift: -1 | 0 | 1 = 0;
  private pointerLocked = false;
  private pedal = 0;
  private trigger = 0;
  private liveBrake = 0;
  private brakingS = false;
  private brakingDown = false;
  private lastGamepadConnected = false;
  private bumper = true;
  private rear = false;
  private away = false;
  get quiet() {
    return this.away;
  }
  private ignoreHeldPad = false;

  constructor(element: HTMLElement, callbacks: InputAdapterCallbacks = {}) {
    this.element = element;
    this.callbacks = callbacks;
    if (!callbacks.deferUntilReady) this.attach();
  }

  setElement(element: HTMLElement): void {
    this.draggingCanvas = false;
    this.element = element;
  }

  get mousePosition(): number {
    return this.mouse.position;
  }

  getScheme(): InputScheme {
    return this.scheme;
  }

  setScheme(scheme: InputScheme): void {
    this.clearDrift();
    this.scheme = scheme;
    this.mouse.reset();
    this.useMouseAxis = false;
    this.digitalSteer = scheme !== 'mouse_steer';
    this.freelookYaw = 0;
    this.freelookPitch = 0;
    this.draggingCanvas = false;
    if (scheme !== 'mouse_steer' && document.pointerLockElement === this.element) {
      document.exitPointerLock();
    }
  }

  setSteeringAssist(assist: Readonly<AssistConfig>): void {
    this.mouse.assist = assist;
  }

  setControlResponse(keyboard: number, mouse: number, freelook: number): void {
    this.keyboardResponse = keyboard;
    this.mouseResponse = mouse / 100;
    this.lookResponse = freelook / 100;
  }

  isPointerLocked(): boolean {
    return this.pointerLocked;
  }

  requestPointerLockIfNeeded(): void {
    if (this.scheme !== 'mouse_steer') return;
    if (document.pointerLockElement === this.element) return;
    try {
      const result = this.element.requestPointerLock() as unknown as Promise<void> | undefined;
      if (result && typeof result.catch === 'function') {
        result.catch(() => {
          // Browsers may reject pointer lock outside user gesture or in restricted iframes.
        });
      }
    } catch {
      // Ignore safely in headless/restricted contexts.
    }
  }

  /** Release the cursor for a modal without treating it as a lost lock. */
  suspend(keepBrake = false): void {
    this.clearKeys(keepBrake);
    this.bumper = true;
    this.resetForCircuit();
    if (document.pointerLockElement === this.element) {
      this.pointerLocked = false;
      document.exitPointerLock();
    }
  }

  private lookBack(held: boolean) {
    if (held === this.rear) return;
    this.rear = held;
    this.callbacks.onRear?.(held);
  }
  clearKeys(keepBrake = false): void {
    this.lookBack(false);
    this.clearDrift();
    this.keysDown.clear();
    if (!keepBrake) this.brakingS = this.brakingDown = false;
    this.pedal = this.trigger = this.liveBrake = 0;
    this.mouse.reset();
    this.useMouseAxis = false;
    this.digitalSteer = this.scheme !== 'mouse_steer';
    this.pendingShift = 0;
    this.draggingCanvas = false;
  }

  /** Zero-allocation read of current inputs into `out`. */
  readInto(out: RawInputFrame, dt: number): void {
    this.trigger = 0;
    let brake = this.keysDown.has('KeyS') || this.keysDown.has('ArrowDown') ? 1 : 0;
    const steerLeft = this.keysDown.has('KeyA') || this.keysDown.has('ArrowLeft') ? 1 : 0;
    const steerRight = this.keysDown.has('KeyD') || this.keysDown.has('ArrowRight') ? 1 : 0;
    let handbrake = this.keysDown.has('Space') ? 1 : 0;

    this.driftButtons = this.driftKey
      ? Drift.Enabled |
        (this.keysDown.has(this.driftKey) ? Drift.Held : 0) |
        (steerLeft ? Drift.Left : 0) |
        (steerRight ? Drift.Right : 0) |
        (this.useMouseAxis && this.mouse.position !== 0 ? Drift.Mouse : 0)
      : 0;

    let steer = steerLeft - steerRight;
    let isDigitalSteer = true;

    // Optional Gamepad API polling (Xbox / PlayStation standard mapping)
    const pad = this.readActiveGamepad();
    if (this.ignoreHeldPad && (!pad || !hasDrivingInput(pad))) this.ignoreHeldPad = false;
    this.lookBack(
      this.keysDown.has('KeyZ') || (!this.ignoreHeldPad && !!pad?.buttons[10]?.pressed),
    );
    const bumper = !!pad?.buttons[4]?.pressed;
    if (!this.ignoreHeldPad && bumper && !this.bumper) this.callbacks.onView?.('cycle');
    this.bumper = bumper;
    if (pad !== null && !this.ignoreHeldPad) {
      const padSteer = applyDeadzone(-(pad.axes[0] ?? 0), 0.12);
      const padThrottle = pad.buttons[7]?.value ?? 0;
      const padBrake = pad.buttons[6]?.value ?? 0;
      const padHandbrake = pad.buttons[0]?.pressed || pad.buttons[1]?.pressed ? 1 : 0;
      if (Math.abs(padSteer) > 0 || padThrottle > 0.05 || padBrake > 0.05 || padHandbrake > 0) {
        if (this.driftKey) {
          // Keep an override even if this render frame advances zero ticks.
          this.driftEdges |= Drift.Pad;
          this.driftButtons |= Drift.Pad;
        }
        if (Math.abs(padSteer) > 0) {
          steer = padSteer;
          isDigitalSteer = false;
        }
        this.trigger = clamp01(padThrottle);
        brake = Math.max(brake, clamp01(padBrake));
        handbrake = Math.max(handbrake, padHandbrake);
        this.lastGamepadConnected = true;
      }
    }

    // Keep showing mouse movement during a key or wheel correction. Once
    // released, only a fresh horizontal movement can steer the car again.
    if (steer !== 0) this.useMouseAxis = false;
    else if (!this.useMouseAxis && this.mouse.position !== 0) this.mouse.reset();
    if (this.useMouseAxis) {
      steer = this.mouse.steer;
      isDigitalSteer = false;
    }

    // Smoothly return freelook to center when mouse button isn't actively held
    if (!this.draggingCanvas) {
      this.freelookYaw = expDamp(this.freelookYaw, 0, 7.5, dt);
      this.freelookPitch = expDamp(this.freelookPitch, 0, 7.5, dt);
    }

    out.throttle = this.trigger;
    this.liveBrake = out.brake = brake;
    out.steer = clamp(steer, -1, 1);
    out.handbrake = handbrake;
    out.mouseSteerNorm = this.mouse.position;
    out.freelookYaw = this.freelookYaw;
    out.freelookPitch = this.freelookPitch;
    // Keep the return curve of the device that made the turn. A neutral
    // wheel or a released key must not switch to the menu's default curve.
    if (steer !== 0) this.digitalSteer = isDigitalSteer;
    out.isDigitalSteer = this.digitalSteer;
    out.keyboardResponse = this.keyboardResponse;
    out.gearShiftRequest = this.pendingShift;
    this.pendingShift = 0;
  }

  // The browser samples gamepads once per frame, but a frame may advance zero or many ticks.
  advanceTick(out: RawInputFrame, vehicle: Readonly<VehicleSnapshot>): void {
    if (this.scheme === 'mouse_steer') {
      this.mouse.advance();
      out.mouseSteerNorm = this.mouse.position;
      if (this.useMouseAxis) out.steer = this.mouse.steer;
    }
    this.steerBeforeDrift = out.steer;
    out.driftInput = this.driftKey ? this.driftButtons | this.driftEdges : 0;
    this.driftEdges = 0;
    if (this.driftKey) this.drift.step(out.driftInput, vehicle);
    // Only a key sampled while braking forward may survive a manual pause.
    // A frame can cross into reverse between ticks. Leave fresh inputs alone.
    if (vehicle.gear > 0 && vehicle.forwardSpeedMs >= AUTO_REVERSE_SPEED_MS) {
      this.brakingS ||= this.keysDown.has('KeyS');
      this.brakingDown ||= this.keysDown.has('ArrowDown');
    } else {
      this.brakingS = this.brakingDown = false;
    }
    out.brake = this.brakingS || this.brakingDown ? 1 : this.liveBrake;
    const held = this.keysDown.has('KeyW') || this.keysDown.has('ArrowUp');
    this.pedal = held && out.brake === 0 ? keyThrottle(this.pedal, vehicle, out.steer) : 0;
    out.throttle = Math.max(this.trigger, this.pedal);
  }

  hasGamepadActive(): boolean {
    return this.lastGamepadConnected;
  }

  dispose(): void {
    this.lookBack(false);
    window.removeEventListener('keydown', this.handleKeyDown);
    window.removeEventListener('keyup', this.handleKeyUp);
    window.removeEventListener('mousemove', this.handleMouseMove);
    window.removeEventListener('mousedown', this.handleMouseDown);
    window.removeEventListener('mouseup', this.handleMouseUp);
    window.removeEventListener('contextmenu', this.handleContextMenu);
    window.removeEventListener('blur', this.handleWindowBlur);
    window.removeEventListener('click', this.handleClick, true);
    document.removeEventListener('mouseleave', this.handleLeave);
    document.removeEventListener('visibilitychange', this.handleVisibility);
    document.removeEventListener('pointerlockchange', this.handlePointerLockChange);
  }

  attachAfterLoading(): void {
    // Sample at unlock, including pedals pressed during GPU submission.
    this.resetForCircuit();
    this.attach();
  }

  private attach(): void {
    window.addEventListener('keydown', this.handleKeyDown);
    window.addEventListener('keyup', this.handleKeyUp);
    window.addEventListener('mousemove', this.handleMouseMove);
    window.addEventListener('mousedown', this.handleMouseDown);
    window.addEventListener('mouseup', this.handleMouseUp);
    window.addEventListener('contextmenu', this.handleContextMenu);
    window.addEventListener('blur', this.handleWindowBlur);
    window.addEventListener('click', this.handleClick, true);
    document.addEventListener('mouseleave', this.handleLeave);
    document.addEventListener('visibilitychange', this.handleVisibility);
    document.addEventListener('pointerlockchange', this.handlePointerLockChange);
  }

  readActiveGamepad(): Gamepad | null {
    return connectedPad();
  }

  // A controller may still be held when a player confirms a menu item
  // or recovers. Require neutral once before applying another input.
  resetForCircuit(): void {
    this.clearDrift();
    this.freelookYaw = this.freelookPitch = 0;
    const pad = connectedPad();
    this.ignoreHeldPad = pad !== null && hasDrivingInput(pad);
  }

  private readonly handleKeyDown = (event: KeyboardEvent): void => {
    // Browser shortcuts such as Find must never accept a ride or change the scene.
    if (
      event.defaultPrevented ||
      event.isComposing ||
      event.ctrlKey ||
      event.metaKey ||
      event.altKey
    )
      return;
    if (this.away) {
      if (!event.repeat && (event.code === 'Escape' || event.code === 'KeyP')) {
        // The menu takes over the stopped clock and audio directly.
        this.away = false;
        this.callbacks.onPauseToggle?.();
      }
      return;
    }
    // Range controls own their arrow keys. A paused session still owns
    // resume and recovery while the driver is adjusting the camera.
    const target = event.target as HTMLElement | null;
    if (
      target?.tagName === 'INPUT' &&
      (target as HTMLInputElement).type === 'range' &&
      (event.code === 'Escape' || event.code === 'KeyP' || event.code === 'KeyR')
    ) {
      this.callbacks.onMenuKey?.(event);
      return;
    }
    if (
      target &&
      (target.isContentEditable ||
        target.tagName === 'INPUT' ||
        target.tagName === 'SELECT' ||
        target.tagName === 'TEXTAREA')
    ) {
      return;
    }

    if (this.callbacks.onMenuKey?.(event)) return;
    this.callbacks.onUserGesture?.();
    if (
      event.code === 'ArrowUp' ||
      event.code === 'ArrowDown' ||
      event.code === 'ArrowLeft' ||
      event.code === 'ArrowRight' ||
      event.code === 'Space'
    ) {
      event.preventDefault();
    }

    if (event.repeat && !this.keysDown.has(event.code)) return;
    if (event.code === 'KeyS' || event.code === 'ArrowDown') this.pedal = 0;
    if (event.code === this.driftKey && !event.repeat && !this.keysDown.has(event.code))
      this.driftEdges |= Drift.Pressed;
    this.keysDown.add(event.code);
    if (event.repeat) return;

    if (import.meta.env.DEV && event.code === 'KeyT') this.callbacks.onToggleTuningPanel?.();
    switch (event.code) {
      case 'KeyR':
        this.callbacks.onReset?.();
        break;
      case 'KeyP':
      case 'Escape':
        this.callbacks.onPauseToggle?.();
        break;
      case 'Digit1':
        this.callbacks.onDrivingModeKey?.(0);
        break;
      case 'Digit2':
        this.callbacks.onDrivingModeKey?.(1);
        break;
      case 'Digit3':
        this.callbacks.onDrivingModeKey?.(2);
        break;
      case 'KeyE':
        this.pendingShift = 1;
        break;
      case 'KeyQ':
        this.pendingShift = -1;
        break;
      case 'KeyC':
        this.callbacks.onCycleInputScheme?.();
        break;

      case 'KeyM':
        this.callbacks.onToggleAudioMute?.();
        break;
      case 'KeyF':
        this.callbacks.onAcceptOrRequestCall?.();
        break;
      case 'KeyN':
        this.callbacks.onToggleNav3d?.();
        break;
      case 'KeyG':
        this.callbacks.onToggleGarage?.();
        break;
      case 'KeyI':
        this.callbacks.onView?.('meter');
        break;
      case 'KeyV':
        this.callbacks.onView?.('cycle');
        break;
      case 'BracketLeft':
        this.callbacks.onView?.('narrower');
        break;
      case 'BracketRight':
        this.callbacks.onView?.('wider');
        break;
      case 'Backslash':
        this.callbacks.onView?.('reset');
        break;
      case 'KeyL':
        this.callbacks.onCycleTimeOfDay?.();
        break;
      default:
        break;
    }
  };

  private readonly handleKeyUp = (event: KeyboardEvent): void => {
    if (event.code === this.driftKey) this.driftEdges &= ~Drift.Pressed;
    this.keysDown.delete(event.code);
    if (event.code === 'KeyS') this.brakingS = false;
    if (event.code === 'ArrowDown') this.brakingDown = false;
    if (!this.keysDown.has('KeyW') && !this.keysDown.has('ArrowUp')) this.pedal = 0;
  };

  private readonly handleMouseDown = (event: MouseEvent): void => {
    if (this.away) return;
    this.callbacks.onUserGesture?.();
    // Keep the drag origin even if the mouse crosses the HUD or lock is denied.
    const steer = this.scheme === 'mouse_steer' && event.button === 0;
    const look = this.scheme === 'mouse_freelook' && (event.button === 0 || event.button === 2);
    this.draggingCanvas = event.target === this.element && (steer || look);
    if (this.draggingCanvas && steer) this.requestPointerLockIfNeeded();
  };

  private readonly handleContextMenu = (event: MouseEvent): void => {
    if (this.scheme === 'mouse_freelook' && event.target === this.element && event.button === 2)
      event.preventDefault();
  };

  private readonly handleMouseUp = (): void => {
    this.draggingCanvas = false;
  };

  private readonly handleMouseMove = (event: MouseEvent): void => {
    if (this.away) return;
    if (!event.buttons) this.draggingCanvas = false;
    if (this.scheme === 'mouse_steer' && (this.pointerLocked || this.draggingCanvas)) {
      if (event.movementX) {
        this.useMouseAxis = true;
        if (this.driftKey) this.driftEdges |= Drift.Mouse;
      }
      this.mouse.move(event.movementX, this.mouseResponse);
      return;
    }
    if (this.scheme === 'mouse_freelook' && this.draggingCanvas) {
      this.freelookYaw = clamp(
        this.freelookYaw - event.movementX * 0.0045 * this.lookResponse,
        -1.65,
        1.65,
      );
      this.freelookPitch = clamp(
        this.freelookPitch - event.movementY * 0.003 * this.lookResponse,
        -0.35,
        0.55,
      );
    }
  };

  private readonly handlePointerLockChange = (): void => {
    const lockedNow = document.pointerLockElement === this.element;
    const wasLocked = this.pointerLocked;
    this.pointerLocked = lockedNow;
    if (lockedNow && this.away) this.suspend();
    if (!this.away && wasLocked && !lockedNow && this.scheme === 'mouse_steer') {
      this.clearKeys();
      // Chrome can consume Escape itself while locked. Only a focused
      // unlock belongs to the menu. Tab/app switches also release the lock.
      if (document.hidden || !document.hasFocus()) this.handleWindowBlur();
      else this.callbacks.onPointerLockLost?.();
    }
  };

  private setQuiet(quiet: boolean) {
    this.away = quiet;
    this.suspend();
    this.callbacks.onQuietChange?.(quiet);
  }

  private readonly handleVisibility = () => {
    if (document.hidden) this.handleWindowBlur();
  };

  private readonly handleLeave = () => {
    // Crossing a HUD element is still inside the document.
    if (document.pointerLockElement !== this.element) this.handleWindowBlur();
  };

  private readonly handleClick = (event: MouseEvent) => {
    if (!this.away) return;
    // Do not activate a HUD action underneath the returning cursor.
    event.preventDefault();
    event.stopImmediatePropagation();
    if (
      event.target !== this.element ||
      event.button !== 0 ||
      !event.detail ||
      document.hidden ||
      !document.hasFocus()
    )
      return;
    this.setQuiet(false);
    this.callbacks.onUserGesture?.();
    this.requestPointerLockIfNeeded();
  };

  private readonly handleWindowBlur = (): void => {
    if (!this.away && this.callbacks.canQuietPause?.()) this.setQuiet(true);
    else this.clearKeys();
  };
}

function applyDeadzone(value: number, deadzone: number): number {
  const abs = Math.abs(value);
  if (abs <= deadzone) return 0;
  return Math.sign(value) * ((abs - deadzone) / (1 - deadzone));
}

function hasDrivingInput(pad: Gamepad) {
  return (
    Math.abs(pad.axes[0] ?? 0) > 0.12 ||
    (pad.buttons[6]?.value ?? 0) > 0.05 ||
    (pad.buttons[7]?.value ?? 0) > 0.05 ||
    !!pad.buttons[0]?.pressed ||
    !!pad.buttons[1]?.pressed ||
    !!pad.buttons[10]?.pressed
  );
}

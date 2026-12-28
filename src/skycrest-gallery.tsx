import { useEffect, useRef, useState } from 'preact/hooks';
import type { openSkycrestRoom } from './renderer/skycrest-room';
import './hud/skycrest-gallery.css';

type Room = Awaited<ReturnType<typeof openSkycrestRoom>>;

export function SkycrestGallery({ en, disabled }: { en: boolean; disabled: boolean }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const display = useRef<HTMLDivElement>(null);
  const room = useRef<Room>();
  const [open, setOpen] = useState(false);
  const [door, setDoor] = useState(false);
  const [detail, setDetail] = useState(false);
  const [ready, setReady] = useState(false);
  const [failed, setFailed] = useState(false);
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    const stage = display.current;
    if (!open || !stage) return;
    const task = new AbortController();
    const signal = task.signal;
    setFailed(false);
    setReady(false);
    setDoor(false);
    setDetail(false);
    void import('./renderer/skycrest-room')
      .then(async ({ openSkycrestRoom }) => {
        if (signal.aborted) return;
        const session = await openSkycrestRoom(stage, signal);
        if (!signal.aborted) {
          room.current = session;
          setReady(true);
        }
      })
      .catch((error: unknown) => {
        if (signal.aborted) return;
        console.warn('Skycrest preview unavailable', error);
        setFailed(true);
      });
    return () => {
      task.abort();
      room.current = undefined;
    };
  }, [open, retry]);

  return (
    <>
      <button
        class="gt-inspect"
        type="button"
        disabled={disabled}
        onClick={() => {
          dialog.current?.showModal();
          setOpen(true);
        }}
      >
        <svg viewBox="0 0 32 24" width="26" height="20" aria-hidden="true">
          <g
            fill="none"
            stroke="currentColor"
            stroke-width="1.7"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <path d="M7 7 Q8 1 16 1 T25 7 M10 6L7 8 4 5 M2 11C0 20 32 20 30 11 M25 13l5-3 1 5" />
            <path d="M11 12l2-4h6l2 4m-11 0h12v3H10z" />
          </g>
        </svg>
        {en ? 'View in garage' : '차고에서 보기'}
      </button>
      <dialog
        ref={dialog}
        class="gt-gallery"
        aria-label={en ? 'Skycrest GT-32 garage' : 'Skycrest GT-32 차고'}
        onClose={() => setOpen(false)}
        onKeyDown={(e) => {
          e.stopPropagation();
          const step = 0.125;
          if (e.key === 'ArrowLeft') room.current?.turn(step, 0);
          else if (e.key === 'ArrowRight') room.current?.turn(-step, 0);
          else if (e.key === 'ArrowUp') room.current?.turn(0, 0.042);
          else if (e.key === 'ArrowDown') room.current?.turn(0, -0.042);
          else return;
          e.preventDefault();
        }}
      >
        <div
          class="gt-display"
          ref={display}
          onPointerDown={(e) => {
            if (e.isPrimary) e.currentTarget.setPointerCapture(e.pointerId);
          }}
          onPointerMove={(e) => {
            if (e.isPrimary && e.currentTarget.hasPointerCapture(e.pointerId))
              room.current?.turn(e.movementX * 0.006, -e.movementY * 0.004);
          }}
          onWheel={(e) => {
            e.preventDefault();
            room.current?.zoom(e.deltaY * 0.004);
          }}
        />
        <header>
          <div>
            <span>1989 / 5MT</span>
            <h2>Skycrest GT-32</h2>
          </div>
          <button type="button" autoFocus onClick={() => dialog.current?.close()}>
            {en ? 'Close' : '닫기'} ×
          </button>
        </header>
        {!ready && (
          <div class="gt-loading" role="status">
            {failed ? (
              <button type="button" onClick={() => setRetry((n) => n + 1)}>
                {en ? 'Reload car' : '차량 다시 불러오기'}
              </button>
            ) : en ? (
              'Opening garage…'
            ) : (
              '차고를 여는 중…'
            )}
          </div>
        )}
        {ready && (
          <footer>
            <span>{en ? 'Drag or use arrow keys to rotate' : '드래그 또는 방향키로 회전'}</span>
            <div>
              <button
                type="button"
                aria-label={en ? 'Zoom in' : '확대'}
                onClick={() => room.current?.zoom(-0.42)}
              >
                ＋
              </button>
              <button
                type="button"
                aria-label={en ? 'Zoom out' : '축소'}
                onClick={() => room.current?.zoom(0.42)}
              >
                −
              </button>
              <button
                type="button"
                aria-pressed={door}
                onClick={() => {
                  room.current?.door(!door);
                  setDoor(!door);
                  setDetail(false);
                }}
              >
                {door ? (en ? 'Close door' : '문 닫기') : en ? 'Open door' : '문 열기'}
              </button>
              <button
                type="button"
                aria-pressed={detail}
                onClick={() => {
                  room.current?.door(true, !detail);
                  setDoor(true);
                  setDetail(!detail);
                }}
              >
                {detail ? (en ? 'Exterior' : '차체 보기') : en ? 'Interior' : '실내 보기'}
              </button>
              <button
                type="button"
                onClick={() => {
                  room.current?.reset();
                  setDetail(false);
                  setDoor(false);
                }}
              >
                {en ? 'Reset view' : '시점 복원'}
              </button>
            </div>
          </footer>
        )}
      </dialog>
    </>
  );
}

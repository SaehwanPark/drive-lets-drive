/// <reference types="vite/client" />

declare const __DRIVE_VERSION__: string;
declare const __DRIVE_SOURCE__: Readonly<{
  commit: string;
  branch: string | null;
  dirty: boolean;
}> | null;

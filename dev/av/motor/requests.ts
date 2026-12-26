import type { Plugin } from 'vite';

// Worklet fetches don't pass through page.route. Reject only the emitted
// script on the serving side. The URL helper and the game itself stay live.
export function motorFaults() {
  const plugin: Plugin = {
    name: 'drop-motor',
    configureServer(dev) {
      dev.middlewares.use((req, res, next) => {
        const url = new URL(req.url ?? '/', 'http://localhost');
        if (!url.pathname.endsWith('pulse-processor.ts') || url.searchParams.has('url'))
          return next();
        status.urls.push(url.search);
        if (!status.offline) return next();
        status.blocked++;
        res.statusCode = 404;
        res.setHeader('Content-Type', 'text/javascript');
        res.setHeader('Cache-Control', 'no-store');
        res.end();
      });
    },
  };
  const status = { plugin, offline: false, blocked: 0, urls: [] as string[] };
  return status;
}

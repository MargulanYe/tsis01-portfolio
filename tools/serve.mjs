import http from 'node:http';
import path from 'node:path';
import fs from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../site');
const argumentsList = process.argv.slice(2);
const argumentValue = (name, fallback) => {
  const index = argumentsList.indexOf(name);
  return index >= 0 && argumentsList[index + 1] ? argumentsList[index + 1] : fallback;
};
const port = Number(argumentValue('--port', process.env.PORT || 5173));
const host = argumentValue('--host', '0.0.0.0');
const mime = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon', '.txt': 'text/plain; charset=utf-8', '.json': 'application/json; charset=utf-8' };
http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, 'http://localhost');
    if (url.pathname === '/__qa__/harness.html') {
      const bytes = await fs.readFile(path.resolve(root, '../tools/qa-harness.html'));
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
      res.end(bytes);
      return;
    }
    if (url.pathname === '/__qa__/deny-storage.js') {
      res.writeHead(200, { 'Content-Type': 'text/javascript; charset=utf-8', 'Cache-Control': 'no-store' });
      res.end("Object.defineProperty(window, 'localStorage', { configurable: true, get() { throw new DOMException('Storage denied by local QA fixture', 'SecurityError'); } });");
      return;
    }
    if (url.pathname === '/__qa__/blocked-content' || url.pathname === '/__qa__/denied-storage') {
      const html = await fs.readFile(path.resolve(root, 'index.html'), 'utf8');
      let instrumented = url.pathname === '/__qa__/blocked-content'
        ? html.replace(/<script\b[^>]*src=["']assets\/content\.js["'][^>]*>\s*<\/script>/i, '')
        : html.replace('</head>', '<script src="/__qa__/deny-storage.js"></script></head>');
      instrumented = instrumented
        .replaceAll('href="assets/', 'href="/assets/').replaceAll('src="assets/', 'src="/assets/');
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
      res.end(instrumented);
      return;
    }
    const requested = decodeURIComponent(url.pathname === '/' ? '/index.html' : url.pathname);
    const target = path.resolve(root, '.' + requested);
    if (!target.startsWith(root + path.sep)) throw new Error('outside-root');
    const bytes = await fs.readFile(target);
    res.writeHead(200, { 'Content-Type': mime[path.extname(target)] || 'application/octet-stream', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' });
    res.end(bytes);
  } catch {
    try {
      const fallback = await fs.readFile(path.resolve(root, '404.html'));
      res.writeHead(404, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
      res.end(fallback);
    } catch {
      res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end('404 - File not found');
    }
  }
}).listen(port, host, () => process.stdout.write(`Portfolio preview: http://${host}:${port}\n`));

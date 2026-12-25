'use strict';
// GRAMMAR KNIGHT: keeps the game's files on this device, so that opening the game again does not download them again.
// Big files (3D models, pictures, music and voices) have a mark in their address (?v=...). They come from the device. A new mark means a new file.
// The page and the small code files are always checked with the server first, so an update is seen at once. Without internet the kept copies are used.
// Players, coins and scores are not kept here (they are in localStorage), so clearing this never touches them.
const BOX = 'grammar-knight-files', SMALL = /\/($|index\.html$|[\w-]+\.(js|webmanifest)$|icons\/|lib\/[\w-]+\.woff2$)/, HOME = new URL('./', self.location).pathname;
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
const put = async (req, res) => { if (res.status === 200 && res.type === 'basic') try { await (await caches.open(BOX)).put(req, res); } catch (e) {} }; // a full disk must not stop the game
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== self.location.origin || !u.pathname.startsWith(HOME)) return; const path = u.pathname.slice(HOME.length - 1);
  if (u.searchParams.has('v')) e.respondWith((async () => { const have = await caches.match(e.request, { cacheName: BOX }); if (have) return have; const res = await fetch(e.request); e.waitUntil(put(e.request, res.clone())); return res; })());
  else if (SMALL.test(path) && !path.endsWith('/sw.js')) e.respondWith((async () => {
    const key = u.origin + u.pathname; try { const res = await fetch(key, { cache: 'no-cache', credentials: 'same-origin' }); e.waitUntil(put(key, res.clone())); return res; }
    catch (err) { const have = await caches.match(key, { cacheName: BOX }) || (e.request.mode === 'navigate' && await caches.match(u.origin + HOME, { cacheName: BOX })); if (have) return have; throw err; }
  })());
});
// The page sends the list of everything it uses. What is missing is stored (mostly from the browser's own memory of this visit), and old versions are removed.
self.addEventListener('message', e => {
  if (!e.data || !e.data.keep) return; e.waitUntil((async () => {
    const box = await caches.open(BOX), want = new Set(e.data.keep), known = new Set(e.data.known), bare = u => u.split('?')[0], newer = new Map(e.data.known.map(u => [bare(u), u]));
    for (const r of await box.keys()) { const u = new URL(r.url); if (u.searchParams.has('v') && !known.has(r.url)) { await box.delete(r); if (newer.has(bare(r.url))) want.add(newer.get(bare(r.url))); } } // a file that was kept here: also its new version
    for (const url of want) if (!await box.match(url)) try { await put(url, await fetch(url)); } catch (err) {}
    if (e.source) e.source.postMessage({ kept: true });
  })());
});

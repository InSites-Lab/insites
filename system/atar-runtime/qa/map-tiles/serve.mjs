// Browser check for the local tile pack (host.mapTiles), with no network tile source involved.
//
//   npm run qa:map-tiles        build, then serve http://127.0.0.1:4178/
//   node qa/map-tiles/serve.mjs --plan    print the tile count of the fixture pack and exit
//
// Every page is served with  Content-Security-Policy: img-src 'self' data:; connect-src 'none'
// which is the part of a Claude artifact's policy that matters to a map: images from another
// origin are refused. Add &csp=off to a page URL to serve it without the header.
//
// The tiles are generated here, each one a coloured square carrying its own z/x/y, so a tile in the
// wrong place is visible. No tile server is contacted.
//
// What to check in the browser, per page:
//   embedded / beside   the map draws; dragging and the wheel change centre and zoom; zoom stops at
//                       the pack's levels; panning stops at its bounds; the attribution is shown;
//                       no image request leaves this origin.
//   none                no pack: live tiles are refused by the policy, and after the tile timeout the
//                       schematic map replaces them — today's behaviour inside an artifact.
//   none + csp=off      no pack on an ordinary page: live tiles load, as they always have.
import http from 'node:http';
import zlib from 'node:zlib';
import { readFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const bundlePath = join(here, '..', '..', 'dist', 'atar-runtime.umd.js');
const PORT = Number(process.env.PORT) || 4178;

// ── Fixture: three points some 25 km apart ──
const POINTS = [
  { id: 'a', name: 'Site A', lat: 33.0245, lng: 35.5775 },
  { id: 'b', name: 'Site B', lat: 33.2424, lng: 35.5747 },
  { id: 'c', name: 'Site C', lat: 33.0603, lng: 35.6044 }
];
const MIN_ZOOM = 9, MAX_ZOOM = 15;
const ATTRIBUTION = [{ text: 'Synthetic test tiles', url: 'https://example.org/' }, 'generated locally, no map data'];

// ── Which tiles a pack around these points holds ──
// Up to the zoom at which all points fit one map panel, the pack covers that panel around all of
// them; above it, one panel around each point. A raster tile is 256 px and its zoom is the map's.
const TILE = 256, PANEL_W = 1000, PANEL_H = 600;
const tileX = (lng, z) => (lng + 180) / 360 * 2 ** z;
const tileY = (lat, z) => { const r = lat * Math.PI / 180; return (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * 2 ** z; };
const lngOf = (x, z) => x / 2 ** z * 360 - 180;
const latOf = (y, z) => Math.atan(Math.sinh(Math.PI * (1 - 2 * y / 2 ** z))) * 180 / Math.PI;

function fitZoom(points) {
  if (points.length < 2) return 13;
  for (let z = 18; z >= 0; z--) {
    const xs = points.map((p) => tileX(p.lng, z) * TILE), ys = points.map((p) => tileY(p.lat, z) * TILE);
    if ((Math.max(...xs) - Math.min(...xs)) * 1.24 <= PANEL_W && (Math.max(...ys) - Math.min(...ys)) * 1.24 <= PANEL_H) return Math.min(12, z);
  }
  return 0;
}

function planPack(points, minZoom, maxZoom) {
  const fit = fitZoom(points), keys = new Set();
  const hx = PANEL_W / 2 / TILE, hy = PANEL_H / 2 / TILE;
  const box = (xs, ys, z) => {
    for (let x = Math.floor(Math.min(...xs) - hx); x <= Math.floor(Math.max(...xs) + hx); x++)
      for (let y = Math.floor(Math.min(...ys) - hy); y <= Math.floor(Math.max(...ys) + hy); y++) keys.add(z + '/' + x + '/' + y);
  };
  for (let z = minZoom; z <= maxZoom; z++) {
    if (z <= fit && points.length > 1) box(points.map((p) => tileX(p.lng, z)), points.map((p) => tileY(p.lat, z)), z);
    else points.forEach((p) => box([tileX(p.lng, z)], [tileY(p.lat, z)], z));
  }
  // Bounds: the ground covered at the zoom where all points fit, so panning stays near them.
  const zb = Math.max(minZoom, Math.min(maxZoom, fit));
  const at = [...keys].filter((k) => k.startsWith(zb + '/')).map((k) => k.split('/').map(Number));
  const x0 = Math.min(...at.map((k) => k[1])), x1 = Math.max(...at.map((k) => k[1])) + 1;
  const y0 = Math.min(...at.map((k) => k[2])), y1 = Math.max(...at.map((k) => k[2])) + 1;
  return { fit, keys, bounds: [[latOf(y1, zb), lngOf(x0, zb)], [latOf(y0, zb), lngOf(x1, zb)]] };
}

// ── A tile image: a tinted square with a border and its own z/x/y written on it ──
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
function crc32(buf) { let c = 0xFFFFFFFF; for (const b of buf) c = CRC[(c ^ b) & 0xFF] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
function chunk(type, data) {
  const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
  const body = Buffer.concat([Buffer.from(type, 'ascii'), data]);
  const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(body));
  return Buffer.concat([len, body, crc]);
}
const FONT = { 0: '111101101101111', 1: '010110010010111', 2: '111001111100111', 3: '111001111001111', 4: '101101111001001', 5: '111100111001111', 6: '111100111101111', 7: '111001001001001', 8: '111101111101111', 9: '111101111001111', '/': '001001010100100' };
const TINTS = [[219, 234, 254], [220, 252, 231], [254, 243, 199], [252, 231, 243], [237, 233, 254], [207, 250, 254], [254, 226, 226]];

function tilePng(z, x, y) {
  const label = z + '/' + x + '/' + y, S = 4;
  const tint = TINTS[z % TINTS.length], shade = (x + y) % 2 ? 0 : 14;
  const ink = (px, py) => {
    const cx = Math.floor((px - 12) / S), cy = Math.floor((py - 12) / S);
    if (cx < 0 || cy < 0 || cy >= 5) return false;
    const i = Math.floor(cx / 4), col = cx % 4, glyph = FONT[label[i]];
    return !!glyph && col < 3 && glyph[cy * 3 + col] === '1';
  };
  const raw = Buffer.alloc((TILE * 3 + 1) * TILE);
  for (let py = 0; py < TILE; py++) {
    const o = py * (TILE * 3 + 1);
    for (let px = 0; px < TILE; px++) {
      const edge = px === 0 || py === 0;
      const c = ink(px, py) ? [30, 41, 59] : edge ? [100, 116, 139] : tint.map((v) => v - shade);
      raw[o + 1 + px * 3] = c[0]; raw[o + 2 + px * 3] = c[1]; raw[o + 3 + px * 3] = c[2];
    }
  }
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(TILE, 0); ihdr.writeUInt32BE(TILE, 4); ihdr[8] = 8; ihdr[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
}

// ── Pages ──
const pack = planPack(POINTS, MIN_ZOOM, MAX_ZOOM);

if (process.argv.includes('--plan')) {
  const byZoom = {};
  pack.keys.forEach((k) => { const z = k.split('/')[0]; byZoom[z] = (byZoom[z] || 0) + 1; });
  console.log('zoom ' + MIN_ZOOM + '..' + MAX_ZOOM + ', all points fit at zoom ' + pack.fit + ': ' + pack.keys.size + ' tiles');
  console.log(Object.keys(byZoom).map((z) => 'z' + z + ': ' + byZoom[z]).join('  '));
  process.exit(0);
}

function mapTiles(mode) {
  if (mode === 'none') return null;
  const base = { minZoom: MIN_ZOOM, maxZoom: MAX_ZOOM, bounds: pack.bounds, attribution: ATTRIBUTION };
  if (mode === 'beside') return Object.assign({ urlTemplate: 'tiles/{z}/{x}/{y}.png' }, base);
  const tiles = {};
  pack.keys.forEach((k) => { const [z, x, y] = k.split('/').map(Number); tiles[k] = 'data:image/png;base64,' + tilePng(z, x, y).toString('base64'); });
  return Object.assign({ tiles }, base);
}

function fixture(type) {
  if (type === 'collection') {
    return {
      type: 'collection',
      collection: { name: 'Map tile fixture', itemCount: POINTS.length },
      sites: POINTS.map((p, i) => ({ id: p.id, name: p.name, lat: p.lat, lng: p.lng, depth: ['rich', 'medium', 'thin'][i], values: { Historical: 'e' } }))
    };
  }
  return {
    type: 'assessment',
    asset: { name: POINTS[0].name, location: 'Fixture', coordinateSource: 'fixture' },
    coordinates: { lat: POINTS[0].lat, lng: POINTS[0].lng },
    comparative: { summary: '', sites: POINTS.slice(1).map((p) => ({ name: p.name, coordinates: { lat: p.lat, lng: p.lng } })) }
  };
}

function page(mode, type) {
  const tiles = mapTiles(mode);
  return '<!doctype html><html><head><meta charset="utf-8"><title>map tiles: ' + mode + ' / ' + type + '</title>' +
    '<style>html,body{margin:0;height:100%}#app{height:100vh}</style></head><body><div id="app"></div>' +
    '<script src="atar-runtime.umd.js"></script><script>\n' +
    'var DATA = ' + JSON.stringify(fixture(type)) + ';\n' +
    'var MAP_TILES = ' + JSON.stringify(tiles) + ';\n' +
    'window.__mount = AtarRuntime.mount(document.getElementById("app"), DATA, MAP_TILES ? { mapTiles: MAP_TILES } : {});\n' +
    '</script></body></html>';
}

function index() {
  const row = (mode, label) => '<li>' + label + ': ' + ['assessment', 'collection'].map((t) =>
    '<a href="page?mode=' + mode + '&type=' + t + '">' + t + '</a>').join(' · ') +
    (mode === 'none' ? ' · <a href="page?mode=none&type=assessment&csp=off">assessment, no policy</a>' : '') + '</li>';
  return '<!doctype html><meta charset="utf-8"><title>map tiles check</title><body style="font:15px system-ui;padding:24px">' +
    '<h1 style="font-size:18px">Local tile pack: browser check</h1>' +
    '<p>Pages are served with <code>img-src \'self\' data:; connect-src \'none\'</code>. Open the Map tab.</p><ul>' +
    row('embedded', 'Tiles embedded in the page') + row('beside', 'Tiles as files beside the page') + row('none', 'No pack') + '</ul></body>';
}

http.createServer((req, res) => {
  const url = new URL(req.url, 'http://127.0.0.1');
  const send = (code, type, body, csp) => {
    const headers = { 'Content-Type': type, 'Cache-Control': 'no-store' };
    if (csp) headers['Content-Security-Policy'] = "img-src 'self' data:; connect-src 'none'";
    res.writeHead(code, headers); res.end(body);
  };
  if (url.pathname === '/') return send(200, 'text/html; charset=utf-8', index(), true);
  if (url.pathname === '/page') {
    const mode = ['embedded', 'beside', 'none'].includes(url.searchParams.get('mode')) ? url.searchParams.get('mode') : 'embedded';
    const type = url.searchParams.get('type') === 'collection' ? 'collection' : 'assessment';
    return send(200, 'text/html; charset=utf-8', page(mode, type), url.searchParams.get('csp') !== 'off');
  }
  if (url.pathname === '/atar-runtime.umd.js') {
    if (!existsSync(bundlePath)) return send(500, 'text/plain', 'dist/atar-runtime.umd.js is missing: run npm run build');
    return send(200, 'text/javascript; charset=utf-8', readFileSync(bundlePath));
  }
  const m = url.pathname.match(/^\/tiles\/(\d+)\/(\d+)\/(\d+)\.png$/);
  if (m && pack.keys.has(m[1] + '/' + m[2] + '/' + m[3])) return send(200, 'image/png', tilePng(+m[1], +m[2], +m[3]));
  send(404, 'text/plain', 'not found');
}).listen(PORT, '127.0.0.1', () => console.log('map tiles check: http://127.0.0.1:' + PORT + '/'));

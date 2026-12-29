// dist/ içindeki dosyaların listesini (SHA-256 + boyut) dist/manifest.json olarak yazar; Full HD paketinin listesini de tazeler.
import fs from 'node:fs'; import path from 'node:path'; import { createHash } from 'node:crypto';
const root = path.resolve(import.meta.dirname, '../..'), sha = f => createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
export const list = (d, skip) => walk(d).map(f => path.relative(d, f).split(path.sep).join('/')).filter(p => !skip.includes(p) && !p.endsWith('.map')).sort().map(p => ({ p, h: sha(path.join(d, p)), s: fs.statSync(path.join(d, p)).size }));
const V = JSON.parse(fs.readFileSync(path.join(root, 'version.json')));
const kod = /VERSION = '([^']+)'/.exec(fs.readFileSync(path.join(root, 'client/src/game/data.js'), 'utf8'))[1]; if (kod !== V.version) throw new Error(`version.json ${V.version}, data.js ${kod}`);
export function make(dist = path.join(root, 'dist')) {
  const files = list(dist, ['manifest.json']), mf = path.join(dist, 'manifest.json');
  const build = process.env.DBC_BUILD || new Date().toISOString().slice(0, 16); const m = { version: V.version, build, minShell: V.minShell, apk: V.apk, news: JSON.parse(fs.readFileSync(path.join(root, 'haberler.json'))), files };
  fs.writeFileSync(mf, JSON.stringify(m)); return m;
}
export function pack(d = path.join(root, 'dist-packs/fullhd')) { const files = list(d, ['pack.json']); fs.writeFileSync(path.join(d, 'pack.json'), JSON.stringify({ v: 1, files })); return files; }
if (import.meta.main ?? process.argv[1] === import.meta.filename) { const m = make(), p = pack(), mb = l => (l.reduce((a, f) => a + f.s, 0) / 1048576).toFixed(1) + ' MB'; console.log(`v${m.version} ${m.build}: ${m.files.length} dosya, ${mb(m.files)} · Full HD ${p.length} dosya, ${mb(p)}`); }

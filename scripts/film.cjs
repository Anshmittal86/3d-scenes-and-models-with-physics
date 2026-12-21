// Film a scene straight from its canvas. Frames already on disk are skipped, so a stopped run carries on where it was.
//   node film.cjs <scene> <outDir> <first> <end> [step] [propsJSON]     run from the project folder; 30 frames = 1 s
//   node film.cjs highland out/mist 0 150 1 '{"preset":"cold_mist"}'
// Needs esbuild (comes with @remotion/cli, or npm i esbuild) and playwright. CHROME=/path picks the browser.
const fs = require('fs'), path = require('path'), {execSync} = require('child_process');
const find = (n) => { for (const d of [process.cwd() + '/node_modules', execSync('npm root -g').toString().trim()]) { const p = path.join(d, n); if (fs.existsSync(p)) return p; } throw new Error(`Install ${n} first: npm i ${n}`); };
const [scene, out, a, b, step = '1', props = '{}'] = process.argv.slice(2);
if (!b) { console.log('usage: node film.cjs <scene> <outDir> <first> <end> [step] [propsJSON]'); process.exit(1); }
(async () => {
  fs.mkdirSync(out, {recursive: true});
  const todo = []; for (let f = +a; f < +b; f += +step) if (!fs.existsSync(path.join(out, `${String(f).padStart(4, '0')}.jpg`))) todo.push(f);
  if (!todo.length) { console.log('all frames are there'); return; }
  const js = require(find('esbuild')).buildSync({entryPoints: ['src/scenes.ts'], bundle: true, write: false, logLevel: 'error'}).outputFiles[0].text;
  const br = await require(find('playwright')).chromium.launch({executablePath: process.env.CHROME || undefined, args: ['--enable-unsafe-swiftshader']});
  const p = await br.newPage(); p.setDefaultTimeout(900000); p.on('pageerror', (e) => console.log('PAGE ERROR', e.message));
  await p.setContent('<body></body>'); await p.addScriptTag({content: js});
  let t0 = Date.now(), n = 0;
  for (const f of todo) {
    const d = await p.evaluate(([s, t, q]) => window.shot(s, t, q), [scene, f / 30, JSON.parse(props || '{}')]);
    const o = path.join(out, `${String(f).padStart(4, '0')}.jpg`); fs.writeFileSync(o + '.part', Buffer.from(d.split(',')[1], 'base64')); fs.renameSync(o + '.part', o);
    if (n++ === 0) { console.log(`painted + first frame: ${((Date.now() - t0) / 1000).toFixed(0)} s`); t0 = Date.now(); }
    else if (n % 20 === 0) console.log(`frame ${f}, ${((Date.now() - t0) / (n - 1) / 1000).toFixed(1)} s per frame, ${todo.length - n} left`);
  }
  await br.close(); console.log(`done: ${n} frames`);
})().catch((e) => { console.error('FAILED', e.message); process.exit(1); });
